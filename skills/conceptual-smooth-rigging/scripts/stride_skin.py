"""Run Stride Skin in an isolated background Blender process. See blender-tools.md."""
import argparse
import hashlib
import importlib
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import bpy

ZIP = Path(__file__).resolve().parents[1] / "assets" / "stride_skin-1.0.0.zip"
DIGEST = "cb4ad1d7ada6b4733ef902ce8719b8162326a14ed9d8b897b37508b1294c6881"


def arguments():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=("analyze", "measure", "paint", "bake"))
    p.add_argument("--object", required=True)
    p.add_argument("--frame", type=int)
    p.add_argument("--map", type=Path, help="JSON overrides of detected bone names")
    p.add_argument("--depth", type=float, default=.38)
    p.add_argument("--smoothing", type=float, default=0.)
    p.add_argument("--match-splits", action="store_true")
    p.add_argument("--mask", default="")
    p.add_argument("--output", type=Path, help="New .blend, required for paint/bake")
    p.add_argument("--start", type=int)
    p.add_argument("--end", type=int)
    p.add_argument("--repair", action="store_true", help="Also repair weights during bake")
    p.add_argument("--contour", type=float, default=.45)
    a = p.parse_args(sys.argv[sys.argv.index("--")+1:])
    if a.mode == "bake":
        if a.start is None or a.end is None or not 1 <= a.end - a.start + 1 <= 4800:
            p.error("Use --start and --end for 1 to 4800 whole frames")
        if a.smoothing and not a.repair:
            p.error("Baking with smoothing requires --repair")
    elif a.start is not None or a.end is not None or a.repair or a.contour != .45:
        p.error("--start, --end, --repair and --contour are for bake only")
    if any(i is not None and abs(i) > 1048573 for i in (a.frame,a.start,a.end)):
        p.error("Frame number out of range")
    if not (.10 <= a.depth <= .70 and 0 <= a.contour <= 1 and 0 <= a.smoothing <= 1):
        p.error("Depth must be .10 through .70. Contour and smoothing must be 0 through 1")
    if a.mode in ("paint", "bake"):
        if not a.output or a.output.suffix.lower() != ".blend" or os.path.lexists(a.output):
            p.error("Supply a new, unused .blend path")
        if not a.output.parent.is_dir():
            p.error("Output directory must already exist")
    elif a.output:
        p.error("Read-only mode does not save a project")
    return a


def apply(mod, a):
    ctx = bpy.context
    src = ctx.view_layer.objects.get(a.object)
    if src is None or src.type != "MESH" or not src.visible_get() or src.mode != 'OBJECT':
        raise ValueError("Select a visible mesh in Object Mode in the active view layer")
    ctx.view_layer.objects.active = src
    src.select_set(True)
    st = src.stride_skin
    op = bpy.ops.stride_skin
    if op.detect() != {"FINISHED"}:
        raise ValueError("No compatible armature")
    if a.map:
        mapping = json.loads(a.map.read_text())
        if not isinstance(mapping,dict) or set(mapping)-set(mod.FIELDS):
            raise ValueError("Unknown mapping field. Valid fields: " + str(mod.FIELDS))
        for k, v in mapping.items():
            setattr(st,k,v)
    st.depth, st.strength = a.depth,a.smoothing
    st.match_splits, st.mask = a.match_splits,a.mask
    frame = a.frame if a.frame is not None else (a.start if a.mode=="bake" else ctx.scene.frame_current)
    ctx.scene.frame_set(frame)
    if a.mode=="bake":
        result=op.bake_volume(start=a.start,end=a.end,repair=a.repair,fullness=a.contour)
    else:
        call={"analyze":op.analyze,"measure":op.measure,"paint":op.paint_copy}[a.mode]
        result=call()
    target=ctx.active_object
    q=target.stride_skin
    record=dict(mode=a.mode,source=src.name,object=target.name,frame=frame,
                mapped={k:getattr(st,k) for k in mod.FIELDS},
                note=q.note,details=q.details,blocked=bool(q.blocked or result!={"FINISHED"}))
    print("STRIDE_RESULT "+json.dumps(record))
    if record["blocked"]:
        raise ValueError(record["note"])
    if a.output:
        if target==src or target.data==src.data:
            raise ValueError("Expected an independent corrected mesh")
        # Use an exclusive output reservation. Preserve the source file.
        with a.output.open("xb"):
            pass
        bpy.context.preferences.filepaths.save_version=0
        try:
            status=bpy.ops.wm.save_as_mainfile(filepath=str(a.output.absolute()),
                    check_existing=False,relative_remap=True,compress=True)
            if status!={"FINISHED"}:
                raise RuntimeError("File save failed")
        finally:
            if a.output.exists() and not a.output.stat().st_size:
                a.output.unlink()


def main():
    if not bpy.app.background or not bpy.data.filepath or hasattr(bpy.types.Object,"stride_skin"):
        raise ValueError("Launch fresh background Blender with --factory-startup and an input file")
    a=arguments()
    if hashlib.sha256(ZIP.read_bytes()).hexdigest()!=DIGEST:
        raise ValueError("Unexpected Stride Skin bundle")
    with TemporaryDirectory() as tmp:
        with ZipFile(ZIP) as z:
            z.extractall(Path(tmp)/"stride_temporary")
        sys.path.insert(0,tmp)
        mod=importlib.import_module("stride_temporary")
        mod.register()
        try:
            apply(mod,a)
        finally:
            mod.unregister()
            sys.path.remove(tmp)

if __name__=="__main__":
    main()
