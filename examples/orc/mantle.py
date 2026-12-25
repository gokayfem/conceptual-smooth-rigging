"""Live two-bone replacement term for linear armature skinning.
Coordinates are mesh-local. See install() for the required bind convention.
Blender 5.2. No script, handler or driver is needed for playback.
"""

import bpy
import numpy as np
from math import radians
from hashlib import sha256

GEOM = "NodeSocketGeometry"
VEC = "NodeSocketVector"
ROT = "NodeSocketRotation"
F = "NodeSocketFloat"


class Graph:
    def __init__(self, name, inputs, outputs):
        self.nt = bpy.data.node_groups.new(name, "GeometryNodeTree")
        self.sockets = {}
        for mode, items in [("INPUT", inputs), ("OUTPUT", outputs)]:
            for key, typ in items:
                self.sockets[(mode, key)] = self.nt.interface.new_socket(
                    name=key, socket_type=typ, in_out=mode
                )
        self.inp = self.node("NodeGroupInput", 0, 0)
        self.out = self.node("NodeGroupOutput", 1, 0)

    def node(self, kind, x, y, label="", **kwargs):
        n = self.nt.nodes.new(kind)
        for key, v in kwargs.items():
            setattr(n, key, v)
        n.location = (x * 235, -y * 190)
        n.label = label
        n.width = 192
        return n

    def wire(self, n, key, val):
        if isinstance(val, bpy.types.NodeSocket):
            self.nt.links.new(val, n.inputs[key])
        else:
            n.inputs[key].default_value = val

    def make(self, kind, loc, vals, label="", out=0, **kw):
        n = self.node(kind, *loc, label, **kw)
        for k, v in vals.items():
            self.wire(n, k, v)
        return n.outputs[out]

    def group(self, tree, loc, vals, label=""):
        n = self.node("GeometryNodeGroup", *loc, label, node_tree=tree)
        for k, v in vals.items():
            self.wire(n, k, v)
        return n.outputs

    def vec(self, op, loc, a, b, label=""):
        return self.make(
            "ShaderNodeVectorMath",
            loc,
            {0: a, "Scale" if op == "SCALE" else 1: b},
            label,
            "Value" if op == "DOT_PRODUCT" else "Vector",
            operation=op,
        )

    def calc(self, op, loc, a, b, label=""):
        return self.make("ShaderNodeMath", loc, {0: a, 1: b}, label, operation=op)

    def apply(self, loc, v, rot, label=""):
        return self.make("FunctionNodeRotateVector", loc, {0: v, 1: rot}, label)

    def ramp(self, loc, v, limits, label, reverse=False):
        return self.make(
            "ShaderNodeMapRange",
            loc,
            {
                "Value": v,
                "From Min": radians(limits[0]),
                "From Max": radians(limits[1]),
                "To Min": float(reverse),
                "To Max": float(not reverse),
            },
            label,
            interpolation_type="SMOOTHSTEP",
            clamp=True,
        )

    def finish(self, x, y, *args):
        for i, val in enumerate(args):
            self.wire(self.out, i, val)
        self.out.location = (x * 235, -y * 190)
        for n in self.nt.nodes:
            n.select = False
            for so in n.outputs:
                if not so.is_linked:
                    so.hide = True
        return self.nt


def reader(name):
    g = Graph(
        name,
        [("Probes", GEOM), ("First point", "NodeSocketInt")],
        [("Origin", VEC), ("Rotation", ROT)],
    )
    geo, k = g.inp.outputs[:2]
    pos = g.make("GeometryNodeInputPosition", (0, 1.3), {})
    sides = []
    for j in range(3):
        idx = k if j == 0 else g.calc("ADD", (1, j * 1.7), k, j)
        p = g.make(
            "GeometryNodeSampleIndex",
            (2, j * 1.7),
            {0: geo, 1: pos, 2: idx},
            ["Center", "Along arm", "Across arm"][j],
            data_type="FLOAT_VECTOR",
            domain="POINT",
        )
        if j == 0:
            o = p
        else:
            sides.append(g.vec("SUBTRACT", (3, j * 1.7), p, o))
    n = g.node("FunctionNodeAxesToRotation", 4, 2, "Rigid bone frame")
    n.secondary_axis = "Y"
    n.primary_axis = "X"
    g.wire(n, 0, sides[0])
    g.wire(n, 1, sides[1])
    return g.finish(5, 0, o, n.outputs[0])


