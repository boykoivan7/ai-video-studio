# CLAUDE.md — AI Video Studio workspace

## Layout

- `universal-video-analyzer/` (UVA): Python library engine and HTTP API. Its own git repository and `CLAUDE.md` with technical rules.
- `video-production-studio/`: TypeScript/React web UI, plus the Python studio backend in `server/` (episodes, edit plans, OTIO export, `studio mcp`). Its own git repository and `CLAUDE.md`.
- `docs/vision.md`: product direction and decisions D1–D11. Read it before planning; never reverse a recorded decision unless the user asks.
- `docs/iterations/`: the single iteration log for all repositories (process in its `README.md`).

This workspace folder is itself a git repository for the shared documents only. Commit shared documents here, and code in the project's own repository.

## How the projects connect

- The UI talks to UVA only through UVA's HTTP API, never through its database or files.
- The contract is UVA's `docs/openapi.json`. An API change is: change UVA (`catalog/`, `api/`) → `uva api-schema -o docs/openapi.json` → in the UI, `npm run api:types` → fix type errors. Both repositories change in the same iteration.

## Working style

- Work one iteration at a time. Finish it, record it in `docs/iterations/`, summarize it for the user, and wait for the go-ahead before starting the next. Before new kinds of work (a new repository, new technology), propose the plan first.
- In each repository an iteration uses a branch named after the iteration, e.g. `iteration-011-sources`, in every repository it touches. Commit in each repository separately; the shared log links them.
- Product decisions in short: free local tools first; the AI assistant is the user's existing subscription (Claude Code, Cursor, …) working through tools (MCP, `--json` CLI), never an API key; keep tool output compact; free DaVinci Resolve via timeline files; localhost web UI; media on external HDDs.

## Environment

- UVA: `cd universal-video-analyzer && source activate.sh` (sets paths this machine needs; plain pip fails without it).
- UI: `cd video-production-studio && . ~/.nvm/nvm.sh && nvm use` (Node 24; the machine default is older).
- Studio backend: `cd video-production-studio/server && source activate.sh`.
- Dev library for agents and the UI (not the real catalog): `source universal-video-analyzer/data/dev/env.sh`, then `uva serve`.
- Never run UVA commands that write to `universal-video-analyzer/data/analyzer.db` during manual testing; export a scratch `UVA_DATABASE_URL` on its own line and verify it with `uva status` first (details in UVA's `CLAUDE.md`).
