# Copying and AI-use suspicion

Contents: signals, how to compute the percentage, thresholds, false-positive control, wording.

## Signals (weigh them together, never alone)

Copying between students:
- identical unusual mistakes (the same wrong range, the same typo in a name);
- identical unusual solution when many valid ones exist;
- identical file metadata (author, created and last modified time, application version);
- identical names of sheets, variables, aliases, measures, comments;
- submission times seconds or minutes apart with matching content.

AI use:
- functions or methods not covered by the syllabus;
- a solution much cleaner or more advanced than the student's earlier work (use `memory/students.json`);
- generic explanatory comments or docstrings in a beginner submission;
- style that differs from the student's own earlier submissions (compare with the student profile in `memory/students.json`: typical solution style, usual mistakes, previous scores).

## Percentage

Give one number per student: the share of strong signals found among those that could be checked, rounded to the nearest 5. Do not present it as a probability of guilt. Suggested wording of levels: under 30% low, 30-60% worth a look, over 60% high. These thresholds are a starting point; the teacher can change them and the choice is saved in `memory/teacher_style.json`.

## Limits and false positives

- Students in the same group often use the teacher's example, so identical correct answers are weak evidence. Identical mistakes are strong evidence.
- A student who improves fast may be learning, not cheating. Compare with their own history before raising the number.
- File metadata can be changed by upload or conversion. Treat it as a weak signal.
- With fewer than 3 submissions to compare, say that the comparison is limited.

## Reporting

Write the percentage, the reasons in one sentence, and who the work resembles. Present it as a suspicion for the teacher's decision. Never deduct points, never put it in a student comment, never state it as a fact.
