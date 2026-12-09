# JurisAI

JurisAI is a government-scheme assistant with a FastAPI backend and React chat UI.

## Local development

Use the current `main` branch as the development baseline.
Create a goal-based branch before you change source files.
See [the Git workflow](docs/version_control_workflow.md).

1. Configure `.env` for MongoDB, Qdrant, and the selected LLM provider.
2. Start Docker Desktop.
3. Run `uv sync`.
4. Run `bun install --frozen-lockfile`.
5. Run `make start` from the repository root.
6. Open [the chat UI](http://127.0.0.1:5173/).

`make start` starts MongoDB and Qdrant only when they are not running. It waits
for both services before it runs the API and web app together. It checks ports
8000 and 5173 and stops with an error if either port is in use.
Press Ctrl-C to stop the app. MongoDB and Qdrant keep running.
Use `make status` to check services, `make logs` to follow their logs, and
`make stop` to stop them. `make stop` keeps containers and data volumes.
Run `make help` to show these commands. `make run` is an alias for `make start`.
The provider default is `openrouter/free`.
Set its API key or configure another supported provider.

The Compose file binds MongoDB and Qdrant to the local host.
It keeps database contents in named volumes.
Do not remove these volumes during normal checkout cleanup.

## Checks

Run `bun run lint:web` for frontend lint.
Run `bun run build:web` for a production build.
Run `uv run python -m unittest discover -s tests -p 'test_*.py'` for backend tests.

The chat streams progress and answers.
It stores sessions in MongoDB.
It shows scheme details and labeled source links.
See [the data pipeline](docs/production-data-pipeline.md) for indexing.

## Phoenix observability

Run `uv sync` to install the tracing dependencies.
Configure the Phoenix collector.
Restart the backend.
LLM child spans show the provider, requested model, returned model, and reported token usage.
Phoenix groups chat traces by `session.id`.
See [Phoenix tracing](docs/phoenix_tracing.md) for setup and verification commands.
