#!/usr/bin/env python3
"""Create and check a local review of the first finished 3D sequence."""
import argparse
from fractions import Fraction
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

TESTS = ("performance", "model_and_acting", "interaction", "deformation",
         "world_and_lighting", "camera_and_timing")
INSPECT = Path(__file__).with_name("check_film.py")
RESOLVE = Path(__file__).with_name("resolve_inputs.py")

def require(ok, reason):
    if not ok:
        raise ValueError(reason)

def note(s, label):
    require(isinstance(s, str) and bool(s.strip()), "Missing " + label)

def read(path):
    return json.loads(path.read_text(encoding="utf-8"))

def new(path, value):
    with path.open("x", encoding="utf-8") as file:
        json.dump(value, file, indent=2, ensure_ascii=False)
        file.write("\n")

def digest(path):
    require(path.is_file() and path.stat().st_size, "Empty or missing file " + str(path))
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def check_plan(p):
    for k in ("action", "reference", "shared_build", "next_shot_risk"):
        note(p[k], k)
    rate = Fraction(str(p["fps"]))
    require(rate > 0 and type(p["frames"]) is int and p["frames"] >= 2,
            "Specify a positive frame rate and at least two frames")
    require(p["audio"] in ("required", "absent"), "Choose required or absent for audio")
    if not 4 <= p["frames"]/rate <= 8:
        note(p["duration_reason"], "reason for choosing a different duration")
    for key in TESTS:
        note(p["targets"][key], key + " target")

def plan_record(p, root):
    if "input_plan" not in p:
        return None
    link = p["input_plan"]
    require(isinstance(link, dict) and set(link)=={"file","step"},
            "input_plan needs a local file and step")
    note(link["file"], "input plan file")
    note(link["step"], "input plan step")
    path = (root/link["file"]).resolve()
    result = dict(path=os.path.relpath(path,root),step=link["step"],sha256=digest(path))
    run = subprocess.run([sys.executable, str(RESOLVE), str(path), "--require="+link["step"]],
                         stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    require(run.returncode==0, "Input plan failed. " + run.stderr.strip())
    require(digest(path)==result["sha256"],"Input plan changed during inspection")
    return result

def decode(path, p, view):
    opt = ["--size",p["size"],"--audio",p["audio"]] if view=="film" else []
    run = subprocess.run([sys.executable, str(INSPECT), str(path.resolve()),
                         "--fps",str(p["fps"]),"--frames",str(p["frames"]),*opt],
                         capture_output=True,text=True)
    if run.returncode:
        raise ValueError(f"Invalid {view} file\n" + (run.stdout or run.stderr))
    info=json.loads(run.stdout)
    return dict(warnings=info["review"], changes=info["images"]["possible_unmarked_cuts"],
                holds=info["images"]["unmarked_near_still"])

def run(a):
    root=a.folder.resolve()
    spec=root/"targets.json"
    form=root/"review.json"
    if a.action=="init":
        root.mkdir(parents=True,exist_ok=True)
        new(spec,dict(action="", reference="", shared_build="", next_shot_risk="",
             size="1920x1080",fps="48",frames=288,audio="required",duration_reason="",
             targets={k:"" for k in TESTS}))
        print("Fill in targets.json before building the first sequence.")
        return
    p=read(spec)
    check_plan(p)
    inputs=plan_record(p,root)
    if a.action=="prepare":
        require(not form.exists(),"Save the old review. Use a fresh revision folder.")
        def record(path):
            return dict(path=os.path.relpath(path.resolve(),root),sha256=digest(path))
        files={k:record(getattr(a,k)) for k in ("film","second","scene")}
        deps=[record(x) for x in a.include]
        require(len({v["sha256"] for v in files.values()})==3,
                "The two camera clips and the native scene must be distinct files")
        clips={v:decode(getattr(a,v),p,v) for v in ("film","second")}
        new(form,dict(plan_sha256=digest(spec),files=files,dependencies=deps,clips=clips,input_plan=inputs,
            reviewer="",same_timeline_and_uncut_second_view=False,warning_review="",
            blockers=[],findings={k:dict(status="unreviewed",frame=None,observation="")
                                  for k in TESTS}))
        print("Review these exact files. Enter findings in review.json.")
        return
    r=read(form)
    require(digest(spec)==r["plan_sha256"],"Changed targets. Prepare a new review.")
    require(r.get("input_plan")==inputs,"Changed input plan. Prepare a new review.")
    for k in ("film","second","scene"):
        require(k in r["files"],"Missing file role " + k)
    for v in list(r["files"].values())+r["dependencies"]:
        require(digest(root/v["path"])==v["sha256"],"File changed. Review again: "+v["path"])
    require(len({r["files"][v]["sha256"] for v in ("film","second","scene")})==3,
            "Duplicate evidence")
    note(r["reviewer"],"reviewer (person or agent)")
    require(r["same_timeline_and_uncut_second_view"] is True,
            "Verify the two cameras show the same timeline and the second view is uncut")
    require(r["blockers"]==[], "Unresolved issues: "+str(r["blockers"]))
    for k in TESTS:
        test=r["findings"][k]
        require(test["status"]=="pass","Review or revise "+k)
        require(type(test["frame"]) is int and 1<=test["frame"]<=p["frames"],
                "Give a 1-based local clip frame for "+k)
        note(test["observation"],k+" observation")
    for view in ("film","second"):
        if r["clips"][view]["warnings"]:
            note(r["warning_review"],"disposition for all flagged frames")
    print("Recorded review passed for these files. Artistic judgments are the reviewer's.")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="action",required=True)
    for action in ("init","prepare","check"):
        c=sub.add_parser(action)
        c.add_argument("folder",type=Path,help="Working directory for this review")
        if action=="prepare":
            for role in ("film","second","scene"):
                c.add_argument(role,type=Path)
            c.add_argument("--include",action="append",type=Path,default=[],
                           help="Additional build file or evidence (repeatable)")
    try:
        run(parser.parse_args())
    except (ValueError,KeyError,OSError,TypeError,ZeroDivisionError) as error:
        print("Blocked:",error,file=sys.stderr)
        sys.exit(1)

if __name__=="__main__":
    main()