def split(name, guard, bias_on):
    g = Graph(
        name,
        [("Parent", ROT), ("Child", ROT)],
        [
            ("Relative", ROT),
            ("Swing axis", VEC),
            ("Swing", F),
            ("Twist", F),
            ("Branch guard", F),
            ("Shape strength", F),
        ],
    )
    b, c = g.inp.outputs[:2]
    ib = g.make("FunctionNodeInvertRotation", (1, -0.4), {0: b})
    r = g.make(
        "FunctionNodeRotateRotation",
        (2, 0),
        {0: ib, 1: c},
        "Child in parent frame",
        rotation_space="LOCAL",
    )
    # Shortest swing of local X; sign of the quaternion never enters.
    x = (1.0, 0.0, 0.0)
    rx = g.apply((3, 0.65), x, r)
    ax = g.vec("CROSS_PRODUCT", (4, 0.5), x, rx, "Swing axis")
    length = g.make(
        "ShaderNodeVectorMath", (5, 1.65), {0: ax}, out="Value", operation="LENGTH"
    )
    cos = g.vec("DOT_PRODUCT", (4, 2.05), x, rx)
    a = g.calc("ARCTAN2", (6, 1.8), length, cos, "Swing angle")
    # Quaternion twist projection onto local X has coordinates (w,x,0,0).
    # atan2(2*w*x, w*w-x*x) keeps the result invariant under q -> -q.
    wv = g.make("FunctionNodeRotationToQuaternion", (3, 3.8), {0: r}, out="W")
    xv = wv.node.outputs["X"]
    wx = g.calc("MULTIPLY", (4, 3.7), wv, xv)
    ww = g.calc("MULTIPLY", (4, 4.8), wv, wv)
    xx = g.calc("MULTIPLY", (4, 5.9), xv, xv)
    nom = g.calc("MULTIPLY", (5, 3.7), wx, 2)
    den = g.calc("SUBTRACT", (5, 4.9), ww, xx)
    t = g.calc("ARCTAN2", (6, 4), nom, den, "Signed twist")
    abs_t = g.make("ShaderNodeMath", (7, 4), {0: t}, operation="ABSOLUTE")
    gain_a = g.ramp((8, 2), a, guard, "Swing limit", True)
    gain_t = g.ramp((8, 4), abs_t, guard, "Twist limit", True)
    fade = g.calc("MULTIPLY", (9, 3), gain_a, gain_t, "Before a half turn")
    abs_w = g.make("ShaderNodeMath", (4, 7.2), {0: wv}, operation="ABSOLUTE")
    half_angle = g.make("ShaderNodeMath", (5, 7.2), {0: abs_w}, operation="ARCCOSINE")
    angle = g.calc("MULTIPLY", (6, 7.2), half_angle, 2, "Relative rotation")
    bias = g.ramp((8, 7.2), angle, bias_on, "Activate rest correction")
    return g.finish(10, 0, r, ax, a, t, fade, bias)


