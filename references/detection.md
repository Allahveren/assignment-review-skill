# Copying and AI-use suspicion

Contents: signals, levels, false-positive control, reporting.

## Signals (weigh them together, never alone)

Copying between students:
- identical unusual mistakes (the same wrong range, the same typo in a name);
- highly similar code or solution structure;
- an identical uncommon approach when many valid ones exist;
- identical names of sheets, variables, aliases, measures, comments;
- relevant file metadata (author, created and modified time) - supporting evidence only.

AI use:
- methods not covered in the syllabus;
- a sudden, significant change from the student's established style (compare with `memory/students.json`);
- generic explanatory comments or docstrings unlike the student's earlier work.

## Levels

- **Low**: no signal, or one weak signal.
- **Medium**: two or more independent signals, or one strong signal (such as an identical unusual mistake) without support.
- **High**: several independent strong signals that point the same way (for example identical unusual mistakes plus near-identical structure plus matching metadata).

Never give a percentage: it would look like a measured probability, which it is not.

## Limits and false positives

- One signal alone is not enough.
- Students in the same group often follow the teacher's example, so identical correct answers are weak evidence. Identical mistakes are strong evidence, but similar mistakes can still happen independently.
- A sophisticated or clean solution is not proof of AI use. Fast improvement may be learning.
- File metadata can change on upload or conversion: support only, never proof.
- With fewer than 3 submissions to compare, or no history for the student, say the comparison is limited.

## Reporting

Give the level, the observable evidence, a one-sentence explanation and, for copying, the submissions that are unusually similar. Present it as a suspicion for the teacher's decision. Never deduct points, never put it in a student comment, never state it as fact.
