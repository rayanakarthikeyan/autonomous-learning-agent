# Phase 1 · Reading the two systems

This is a static review of the [Group 2 snapshot](https://github.com/springboardmentor425/Designing-an-Autonomous-Learning-Agent-with-Checkpoint-Verification-and-Feynman-Pedagogy---Group-2/tree/2c5db2fb2298837e676f697c9d22999d95df3264) and [Karthikeyan-Rayana snapshot](https://github.com/springboardmentor425/Designing-an-Autonomous-Learning-Agent-with-Checkpoint-Verification-and-Feynman-Pedagogy-/tree/7435b0e898a44cd3df6ef4c4a4a0f0316e5e78f4). The comparison covers Git history, Python modules, graph registration, notebooks and build configuration. No reference code or credentials were executed. The projects share a great deal of code. Differences between snapshots establish what each contains, but cannot establish sole authorship.

## What problem were they solving?

A research assistant can write a detailed report without learning anything about the reader's understanding. The teaching workflow turns that report into smaller objectives, asks for evidence and revisits material the reader missed. The two workflows have different stopping conditions. Research stops when it has enough material or hits a budget. Teaching stops when the learner passes every checkpoint.

## Follow the registered graphs

[langgraph.json](https://github.com/springboardmentor425/Designing-an-Autonomous-Learning-Agent-with-Checkpoint-Verification-and-Feynman-Pedagogy---Group-2/tree/2c5db2fb2298837e676f697c9d22999d95df3264/langgraph.json) exposes seven graphs. The file called autonomous_learning_agent.py also contains graph definitions, but the registered learning entry point is learning_agent.py. The empty generate_checkpoint.py is not where checkpoint generation happens.

| Stage | Where to read in the group project | Mechanism |
| --- | --- | --- |
| Scope | [research_agent_scope.py](https://github.com/springboardmentor425/Designing-an-Autonomous-Learning-Agent-with-Checkpoint-Verification-and-Feynman-Pedagogy---Group-2/tree/2c5db2fb2298837e676f697c9d22999d95df3264/src/deep_research_from_scratch/research_agent_scope.py) | A structured clarification decision either ends the turn with a question or routes to a research brief. |
| Gather | [research_agent.py](https://github.com/springboardmentor425/Designing-an-Autonomous-Learning-Agent-with-Checkpoint-Verification-and-Feynman-Pedagogy---Group-2/tree/2c5db2fb2298837e676f697c9d22999d95df3264/src/deep_research_from_scratch/research_agent.py), utils.py | A tool-calling loop searches Tavily, deduplicates URLs, summarizes pages, reflects and compresses findings. The MCP variant can use a filesystem server over stdio. |
| Delegate | [multi_agent_supervisor.py](https://github.com/springboardmentor425/Designing-an-Autonomous-Learning-Agent-with-Checkpoint-Verification-and-Feynman-Pedagogy---Group-2/tree/2c5db2fb2298837e676f697c9d22999d95df3264/src/deep_research_from_scratch/multi_agent_supervisor.py) | The supervisor asks workers to investigate subquestions. Async gather joins results. The code checks a six-iteration budget and tells the model to use up to three concurrent workers. A prompt limit alone is not a semaphore. |
| Write | research_agent_full.py and [deep_research_agent.py](https://github.com/springboardmentor425/Designing-an-Autonomous-Learning-Agent-with-Checkpoint-Verification-and-Feynman-Pedagogy---Group-2/tree/2c5db2fb2298837e676f697c9d22999d95df3264/src/deep_research_from_scratch/deep_research_agent.py) | A writer synthesizes notes. The latter graph also writes a UUID-named Markdown file for later use. |
| Teach | [learning_agent.py](https://github.com/springboardmentor425/Designing-an-Autonomous-Learning-Agent-with-Checkpoint-Verification-and-Feynman-Pedagogy---Group-2/tree/2c5db2fb2298837e676f697c9d22999d95df3264/src/deep_research_from_scratch/learning_agent.py) | Select the latest Markdown by modification time, clarify the learner's goal, extract objectives, then batch-generate material and three questions per checkpoint. |
| Check | administer_quiz, evaluate_submission, simplified_teaching | A LangGraph interrupt yields a learner view. Resumed answers go to a structured evaluator. A failure prompts an everyday analogy focused on the error. A pass increments an index. |

LangChain binds tools and chat models, LangGraph controls routing, TypedDict describes state and Pydantic models describe expected model output. The state modules separate scope, supervisor and worker data. Reducers combine messages or notes across calls. The group uses Gemini in these paths. The presence of other provider packages in pyproject.toml does not mean each is used in every graph. Docker and Jupyter support running and exploring the workflows.

## What the individual branch shows

The branch history begins with a small Gemini call about REST, later removed. The setup upload, README edit, notebooks and source uploads appear in e3ee1f9, 77c57e3, 9254ccc and 7435b0e. Comparing the Python sources while ignoring whitespace reveals specific differences worth discussing in an interview.

- The branch selects Groq's Llama 3.3 70B Versatile in teaching, research, compression and supervision and adds langchain-groq. The teaching algorithm largely matches Group 2.
- [Scoping](https://github.com/springboardmentor425/Designing-an-Autonomous-Learning-Agent-with-Checkpoint-Verification-and-Feynman-Pedagogy-/tree/7435b0e898a44cd3df6ef4c4a4a0f0316e5e78f4/src/deep_research_from_scratch/research_agent_scope.py) wraps structured calls in three attempts with one- and two-second waits for quota errors. Its brief update omits the group's supervisor_messages seed. This is an integration point to test before assuming equivalent delegation.
- [Utilities](https://github.com/springboardmentor425/Designing-an-Autonomous-Learning-Agent-with-Checkpoint-Verification-and-Feynman-Pedagogy-/tree/7435b0e898a44cd3df6ef4c4a4a0f0316e5e78f4/src/deep_research_from_scratch/utils.py) cap page text at 15,000 characters before summarization. The prompts add tool guidance. Truncation controls input size but can discard relevant evidence.
- [Notebook 6](https://github.com/springboardmentor425/Designing-an-Autonomous-Learning-Agent-with-Checkpoint-Verification-and-Feynman-Pedagogy-/tree/7435b0e898a44cd3df6ef4c4a4a0f0316e5e78f4/notebooks/6_checkpoint_agent.ipynb) demonstrates MemorySaver and resume. The group notebook includes a fuller file-loading flow. The branch also includes Windows setup notes and a NAND flip-flop report. A generated report still needs review. For example, a NAND gate outputs zero only when both inputs are one.
- A runtime checkpoint saves execution state. A learning checkpoint tests a person. An in-memory saver demonstrates the former during a process. The registered teaching module does not itself define a persistent, learner-facing attempt ledger. A hosting runtime can supply separate persistence.

## Decisions for this implementation

1. Keep a scoped learning goal, optional source retrieval, ordered lessons, structured model output and an interactive retry loop. Make source selection explicit for each course.
2. Separate evidence from policy. The reference evaluator returns both score and passed. Compute a single decision locally and test boundaries.
3. In the reference, every checkpoint starts with passed false. After incrementing the index the router looks at the next checkpoint's flag. This can send an untouched lesson into remediation. Here only an actual failed submission supplies a retry lesson.
4. In the reference, the tutor simplifies. Here the learner also teaches back and applies the idea, so fluent recall alone cannot pass.
5. Preserve attempts across restarts. Keep the first implementation small enough to explain with a state diagram. Multiple research workers, MCP and hosted graph execution are outside this version.