def correction(name):
    g = Graph(
        name,
        [
            ("Parent", ROT),
            ("Relative", ROT),
            ("Origin shift", VEC),
            ("Bind vector", VEC),
            ("Swing axis", VEC),
            ("Swing", F),
            ("Twist", F),
            ("Old share", F),
            ("Swing share", F),
            ("Twist share", F),
            ("Rest correction", VEC),
        ],
        [("Delta", VEC)],
    )
    rot, r, shift, bv, ax, a, phi, t, s, u = g.inp.outputs[:10]
    # Offset between old and new blended bone origins.
    d = g.calc("SUBTRACT", (1, -1), s, t)
    translation = g.vec("SCALE", (2, -1), shift, d, "Pivot shift")
    # In parent space the old contribution is v + t*(Qv-v).
    rb = g.apply((1, 0.25), bv, r)
    db = g.vec("SUBTRACT", (2, 0.25), rb, bv)
    blend = g.vec("SCALE", (3, 0.25), db, t)
    old = g.vec("ADD", (4, 0.25), bv, blend, "Old linear blend")
    # Interpolated twist followed by swing.
    tu = g.calc("MULTIPLY", (1, 1.9), phi, u, "Spread twist")
    sa = g.calc("MULTIPLY", (1, 3.2), a, s, "Spread swing")
    rt = g.make(
        "FunctionNodeAxisAngleToRotation", (2, 1.8), {0: (1.0, 0.0, 0.0), 1: tu}
    )
    rs = g.make("FunctionNodeAxisAngleToRotation", (2, 3.25), {0: ax, 1: sa})
    revised = g.vec("ADD", (2, 4.7), bv, g.inp.outputs[10], "Adjusted bind vector")
    b1 = g.apply((3, 1.85), revised, rt, "Twisted bind vector")
    new = g.apply((4, 1.85), b1, rs, "Add swing")
    local = g.vec("SUBTRACT", (5, 1), new, old)
    delta = g.apply((6, 1), local, rot, "Into mesh coordinates")
    result = g.vec("ADD", (7, -0.6), translation, delta)
    return g.finish(8, -0.6, result)


def tree(name, probe, use_bias, guard, bias_on):
    g = Graph(name, [("Geometry", GEOM), ("Strength", F)], [("Geometry", GEOM)])
    strength = g.sockets[("INPUT", "Strength")]
    strength.min_value = 0.0
    strength.max_value = 1.0
    strength.default_value = 1.0
    strength.description = (
        "Blend between the original armature and the redistributed shoulder motion"
    )
    g.nt.is_modifier = True
    src = g.make(
        "GeometryNodeObjectInfo",
        (0, 2),
        {0: probe},
        "Posed points",
        "Geometry",
        transform_space="RELATIVE",
    )
    read = reader(name + " | Bone frame")
    ob, rb = g.group(read, (1, 1.6), {0: src, 1: 0}, "Shoulder frame")[:2]
    oc, rc = g.group(read, (1, 3), {0: src, 1: 3}, "Arm frame")[:2]
    shift = g.vec("SUBTRACT", (2, 1.4), oc, ob)
    dec = g.group(
        split(name + " | Decompose", guard, bias_on),
        (2, 3),
        {0: rb, 1: rc},
        "Separate swing and twist",
    )

    def attr(key, loc, kind="FLOAT"):
        return g.make(
            "GeometryNodeInputNamedAttribute",
            loc,
            {"Name": name + "." + key},
            data_type=kind,
        )

    bv = attr("bind", (3, 4.9), "FLOAT_VECTOR")
    t = attr("original", (3, 6.0))
    s = attr("swing", (3, 7.1))
    u = attr("twist", (3, 8.2))
    bias = (0.0, 0.0, 0.0)
    if use_bias:
        bias = g.vec(
            "SCALE",
            (4, 9.3),
            attr("shape", (2, 9.3), "FLOAT_VECTOR"),
            dec[5],
            "Extra rest offset",
        )
    delta = g.group(
        correction(name + " | Interpolate"),
        (5, 3),
        dict(enumerate([rb, dec[0], shift, bv, dec[1], dec[2], dec[3], t, s, u, bias])),
        "Replacement offset",
    )[0]
    mask = attr("mask", (4, 2))
    guarded = g.calc(
        "MULTIPLY", (4, 0.6), dec[4], g.inp.outputs[1], "Prevent angular wrap"
    )
    tissue = g.calc("MULTIPLY", (7, 3.6), guarded, dec[5], "Tissue gain")
    tissue.node.name = "Tissue gain"
    gain = g.calc("MULTIPLY", (5, 1), mask, guarded, "Pair weight × strength")
    sel = g.calc("GREATER_THAN", (6, 1), gain, 0, "Limit to marked vertices")
    offset = g.vec("SCALE", (6, 2.8), delta, gain)
    out = g.make(
        "GeometryNodeSetPosition", (7, 0), {0: g.inp.outputs[0], 1: sel, 3: offset}
    )
    result = g.finish(9, 0, out)
    tissue.hide = False
    return result


