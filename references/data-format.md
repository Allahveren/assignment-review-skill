# Results file and memory format

Contents: results.json layout, memory/ files, status values.

## results.json (input of `scripts/check_report.py`, `scripts/build_report.py`, `scripts/publish_plan.py`)

An example with fictional students is in `assets/results_example.json`. Fields:

- `max_points`: the top of the teacher's scale (10, 100 or another number). `rounding_step`: optional; 0.5 for a 10-point scale, 1 for 100.
- `roster`: the full list of students of the group (everyone must appear in `students`).
- `labels`: every sheet name, column header and status word in the teacher's language (copy the English keys from the example and translate the values).
- `students[]`: `name`, `part_scores` (the share earned of each part: 0, 0.5 or 1; the list has one entry per part, the same length for every student), `score` (`max_points` times the sum of shares divided by the number of parts, rounded to the rounding step), `correct`, `warning`, `error` (counts), `status` (`checked`, `late`, `not_submitted`), `late_by` (required when late), `feedback` (short Classroom comment), `grade_label` (optional, letter or band label if the teacher uses them), `notes`, `issues[]`, `suspicion` (`percent`, `reason`), `analysis` (`strong`, `weak`, `history`, `trend`, `early_warning`).
- `issues[]`: `type` (`warning` or `error`), `where` (worksheet and cell, query number, page or cell number), `what`, `comment`, `correct_version`, `link`.
- `points_to_watch`: list of short lines (include the group's hardest topic).

Terms used everywhere: a **part** is one graded unit of the assignment (an Excel worksheet, a SQL, Python, Power BI or statistics question) worth 10 divided by the number of parts; a **report sheet** is one of the 3 sheets of the Excel report.

## memory/ (local only, created by `scripts/init_memory.py`)

- `settings.json`: `language`, `grading_scale` (`max_points`, `rounding_step`, optional `bands` with limits, per group or task if they differ), `sql_dialect`, `ai_service_approved`, `code_execution_approved`.
- `decisions.json`: list of the teacher's rulings: `date`, `situation`, `decision`, `scope` (`task`, `group` or `always`). Read before asking a question; add a record after every new ruling.
- `students.json`: group, then student, then a profile: `strong_topics`, `weak_topics`, `solution_style`, `habits` (for example submits late), and a list of session records (`session`, `score`, `status`, `weak_topics`).
- `rubric_bank.json`: per task, the expected answers and accepted alternatives (add an alternative whenever the teacher accepts one).
- `teacher_style.json`: feedback tone, strictness, `default_practice_count`, `default_homework_count` (set once the teacher has chosen the same number repeatedly), preferred question types, notes learned from earlier tasks and edits.

Update these after every review. Never copy student files into `memory/`.
