#!/usr/bin/env python3
"""Create the local memory/ folder on first use (safe to run again).

Usage: python3 scripts/init_memory.py [working_dir]

Creates memory/ with empty template files and makes sure .gitignore lists it,
so personal data never reaches a repository. Existing files are never overwritten.
Writes only inside the working directory; uses no network.
"""
import json
import sys
from pathlib import Path

TEMPLATES = {
    "settings.json": {"language": None, "grading_scale": None, "sql_dialect": None, "ai_service_approved": None, "ai_service": None,
                      "code_execution_approved": None, "late_penalty": {"after_hours": 24, "points": 1},  # points on a 10-point scale
                      "syllabus_covered": {}},  # group -> session -> topics covered up to that session
    "decisions.json": [],   # the teacher's rulings, read before asking a question
    "students.json": {},    # group -> student -> profile and list of session records
    "untaught_rulings.json": {},  # group -> item -> {ruling: allowed|not_allowed, tool, date}
    "rubric_bank.json": {},  # task id -> expected answers and accepted alternatives
    "teacher_style.json": {"feedback_tone": None, "strictness": None, "default_practice_count": None, "default_homework_count": None, "question_types": [], "notes": []},
}


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    mem = root / "memory"
    try:
        mem.mkdir(parents=True, exist_ok=True)
        for name, content in TEMPLATES.items():
            path = mem / name
            if not path.exists():
                path.write_text(json.dumps(content, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        gi = root / ".gitignore"
        lines = gi.read_text(encoding="utf-8").splitlines() if gi.exists() else []
        if "memory/" not in lines:
            lines.append("memory/")
            gi.write_text("\n".join(lines) + "\n", encoding="utf-8")
    except OSError as err:
        print(f"Could not prepare memory folder: {err}", file=sys.stderr)
        return 1
    print(f"Memory ready at {mem}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