def basis(axis, perp=None):
    def unit(v):
        v = np.asarray(v, dtype=np.float64)
        n = np.linalg.norm(v)
        if not np.isfinite(n) or n < 1e-9:
            raise ValueError("Degenerate bind axis")
        return v / n

    x = unit(axis)
    if perp is None:
        perp = np.eye(3)[np.argmin(abs(x))]
    y = unit(perp - np.dot(x, perp) * x)
    return np.stack([x, y, np.cross(x, y)], axis=1)


def provenance(mesh, q=None, faces=None, expected_sha=None):
    """Ordered rest coordinates and connectivity. Use on mesh data, not a posed copy.

    Pass the solver's q and dense ordered faces at install, or pass a digest
    recorded by this function at export. A point count alone cannot identify
    the bind mesh. This check is intentionally exact, including UV-seam twins.
    Weights, shape keys and modifiers are outside this geometry digest.
    """
    nv, ne, nf, nc = map(len, (mesh.vertices, mesh.edges, mesh.polygons, mesh.loops))
    xyz = np.empty((nv, 3), np.float32)
    mesh.vertices.foreach_get("co", xyz.ravel())
    if q is not None and not np.array_equal(xyz, np.asarray(q, "f")):
        raise ValueError("Bind position or vertex order differs from supplied q")
    sizes = np.empty(nf, np.int32)
    mesh.polygons.foreach_get("loop_total", sizes)
    loops = np.empty(nc, np.int32)
    mesh.loops.foreach_get("vertex_index", loops)
    edges = np.empty((ne, 2), np.int32)
    mesh.edges.foreach_get("vertices", edges.ravel())
    if faces is not None:
        faces = np.asarray(faces)
        if (
            faces.ndim != 2
            or faces.shape[0] != nf
            or np.any(sizes != faces.shape[1])
            or not np.array_equal(faces.ravel(), loops)
        ):
            raise ValueError("Ordered faces differ from the supplied bind mesh")
    h = sha256(b"Mantle mesh v1")
    for data in (
        np.asarray([nv, ne, nf, nc], "<u8"),
        xyz.astype("<f4"),
        edges.astype("<i4"),
        sizes.astype("<i4"),
        loops.astype("<i4"),
    ):
        h.update(data.tobytes())
    digest = h.hexdigest()
    if expected_sha is not None and digest != expected_sha:
        raise ValueError("Bind mesh fingerprint mismatch")
    return xyz, digest


