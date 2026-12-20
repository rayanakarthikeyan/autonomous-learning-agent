# Interview questions and answers

## A short opening answer

“I built a Python tutor that turns a topic into a sequence of lessons. At each step the learner answers a concept question, solves a new application and teaches the idea back. The live model suggests marks and feedback. Python decides whether to advance, and SQLite remembers each attempt. I can demonstrate a failed answer, a targeted retry and a restart without a network connection using the practice course.”

Use your own words. Be ready to open the referenced function and trace an actual record.

## Fundamentals

**1. Why build this when a chatbot can already explain a topic?**

A generic explanation does not require evidence before continuing. Here the ordered roadmap, explicit progression rule and attempt record make it possible to inspect exactly why a learner was asked to retry.

**2. What is autonomous about it?**

After the learner sets the goal, the live planner selects objectives and exercises. The controller chooses the next action from a review without a person manually selecting the next lesson. Each assessment still requires a human response.

**3. What does the offline demo demonstrate?**

The session controller, grading policy, simple rule-based feedback, history and recovery. The lessons are authored. The demo cannot demonstrate the quality of LLM generation.

**4. How would you describe the original project and your contribution?**

The group combined supervised research with a checkpoint tutor. The individual branch shows a Groq configuration, scoping retries, input truncation and notebook changes. Bulk uploads make exclusive authorship difficult to infer. The independent repository implements its own smaller controller, local mastery checks, teach-back and attempt history. See the [comparison](REFERENCE_ANALYSIS.md).

## AI and machine learning

**5. Does the agent learn by updating its weights?**

No. Learning here refers to the student. Adaptation comes from a stored history and the latest review. A new call does not fine-tune the hosted model.

**6. Where is retrieval-augmented generation used?**

When search is enabled, snippets from a topic query enter the planner context. A selected report can also ground the prompt. A plain start has no retrieval. There is no vector index.

**7. Why request JSON and still validate it?**

Valid JSON could contain a score of 90 where 0–10 is required, omit a question or include an unauthorized pass flag. Pydantic checks that contract before storage. The remaining problem is semantic quality.

**8. What is the effect of a temperature of 0.2?**

It favors higher-probability tokens over more varied sampling. It does not guarantee determinism or correctness. A fair evaluation would repeat prompts and measure disagreement against instructor labels.

**9. What is the biggest model-quality risk?**

A model could generate an incorrect key idea, then use it as a grading reference. Review source material and key ideas independently, especially before using a course with other learners.

## Checkpoint verification and Feynman pedagogy

**10. Can an 84 fail?**

Yes. Concept 10, application 10 and explanation 6 produce 30 + 30 + 24. The explanation must reach 7. This is a useful boundary test because a total-only implementation would incorrectly advance.

**11. Why use a hard misconception gate?**

A specific false belief can undermine the next lesson even when other evidence is strong. The trade-off is false retries if a model mistakes a valid explanation for a misconception. The feedback remains visible for inspection.

**12. What separates a learning checkpoint from a runtime checkpoint?**

One measures understanding. The other records where a computation can continue. In this program a Review supports the first. A persisted course and attempt sequence support the second.

**13. How do you discourage memorization?**

Ask for a transfer case and a simple explanation of why it works. Reject full-text repeats locally and instruct the model to penalize jargon and copying. The same questions recur, so memorization is still possible.

**14. What would good remediation look like?**

If someone reverses queue order, show two people arriving at a ticket counter. Ask where the second person stands, who gets served and why. A concrete example targets the incorrect belief better than repeating an abstract definition.

## Architecture and trade-offs

**15. Why replace LangGraph with a Python loop?**

The implemented workflow has a single active checkpoint and a few transitions. A loop makes the invariant easy to test. Parallel research, durable intermediate tasks and independent worker retries could justify a graph framework later.

**16. How do you prevent the next lesson from looking failed?**

A new lesson has no attempt. The retry property returns the latest review only when that actual submission failed. An untouched checkpoint has no default failure flag.

**17. What if two windows submit at once?**

Both might pay for inference. Both try to insert the same course ID and sequence number. SQLite accepts one. The second gets a stale-session error. Exactly-once external inference would need a separate idempotency design.

**18. What happens during a crash?**

Before commit, the learner returns to the prior state. After commit, the next process derives progress from saved decisions even if the CLI did not print confirmation. Partially typed answers are never committed.

**19. Can a learner prompt-inject the evaluator?**

Yes, model judgments can be influenced. The system separates instructions from submitted data, restricts output and keeps writes and decisions in Python. A manipulated but plausible set of marks can still pass. Do not use this as a high-stakes exam grader.

**20. What does the test suite establish?**

It checks software behavior including thresholds, restarts, stale writes, data validation, malformed model output and HTTP failures. Simulated API responses make tests reproducible. They cannot establish current provider availability, content accuracy or learning outcomes.

## Applications

**21. How would you adapt this for developer onboarding?**

Use an approved public report and a scoped goal, such as tracing a pull request. Review the generated objectives and examples with a maintainer. Sending confidential internal documents would require an approved processing environment.

**22. How would you measure whether learners retain more?**

Compare similar groups on the same delayed assessment with unseen problems. Track completion and retries separately from delayed accuracy. A higher in-session pass rate alone could reflect easier questions.

**23. What changes for a classroom?**

Add identities, course ownership, access controls, instructor review, data retention rules and a shared database. Calibrate the rubric against human judgments before drawing conclusions from grades.

## Practice exercise

Find `Review.passed`, predict the outcome for marks 5, 6 and 9, then run `uv run pytest -q -k mastery`. Explain why changing one threshold in the prompt would not change the Python rule.
