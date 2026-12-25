"""Compare parent-relative angular motion of a set of Blender bones.

See references/dynamics.md for safe invocation, bone assignment and caveats.
Never saves a Blender scene. Run in a separate background Blender process.
"""
import argparse
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

METRICS = ("speed", "acceleration", "jerk", "band_jerk")
METHOD = {
    "rig": "Sampled evaluated Blender pose. Orientations relative to parent, root relative to world. Excludes surface deformation and translation.",
    "speed": "Degrees per second. Principal SO(3) log of Q[n+1] Q[n] inverse divided by dt. Quaternion signs have no effect.",
    "acceleration": "Degrees per square second. Difference of adjacent angular velocity vectors in parent coordinates divided by dt.",
    "jerk": "Degrees per cubic second. Difference of adjacent angular acceleration vectors divided by dt.",
    "band_jerk": "Degrees per cubic second. Fourier second derivative of angular velocity with a common 6 to 8 Hz passband and raised-cosine shoulders from 2 to 6 and 8 to 12 Hz. Even extension, interval-average sinc correction. Excludes the first and last 0.375 s.",
    "density": "Repeat on integer subsamples of exactly the same evaluated poses. The raw derivatives include endpoints and respond to key interpolation, finite differences, undersampling and numerical noise.",
    "aggregation": "All statistics are magnitudes. Group distributions pool all matching labels with equal weight. The peak columns give elapsed seconds, fractional Blender frame and the responsible joint.",
    "scope": "The filtered measure isolates oscillation in one band. Its extrema can be displaced by ringing. Inspect nearby frames. An accent can be intentional. These metrics cannot rank acting quality or judge physical plausibility alone.",
}
SCHEMA = "rig.angular.v1"


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024*1024), b""):
            h.update(chunk)
    return h.hexdigest()