def install(
    mesh_object,
    armature_object,
    bone_b,
    bone_c,
    origin,
    axis,
    t,
    s,
    u,
    m,
    name="Mantle",
    perp=None,
    q=None,
    dq=None,
    guard=(150, 177),
    bias_on=(20, 50),
    faces=None,
    expected_sha=None,
):
    """Install after a linear Armature modifier. Input arrays span the POINT domain.

    t is C's normalized original share of B+C. s and u are new swing and twist
    shares. m multiplies the pair's original weight by the selected patch mask.
    q defaults to the mesh basis. q, origin, axis and perp use mesh coordinates.
    Requires rigid, positively oriented bone transforms in these coordinates.
    No B-Bones, envelope weights, remeshing or moving mesh-to-rig transforms.
    The modifier fades out as twist or swing approaches a half turn. The optional
    dq is a mesh-space rest correction applied to the target term only, smoothly
    turned on as the relative rotation angle rises across bias_on.
    Shape, cloth and other terms already in the input position are retained.
    Pass q and faces or expected_sha when applying previously computed fields.
    """
    ob = mesh_object
    rig = armature_object
    if not 0 <= guard[0] < guard[1] < 180 or not 0 <= bias_on[0] < bias_on[1] <= 180:
        raise ValueError("Invalid angle range")
    if ob.type != "MESH" or rig.type != "ARMATURE":
        raise TypeError("Need mesh and rig objects")
    if ob.mode == "EDIT" or ob.data.users > 1:
        raise ValueError("Single-user mesh in object mode required")
    if not name or len(name.encode("utf8")) > 48:
        raise ValueError("Use a short, distinct name")
    if bone_b == bone_c:
        raise ValueError("Need two distinct deform bones")
    if not any(
        mod.type == "ARMATURE"
        and mod.object == rig
        and mod.use_vertex_groups
        and not mod.use_deform_preserve_volume
        and not mod.use_bone_envelopes
        for mod in ob.modifiers
    ):
        raise ValueError("Matching linear armature skinning modifier required")
    bind = rig.matrix_world.inverted() @ ob.matrix_world
    for key in (bone_b, bone_c):
        p = rig.pose.bones[key]
        if not p.bone.use_deform or p.bone.bbone_segments > 1:
            raise ValueError("Rigid deform bone required")
        M = np.array(
            bind.inverted() @ p.matrix @ p.bone.matrix_local.inverted() @ bind
        )[:3, :3]
        if np.linalg.det(M) < 0 or np.max(np.abs(M.T @ M - np.eye(3))) > 0.0002:
            raise ValueError("Reflected, scaled or sheared bone")
    origin = np.asarray(origin, dtype=np.float64)
    if origin.shape != (3,) or not np.isfinite(origin).all():
        raise ValueError("Invalid mesh-space pivot")
    axes = basis(axis, perp)
    q, digest = provenance(ob.data, q, faces, expected_sha)
    nv = len(q)
    if nv == 0:
        raise ValueError("Empty mesh")
    data = {
        "bind": (q - origin) @ axes,
        "original": t,
        "swing": s,
        "twist": u,
        "mask": m,
    }
    if dq is not None:
        if np.shape(dq) != (nv, 3):
            raise ValueError("Need one delta vector per vertex")
        data["shape"] = np.asarray(dq) @ axes
    for k, v in data.items():
        if ob.data.attributes.get(name + "." + k):
            raise ValueError("Use a fresh attribute prefix")
        v = np.asarray(v, dtype="f")
        if not np.isfinite(v).all() or (
            k not in ("bind", "shape") and v.shape != (nv,)
        ):
            raise ValueError(k)
        if k == "mask" and (v.min() < 0 or v.max() > 1.0002):
            raise ValueError("Invalid strength mask")
        data[k] = v
    # Mesh-relative basis points parented with a constant mesh-to-rig transform.
    size = max(1.0, float(np.ptp(q, axis=0).max()) * 4)
    marks = [origin, origin + size * axes[:, 0], origin + size * axes[:, 1]] * 2
    cloud = bpy.data.meshes.new(name + " | Points")
    cloud.from_pydata(marks, [], [])
    probe = bpy.data.objects.new(name + " | Probe", cloud)
    bpy.context.scene.collection.objects.link(probe)
    probe.parent = rig
    probe.matrix_basis = bind
    probe.hide_render = True
    probe.hide_set(True)
    probe.hide_select = True
    for j, key in enumerate([bone_b, bone_c]):
        probe.vertex_groups.new(name=key).add(
            [3 * j + i for i in range(3)], 1, "REPLACE"
        )
    pm = probe.modifiers.new("Read bone motion", "ARMATURE")
    pm.object = rig
    pm.use_deform_preserve_volume = False
    pm.use_bone_envelopes = False
    for k, v in data.items():
        vector = k in ("bind", "shape")
        a = ob.data.attributes.new(
            name + "." + k, "FLOAT_VECTOR" if vector else "FLOAT", "POINT"
        )
        a.data.foreach_set("vector" if vector else "value", v.ravel())
    mod = ob.modifiers.new(name, "NODES")
    mod.node_group = tree(name, probe, dq is not None, guard, bias_on)
    mod.node_group["bind_sha256"] = digest
    return mod
