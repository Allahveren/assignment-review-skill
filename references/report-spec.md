# Report layout

Contents: sheets, columns, design rules, feedback.

Build the file with `scripts/build_report.py` from the checked results file. It creates 2 report sheets (3 only if the results file has `"errors_sheet": true`); all names and headers come from the `labels` in the results file (the teacher's language).

1. **Overall summary**
   - Group figures at the top: total students, submitted, missing, group average (graded students only; excused, extension and not submitted excluded), highest, lowest. The script computes them; never type them by hand.
   - Table: Student, Score, Correct, Warning, Error, Status, Suspicion level, Evidence / similarity, Mentor notes, Classroom feedback (and Grade label when letters or bands are used).
   - **Mentor notes** hold short data only: the score and the delay ("8", "5, late by 2 min"), never prose. Name the column "Mentor notes" (in the teacher's language), never a person's name, because the mentor may change. For students who did not submit, both Mentor notes and Classroom feedback read "Not submitted" (in the teacher's language); never leave the feedback empty.
   - Below the table, only when earlier-session work exists, a separate **Earlier sessions** section: Student, Session, Submitted at / delay, Score, Late penalty, Correct, Warning, Error, short note (empty when there is none). Group figures use the latest session only.
   - A late penalty is shown as its own note ("Late penalty: -1 (late by 30 h)") in the Late penalty column and in the mentor notes; the score shown is the final one.
   - Below: the group's weakest topics and recommendations for the next lesson.
2. **Student analysis:** Student, Scores by session, Strong topics, Weak topics, Recurring mistakes, Trend, Recommendation, Academic warning, Submission warning, Late submissions (each delay with its session). Earlier-session work counts toward that session; late work counts as submitted, and repeated late submissions get a note in the submission warning. With fewer than two earlier sessions the trend reads "insufficient historical data".

Per-item Correct/Warning/Error details are written into each student's own file (`references/student-feedback.md`), not into this report. Optional old layout (`errors_sheet: true`): sheet 2 Errors & Warnings with Student, Session, Task/question, Where, What the student submitted, Explanation, Correct solution, Type, File link; the analysis then becomes sheet 3.

Design: dark header row, frozen header, readable column widths, light red for errors and light amber for warnings, nothing decorative beyond that. Short formal sentences.

The file reads as the teacher's own review: no mention of AI, automatic checking or an assistant's name. No "decisions" section.

Feedback: specific to the submission, one key strength or weakness, one concrete recommendation, short, never generic or repeated between students, never about another student, copying or AI.
