# AI Video Studio

Workspace for a local, free-first media library and AI-assisted video production.

| Folder | What it is |
|---|---|
| [`universal-video-analyzer/`](universal-video-analyzer) | **UVA**, the library engine: scanning, processing, transcription, shot analysis, search, asset requests, free stock, HTTP API, CLI and MCP server for agents (Python). Its own git repository. |
| [`video-production-studio/`](video-production-studio) | The web UI (Library, Search, Studio, Requests, Taste) and the studio backend in `server/` (episodes, edit plans, OTIO export for DaVinci Resolve, `studio mcp`). Its own git repository. |
| [`docs/status.md`](docs/status.md) | Where things stand, how to run everything, the next phase and open items. Start a new chat here. |
| [`docs/vision.md`](docs/vision.md) | What the system should become, the decisions behind it (D1–D25), the roadmap. |
| [`docs/recovery.md`](docs/recovery.md) | Backup, restore and recovery: database backups, Studio files, caches, scratch mode, stuck jobs. |
| [`docs/iterations/`](docs/iterations) | One log of development iterations across both repositories. |
| [`dev.sh`](dev.sh) | Starts UVA, Studio and the UI on the dev library with one command. |

This folder is a small git repository for the shared documents only; the two projects are ignored here and versioned on their own. Releases are tagged `v1.0.0` in both project repositories; each has its own `CHANGELOG.md`.

## Working here

Open the editor and the AI assistant at this folder, so both projects and the shared documents are in view.

```bash
./dev.sh            # uva serve (:8765), studio serve (:8766), UI (:5199) on the dev library
./dev.sh --scratch  # same, with a scratch episodes folder for saving tests
./dev.sh --restart  # stop servers already on the ports first
```

Open http://localhost:5199. Logs are in `.dev-logs/`.

By hand:

```bash
# Library engine and API (http://127.0.0.1:8765)
cd universal-video-analyzer && source activate.sh && uva serve

# Studio backend (http://127.0.0.1:8766)
cd video-production-studio/server && source activate.sh && studio serve

# Web UI (http://localhost:5199)
cd video-production-studio && . ~/.nvm/nvm.sh && nvm use && npx vite --port 5199 --strictPort
```

Never run UVA commands that write to `universal-video-analyzer/data/analyzer.db` during manual tests; use a scratch database or the dev library (see `docs/recovery.md`).
