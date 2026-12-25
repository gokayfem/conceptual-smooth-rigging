"""Sample physical observations from Blender without changing the .blend.

Run in background Blender. See references/blender-tools.md for the JSON
contract. Feed the output to measure_motion.py.
"""
import argparse
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Quaternion

# Restrict material-point tracking to modifiers known to preserve indices.
DEFORM = {"ARMATURE","CAST","CLOTH","CORRECTIVE_SMOOTH","CURVE","DISPLACE",
          "HOOK","LAPLACIANDEFORM","LAPLACIANSMOOTH","LATTICE","MESH_CACHE",
          "MESH_DEFORM","SHRINKWRAP","SIMPLE_DEFORM","SMOOTH","SOFT_BODY",
          "SURFACE_DEFORM","WARP","WAVE"}


def fields(obj,allowed,required=()):
    if not isinstance(obj,dict) or set(obj)-set(allowed) or set(required)-set(obj):
        raise ValueError(f"Expected keys from {sorted(allowed)}, required {sorted(required)}. Got {obj}")


def integer(x):
    if type(x) is not int:
        raise ValueError(f"Expected an integer, got {x}")
    return x


def vec(x,n):
    a=np.asarray(x,dtype=float)
    if a.shape!=(n,) or not np.isfinite(a).all():
        raise ValueError(f"Expected {n} finite components")
    return a


def unit(v):
    n=np.linalg.norm(v)
    if n<1e-12 or not math.isfinite(n):
        raise ValueError("Degenerate sampled basis")
    return v/n


def rotation(M):
    basis=M[:3,:3]
    scale=np.linalg.norm(basis[:,0])
    if not np.isfinite(scale) or scale<1.e-8:
        raise ValueError("Invalid scale")
    R=basis/scale
    if np.linalg.det(R)<0 or not np.allclose(R.T@R,np.eye(3),atol=1e-4):
        raise ValueError("Reflection, shear or nonuniform scale. Use a rigid proxy or a surface triangle.")
    return R,scale


def quat(R):
    return list(Matrix(R).to_quaternion().normalized())


def unique_pairs(pairs):
    out={}
    for k,v in pairs:
        if k in out:
            raise ValueError("Duplicate field " + k)
        out[k]=v
    return out


def pick_surface(name, world_point, max_distance):
    """Suggest a fixed triangle probe at the current frame. Distances in BU.

    Inspect the returned face before using it. Nearest can be on the wrong
    side of a thin garment. Call once for a plant, never at each sample.
    """
    if not math.isfinite(max_distance) or max_distance <= 0:
        raise ValueError("Set a positive search radius in world Blender units")
    dg = bpy.context.evaluated_depsgraph_get()
    obj = bpy.context.view_layer.objects[name].evaluated_get(dg)
    if obj.type != "MESH" or any(m.show_viewport and m.type not in DEFORM for m in obj.modifiers):
        raise ValueError("Point selection needs a mesh with stable topology")
    M = np.asarray(obj.matrix_world)
    R, scale = rotation(M)
    p = R.T @ (vec(world_point, 3) - M[:3,3]) / scale
    ok, loc, _, k = obj.closest_point_on_mesh(p.tolist(), distance=max_distance / scale)
    if not ok or k < 0:
        raise ValueError("No candidate within search radius")
    ids = tuple(obj.data.polygons[k].vertices)
    if len(ids) != 3:
        raise ValueError("Choose an existing stable triangle or a single vertex")
    a, b, c = np.array([obj.data.vertices[i].co for i in ids])
    cols = np.column_stack((b-a, c-a))
    uv, _, rank, _ = np.linalg.lstsq(cols, np.asarray(loc)-a, rcond=1e-8)
    weights = np.array([1-sum(uv), *uv])
    if rank != 2 or min(weights) < -1e-4:
        raise ValueError("Invalid triangle or ambiguous correspondence")
    weights = np.clip(weights, 0, 1)
    weights /= weights.sum()
    distance = np.linalg.norm(weights @ np.array([a,b,c]) - p) * scale
    if distance > max_distance:
        raise ValueError("Candidate exceeds search radius")
    return {"object":name, "face":k, "barycentric":weights.tolist()}


