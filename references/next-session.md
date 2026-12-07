# Preparing the next session

Contents: what to prepare, questions to ask, how to choose topics, style learning.

## When

This step is optional. After the review is complete, offer it in one line. Start only after the teacher agrees.

## What is prepared

1. **Practice exercises** for the lesson on the new topic (done in class).
2. **A homework assignment** for the new session.

## Ask the teacher first

1. The topic of the next lesson (check it against the covered topics).
2. How many practice exercises and how many homework tasks (the number of parts changes the weight of each part, see grading).
3. In which tool each one is, and how hard.

### Remembering the counts

Ask for the counts the first times. When the teacher gives the same number repeatedly (for example the same count in three sessions in a row), say so once ("you usually use 10 parts; shall I use it from now on?"), and after the teacher agrees save it as `default_practice_count` and `default_homework_count` in `memory/teacher_style.json`. From then on do not ask for the counts; use the default and state it in one line so the teacher can change it. Learn other repeated choices the same way (tool, difficulty, wording of tasks), so that over time the draft needs fewer questions. The draft is still shown to the teacher before use.

## Choosing topics (mixed)

Combine two sources:
- topics covered up to that day: from Classroom Materials (or the syllabus if the teacher gave one) and from `memory/` (group weak topics from the last reviews get extra weight);
- topics of the new session.

Spread them so the tasks connect the old with the new instead of repeating one topic. Write the proposed topic list and agree it with the teacher before writing any task. If the teacher changes it, save the decision in `memory/decisions.json`.

## Writing the tasks

Follow the teacher's style (`memory/teacher_style.json`): wording, number of sub-questions per part, how much is given as an example. Include the expected answers and accepted alternatives, and add them to `memory/rubric_bank.json`. Show the draft to the teacher before it is used. Update the style notes after the teacher's edits, so the next draft needs fewer changes.
