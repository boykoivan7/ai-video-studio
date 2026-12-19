# Status — start here

The handoff between chats. A new chat reads this file instead of earlier conversations or the whole iteration log. Update it at the end of every iteration; rewrite "Next phase" when a phase ends.

- **Updated:** 2026-12-19, after iteration 031.
- **Done:** phases 1–7. Phase 6 leftovers are listed under "Open items".
- **Next:** phase 8, Filling gaps. Next iteration number: **032**.

## Where things are

| What | State |
|---|---|
| Branches | Iterations 020–027 are merged into `main` in both code repositories. VPS branch `iteration-031-timeline` continues from `iteration-030-collections` and includes 028–031. The workspace 031 branch continues from workspace 030. User preference: chain each iteration from its predecessor and merge the final phase branch. |
| UVA | Library engine: assets, jobs pipeline (metadata, proxy, audio, thumbnails, shots, describe, summary, transcription), HTTP API, `uva mcp`. 513 tests. |
| VPS UI | Pages: Sources, Processing, Library, Asset, Search, Taste (`/rate`), Studio (`/studio`) with series, episode and collection pages. Search results can be saved to collections. 57 UI tests. |
| VPS `server/` | Studio backend: file-backed series, episodes, collections and plans; OTIO export (D11); `studio mcp`; HTTP API (`studio serve`, port 8766). Selects are validated through UVA and paginated. The server suite has 34 tests. |
| Agents | Codex and Antigravity (free tiers) use `uva mcp` and `studio mcp`. |

## Running it

- Dev library (never the real `data/analyzer.db`): `source universal-video-analyzer/data/dev/env.sh`, check `uva status | grep Database` shows `data/dev/library.db`, then `uva serve` (API on :8765; its worker runs jobs).
- UI: `cd video-production-studio && . ~/.nvm/nvm.sh && nvm use && npx vite --port 5199 --strictPort` → http://localhost:5199.
- Studio pages also need `studio serve` from `video-production-studio/server` (port 8766). After merging iteration 030, activate the server environment, install dependencies with `python -m pip install -e ".[dev]"`, then run `studio serve` alongside `uva serve` and the UI. The current server `.venv` still lacks FastAPI/Uvicorn because PyPI was unreachable during iteration 030.
- After changing UVA code, restart `uva serve`: an old worker fails jobs of new types.
- Installed models (`universal-video-analyzer/data/models/`, not in git):
  - Whisper small and medium, with Silero VAD;
  - `vision/qwen25vl3b` (descriptions and summaries, through llama-server);
  - `aesthetic/` (CLIP B/32 and L/14 with LAION heads);
  - `text/` (multilingual E5 small, multilingual CLIP text).

  Ask the user before downloading anything new, and delete models that lose a comparison.

## Next phase: 8 — Filling gaps

From `vision.md` section 9. Phase 7 is complete on the chained branch `iteration-031-timeline` in `video-production-studio` and the workspace docs branch.
- Agent-created asset requests shown in the UI.
- Free stock providers with license and attribution tracking.
- Fulfill recording requests through an inbox folder and link the new media automatically.
- Keep locally generated voice-over and music for a later phase.

Start iteration 032 by proposing a short iteration plan before implementation. Read the latest log, `docs/iterations/031-timeline-preview.md`, and `video-production-studio/server/README.md`. Code changes should continue from `iteration-031-timeline` so each phase iteration retains the previous work.

## Open items (not in phase 7)

- Query translation uk→en for search by meaning: "міст" reads as "cities" (vision, phase 6 roadmap; log 026).
- Summaries per occasion (day or place); multi-shot summaries often cover only the first scene (log 027).
- Thresholds for alternatives and search are rough; re-check them as the user's marks grow (logs 025, 026).
- Photos: no EXIF GPS or date, no ranking, not found by search by meaning.
- From 019: the studio's tool definitions are large (about 4.4k characters); Antigravity keeps old MCP servers running after code changes.
- Whether the free Resolve can be scripted.
