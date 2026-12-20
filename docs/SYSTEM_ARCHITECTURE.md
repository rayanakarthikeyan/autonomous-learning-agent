# Phase 2 · System architecture

The central abstraction is an ordered course with an append-only attempt history. A checkpoint holds its lesson and two questions. The third task is always to explain the mechanism to a beginner. Python decides which checkpoint to show. A model proposes content and evaluates evidence.

```mermaid
flowchart TD
  UI[CLI] --> A[Learning session]
  UI --> S[Optional report or Tavily snippets]
  S --> P[Groq planner]
  P --> C[Validated course]
  D[Offline course] --> C
  C --> DB[(Local SQLite)]
  DB --> A
  A --> G{Course mode}
  G --> L[Groq evaluator]
  G --> R[Practice rules]
  L --> V[Validated feedback]
  R --> V
  V --> H[Python mastery rule]
  H --> DB
  H --> UI
```

## Boundaries and implementation order

1. Define the contracts and mastery rule in `src/learning_agent/models.py`. Keep this layer free of I/O.
2. Implement a practice course in `practice.py` and a live tutor in `tutor.py`. Put transport and source handling in `providers.py`. Limit research to a user-selected file or a single search query.
3. Store a course snapshot and ordered submissions in `store.py`. Let `session.py` reconstruct the next task. Wire commands, configuration and prompts in `cli.py`.
4. Exercise both tutor paths under `tests/`, including simulated provider failures. Document a replayable demonstration and publish the independent history.

## Invariants

- Each course belongs to one local database entry. Resumption loads the original lessons even if search results or the model change.
- The next index equals the count of accepted attempts. A failed attempt changes the help shown, never the index. Completion means the index equals the course length.
- Two readers can see the same task. Only one may append the next sequence number. A stale writer must reload.
- No database write transaction spans a network request. A rejected provider response leaves the session unchanged.

## Why a small state machine?

There is one learner decision per turn and a linear prerequisite order. A loop and an explicit transition rule fit this graph. A graph runtime becomes more attractive when several workers run concurrently, pause independently or recover midway through long research jobs. SQLite fits one local learner. A shared service would need identity, access controls and a deployment plan.
