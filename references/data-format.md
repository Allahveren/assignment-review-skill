# Results file and memory format

Contents: results.json layout, statuses, memory/ files.

Terms: a **part** is one graded unit (an Excel worksheet, a SQL, Python, Power BI or statistics question); a **report sheet** is one of the sheets of the teacher's Excel report (2 by default).

## results.json

Input of `scripts/check_report.py`, `scripts/build_report.py` and `scripts/publish_plan.py`. A fictional example is in `assets/results_example.json`.

Top level:
- `max_points`: top of the teacher's scale (10, 100 or another number).
- `session`: name of the latest session reviewed (used in the Session column).
- `rounding_step`: optional; default 0.5 when `max_points` is 10 or less, otherwise 1.
- `part_weights`: optional list, one weight per part, when the teacher weights parts differently; default equal weights. Weights are relative (they are scaled to `max_points`).
- `late_penalty`: optional rule `{"after_hours": 24, "points": 1}` (points on a 10-point scale; other scales deduct points x max_points / 10, rounded to the rounding step). Defaults as shown.
- `bonus_max`: optional; points available for bonus tasks, scored separately.
- `roster`: the full student list of the group.
- `earlier_sessions`: optional list of reviewed work from earlier sessions that was not returned in Classroom (see below).
- `errors_sheet`: optional, default false; true adds the Errors & Warnings sheet. Without it `issues` still feed the counts, the checks and the student files (`scripts/annotate_student_file.py`).
- `labels`: every sheet name, header and status word in the teacher's language (copy the keys from the example).
- `group`: `weak_topics` (list) and `next_lesson` (list of recommendations).

Each item of `students`:
- `name`, `status`: `submitted`, `late` (submitted after deadline), `not_submitted`, `extension`, `excused`.
- `late_by` (text, for example "30 h") and `late_hours` (number above 0): both required for `late`.
- `late_penalty`: points deducted for lateness (0 when `late_hours` is not above `after_hours`). `score` = rounded score minus `late_penalty`, never below 0; `check_report.py` verifies both.
- `part_scores`: share earned per part, each 0, 0.5 or 1 (or 0.25/0.75 only if the teacher's rubric allows quarter steps; set `allowed_shares` at top level then). Same length for every graded student. Not needed for `extension` and `excused`.
- `score`: max_points x weighted share, rounded to the step. `null` for `extension` and `excused`. `null` for `not_submitted` too (no grade is entered; the teacher decides).
- `bonus_share` (0 to 1) and `bonus_points` when `bonus_max` is set.
- `correct`, `warning`, `error`: counts; warning and error counts must match `issues`.
- `issues[]`: `type` (`warning` or `error`), `task`, `where`, `what`, `comment`, `requirement` (required for errors: the task requirement such as "R4", or "Syllabus: <topic> not yet taught" (only after the teacher ruled it not allowed)), `correct_version`, `link`.
- `suspicion`: `level` (`low`, `medium`, `high`), `evidence` (list, required for medium and high), `similar_to` (list of names, for copying).
- `feedback`, `notes`, `grade_label` (optional).
- `analysis`: `sessions_available` (number of earlier sessions with data), `history`, `strong`, `weak`, `recurring`, `trend`, `recommendation`, `academic_warning`, `submission_warning` (text with the evidence, or empty).

Each item of `earlier_sessions` (one student, one earlier session; the student must be in the roster): `name`, `session`, `status` (`submitted`, `late` or `not_submitted`), `submitted_at`, `late_by`, `late_hours`, `late_penalty`, `max_points` and `rounding_step` and `part_weights` of that session, `part_scores`, `score`, `correct`, `warning`, `error`, `issues[]` (same layout), `feedback`, `notes` (optional). Checked like a student record with the session's own scale. The Errors sheet shows `session` for each issue. A student who is late twice or more (latest plus earlier sessions) needs a `submission_warning` in `analysis`; the analysis sheet lists each delay with its session.

## memory/ (local only, created by `scripts/init_memory.py`)

- `settings.json`: `language`, `grading_scale` (`max_points`, `rounding_step`, bands, weights or rubric notes; per group or task if they differ), `sql_dialect`, `ai_service_approved` (with the service name), `code_execution_approved`, `feedback_delivery` (`shared_material` default, chosen by the teacher; or `per_student_material`, `drive_link`), `late_penalty` (`after_hours`, `points`; default 24 and 1), `syllabus_covered` (group, then session, then the topics covered up to it; read from Classroom Materials, or given by the teacher if Materials are not enough).
- `decisions.json`: the teacher's rulings: `date`, `situation`, `decision`, `scope` (`task`, `group`, `always`).
- `students.json`: group, then student, then a profile: scores by session, performance by topic, strong and weak areas, recurring mistakes (with the sessions they appeared in), careless vs conceptual notes, solution patterns, submission habits, previous recommendations.
- `untaught_rulings.json`: group, then item (function/method/command), then `ruling` (`allowed` or `not_allowed`), `tool`, `date`, and the students and places where it was first seen. Reused so the same item is not asked again for that group or course.
- `rubric_bank.json`: per task, expected answers and accepted alternatives.
- `teacher_style.json`: feedback tone, strictness, default practice and homework counts, question types, notes.

Update after every review. Back up a file before changing its structure. Never copy student files into `memory/`. Store only what assessment needs.
