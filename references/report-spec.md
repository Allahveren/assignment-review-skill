# Report layout

Contents: sheets, columns, design rules, feedback.

Build the file with `scripts/build_report.py` from the checked results file. It creates 3 report sheets; all names and headers come from the `labels` in the results file (the teacher's language).

1. **Overall summary**
   - Group figures at the top: total students, submitted, missing, group average (graded students only; excused and extension excluded), highest, lowest. The script computes them; never type them by hand.
   - Table: Student, Score, Correct, Warning, Error, Status, Suspicion level, Evidence / similarity, Notes for the teacher, Classroom feedback (and Grade label when letters or bands are used).
   - Below: the group's weakest topics and recommendations for the next lesson.
2. **Errors & Warnings:** Student, Task/question, Where (worksheet and cell when applicable), What the student submitted, Explanation (with the violated requirement for errors), Correct solution, Type, File link. A screenshot of the mistake when possible. Never invent addresses or task references.
3. **Student analysis:** Student, Scores by session, Strong topics, Weak topics, Recurring mistakes, Trend, Recommendation, Academic warning, Submission warning. With fewer than two earlier sessions the trend reads "insufficient historical data".

Design: dark header row, frozen header, readable column widths, light red for errors and light amber for warnings, nothing decorative beyond that. Short formal sentences.

The file reads as the teacher's own review: no mention of AI, automatic checking or an assistant's name. No "decisions" section.

Feedback: specific to the submission, one key strength or weakness, one concrete recommendation, short, never generic or repeated between students, never about another student, copying or AI.
