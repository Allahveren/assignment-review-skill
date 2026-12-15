# Feedback inside the student's file

Contents: what is written, design, how to produce it, safety, delivery.

The per-item Correct / Warning / Error details do NOT go into the teacher's report (it keeps grades, statuses, summary, suspicion table and student analysis). They are written into a copy of each student's own submitted file, so the teacher does not have to read and relay them and the students can study them before the lesson.

## Hard rules

- The result is the **student's own workbook**: same sheets, answers, formulas, layout and order, only with feedback added. Never create a new or empty workbook and put the feedback in it. Start from the downloaded file every time.
- **Every visible sheet of every student who submitted** gets its block; the script stops if a sheet is missing from the feedback.
- Besides the block, each cell named in `where` is coloured (red Error, amber Warning, green Correct) and gets a cell note, so it is obvious which cell is wrong. Use exact cell addresses or ranges in `where`.
- **Sheet tab colour:** red if points were deducted on that sheet (its `share` below 1), yellow if there are warnings or errors but no deduction (for example 2 of 10 sub-questions off while the sheet keeps full points), no colour if the sheet is fully correct. Pass the sheet's earned `share` in the feedback file so the colour matches the grade.
- The script re-reads the original and the result and deletes the result if any cell value, formula or merged range changed. Do not bypass this check.

## Content

For each part (worksheet, question) a note block next to that part's task:
- **Correct:** one short line on what was done right (several correct points can be one line).
- **Warning** and **Error:** where (cell or line), what was done, why it is a warning or an error (with the violated requirement for errors), and the correct version. One item per row.
- A one-sentence summary of the part (optional) and the score line in the first block.
- Short formal sentences in the teacher's language. Only about this student's work; no mention of other students, copying, AI, automatic checking or an assistant. Same wording discipline as the Classroom feedback.
- Same categories and same typo rule as step 5 of `SKILL.md`: a typo that changes nothing is not listed at all.

## Design

Done by `scripts/annotate_student_file.py`: a block two empty columns to the right of the student's data (next to the task), dark title bar with the score, then one row per item: status cell, location, and explanation with the correct version. Green for Correct, amber for Warning, light red for Error; wrapped text, readable widths, nothing else decorative. Student values and formulas are never changed; only the cells named in `where` get a colour and a note. Texts always go in as plain text, never formulas.

## How

1. Work in the temporary folder (`scripts/workdir.py`). Copy the downloaded file; never edit the original in Drive.
2. For each student write a `feedback.json` from the checked `results.json` (`issues`, `part_scores`) in the layout given in the script header, then run `python3 scripts/annotate_student_file.py student.xlsx feedback.json out.xlsx`.
3. Sheet names must match the student's file; if the student renamed or removed a sheet, say so in the block of the nearest sheet instead of inventing one.
4. Exit code 3 (charts, pivots, images, `.xls`, `.csv`): the file cannot be annotated without losing content. Do not force it; produce the same note as a separate file for that student and tell the teacher.
5. `.xlsm`: macros are kept but never run. SQL, Python, `.txt`: put the same notes as comment lines at the top of a copy of the file or in a separate note file; Power BI: a separate note file (the `.pbix` is not edited).
6. Open each result once (for example the first student's file) and check that the block is readable and that no student cell changed; show a couple of examples to the teacher with the grades.

## Delivery (only after the teacher approves, same gate as grades)

Per `references/classroom.md`, step "Feedback files". Nothing is shared before approval.  The default is one shared Material, so every file may be seen by the whole group: no suspicion, no copying/AI remarks.
