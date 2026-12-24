# CLAUDE.md — AI Video Studio workspace

## Start of a chat

The user starts each phase in a new chat to save tokens. Earlier chats are not available and not needed. Read, in this order and no more:

1. `docs/status.md`: where things stand, how to run them, the next phase, open items.
2. `docs/vision.md`, sections 2 (decisions) and 9 (roadmap), plus the sections that `status.md` names for the phase.
3. Only the iteration logs that `status.md` names, or the latest one. Never read the whole log; `docs/iterations/README.md` has an index to find one by topic.
4. The repository's own `CLAUDE.md` before changing code in it.

Then propose the phase's plan as a short list of iterations and wait for the user's go-ahead. Search the code for details instead of reading whole files or old logs.

The user writes in Ukrainian: answer in Ukrainian. Documents, code, commits and logs are in English.

## Layout

- `universal-video-analyzer/` (UVA): Python library engine and HTTP API. Its own git repository and `CLAUDE.md` with technical rules.
- `video-production-studio/`: TypeScript/React web UI, plus the Python studio backend in `server/` (episodes, edit plans, OTIO export, `studio mcp`). Its own git repository and `CLAUDE.md`.
- `docs/status.md`: the handoff between chats (see above).
- `docs/vision.md`: product direction, decisions (D1–D13) and the roadmap. Never reverse a recorded decision unless the user asks.
- `docs/iterations/`: the single iteration log for all repositories (process in its `README.md`).

This workspace folder is itself a git repository for the shared documents only. Commit shared documents here, and code in the project's own repository.

## How the projects connect

- The UI talks to UVA only through UVA's HTTP API, never through its database or files.
- The contract is UVA's `docs/openapi.json`. An API change is: change UVA (`catalog/`, `api/`) → `uva api-schema -o docs/openapi.json` → in the UI, `npm run api:types` → fix type errors. Both repositories change in the same iteration.

## Working style

- Work one iteration at a time. Finish it, record it in `docs/iterations/` (and its index in `README.md`), update `docs/status.md`, summarize it for the user, and wait for the go-ahead before starting the next.
- When a phase ends, rewrite the "Next phase" section of `docs/status.md` so a new chat can start from it alone, and tell the user the phase can continue in a new chat. Before new kinds of work (a new repository, new technology), propose the plan first.
- In each repository an iteration uses a branch named after the iteration, e.g. `iteration-011-sources`, in every repository it touches. Commit in each repository separately; the shared log links them.
- Product decisions in short: free local tools first; the AI assistant is the user's existing subscription (Claude Code, Cursor, …) working through tools (MCP, `--json` CLI), never an API key; keep tool output compact; free DaVinci Resolve via timeline files; localhost web UI; media on external HDDs.

## Environment

- UVA: `cd universal-video-analyzer && source activate.sh` (sets paths this machine needs; plain pip fails without it).
- UI: `cd video-production-studio && . ~/.nvm/nvm.sh && nvm use` (Node 24; the machine default is older).
- Studio backend: `cd video-production-studio/server && source activate.sh`.
- Dev library for agents and the UI (not the real catalog): `source universal-video-analyzer/data/dev/env.sh`, then `uva serve`.
- Everything at once on the dev library: `./dev.sh` (uva, studio and the UI with the same `UVA_*` variables; `--scratch` for scratch episodes).
- Never run UVA commands that write to `universal-video-analyzer/data/analyzer.db` during manual testing; export a scratch `UVA_DATABASE_URL` on its own line and verify it with `uva status` first (details in UVA's `CLAUDE.md`).
- After changing UVA code, restart a running `uva serve`: its worker fails jobs of types it does not know.
- Scripts that start llama-server must stop it (`vision_server.stop()`); a leftover server holds about 2.8 GB on this 8 GB machine. Check with `ps aux | grep llama-server`.
- The machine is macOS with zsh: `sed -i ''`; never name a shell variable `path` (it is zsh's PATH).
- If Biome reports a parse error, fix the file by hand or restore it; `biome check --write` on broken JSX can mangle it.
