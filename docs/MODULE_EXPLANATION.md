# Module guide

Read in this order to follow a single terminal command. Each section explains the problem, the internal mechanism, why the dependency fits and what would justify another design.

## 1. [cli.py](../src/learning_agent/cli.py) · Translate intent into a turn

**Problem and choice.** A learner needs a repeatable way to start, stop and inspect a course. Standard-library argparse handles subcommands, numeric IDs and mutually exclusive source options. python-dotenv loads a local .env so setting up a demo remains separate from setting up live inference.

**Inside a turn.** The entry point opens one store and dispatches by command. The study loop shows the current material, reads three bounded strings and calls submit. A copied explanation prompts only for a replacement explanation. Output strips terminal control characters. EOF, Ctrl+C and /quit leave the last committed attempt intact.

**Alternative and limit.** A web application could support rich answers. The CLI reads one line per response, and a partial submission is lost on exit.

## 2. [models.py](../src/learning_agent/models.py) · Define trustworthy shapes and one verdict

**Problem and choice.** There are several potential sources of inconsistent data, including model output and saved records. Pydantic uses the same field definitions for parsing, serialization and schema generation. An unknown field such as a provider-supplied passed flag fails validation on a Review.

**Inside a turn.** Goal validates topic and aim. Roadmap checks lesson count and case-insensitive title uniqueness. Answers holds the learner's three responses. Review computes a weighted sum and tests four constraints. Attempt stores the decision taken at submission time. The score is calculated from the marks when displayed.

**Alternative and limit.** Handwritten checks avoid a library but can drift from the model prompt. Structural validation cannot prove an objective is useful or a mark fair. Future rubric changes should version the scoring formula too.

## 3. [providers.py](../src/learning_agent/providers.py) · Bound external inputs

**Problem and choice.** A learner can supply a report or request search. The provider layer keeps credentials, request bodies and retries out of the teaching algorithm. HTTPX offers one synchronous transport for two JSON APIs.

**Inside a turn.** research reads one extra character to detect oversize files, or collects search snippets in a URL-keyed dictionary. generate combines a system instruction with the expected JSON schema and sends payload fields as a separate JSON-encoded user message. It extracts the first chat choice and validates its content. post retries selected transient failures with exponential backoff.

**Alternative and limit.** SDKs may track provider-specific API changes better. A dedicated retrieval pipeline could rank passages. Character caps are rough cost controls, and isolating data in a user message cannot eliminate prompt injection.

## 4. [tutor.py](../src/learning_agent/tutor.py) · Plan and grade

**Problem and choice.** Arbitrary subjects need more flexibility than an authored question bank. The live planner uses one structured generation for an entire small roadmap, reducing round trips. A separate assessor prompt focuses on observable evidence.

**Inside a turn.** plan combines the goal and optional context, validates the resulting roadmap and attaches source labels obtained by the application. assess sends the current lesson, grading ideas, teach-back prompt and three answers. The model returns marks, feedback and a simpler lesson in one call. It has no database access.

**Alternative and limit.** Per-lesson generation could adapt future topics at extra cost. Reusing one model for planning and grading can reinforce its own mistakes. Earlier attempts inform the displayed revision, but the grader sees only this submission and lesson.

## 5. [practice.py](../src/learning_agent/practice.py) · Rehearse without a service

**Problem and choice.** Interview environments can lack API access. Two authored lessons exercise the same storage and routing code. Regular expressions and set membership make offline feedback inspectable.

**Inside a turn.** Exact normalized answers check the removal rule and trace. Three cues check ordering words, the mechanism and a familiar example. Zero, one or two cues earn 0, 3 or 6. All three earn 10. A reversed-order pattern can flag a misconception. An analogy is available for a retry.

**Alternative and limit.** A local language model would support richer phrasing but requires model files and compute. These English rules are specific to stacks and queues. They do not understand arbitrary free text.

## 6. [session.py](../src/learning_agent/session.py) · Control progression

**Problem and choice.** A brand-new checkpoint and a failed checkpoint both have no passing submission for the current lesson. The state machine distinguishes them using the latest actual attempt. A compact Python controller keeps this rule inspectable.

**Inside a turn.** Loading counts saved passes. The resulting zero-based index selects a lesson, or indicates completion. submit rejects completed courses and verbatim repetition, chooses an evaluator by stored mode, builds an attempt with UTC time and appends it. Only then does it update in-memory state. Summary groups scores by lesson and separates current feedback from past revisions.

**Alternative and limit.** A dependency graph could unlock several lessons at once. Counting passes is valid only for this sequential curriculum with one pass per lesson. Loading history is linear in the number of attempts. Summary scans the history once per lesson, bounded here by five lessons.

## 7. [store.py](../src/learning_agent/store.py) · Resume reliably

**Problem and choice.** The next process must recover the exact lesson, marks and prior feedback. SQLite persists validated JSON records while enforcing relationship and ordering constraints. Parameter binding keeps stored text separate from SQL.

**Inside a turn.** create inserts a course snapshot and returns an integer ID. load fetches the snapshot and attempts in sequence order. append inserts the next record inside a transaction. The composite primary key on course ID and sequence prevents two stale readers both recording the same turn. On a conflict the losing writer must reload.

**Alternative and limit.** A single JSON file is easier to inspect but concurrent replacement needs careful coordination. PostgreSQL and normalized columns would suit many users and analytical queries. This version has no schema migration tooling or encryption at rest.
