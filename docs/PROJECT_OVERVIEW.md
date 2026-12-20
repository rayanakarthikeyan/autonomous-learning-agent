# Project overview

## The problem

A learner can repeat “last in, first out” and still be unable to predict what remains after two removals. Reading a generated explanation is weak evidence of learning. This project asks for three observable pieces of evidence before unlocking the next lesson.

| Evidence | Example for stacks | What it reveals |
| --- | --- | --- |
| Recall with understanding | Which item comes off first? | Recognition of the ordering rule |
| Transfer | Push A, B, C and pop twice. What is on top? | Ability to run the rule on a concrete case |
| Teach-back | Explain it to someone using a pile of books. | Whether the learner can connect the rule to a mechanism |

## What the agent controls

Given a topic and aim, the live tutor builds a short, ordered roadmap. It can incorporate one selected report or results from a web search. It presents a single unlocked lesson, collects evidence, returns feedback and chooses between retry, advance and finish. A retry uses a simpler explanation and the original questions. The learner decides when to answer or leave.

The agent is bounded. Its available actions are defined in Python. It does not run arbitrary tools, train a new model or carry out unattended study on a person's behalf. The durable memory is a record of learning activity.

## Two useful ways to demonstrate it

1. **Offline** — run `uv run learn demo`. Deliberately reverse the ordering rule, inspect the correction, pass and quit. Reopen the session to show that progress survives a new process. This demonstrates the control flow independently of inference quality.
2. **Live** — use a Groq key to start a new topic. Compare two course plans for the same topic with different aims. For example, ask for binary search in a sorted array and then for choosing an answer using a monotonic predicate. Inspect whether the objectives and applications actually reflect that difference.

## Scope and ownership

The [reference comparison](REFERENCE_ANALYSIS.md) identifies shared group work and specific differences visible in the individual branch. This independent implementation uses a small state machine, a learner teach-back, a local policy and durable per-attempt history. It replaces the earlier multi-agent research stage with optional bounded retrieval. It is for formative practice. A passing result is evidence under a rubric, not a certification of mastery.
