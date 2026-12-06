#!/usr/bin/env python3
"""Final check of a review before it is shown to the teacher.

Usage: python3 scripts/check_report.py results.json

Reads one JSON file (layout in references/data-format.md), writes nothing, uses no network.
Prints every problem found and exits with 1 if there is any, 0 otherwise.
"""
import json
import math
import sys

STATUSES = {"submitted", "checked", "late", "not_submitted", "extension", "excused"}  # "checked" = old name of submitted
UNGRADED = {"extension", "excused"}
LEVELS = {"low", "medium", "high"}
TREND_WORDS = ("improv", "declin", "stable", "rising", "falling")


def round_step(x: float, step: float) -> float:
    """Round to the nearest multiple of step (a tie goes up)."""
    return math.floor(x / step + 0.5 + 1e-9) * step


def expected_score(shares, weights, max_points, step):
    total_w = sum(weights)
    earned = sum(s * w for s, w in zip(shares, weights))
    return round_step(max_points * earned / total_w, step) if total_w else 0


def check(data: dict) -> list:
    problems = []
    max_points = data.get("max_points", 10)
    step = data.get("rounding_step", 0.5 if max_points <= 10 else 1)
    allowed = set(data.get("allowed_shares", [0, 0.5, 1]))
    missing_policy = data.get("missing_policy", "zero")
    roster = data.get("roster", [])
    students = data.get("students", [])
    names = [s.get("name") for s in students]

    dupes = sorted({n for n in names if names.count(n) > 1})
    if dupes:
        problems.append(f"Duplicate students: {dupes}.")
    missing = sorted(set(roster) - set(names))
    extra = sorted(set(names) - set(roster))
    if missing or extra:
        problems.append(f"Student list does not match the roster. Missing: {missing}. Not in roster (confirm with the teacher): {extra}.")

    graded = [s for s in students if s.get("status") not in UNGRADED]
    counts = {len(s.get("part_scores", [])) for s in graded}
    if len(counts) > 1:
        problems.append(f"Students have different numbers of parts: {sorted(counts)}.")
    n_parts = max(counts) if counts else 0
    weights = data.get("part_weights") or [1] * n_parts
    if n_parts and len(weights) != n_parts:
        problems.append(f"part_weights has {len(weights)} entries but there are {n_parts} parts.")
        weights = [1] * n_parts

    for s in students:
        name = s.get("name", "?")
        status = s.get("status")
        if status not in STATUSES:
            problems.append(f"{name}: unknown status {status!r}.")
            continue
        if status in UNGRADED:
            if s.get("score") is not None:
                problems.append(f"{name}: status {status} must have no score (null).")
            continue
        parts = s.get("part_scores", [])
        bad = [p for p in parts if p not in allowed]
        if bad:
            problems.append(f"{name}: part shares must be one of {sorted(allowed)}, found {bad}.")
        if status == "not_submitted":
            if any(parts):
                problems.append(f"{name}: not submitted but part shares are not zero.")
            want = None if missing_policy == "blank" else 0
            if s.get("score") != want:
                problems.append(f"{name}: not submitted, score should be {want} under the '{missing_policy}' policy.")
        else:
            want = expected_score(parts, weights, max_points, step) if n_parts else 0
            if s.get("score") != want:
                problems.append(f"{name}: score {s.get('score')} should be {want} (shares {parts}, weights {weights}, max {max_points}, step {step}).")
            if not s.get("feedback"):
                problems.append(f"{name}: no Classroom feedback written.")
        if (s.get("score") or 0) > max_points:
            problems.append(f"{name}: score above the maximum {max_points} (bonus is kept separate).")
        if status == "late" and not s.get("late_by"):
            problems.append(f"{name}: submitted after deadline without the delay time.")
        if "bonus_share" in s:
            bmax = data.get("bonus_max")
            if bmax is None:
                problems.append(f"{name}: bonus given but bonus_max is not set.")
            elif s.get("bonus_points") != round_step(bmax * s["bonus_share"], step):
                problems.append(f"{name}: bonus_points should be {round_step(bmax * s['bonus_share'], step)}.")

        issues = s.get("issues", [])
        for kind in ("warning", "error"):
            listed = sum(1 for i in issues if i.get("type") == kind)
            if s.get(kind, 0) != listed:
                problems.append(f"{name}: {s.get(kind, 0)} {kind}(s) counted but {listed} listed in the errors sheet.")
        for i in issues:
            if i.get("type") not in ("warning", "error"):
                problems.append(f"{name}: issue type must be warning or error, found {i.get('type')!r}.")
            if not (i.get("where") or i.get("task")):
                problems.append(f"{name}: an issue has no task or location.")
            if i.get("type") == "error" and not i.get("requirement"):
                problems.append(f"{name}: error at {i.get('where') or i.get('task')} does not name the violated requirement.")

        susp = s.get("suspicion")
        if susp:
            if "percent" in susp:
                problems.append(f"{name}: suspicion must be a level (low/medium/high), not a percentage.")
            lvl = susp.get("level")
            if lvl not in LEVELS:
                problems.append(f"{name}: suspicion level must be low, medium or high, found {lvl!r}.")
            elif lvl in ("medium", "high") and not susp.get("evidence"):
                problems.append(f"{name}: {lvl} suspicion needs observable evidence.")

        a = s.get("analysis", {})
        trend = str(a.get("trend", "")).lower()
        if a.get("sessions_available", 0) < 2 and any(w in trend for w in TREND_WORDS):
            problems.append(f"{name}: trend '{a.get('trend')}' claimed with fewer than 2 earlier sessions; write 'insufficient historical data'.")
    return problems


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    try:
        with open(sys.argv[1], encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, json.JSONDecodeError) as err:
        print(f"Cannot read {sys.argv[1]}: {err}", file=sys.stderr)
        return 2
    problems = check(data)
    for p in problems:
        print("PROBLEM:", p)
    print("OK: all checks passed." if not problems else f"{len(problems)} problem(s) found. Fix them before presenting.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
