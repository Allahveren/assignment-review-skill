#!/usr/bin/env python3
"""Final check of a review before it is shown to the teacher.

Usage: python3 scripts/check_report.py results.json

Reads one JSON file (layout in references/data-format.md), writes nothing, uses no network.
Prints every problem found and exits with 1 if there is any, 0 otherwise.
"""
import unicodedata
import json
import math
import sys

STATUSES = {"submitted", "checked", "late", "not_submitted", "extension", "excused"}  # "checked" = old name of submitted
UNGRADED = {"extension", "excused"}
LEVELS = {"low", "medium", "high"}
DEFAULT_LATE_RULE = {"after_hours": 24, "points": 1}  # points are on a 10-point scale; other scales use max_points / 10
TREND_WORDS = ("improv", "declin", "stable", "rising", "falling")


def round_step(x: float, step: float) -> float:
    """Round to the nearest multiple of step (a tie goes up)."""
    return math.floor(x / step + 0.5 + 1e-9) * step


def expected_score(shares, weights, max_points, step):
    total_w = sum(weights)
    earned = sum(s * w for s, w in zip(shares, weights))
    return round_step(max_points * earned / total_w, step) if total_w else 0


def late_penalty(rec: dict, rule: dict, max_points: float) -> float:
    """Points deducted for work late by more than rule["after_hours"] (rule points are per 10 points of scale)."""
    hours = rec.get("late_hours")
    if rec.get("status") != "late" or not isinstance(hours, (int, float)) or hours <= rule["after_hours"]:
        return 0
    return round(rule["points"] * max_points / 10, 4)


def _nfc(text):
    return unicodedata.normalize("NFC", text) if isinstance(text, str) else text


def check(data: dict) -> list:
    problems = []
    # Names may arrive in NFC (Classroom) or NFD (macOS file names): compare them in one form.
    data = dict(data)
    data["roster"] = [_nfc(n) for n in data.get("roster", [])]
    for key in ("students", "earlier_sessions"):
        data[key] = [dict(r, name=_nfc(r.get("name"))) if isinstance(r, dict) else r for r in data.get(key, [])]
    max_points = data.get("max_points", 10)
    step = data.get("rounding_step", 0.5 if max_points <= 10 else 1)
    allowed = set(data.get("allowed_shares", [0, 0.5, 1]))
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

    rule = {**DEFAULT_LATE_RULE, **(data.get("late_penalty") or {})}
    cfg = {"max_points": max_points, "step": step, "allowed": allowed, "rule": rule,
           "bonus_max": data.get("bonus_max")}
    for s in students:
        check_record(s, cfg, weights, n_parts, problems, roster_member=True)
    for e in data.get("earlier_sessions", []):
        name = e.get("name", "?")
        if not e.get("session"):
            problems.append(f"{name}: earlier-session work has no session name.")
        if name not in roster:
            problems.append(f"{name}: earlier-session work for a student who is not in the roster.")
        mp = e.get("max_points", max_points)
        ecfg = {**cfg, "max_points": mp, "step": e.get("rounding_step", 0.5 if mp <= 10 else 1)}
        parts = e.get("part_scores", [])
        ew = e.get("part_weights") or [1] * len(parts)
        if len(ew) != len(parts):
            problems.append(f"{name}: part_weights has {len(ew)} entries but {len(parts)} parts in {e.get('session')}.")
            ew = [1] * len(parts)
        if e.get("status") in UNGRADED:
            problems.append(f"{name}: earlier-session work must be submitted, late or not submitted.")
        check_record(e, ecfg, ew, len(parts), problems, roster_member=False)
    late_count = {}
    for r in students + data.get("earlier_sessions", []):
        if r.get("status") == "late":
            late_count[r.get("name")] = late_count.get(r.get("name"), 0) + 1
    for s in students:
        if late_count.get(s.get("name"), 0) >= 2 and not s.get("analysis", {}).get("submission_warning"):
            problems.append(f"{s.get('name')}: repeated late submissions ({late_count[s['name']]}) need a submission_warning note in the analysis.")
    return problems


def check_record(s, cfg, weights, n_parts, problems, roster_member):
    """Check one graded record: a student of the latest session or one earlier-session item."""
    max_points, step, allowed = cfg["max_points"], cfg["step"], cfg["allowed"]
    name = s.get("name", "?") + ("" if roster_member else f" ({s.get('session')})")
    status = s.get("status")
    if status not in STATUSES:
        problems.append(f"{name}: unknown status {status!r}.")
        return
    if status in UNGRADED:
        if s.get("score") is not None:
            problems.append(f"{name}: status {status} must have no score (null).")
        return
    parts = s.get("part_scores", [])
    bad = [p for p in parts if p not in allowed]
    if bad:
        problems.append(f"{name}: part shares must be one of {sorted(allowed)}, found {bad}.")
    penalty = round_step(late_penalty(s, cfg["rule"], max_points), step)
    if (s.get("late_penalty") or 0) != penalty:
        problems.append(f"{name}: late_penalty should be {penalty} (late_hours {s.get('late_hours')}, rule {cfg['rule']}, max {max_points}).")
    if status == "not_submitted":
        if any(parts):
            problems.append(f"{name}: not submitted but part shares are not zero.")
        if s.get("notes") and len(s["notes"]) > 60:
            problems.append(f"{name}: mentor notes must be short data only (score, delay), not prose.")
        if s.get("score") is not None:
            problems.append(f"{name}: not submitted must have no score (null); the teacher decides what to enter.")
    else:
        raw = expected_score(parts, weights, max_points, step) if n_parts else 0
        want = max(0, raw - penalty)
        if s.get("score") != want:
            problems.append(f"{name}: score {s.get('score')} should be {want} (shares {parts}, weights {weights}, max {max_points}, step {step}"
                            + (f", late penalty {penalty} after rounding to {raw}" if penalty else "") + ").")
        if not s.get("feedback"):
            problems.append(f"{name}: no Classroom feedback written.")
    if (s.get("score") or 0) > max_points:
        problems.append(f"{name}: score above the maximum {max_points} (bonus is kept separate).")
    if status == "late":
        if not s.get("late_by"):
            problems.append(f"{name}: submitted after deadline without the delay time.")
        if not isinstance(s.get("late_hours"), (int, float)) or s["late_hours"] <= 0:
            problems.append(f"{name}: late work needs a numeric late_hours above 0.")
    if "bonus_share" in s:
        bmax = cfg["bonus_max"]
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
