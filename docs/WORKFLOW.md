# Workflow and debugging guide

## One turn

1. `learn start` validates the topic and aim. The CLI accepts at most one additional context source. A search sends just the topic to Tavily. A file is read as UTF-8. Both routes supply context to the planner. With neither option the model uses its prior knowledge.
2. Groq returns a brief and two to five lessons in one JSON response. Each lesson has an objective, teaching material, two questions and hidden grading ideas. Validation must succeed before the snapshot receives a session ID. The demo supplies its own snapshot.
3. The CLI shows the roadmap and current material. It asks for a concept answer, an application and a plain-language explanation. A case- and whitespace-insensitive match to the full current lesson or the latest remedial text triggers a new explanation prompt, preserving the first two answers.
4. The selected evaluator produces three marks, feedback, missing ideas, possible misconceptions and a simpler lesson. Python computes the outcome.
5. SQLite commits the submission before the in-memory index changes. A failed verdict displays the correction and loops. A pass opens the next lesson or prints the final summary.

```mermaid
stateDiagram-v2
    [*] --> Ready: Save roadmap or resume
    Ready --> Awaiting: Show current lesson
    Awaiting --> Awaiting: Rephrase a copied lesson
    Awaiting --> Evaluate: Three answers
    Evaluate --> Awaiting: Fail and simplify
    Evaluate --> Ready: Pass with lessons left
    Evaluate --> Complete: Final pass
    Awaiting --> Paused: Quit
    Paused --> Ready: Reload history
    Complete --> [*]
```

## Trace one database session

Run these from the repository with `uv run` before each command. Replace 1 with your displayed ID.

| Interaction | New saved record | Next action |
| --- | --- | --- |
| `learn demo` | Course 1 | Show stacks |
| Enter `oldest`, `B`, `I do not know` | Sequence 1, lesson 0, failed, 0 | Offer the red and blue book example |
| Enter `newest`, `A`, `The newest plate is on top so I lift it first.` | Sequence 2, lesson 0, passed, 100 | Show queues without remedial text |
| Type `/quit`, then `learn resume 1` | None | Read one pass and open lesson 1 |
| Enter `oldest`, `B`, `People join the back of the line so the oldest arrival at the front goes first.` | Sequence 3, lesson 1, passed, 100 | Print summary |
| `learn history 1` | None | View answers and feedback in sequence order |

## How to investigate failures

- **No course after starting** — check the topic, the selected file and credentials. The planner must produce a valid roadmap before a row is inserted.
- **No new attempt after a timeout** — resume the ID and re-enter the answers. The last fully committed attempt is the recovery point. An interrupted partial answer set is discarded.
- **Unexpected retry despite a high score** — check individual marks and misconceptions. A high weighted score can coexist with a weak explanation.
- **Wrong session** — use `learn list`. Each invocation of demo or start creates a new ID. A different LEARNING_DB selects another database.
- **Two terminal windows** — if both grade sequence 3, the primary key rejects the second insert. Reload from the winning history. Both requests may already have incurred inference costs.
