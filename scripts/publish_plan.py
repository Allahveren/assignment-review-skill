#!/usr/bin/env python3
"""Plan, validate, then apply: safe preparation of Classroom grades and comments.

Usage:
  python3 scripts/publish_plan.py plan results.json plan.json
  python3 scripts/publish_plan.py validate plan.json [--require-approval]

"plan" writes one entry per student (grade + private comment), plus one per earlier-session item (with its "session") for the teacher to read.
Students with "extension" or "excused" status get no grade entry.
Reads and writes only the given files; uses no network.
"validate" checks the plan. Right before publishing, run it with --require-approval:
it fails unless the teacher's approval has been recorded ("approved": true). The grades are entered into Classroom only after the
teacher approves the plan file; this script never contacts Classroom itself.
"""
import json
import re
import sys

SUSPICION_WORDS = re.compile(r"(plagiar|copied from|copy of|copying from|cheat|ai[- ]generated|suspicion|chatgpt|\d+\s*%)", re.IGNORECASE)
NO_GRADE = {"extension", "excused"}


def make_plan(results: dict) -> dict:
    names = [s["name"] for s in results["students"]]
    entries = []
    for s in results["students"]:
        entry = {"student": s["name"], "comment": s.get("feedback", ""), "status": s["status"]}
        entry["grade"] = None if s["status"] in NO_GRADE else s["score"]
        entries.append(entry)
    for e in results.get("earlier_sessions", []):  # grades for earlier assignments; each goes to its own Classroom assignment
        entries.append({"student": e["name"], "session": e["session"], "comment": e.get("feedback", ""), "status": e["status"],
                        "max_points": e.get("max_points", results.get("max_points", 10)), "rounding_step": e.get("rounding_step"),
                        "grade": None if e["status"] in NO_GRADE or (e["status"] == "not_submitted" and results.get("missing_policy") == "blank") else e["score"]})
    return {"max_points": results.get("max_points", 10), "rounding_step": results.get("rounding_step"), "approved": False, "roster": names, "entries": entries}


def validate(plan: dict, require_approval: bool = False) -> list:
    problems = []
    if require_approval and plan.get("approved") is not True:
        problems.append("The teacher has not approved this plan. Do not publish.")
    names = plan.get("roster", [])
    seen = set()
    for e in plan.get("entries", []):
        who = e.get("student", "?")
        key = (who, e.get("session"))
        if key in seen:
            problems.append(f"{who}: listed twice{' for ' + e['session'] if e.get('session') else ''}.")
        seen.add(key)
        maxp = e.get("max_points", plan.get("max_points", 10))
        step = e.get("rounding_step") or (0.5 if maxp <= 10 else 1) if e.get("session") else plan.get("rounding_step") or (0.5 if maxp <= 10 else 1)
        g = e.get("grade")
        if e.get("status") in NO_GRADE:
            if g is not None:
                problems.append(f"{who}: status {e.get('status')} must not get a grade.")
            continue
        if g is None and e.get("status") == "not_submitted":
            continue
        if not isinstance(g, (int, float)) or not 0 <= g <= maxp or abs(g / step - round(g / step)) > 1e-9:
            problems.append(f"{who}: grade {g!r} must be from 0 to {maxp} in steps of {step}.")
        c = e.get("comment", "")
        if e.get("status") != "not_submitted" and not c:
            problems.append(f"{who}: empty comment.")
        if SUSPICION_WORDS.search(c or ""):
            problems.append(f"{who}: comment mentions copying/AI/percent. That belongs only in the teacher's report.")
        for other in names:
            if other != who and other and other in (c or ""):
                problems.append(f"{who}: comment names another student ({other}).")
    comments = [e.get("comment") for e in plan.get("entries", []) if e.get("comment")]
    repeated = sorted({c for c in comments if comments.count(c) > 1 and len(c) > 30})
    if repeated:
        problems.append(f"The same comment is used for several students; make each one specific: {repeated[:2]}")
    latest = {k[0] for k in seen if k[1] is None}
    if set(names) != latest:
        problems.append(f"Plan does not cover the roster. Missing: {sorted(set(names) - latest)}.")
    return problems


def main() -> int:
    a = sys.argv[1:]
    try:
        if len(a) == 3 and a[0] == "plan":
            with open(a[1], encoding="utf-8") as fh:
                plan = make_plan(json.load(fh))
            with open(a[2], "w", encoding="utf-8") as fh:
                json.dump(plan, fh, indent=2, ensure_ascii=False)
            print(f"Plan written to {a[2]}. Show it to the teacher. approved is false until they agree.")
            return 0
        if len(a) in (2, 3) and a[0] == "validate" and (len(a) == 2 or a[2] == "--require-approval"):
            with open(a[1], encoding="utf-8") as fh:
                problems = validate(json.load(fh), require_approval=len(a) == 3)
            for p in problems:
                print("PROBLEM:", p)
            print("OK: plan is valid." if not problems else f"{len(problems)} problem(s) found.")
            return 1 if problems else 0
    except (OSError, json.JSONDecodeError, KeyError) as err:
        print(f"Error: {err}", file=sys.stderr)
        return 2
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
