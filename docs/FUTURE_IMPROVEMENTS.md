# Future improvements

These proposals are outside the current release. Each includes a way to judge whether the change helped.

| Priority | Limitation today | Proposed experiment | Evidence to collect |
| --- | --- | --- | --- |
| 1 | The model proposes both lessons and grading evidence | Have instructors label a small set of answers and independently review key ideas | False passes, false retries and disagreement by question type |
| 2 | A retry repeats the same questions | Generate an equivalent application with different inputs while keeping the objective fixed | Performance on unseen transfer questions |
| 3 | A source list does not verify individual statements | Associate each key idea with a quoted passage and let a reviewer inspect it | Fraction of claims supported by the chosen passage |
| 4 | The sequence stops after the last pass | Schedule delayed review of objectives with earlier failures | Accuracy on delayed review and time spent |
| 5 | A broad request can produce an unfocused course | Add a clarification turn when a topic has several plausible meanings | Rate of plans learners accept without regeneration |
| 6 | Historical scoring formulas and model versions can change | Store rubric versions, model identity and a migration plan | Replay fixtures from older releases without altering past scores |
| 7 | The CLI assumes a single local learner | Add an accessible interface, explicit consent and per-user storage before any shared deployment | Isolation tests and usability feedback |

A research supervisor would be worth revisiting if single-query retrieval repeatedly fails an evidence-quality evaluation. Measure coverage, latency and cost before introducing additional workers.