def read(args):
    import bpy
    if not bpy.app.background or not bpy.data.filepath:
        raise ValueError("Run in a separate Blender background process on a saved scene.")
    orig = bpy.context.scene
    arm = orig.objects[args.rig]
    if arm.type!="ARMATURE" or arm.data.pose_position!="POSE":
        raise ValueError("Choose an armature in pose mode.")
    joints = {}
    for spec in args.joint:
        tag, sep, name = spec.partition("=")
        if not sep: name = tag
        if not tag or tag in joints or name in joints.values() or name not in arm.pose.bones:
            raise ValueError("Missing or duplicate joint "+spec)
        joints[tag] = name
    start = orig.frame_start if args.start is None else args.start
    end = orig.frame_end if args.end is None else args.end
    fps = orig.render.fps / orig.render.fps_base
    substeps = args.substeps
    if (start < orig.frame_start or end > orig.frame_end or (end-start)/fps<2
            or fps*substeps<24 or len(joints)*(1+(end-start)*substeps)>1000000):
        raise ValueError("Choose 2+ seconds inside the scene, 24+ samples per second and at most a million joint poses.")
    if orig.render.frame_map_old!=orig.render.frame_map_new:
        raise ValueError("Bake retiming before measuring.")
    if args.isolate and (arm.parent or arm.constraints or not arm.animation_data
                         or not arm.animation_data.action):
        raise ValueError("Isolation requires a baked, unparented armature with no object constraints.")
    source = Path(bpy.data.filepath)
    parents = {k: (arm.data.bones[b].parent.name if arm.data.bones[b].parent else None)
               for k, b in joints.items()}
    report = dict(schema=SCHEMA, source=source.name, sha256=sha(source), fps=fps,
                  first_frame=start, last_frame=end, joints=joints, parents=parents, method=METHOD,
                  rig=args.rig, scene=orig.name, isolated=args.isolate)
    scene = orig
    if args.isolate:
        scene = bpy.data.scenes.new("Angular motion sample")
        scene.render.fps,scene.render.fps_base=orig.render.fps,orig.render.fps_base
        scene.collection.objects.link(arm)
        bpy.context.window.scene = scene
    deps = bpy.context.evaluated_depsgraph_get()
    q = np.empty(((end-start)*substeps+1, len(joints), 4))
    for n in range(len(q)):
        scene.frame_set(start+n//substeps, subframe=n%substeps/substeps)
        ev = arm.evaluated_get(deps)
        if args.isolate and any(c.influence > 1e-8 and not c.mute
                               for p in ev.pose.bones for c in p.constraints):
            raise ValueError("Use full scene evaluation for active bone constraints.")
        for j, label in enumerate(joints.values()):
            p = ev.pose.bones[label]
            mat = (p.parent.matrix.inverted() if p.parent else ev.matrix_world) @ p.matrix
            # Refuse ambiguous frame rotation under reflection or anisotropy.
            r = mat.to_3x3()
            length = r.col[0].length
            if (not length or r.determinant() <= 0 or not r.is_orthogonal_axis_vectors
                or any(abs(c.length/length - 1) > 1e-3 for c in r.col)):
                raise ValueError("Non-rigid local transform at "+label+", frame "+str(start+n/substeps))
            q[n, j] = mat.to_quaternion()
    bpy.context.window.scene = orig
    return q, report


def velocity(q, hz):
    if not np.all(np.isfinite(q)) or np.min(np.linalg.norm(q,axis=-1)) < 1e-12:
        raise ValueError("Invalid orientation.")
    # atan2 is invariant to a common scale of its two inputs.
    a, b = q[:-1], q[1:]
    r = np.sum(a*b, axis=-1, keepdims=True)
    v = a[...,:1]*b[...,1:] - b[...,:1]*a[...,1:] + np.cross(a[...,1:], b[...,1:])
    size = np.linalg.norm(v, axis=-1, keepdims=True)
    angle = np.arctan2(size, abs(r))
    return v*np.where(r < 0, -1, 1)*(2*hz)*np.rad2deg(angle)/np.maximum(size, 1e-25)


def band_jerk(v, hz):
    # Reflect at interval boundaries for a continuous periodic extension.
    n = len(v)
    f = np.fft.rfftfreq(2*n, 1/hz)
    taper = np.clip(np.minimum((f-2)/4, (12-f)/4), 0, 1)
    gain = ((np.cos(np.pi*taper)-1)*.5) * (2*np.pi*f)**2 / np.sinc(f/hz)
    sp = np.fft.rfft(np.concatenate([v, v[::-1]]), axis=0)
    return np.fft.irfft(sp * gain[:,None,None], n=2*n, axis=0)[:n]


def self_test():
    hz = 96
    t = np.arange(96*4+1)/hz
    make = lambda a: np.stack([np.cos(a/2), 0*a, 0*a, np.sin(a/2)], -1)[:,None,:]
    q = make(np.pi*t)
    q[1::2] *= -1
    w = velocity(q, hz)
    assert np.allclose(w[:,0], (0,0,180), atol=1e-9)
    assert np.max(np.abs(band_jerk(w,hz))) < 1e-6
    for freq in [1, 7]:
        q = make(np.deg2rad(np.sin(2*np.pi*freq*t)))
        for rate in [24,48,96]:
            b = band_jerk(velocity(q[::96//rate], rate),rate)
            target = (2*np.pi*freq)**3/np.sqrt(2) if freq == 7 else 0
            assert abs(np.sqrt((b[:,0,2]**2).mean())-target)<1e-5


def summary(series, t, names, first, fps):
    i, k = np.unravel_index(series.argmax(), series.shape)
    q50, q95, q99 = np.percentile(series, (50,95,99))
    return dict(rms=round(float(np.sqrt(np.mean(series*series))),4),
                median=round(float(q50),4), p95=round(float(q95),4), p99=round(float(q99),4),
                peak=round(float(series[i,k]),4), peak_s=round(float(t[i]),6),
                frame=round(first+float(t[i])*fps,5), joint=names[k])


def metrics(q, report, step):
    hz = report["fps"]*step
    first = report["first_frame"]
    fps = report["fps"]
    names = list(report["joints"])
    groups = defaultdict(list)
    for j, tag in enumerate(names):
        groups[tag[:-2] if tag.endswith((".L",".R")) else tag].append(j)
    vel = velocity(q, hz)
    acc = np.diff(vel,axis=0)*hz
    jer = np.diff(acc,axis=0)*hz
    gap = int(np.ceil(.375*hz))
    band = band_jerk(vel,hz)[gap:-gap]
    result = dict(n_poses=len(q), individual=defaultdict(dict), pooled=defaultdict(dict))
    for key, vec, offset in zip(METRICS,(vel,acc,jer,band),(.5,1,1.5,.5+gap)):
        t = (np.arange(len(vec))+offset)/hz
        magn = np.linalg.norm(vec,axis=-1)
        for j, name in enumerate(names):
            result["individual"][name][key] = summary(magn[:,[j]], t, [name], first, fps)
        for group,idx in groups.items():
            result["pooled"][group][key] = summary(magn[:,idx], t, [names[j] for j in idx], first, fps)
    # Identify separated high-band events. Label only the strongest joint at each.
    result["band_events"] = []
    for i in range(16):
        a,b = np.unravel_index(magn.argmax(), magn.shape)
        if magn[a,b] <= 0:
            break
        result["band_events"].append(dict(joint=names[b], t_s=round(float(t[a]),5),
                                         frame=round(first+float(t[a])*fps,4), value=round(float(magn[a,b]),2)))
        magn[abs(t-t[a])<=.125] = 0
    return result


def compare(report, previous):
    for k in ["schema","fps","first_frame","last_frame","method","joints","parents","isolated"]:
        if previous[k] != report[k]:
            raise ValueError("Different baseline " + k)
    paired = dict(previous_sha256=previous["sha256"], order=["previous","revised"], rates={})
    for rate, result in report["rates"].items():
        if rate not in previous["rates"]:
            continue
        groups = {}
        for name, measures in result["pooled"].items():
            old = previous["rates"][rate]["pooled"][name]
            groups[name] = {k:{m:[old[k][m], current[m]]
                               for m in ("rms","p95","p99","peak","peak_s")}
                            for k,current in measures.items()}
        paired["rates"][rate] = groups
    if not paired["rates"]:
        raise ValueError("No shared sampling rate.")
    return paired


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path, nargs="?")
    parser.add_argument("--baseline", type=Path)
    parser.add_argument("--rig", help="Armature object in the active scene")
    parser.add_argument("--joint", action="append", help="Repeat for each bone. Use label.L=bone name or just the bone name.")
    parser.add_argument("--start", type=int)
    parser.add_argument("--end", type=int)
    parser.add_argument("--isolate", action="store_true", help="Faster sampling of a standalone baked armature")
    parser.add_argument("--substeps", type=int, choices=[1,2,4,8], default=4)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else None)
    self_test()
    if args.self_test:
        print("Angular controls passed.")
        return
    if not args.report or not args.rig or not args.joint:
        parser.error("Provide report, --rig and at least one --joint.")
    if args.report.suffix != ".json" or args.report.exists():
        raise ValueError("Choose a new .json output path.")
    q, rep = read(args)
    rep["rates"] = {format(s*rep["fps"],".7g"): metrics(q[::args.substeps//s], rep, s)
                    for s in [1,2,4,8] if s<=args.substeps and s*rep["fps"]>=24}
    if args.baseline:
        rep["paired"] = compare(rep, json.loads(args.baseline.read_text()))
    out = json.dumps(rep, indent=2, allow_nan=False)
    with args.report.open("x") as f:
        f.write(out+"\n")
    print(rep["sha256"], args.report)
    print(*list(rep["rates"].values())[-1]["band_events"], sep="\n")


if __name__=="__main__":
    main()
