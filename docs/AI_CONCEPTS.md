# AI concepts, grounded in the code

## From a goal to a plan

An LLM generates tokens conditioned on the instructions and context. The planner in [tutor.py](../src/learning_agent/tutor.py) asks for prerequisites first, specific objectives and new application scenarios. This is task decomposition through prompting. No training examples are fitted to change the model's weights. The CLI scope comes from the topic and aim. Broad or ambiguous inputs can still yield a poor course.

## Retrieval and grounding

A selected report supplies up to 15,000 characters. Search requests three results, keeps usable snippets up to 2,000 characters each and deduplicates by URL. Including those snippets in the planner prompt is a simple form of retrieval-augmented generation. There is no embedding model, vector store, reranker or independent fact checker. The source labels show what was supplied. They do not demonstrate support for every claim. Grading receives the lesson and key ideas, so a planning error can propagate to assessment.

## Structured generation

[Groq JSON Object Mode](https://console.groq.com/docs/structured-outputs) asks for a JSON object. The system message includes a Pydantic-generated schema. Local validation checks the actual data, including strict integer marks, nonempty text, distinct lesson titles and required fields. Returning a well-shaped object with a wrong explanation remains possible. Low temperature reduces sampling variation without guaranteeing identical answers.

## Feynman practice

The learner explains the mechanism using a familiar situation. If the learner says a queue serves the latest arrival, the tutor should identify the reversed order, show a ticket line and ask for another explanation. A gap is absent evidence, such as omitting where a new person joins. A misconception is a concrete false statement. They call for different feedback.

A copied lesson is caught locally when the full text matches after normalization. The live prompt asks the evaluator to penalize mere repetition, jargon and missing reasoning. This cannot detect every paraphrase. The demo only checks expected words, ordering cues and a small set of examples. A coherent analogy can be rejected, and a carefully chosen word salad can pass.

## The mastery rule

Let C, A and E be integer marks from 0 to 10 for concept, application and explanation. The weighted score out of 100 is **3C + 3A + 4E**. Explanation receives the largest share to emphasize teaching back.

| C | A | E | Score | Outcome assuming no misconception |
| --- | --- | --- | --- | --- |
| 7 | 7 | 7 | 70 | Pass |
| 10 | 10 | 6 | 84 | Retry because E is below 7 |
| 10 | 4 | 10 | 82 | Retry because A is below 5 |
| 5 | 6 | 9 | 69 | Retry because the total is below 70 |

Both C and A must reach 5. Any explicit misconception blocks progression. Minor gaps can remain on a pass. The 70 threshold comes from the reference. The weights, floors and misconception rule are design choices, not calibrated measures of student performance.

## What makes the feedback loop agentic?

The planner proposes a path, the evaluator observes a response and the controller acts based on evidence. The state changes after each committed observation. The system adapts help on the current lesson while keeping future objectives fixed. This is a bounded workflow. It does not use reinforcement learning.

## How to evaluate the evaluator

Prepare instructor-graded responses including correct paraphrases, plausible mistakes and attempts to influence the grade. Compare pass decisions and per-dimension marks with those labels. Count false passes separately from false retries. Repeat grading to measure variation. The repository's automated tests cover the software contract. This instructor study remains future work.
