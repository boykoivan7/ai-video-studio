# AI Video Studio

Workspace for a local, free-first media library and AI-assisted video production.

| Folder | What it is |
|---|---|
| [`universal-video-analyzer/`](universal-video-analyzer) | **UVA**, the library engine: scanning, processing, transcription, search, HTTP API (Python). Its own git repository. |
| [`video-production-studio/`](video-production-studio) | The web UI: Library now, Studio (episodes with an AI assistant) later (TypeScript, React). Its own git repository. |
| [`docs/vision.md`](docs/vision.md) | What the system should become, the decisions behind it (D1–D10), the roadmap. |
| [`docs/iterations/`](docs/iterations) | One log of development iterations across both repositories. |

This folder is a small git repository for the shared documents only; the two projects are ignored here and versioned on their own.

## Working here

Open the editor and Claude Code at this folder, so both projects and the shared documents are in view.

```bash
# Library engine and API (http://127.0.0.1:8765)
cd universal-video-analyzer && source activate.sh && uva serve

# Web UI (http://localhost:5173)
cd video-production-studio && nvm use && npm run dev
```
