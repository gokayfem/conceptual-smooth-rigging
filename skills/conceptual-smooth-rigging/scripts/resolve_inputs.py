#!/usr/bin/env python3
"""Decide which project steps have sufficient recorded evidence.
Reads one local JSON plan. Never opens, downloads or runs any named source.
"""
import argparse
import json
from pathlib import Path
import sys

BASES = ("requested", "observed", "inferred", "authored")


def check(ok, message):
    if not ok:
        raise ValueError(message)


def string(x, name):
    check(isinstance(x, str) and x.strip(), f"Expected nonempty text for {name}")
    return x


def mapping(x, name, allowed=None):
    check(isinstance(x, dict), f"Expected object for {name}")
    for key in x:
        check(string(key, name) == key.strip(), f"Extra whitespace in {name} key")
        if allowed is not None:
            check(key in allowed, f"Unexpected {name} field {key}")
    return x


def unique_pairs(pairs):
    obj = {}
    for k, v in pairs:
        check(k not in obj, f"Duplicate JSON key {k}")
        obj[k] = v
    return obj


def resolve(plan):
    mapping(plan, "plan", ("goal", "sources", "claims", "choices", "steps"))
    goal = string(plan.get("goal"), "goal")
    sources = mapping(plan.get("sources"), "sources")
    for source, label in sources.items():
        string(label, f"label of {source}")
    claims = mapping(plan.get("claims"), "claims")
    steps = mapping(plan.get("steps"), "steps")
    check(steps, "Declare at least one step")
    choices = mapping(plan.get("choices", {}), "choices")
    check(choices.keys() <= claims.keys(), "Choice without claims")
    facts = {}
    for name, rows in claims.items():
        check(isinstance(rows, list) and rows, f"Expected claims for {name}")
        by_id = {}
        for row in rows:
            mapping(row, "claim", ("source", "basis", "value", "note"))
            src = string(row.get("source"), f"source of {name}")
            check(src in sources, f"{name} uses an undeclared source {src}")
            check(src not in by_id, f"{name} repeats source {src}. Give distinct readings separate IDs.")
            check(row.get("basis") in BASES, f"Unknown basis for {name}")
            string(row.get("value"), name)
            if row["basis"] in ("inferred", "authored") or "note" in row:
                string(row.get("note"), f"note on {name}")
            by_id[src] = row
        ordered = [by_id[x] for x in sorted(by_id)]
        values = {r["value"] for r in ordered}
        f = facts[name] = {"claims": ordered, "state": "conflict"}
        if name in choices:
            pick = mapping(choices[name], "choice", ("source", "reason"))
            string(pick.get("reason"), f"reason for choosing {name}")
            src = string(pick.get("source"), f"choice for {name}")
            check(src in by_id, f"Unknown candidate for {name}")
            f["choice"] = pick
            selected = by_id[src]["value"]
            requested = {r["value"] for r in ordered if r["basis"] == "requested"}
            if requested - {selected}:
                f["reason"] = "Choice would override a requested value. Resolve competing targets or separate the target and existing state."
                continue
        elif len(values) == 1:
            selected = ordered[0]["value"]
        else:
            continue
        f.update(value=selected, state="resolved")
    result = {}
    for step, needs in steps.items():
        mapping(needs, f"requirements of {step}")
        check(needs, f"Declare evidence required for {step}")
        used, gaps = {}, {}
        for name, bases in needs.items():
            check(isinstance(bases, list) and bases and all(x in BASES for x in bases),
                  f"Expected accepted bases for {step}, {name}")
            f = facts.setdefault(name, {"state": "missing", "claims": []})
            if f["state"] != "resolved":
                gaps[name] = f["state"]
                continue
            ids = [r["source"] for r in f["claims"]
                   if r["value"] == f["value"] and r["basis"] in bases]
            if ids:
                used[name] = ids
            else:
                gaps[name] = "needs " + " or ".join(sorted(set(bases)))
        result[step] = {"ready": not gaps, "uses": used, "gaps": gaps}
    return {"goal": goal, "sources": sources, "facts": facts, "steps": result}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--require", metavar="STEP", help="Fail if this step is missing or deferred")
    args = parser.parse_args()
    try:
        result = resolve(json.loads(args.plan.read_text(encoding="utf-8"), object_pairs_hook=unique_pairs))
        print(json.dumps(result, indent=2, ensure_ascii=False, sort_keys=True))
        if args.require is not None:
            check(args.require in result["steps"], f"Unknown step {args.require}")
            step = result["steps"][args.require]
            check(step["ready"], f"Deferred {args.require}. Gaps: {step['gaps']}")
    except (ValueError, OSError) as e:
        print("Blocked:", e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
