# Status — start here

The handoff between chats. A new chat reads this file instead of earlier conversations or the whole iteration log. Update it at the end of every iteration; rewrite "Next phase" when a phase ends.

- **Updated:** 2026-12-19, after iteration 029.
- **Done:** phases 1–6. Phase 7 is in progress. Phase 6 leftovers are listed under "Open items".
- **Next:** phase 7, Studio v1. Next iteration number: **030**.

## Where things are

| What | State |
|---|---|
| Branches | Iterations 020–027 are merged into `main` in both code repositories. VPS branch `iteration-029-studio-pages` includes both 028's API and 029's UI; the workspace 029 branch includes the 028 handoff docs. User preference: chain every new iteration from the previous iteration branch and merge the final phase branch. Start 030 from `iteration-029-studio-pages`. |
| UVA | Library engine: assets, jobs pipeline (metadata, proxy, audio, thumbnails, shots, describe, summary, transcription), HTTP API, `uva mcp`. 513 tests. |
| VPS UI | Pages: Sources, Processing, Library, Asset, Search, Taste (`/rate`), Studio (`/studio`) with series and episode pages. 53 UI tests. |
| VPS `server/` | Studio backend: file-backed series, episodes and plans; OTIO export (D11); `studio mcp`; HTTP API (`studio serve`, port 8766). Iteration 028's API is now included in the 029 branch. The server suite has 29 tests. |
| Agents | Codex and Antigravity (free tiers) use `uva mcp` and `studio mcp`. |

## Running it

- Dev library (never the real `data/analyzer.db`): `source universal-video-analyzer/data/dev/env.sh`, check `uva status | grep Database` shows `data/dev/library.db`, then `uva serve` (API on :8765; its worker runs jobs).
- UI: `cd video-production-studio && . ~/.nvm/nvm.sh && nvm use && npx vite --port 5199 --strictPort` → http://localhost:5199.
- Studio pages also need `studio serve` from `video-production-studio/server` (port 8766). After merging iteration 029, activate the server environment, install its updated package dependencies, then run `studio serve` alongside `uva serve` and the UI.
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

Starting points for iteration 030:
- iteration log 029 (UI pages and API usage);
- `video-production-studio/server/README.md` (Studio API contract and setup).

Iteration 029 includes both the Studio API from iteration 028 and the UI pages at `/studio`, series detail, and episode detail. The UI expects the API at `http://127.0.0.1:8766`. Iteration 030 covers selects and collections; timeline preview and the edit-plan refinement/export loop remain for a later iteration.

## Open items (not in phase 7)

- Query translation uk→en for search by meaning: "міст" reads as "cities" (vision, phase 6 roadmap; log 026).
- Summaries per occasion (day or place); multi-shot summaries often cover only the first scene (log 027).
- Thresholds for alternatives and search are rough; re-check them as the user's marks grow (logs 025, 026).
- Photos: no EXIF GPS or date, no ranking, not found by search by meaning.
- From 019: the studio's tool definitions are large (about 4.4k characters); Antigravity keeps old MCP servers running after code changes.
- Whether the free Resolve can be scripted.
