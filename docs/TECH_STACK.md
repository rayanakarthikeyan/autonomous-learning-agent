# Technology choices

| Component | Role and reason | Trade-off or alternative |
| --- | --- | --- |
| Python 3.11+ | Type hints, standard CLI parsing, UTC timestamps and SQLite in a small package | A browser interface needs an additional presentation layer |
| Pydantic 2 | Validates incoming JSON, produces prompt schemas and serializes snapshots | Dataclasses would require separate runtime checks and schema generation |
| HTTPX | A synchronous JSON client shared by search and chat completion | Provider SDKs can expose richer error details. Direct HTTP keeps two small contracts visible |
| python-dotenv | Loads configuration from the working directory without overwriting shell variables | Hosted deployments should provision environment variables directly |
| [Groq](https://console.groq.com/docs/model/llama-3.3-70b-versatile) | Default Llama 3.3 70B Versatile endpoint for planning and grading, following the individual branch | Service availability, quotas, inference costs and model changes affect live courses |
| [Tavily Search](https://docs.tavily.com/documentation/api-reference/endpoint/search) | Optional query-based retrieval of web snippets | Search ranking and coverage vary. A selected report offers tighter scope |
| SQLite | Local transactional progress with no database server | Anyone with access to the file can read or modify it. It is designed here for one local learner |
| uv and Hatchling | Resolve and lock dependencies, build a wheel, install the CLI | pip can install the package, but a plain install does not reproduce the uv lock |
| pytest and Ruff | Isolate tests, replace HTTP requests, check style and common errors | Neither tool evaluates the factual accuracy of generated lessons |

## Runtime configuration

| Variable | When used | Default |
| --- | --- | --- |
| GROQ_API_KEY | Starting a live course or submitting live answers | Unset |
| GROQ_MODEL | Both live generation calls | llama-3.3-70b-versatile |
| TAVILY_API_KEY | Only during a start with --search | Unset |
| LEARNING_DB | All commands | ~/.learning-agent/progress.sqlite3 |

The model override must support chat completions with JSON object output. The course stores the mode and generated lessons. Resumed live evaluations use the current model setting. A model change can change grading behavior.

## Failure handling

Each HTTP call uses a 60-second HTTPX timeout setting. Transport errors and HTTP 429, 500, 502, 503 and 504 trigger at most two retries after one and two seconds. This is a request budget, not a total wall-clock deadline. A 401, invalid JSON or invalid schema returns an error without retry. The client never prints response bodies or authorization headers. A retried request can incur another charge.

The [test workflow](../.github/workflows/checks.yml) installs the lockfile on Python 3.11. The [checkout](https://github.com/actions/checkout) and [setup-uv](https://github.com/astral-sh/setup-uv) actions are pinned to commits. No live credentials are needed in CI.
