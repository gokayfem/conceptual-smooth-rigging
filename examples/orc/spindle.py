"""Interpolate anatomical frames along a loaded limb, anchored to both ends."""

import bpy as b
import numpy as np
from mantle import Graph, GEOM, F, reader, split, basis, provenance


def install(obj, rig, bones, pivot, tip, rest, fields, name, strength=1.0):
    X = basis(tip - pivot, None)
    length = np.linalg.norm(tip - pivot)
    cloud = b.data.meshes.new(name + " | Sensors")
    marks = [pivot, pivot + 12 * X[:, 0], pivot + 12 * X[:, 1]]
    cloud.from_pydata(marks * 3, [], [])
    probe = b.data.objects.new(name + " | Probe", cloud)
    b.context.scene.collection.objects.link(probe)
    probe.parent = rig
    probe.matrix_basis = rig.matrix_world.inverted() @ obj.matrix_world
    probe.hide_render = True
    probe.hide_set(True)
    probe.hide_select = True
    for j, key in enumerate(bones):
        probe.vertex_groups.new(name=key).add(
            list(range(3 * j, 3 * j + 3)), 1, "REPLACE"
        )
    probe.modifiers.new("Read movement", "ARMATURE").object = rig
    data = [
        ("arm", fields[:, 0]),
        ("roll", fields[:, 1]),
        ("swing", fields[:, 2]),
        ("elbow", fields[:, 3]),
        ("lever", (rest - tip) @ X),
    ]
    for k, v in data:
        a = obj.data.attributes.new(
            name + "." + k, "FLOAT" if v.ndim == 1 else "FLOAT_VECTOR", "POINT"
        )
        a.data.foreach_set(
            "value" if v.ndim == 1 else "vector", np.asarray(v, "f").ravel()
        )
    g = Graph(
        name + " | Section frames", [("Skin", GEOM), ("Strength", F)], [("Skin", GEOM)]
    )
    f = g.sockets[("INPUT", "Strength")]
    f.default_value = strength
    f.min_value = 0.0
    f.max_value = 1.0
    geo = g.make(
        "GeometryNodeObjectInfo",
        (0, 3),
        {0: probe},
        "Three bone frames",
        "Geometry",
        transform_space="RELATIVE",
    )
    read = reader(name + " | Basis")
    origin, R = g.group(read, (1, 1), {0: geo, 1: 0}, "Shoulder girdle")[:2]
    second, H = g.group(read, (1, 3), {0: geo, 1: 3}, "Upper arm")[:2]
    _, E = g.group(read, (1, 5), {0: geo, 1: 6}, "Elbow helper")[:2]
    dec = g.group(
        split(name + " | Separate swing from roll", (154, 177), (21, 44)),
        (2, 4),
        {0: R, 1: H},
    )

    def attr(k, j, x):
        return g.make(
            "GeometryNodeInputNamedAttribute",
            (j, x),
            {"Name": name + "." + k},
            data_type="FLOAT_VECTOR" if k == "lever" else "FLOAT",
        )

    swing = attr("swing", 2, 2)
    phi = g.calc("MULTIPLY", (3, 3), swing, dec[2])
    rho = g.calc("MULTIPLY", (3, 6), attr("roll", 2, 7), dec[3])
    a = g.make("FunctionNodeAxisAngleToRotation", (4, 3), {0: dec[1], 1: phi})
    z = g.make("FunctionNodeAxisAngleToRotation", (4, 6), {0: (1.0, 0.0, 0.0), 1: rho})

    def comb(j, prev, q):
        return g.make(
            "FunctionNodeRotateRotation",
            (j, 3),
            {0: prev, 1: q},
            rotation_space="LOCAL",
        )

    ray = comb(6, comb(5, R, a), z)
    # Interpolate frames, not opposing positions. The radial section remains rigid internally.
    mix = g.node("ShaderNodeMix", 7, 5, "Toward the hinge", data_type="ROTATION")
    g.wire(mix, 0, attr("elbow", 6, 6))
    for sk, v in [("A", ray), ("B", E)]:
        g.nt.links.new(
            v, next(p for p in mix.inputs if p.name == sk and p.type == "ROTATION")
        )
    rot = next(p for p in mix.outputs if p.type == "ROTATION")
    delta = g.vec("SUBTRACT", (3, 1), second, origin)
    along = g.vec("SCALE", (4, 1), delta, swing)
    center = g.vec("ADD", (5, 1), origin, along)
    a = g.apply((7, 2), (float(length), 0.0, 0.0), ray)
    end = g.vec("ADD", (8, 1), center, a)
    v = g.apply((8, 4), attr("lever", 7, 8), rot)
    goal = g.vec("ADD", (9, 2), end, v)
    pos = g.make("GeometryNodeInputPosition", (9, 4), {})
    offset = g.vec("SUBTRACT", (10, 3), goal, pos)
    a = g.calc("MULTIPLY", (8, -1), g.inp.outputs[1], dec[4])
    if name == "Frame.R":
        # The bare side already carries pose-dependent rib compression.
        # Leave it intact for modest shoulder turns. The split group uses
        # the shortest relative rotation between the two bone frames.
        a = g.calc("MULTIPLY", (9, -0.85), a, dec[5], "Preserve modest turns")
    mask = attr("arm", 9, -2)
    amount = g.calc("MULTIPLY", (10, 0), a, mask)
    chosen = g.calc("GREATER_THAN", (11, -1), mask, 1.0e-7)
    scaled = g.vec("SCALE", (11, 2), offset, amount)
    ret = g.make(
        "GeometryNodeSetPosition",
        (12, -1),
        {"Geometry": g.inp.outputs[0], "Selection": chosen, "Offset": scaled},
    )
    g.nt["bind_sha256"] = provenance(obj.data, rest)[1]
    if name == "Frame.R":
        fair = obj.modifiers["Mantle"].node_group.nodes["Fair"].node_tree
        tension = g.calc(
            "MULTIPLY", (11, 7), a, dec[5], "Respond to the shoulder rotation"
        )
        tension = g.calc(
            "MULTIPLY", (12, 7), tension, 0.59, "Limit change to tissue thickness"
        )

        ret = g.group(
            fair, (13, 2), {0: ret, 1: tension}, "Release compression at the upper end"
        )[0]

    return g.finish(13, -1, ret)
