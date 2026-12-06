# Results file and memory format

Contents: results.json layout, statuses, memory/ files.

Terms: a **part** is one graded unit (an Excel worksheet, a SQL, Python, Power BI or statistics question); a **report sheet** is one of the 3 sheets of the Excel report.

## results.json

Input of `scripts/check_report.py`, `scripts/build_report.py` and `scripts/publish_plan.py`. A fictional example is in `assets/results_example.json`.

Top level:
- `max_points`: top of the teacher's scale (10, 100 or another number).
- `rounding_step`: optional; default 0.5 when `max_points` is 10 or less, otherwise 1.
- `part_weights`: optional list, one weight per part, when the teacher weights parts differently; default equal weights. Weights are relative (they are scaled to `max_points`).
- `bonus_max`: optional; points available for bonus tasks, scored separately.
- `roster`: the full student list of the group.
- `labels`: every sheet name, header and status word in the teacher's language (copy the keys from the example).
- `group`: `weak_topics` (list) and `next_lesson` (list of recommendations).

Each item of `students`:
- `name`, `status`: `submitted`, `late` (submitted after deadline), `not_submitted`, `extension`, `excused`.
- `late_by`: required for `late`.
- `part_scores`: share earned per part, each 0, 0.5 or 1 (or 0.25/0.75 only if the teacher's rubric allows quarter steps; set `allowed_shares` at top level then). Same length for every graded student. Not needed for `extension` and `excused`.
- `score`: max_points x weighted share, rounded to the step. `null` for `extension` and `excused`. 0 for `not_submitted` unless `missing_policy` at top level is `"blank"`.
- `bonus_share` (0 to 1) and `bonus_points` when `bonus_max` is set.
- `correct`, `warning`, `error`: counts; warning and error counts must match `issues`.
- `issues[]`: `type` (`warning` or `error`), `task`, `where`, `what`, `comment`, `requirement` (required for errors: the task requirement such as "R4", or "Syllabus: <topic> not yet taught"), `correct_version`, `link`.
- `suspicion`: `level` (`low`, `medium`, `high`), `evidence` (list, required for medium and high), `similar_to` (list of names, for copying).
- `feedback`, `notes`, `grade_label` (optional).
- `analysis`: `sessions_available` (number of earlier sessions with data), `history`, `strong`, `weak`, `recurring`, `trend`, `recommendation`, `academic_warning`, `submission_warning` (text with the evidence, or empty).

## memory/ (local only, created by `scripts/init_memory.py`)

- `settings.json`: `language`, `grading_scale` (`max_points`, `rounding_step`, bands, weights or rubric notes; per group or task if they differ), `sql_dialect`, `ai_service_approved` (with the service name), `code_execution_approved`, `missing_policy`.
- `decisions.json`: the teacher's rulings: `date`, `situation`, `decision`, `scope` (`task`, `group`, `always`).
- `students.json`: group, then student, then a profile: scores by session, performance by topic, strong and weak areas, recurring mistakes (with the sessions they appeared in), careless vs conceptual notes, solution patterns, submission habits, previous recommendations.
- `rubric_bank.json`: per task, expected answers and accepted alternatives.
- `teacher_style.json`: feedback tone, strictness, default practice and homework counts, question types, notes.

Update after every review. Back up a file before changing its structure. Never copy student files into `memory/`. Store only what assessment needs.
