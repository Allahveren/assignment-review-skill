# Report layout

Contents: sheets, columns, design rules.

Build the file with `scripts/build_report.py` from the checked results file. It creates 3 report sheets.

1. **Overall summary:** Student, Score, Correct, Warning, Error, Status, Suspicion, Reason / similarity, Notes for the teacher, Classroom feedback. Below the table: "Points to watch" (the group's hardest topic included).
2. **Errors:** Student, Where, What the student did, Comment, Correct version, Type, File link. Only warnings and errors. Add a small image of the mistake when possible.
3. **Student analysis:** Student, Strong topics, Weak topics, Scores by session, Trend, Early warning.

Design: dark header row, frozen header, readable column widths, light red for errors and light amber for warnings, nothing decorative beyond that. Short formal sentences in the teacher's language.

The file must read as the teacher's own review: no mention of AI, automatic checking or an assistant's name. There is no "decisions" section: open questions are asked before the file is built.

Each Classroom feedback line is short, matches the score, and ends with one practice recommendation for the weakest topic. The sample in `examples/sample_report.png` shows the intended look.