def extract(cfg):
    ctx=bpy.context
    scene=ctx.scene
    fields(cfg,("start","end","substeps","meters_per_unit","supports","contacts",
                "source","rotations","com","com_source","gravity","flight","resets"))
    start=integer(cfg.get("start",scene.frame_start))
    end=integer(cfg.get("end",scene.frame_end))
    S=integer(cfg.get("substeps",1))
    if start < -1048574 or end>1048574 or end<start or S<1 or (end-start)*S>200000:
        raise ValueError("Invalid sample range. Split long analyses into explicit windows.")
    scale=float(cfg.get("meters_per_unit",scene.unit_settings.scale_length))
    if scale<=0 or not math.isfinite(scale):
        raise ValueError("Need positive meters_per_unit")
    def tick(f):
        x=(f-start)*S
        if abs(round(x)-x)>1e-6:
            raise ValueError(f"Time {f} is off the sample grid")
        return round(x)
    last=tick(end)
    intervals=[]
    def span(times):
        a,b=map(tick,times)
        if not 0<=a<b<=last+S or a>last:raise ValueError(f"Invalid half-open interval {times}")
        return range(a,b)
    resets={tick(f) for f in cfg.get("resets",[])}
    if any(f<0 or f>last for f in resets):raise ValueError("Reset outside sample range")
    flight=[span(r) for r in cfg.get("flight",[])]
    supports=cfg.get("supports",{})
    if flight and ("gravity" not in cfg or not cfg.get("com")):
        raise ValueError("Flight needs gravity and a mass model")
    for c in cfg.get("contacts",[]):
        ks=("id","support","point","frames")
        fields(c,ks,ks)
        if c["support"] not in supports or not isinstance(c["id"],str) or not c["id"]:
            raise ValueError("Contact needs an ID and mapped support")
        if any(c["id"]==q["id"] for _,q in intervals):raise ValueError("Use a new ID for each plant or patch")
        intervals.append((span(c["frames"]),c))
    if not intervals and not cfg.get("com") and not cfg.get("rotations"):
        raise ValueError("No observations requested")
    probes=cfg.get("com",[])
    if probes and not cfg.get("com_source"):
        raise ValueError("Document the mass approximation via com_source")
    for c in probes:
        fields(c,("mass","point"),("mass","point"))
        if c["mass"]<=0 or not math.isfinite(c["mass"]):raise ValueError("Invalid probe mass")
    counts,scales={},{}
    record={"fps":S*scene.render.fps/scene.render.fps_base,
            "source":f"{Path(bpy.data.filepath).name} | {scene.name}, viewport, "
                     f"tick 0 = scene frame {start}, {S} samples/frame, {scale} m/BU. "
                     +cfg.get("source","Check the sampler config for proxy vs surface points."),
            "samples":[]}
    if probes:record["com_source"]=cfg["com_source"]
    if "gravity" in cfg:record["gravity"]=vec(cfg["gravity"],3).tolist()
    if cfg.get("rotations"):record["rotation_space"]="bone relative to posed parent or rig, object relative to world"
    def observe(g,t):
        cache={}
        def obj(name):
            if name not in cache:
                o=ctx.view_layer.objects[name]
                cache[name]=o.evaluated_get(g)
            return cache[name]
        def transform(x):
            o=obj(x["object"])
            mw=np.asarray(o.matrix_world)
            if "bone" in x:mw=mw@np.asarray(o.pose.bones[x["bone"]].matrix)
            return mw
        def point(x,support=None):
            name=x["object"]
            o=obj(name)
            mw=transform(x)
            if "face" in x or "vertex" in x:
                is_face="face" in x
                fields(x,("object","face","barycentric") if is_face else ("object","vertex"))
                if o.type!="MESH" or any(m.show_viewport and m.type not in DEFORM for m in o.modifiers):
                    raise ValueError(f"{name} needs a mesh with stable topology for material sampling")
                m=o.data
                n=(len(m.vertices),len(m.polygons))
                if counts.setdefault(name,n)!=n:raise ValueError("Mesh size changed")
                if is_face:
                    k=integer(x["face"])
                    if k<0:raise ValueError("Negative face index")
                    ids=tuple(m.polygons[k].vertices)
                    if len(ids)!=3 or counts.setdefault((name,k),ids)!=ids:
                        raise ValueError("Use stable triangular polygon indices")
                    bary=vec(x.get("barycentric",[1/3]*3),3)
                    if min(bary)<0 or abs(sum(bary)-1)>1.e-6:raise ValueError("Invalid barycentric coefficients")
                    triangle=np.array([m.vertices[i].co for i in ids]) @ mw[:3,:3].T
                    p=bary@triangle + mw[:3,3]
                    if support is not None:
                        a=unit(triangle[1]-triangle[0])
                        z=unit(np.cross(a,triangle[2]-triangle[0]))
                        R=np.stack((a,np.cross(z,a),z),axis=1)
                else:
                    if support is not None:raise ValueError("A single vertex does not define a contact frame")
                    k=integer(x["vertex"])
                    if k<0:raise ValueError("Negative vertex index")
                    p=mw[:3,:3]@np.array(m.vertices[k].co)+mw[:3,3]
            else:
                fields(x,("object","bone","local","q") if support is not None else ("object","bone","local"))
                p=mw[:3,:3]@vec(x.get("local",[0.,0.,0.]),3)+mw[:3,3]
                if support is not None:
                    R,z=rotation(mw)
                    if abs(scales.setdefault(support,z)-z)>1.e-5*z:
                        raise ValueError("Support scale changed during sampling")
                    a=unit(vec(x.get("q",[1,0,0,0]),4))
                    R=R@np.array(Quaternion(list(a)).to_matrix())
            if support is not None:return {"p":(p*scale).tolist(),"q":quat(R)}
            return p*scale
        row={"frame":t}
        if t in resets:row["reset"]=True
        active=[c for r,c in intervals if t in r]
        if active:
            row["supports"]={key:point(supports[key],key) for key in sorted({c["support"] for c in active})}
            row["contacts"]={c["id"]:{"p":point(c["point"]).tolist(),"support":c["support"]} for c in active}
        if probes:
            row["com"]=np.average([point(c["point"]) for c in probes],axis=0,
                                   weights=[c["mass"] for c in probes]).tolist()
        if any(t in r for r in flight):
            if active:raise ValueError("Support overlaps explicit flight")
            row["flight"]=True
        if cfg.get("rotations"):
            q=row["rotations"]={}
            for label,x in cfg["rotations"].items():
                fields(x,("object","bone"),("object",))
                if "bone" in x:
                    bone=obj(x["object"]).pose.bones[x["bone"]]
                    mw=np.array(bone.matrix)
                    if bone.parent:mw=np.linalg.inv(np.array(bone.parent.matrix))@mw
                else:mw=transform(x)
                q[label]=quat(rotation(mw)[0])
        return row
    old=(scene.frame_current,scene.frame_subframe)
    try:
        for t in range(last+1):
            scene.frame_set(start+t//S,subframe=(t%S)/S)
            record["samples"].append(observe(ctx.evaluated_depsgraph_get(),t))
    finally:
        scene.frame_set(old[0],subframe=old[1])
    return record


if __name__=="__main__":
    if not bpy.app.background or not bpy.data.filepath:
        raise ValueError("Launch background Blender with a scene file")
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    if args.output.exists():raise FileExistsError(args.output)
    data=extract(json.loads(args.config.read_text(),object_pairs_hook=unique_pairs))
    raw=json.dumps(data,allow_nan=False,separators=(",",":"))
    with args.output.open("x") as f:f.write(raw+"\n")
