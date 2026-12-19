# Status — start here

The handoff between chats. A new chat reads this file instead of earlier conversations or the whole iteration log. Update it at the end of every iteration; rewrite "Next phase" when a phase ends.

- **Updated:** 2026-12-19, after iteration 028.
- **Done:** phases 1–6. Phase 7 is in progress. Phase 6 leftovers are listed under "Open items".
- **Next:** phase 7, Studio v1. Next iteration number: **029**.

## Where things are

| What | State |
|---|---|
| Branches | Iterations 020–027 are merged into `main` in both code repositories. Iteration 028: VPS and workspace branches are both `iteration-028-studio-api`, created from their respective `main` branches. |
| UVA | Library engine: assets, jobs pipeline (metadata, proxy, audio, thumbnails, shots, describe, summary, transcription), HTTP API, `uva mcp`. 513 tests. |
| VPS UI | Pages: Sources, Processing, Library, Asset, Search (by meaning and exact words), Taste (`/rate`). No episode pages yet. 49 tests. |
| VPS `server/` | Studio backend: file-backed series and episodes, edit plan checks, OTIO export (D11), `studio mcp`, and new localhost HTTP API (`studio serve`, port 8766) for series, episodes, context packs and used clips. Iteration 028 adds context and series MCP tools. |
| Agents | Codex and Antigravity (free tiers) use `uva mcp` and `studio mcp`. |

## Running it

- Dev library (never the real `data/analyzer.db`): `source universal-video-analyzer/data/dev/env.sh`, check `uva status | grep Database` shows `data/dev/library.db`, then `uva serve` (API on :8765; its worker runs jobs).
- UI: `cd video-production-studio && . ~/.nvm/nvm.sh && nvm use && npx vite --port 5199 --strictPort` → http://localhost:5199.
- After changing UVA code, restart `uva serve`: an old worker fails jobs of new types.
- Installed models (`universal-video-analyzer/data/models/`, not in git):
  - Whisper small and medium, with Silero VAD;
  - `vision/qwen25vl3b` (descriptions and summaries, through llama-server);
  - `aesthetic/` (CLIP B/32 and L/14 with LAION heads);
  - `text/` (multilingual E5 small, multilingual CLIP text).

  Ask the user before downloading anything new, and delete models that lose a comparison.

## Next phase: 7 — Studio v1

From `vision.md` section 9 (workflow in section 4, "Produce an episode"; token rules in section 5). Iteration 028 completed the file-backed series/context foundation and Studio HTTP API on VPS `main` ancestry.
- Series and episodes; context packs; used-clip tracking.
- Selects and collections; timeline preview in the UI.
- Refinement loop: the agent revises the edit plan; the export is regenerated.

Starting points for iteration 029:
- `video-production-studio/server/README.md` (series, episodes, HTTP API and MCP tools);
- iteration log 028 (API contract and storage).

The UI still has no Studio pages. The HTTP API is available with `studio serve` from the server environment. Connect the UI to it and add the series and episode pages in iteration 029.

## Open items (not in phase 7)

- Query translation uk→en for search by meaning: "міст" reads as "cities" (vision, phase 6 roadmap; log 026).
- Summaries per occasion (day or place); multi-shot summaries often cover only the first scene (log 027).
- Thresholds for alternatives and search are rough; re-check them as the user's marks grow (logs 025, 026).
- Photos: no EXIF GPS or date, no ranking, not found by search by meaning.
- From 019: the studio's tool definitions are large (about 4.4k characters); Antigravity keeps old MCP servers running after code changes.
- Whether the free Resolve can be scripted.
