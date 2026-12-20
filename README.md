# Autonomous Learning Agent

An interactive Python tutor that asks you to **explain an idea, apply it and teach it back** before moving on. Start a live course on a topic of your choice or run a complete offline exercise on stacks and queues.

Reading “last in, first out” takes seconds. Predicting what stays on a stack after two removals takes understanding. This project turns that distinction into a learning loop with explicit checkpoints, targeted revision and a history you can inspect after restarting.

## Try it in a terminal

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and use Python 3.11 or later. From a fresh checkout, run

```sh
git clone https://github.com/rayanakarthikeyan/autonomous-learning-agent.git
cd autonomous-learning-agent
uv sync --locked --python 3.11
uv run learn demo
```

The installation downloads dependencies. The demo itself needs no network or API key. It uses authored content and simple English rules. Live courses use an LLM.

### A two-minute demonstration

At the first stack checkpoint, try `oldest`, `B` and `I do not know`. The tutor flags the reversed order and offers a simpler book example. Answer again with `newest`, `A` and `The newest plate is on top so I lift it first.` The queue checkpoint opens.

Type `/quit` at any prompt. Find your session ID and replace `1` below if necessary.

```sh
uv run learn list
uv run learn resume 1
uv run learn summary 1
uv run learn history 1
```

For queues, try `oldest`, `B` and `People join the back of the line so the oldest arrival at the front goes first.` An excerpt from a completed demonstration looks like this

```text
#1 | Stacks and queues | practice | 2/2 passed | 3 attempts
1. Stacks [passed] 0 -> 100
   Predict which item a pop removes.
   Passed after revision
2. Queues [passed] 100
   Predict which item a dequeue removes.
```

## Build a live course

Copy [.env.example](.env.example) to `.env` in the project root. Use `Copy-Item .env.example .env` in PowerShell or `cp .env.example .env` on macOS or Linux. Set `GROQ_API_KEY` locally. The default [Groq model](https://console.groq.com/docs/model/llama-3.3-70b-versatile) is `llama-3.3-70b-versatile`. Override `GROQ_MODEL` with a compatible JSON-capable model if needed.

```sh
uv run learn start "Binary search" --aim "Trace the bounds and explain why sorting matters"
uv run learn start "Learning checkpoints" --report docs/AI_CONCEPTS.md
uv run learn start "Database indexes" --search
```

Each command starts a separate course. Choose one. The first uses model knowledge. The second sends a selected UTF-8 text file of up to 15,000 characters. The third also requires `TAVILY_API_KEY` for [web search](https://docs.tavily.com/documentation/api-reference/endpoint/search). Search and report inputs are mutually exclusive.

**Data and cost.** Live generation sends the goal and any selected material to Groq. Grading sends the current lesson and your answers. Search sends the topic to Tavily. Provider charges and quotas may apply. Keep secrets and confidential notes out of prompts and reports. The SQLite database stores lessons and submitted answers in plain text under `~/.learning-agent/progress.sqlite3`. Set `LEARNING_DB` to change its location. Only completed evaluations are saved.

## How the agent works

```mermaid
flowchart LR
  T[Topic and aim] --> P[Plan with optional sources]
  P --> C[Course snapshot]
  D[Offline practice] --> C
  C --> L[Teach one lesson]
  L --> Q[Concept, application, teach-back]
  Q --> R[Review evidence]
  R --> G{Python mastery rule}
  G -->|Retry| H[Simpler explanation]
  H --> Q
  G -->|Pass| N{More lessons?}
  N -->|Yes| L
  N -->|No| F[Learning summary]
  C --> S[(SQLite)]
  G --> S
```

- **Plan** two to five ordered lessons with an objective, example, questions and grading ideas.
- **Check** a concept, a new application and a Feynman-style explanation in the learner's own words.
- **Decide** in Python. Each mark runs from 0 to 10. The score is `3 × concept + 3 × application + 4 × explanation`. Passing requires 70/100 overall, at least 5 on each of the first two tasks, at least 7 on the explanation and no flagged misconception.
- **Adapt** the explanation after a failed attempt. Preserve every graded response and show where revision was needed. Resume from the first unpassed lesson.

The 70 threshold follows the reference project. The weighting and extra conditions are local design choices. Model-generated lessons and assessments can be wrong. The offline checker recognizes limited phrases. This is a practice tool for formative feedback.

## Engineering and tests

Python's argparse and SQLite handle the interface and persistence. Pydantic validates data, HTTPX connects to providers, and python-dotenv loads local settings. The controller is a sequential state machine. It keeps grading decisions separate from model output.

```text
src/learning_agent/
  cli.py          Commands and interactive study
  models.py       Schemas and mastery policy
  tutor.py        Live planning and evaluation prompts
  providers.py    Groq, Tavily and local report handling
  practice.py     Key-free exercises and rules
  session.py      Progression, retry and summaries
  store.py        SQLite snapshots and attempt history
tests/            Policy, workflow, CLI and simulated provider tests
docs/             Reference comparison and engineering guides
pyproject.toml    Package, CLI and tool configuration
uv.lock           Resolved dependencies
```

```sh
uv run pytest -q
uv run ruff check
uv run ruff format --check
```

The [CI workflow](.github/workflows/checks.yml) runs these checks without secrets. The tests simulate provider responses and cover malformed data, retry limits, checkpoint boundaries, recovery and concurrent submissions. Live provider behavior and the educational quality of generated lessons need separate evaluation.

## Reading guide

| Start here | Dig deeper |
| --- | --- |
| [Project overview](docs/PROJECT_OVERVIEW.md) | [Reference analysis](docs/REFERENCE_ANALYSIS.md) |
| [Architecture](docs/SYSTEM_ARCHITECTURE.md) | [Module walkthrough](docs/MODULE_EXPLANATION.md) |
| [Workflow and debugging](docs/WORKFLOW.md) | [Technology choices](docs/TECH_STACK.md) |
| [AI concepts](docs/AI_CONCEPTS.md) | [Interview questions](docs/INTERVIEW_QUESTIONS.md) |

The next priorities are instructor-calibrated grading, fresh retry questions and evidence for individual claims. See [future improvements](docs/FUTURE_IMPROVEMENTS.md).

## Attribution

This independent implementation draws on the learning workflow of the [Springboard Group 2 project](https://github.com/springboardmentor425/Designing-an-Autonomous-Learning-Agent-with-Checkpoint-Verification-and-Feynman-Pedagogy---Group-2/tree/2c5db2fb2298837e676f697c9d22999d95df3264) and the [Karthikeyan-Rayana branch](https://github.com/springboardmentor425/Designing-an-Autonomous-Learning-Agent-with-Checkpoint-Verification-and-Feynman-Pedagogy-/tree/7435b0e898a44cd3df6ef4c4a4a0f0316e5e78f4). Credit for the original research and checkpoint architecture belongs to its contributors. This repository has its own code and Git history. The [comparison](docs/REFERENCE_ANALYSIS.md) explains what was retained, changed and left out.
