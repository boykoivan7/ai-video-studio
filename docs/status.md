# Status — start here

The handoff between chats. A new chat reads this file instead of earlier conversations or the whole iteration log. Update it at the end of every iteration; rewrite "Next phase" when a phase ends.

- **Updated:** 2026-12-22, after iteration 035.
- **Done:** phases 1–7; iterations 032–035 followed a review and a live agent run of phase 7. Phase 6 leftovers are listed under "Open items".
- **Next:** merge phase 7 into `main`, then phase 8, Filling gaps. Next iteration number: **036**.

## Where things are

| What | State |
|---|---|
| Branches | Iterations 020–027 are merged into `main` in both code repositories. UVA branch `iteration-034-uva-tools` (from `main`) holds 034. VPS branch `iteration-035-refinement` continues from `iteration-033-agent-run` and includes 028–033 and 035; none of them is merged into `main` yet. The workspace 035 branch continues from workspace 034 and holds all docs up to 035. The workspace `AGENTS.md` (a Codex copy of `CLAUDE.md`) is untracked: decide whether to commit it and add `AGENTS.md` files to the code repositories. User preference: chain each iteration from its predecessor and merge the final phase branch. |
| UVA | Library engine: assets, jobs pipeline (metadata, proxy, audio, thumbnails, shots, describe, summary, transcription), HTTP API, `uva mcp`. 515 tests. MCP `find_moments` leaves out weak matches; asset tools take a file name (034). |
| VPS UI | Pages: Sources, Processing, Library, Asset, Search, Taste (`/rate`), Studio (`/studio`) with series, episode and collection pages. Search results can be saved to collections. The episode page has plan versions, notes for the agent and keyframes. 60 UI tests. |
| VPS `server/` | Studio backend: file-backed series, episodes, collections and plans; OTIO export (D11); `studio mcp`; HTTP API (`studio serve`, port 8766). Selects are validated through UVA and paginated. Errors are 404/422/503; series plans warn about repeated footage. Its OpenAPI schema (`server/docs/openapi.json`) generates the UI's Studio types (`npm run studio:types`). `studio mcp` has 11 tools (4,956 characters of definitions). Plans are versioned; the user's notes reach the agent in `get_episode`. The server suite has 50 tests. |
| Agents | Codex and Antigravity (free tiers) use `uva mcp` and `studio mcp`. |

## Running it

- Dev library (never the real `data/analyzer.db`): `source universal-video-analyzer/data/dev/env.sh`, check `uva status | grep Database` shows `data/dev/library.db`, then `uva serve` (API on :8765; its worker runs jobs).
- UI: `cd video-production-studio && . ~/.nvm/nvm.sh && nvm use && npx vite --port 5199 --strictPort` → http://localhost:5199.
- Studio pages also need `studio serve` from `video-production-studio/server` (port 8766), run alongside `uva serve` and the UI. For manual tests export a scratch `STUDIO_EPISODES_DIR` first. Note that `data/dev/env.sh` changes into the UVA folder.
- After changing UVA code, restart `uva serve`: an old worker fails jobs of new types.
- Installed models (`universal-video-analyzer/data/models/`, not in git):
  - Whisper small and medium, with Silero VAD;
  - `vision/qwen25vl3b` (descriptions and summaries, through llama-server);
  - `aesthetic/` (CLIP B/32 and L/14 with LAION heads);
  - `text/` (multilingual E5 small, multilingual CLIP text).

  Ask the user before downloading anything new, and delete models that lose a comparison.

## Next phase: 8 — Filling gaps

Phase 7 (Studio v1) is complete with its follow-ups 032–035. First, with the user's go-ahead, merge the phase 7 branches into `main`: VPS `iteration-035-refinement`, UVA `iteration-034-uva-tools`, workspace `iteration-035-refinement`. Then start phase 8 from `iteration-035-refinement` (VPS) and `main` (UVA).

Read `docs/iterations/035-refinement.md`, `docs/iterations/033-agent-run.md` (how an agent run is measured) and `video-production-studio/server/README.md`.

Phase 8 from `vision.md` section 9:
- Agent-created asset requests shown in the UI.
- Free stock providers with license and attribution tracking.
- Fulfill recording requests through an inbox folder and link the new media automatically.
- Keep locally generated voice-over and music for a later phase.

Start by proposing a short iteration plan before implementation. Not yet tried end to end: the user writes notes in the episode page and an agent addresses them (035).

## Open items

- Query translation uk→en for search by meaning: "міст" reads as "cities" (vision, phase 6 roadmap; log 026).
- Summaries per occasion (day or place); multi-shot summaries often cover only the first scene (log 027).
- Thresholds for alternatives and search are rough; re-check them as the user's marks grow (logs 025, 026).
- Photos: no EXIF GPS or date, no ranking, not found by search by meaning.
- Tool cost per session (033): definitions 8.1k characters (studio 5.0k, UVA 3.2k), a whole episode about 21–28k characters with calls. Antigravity keeps old MCP servers running after code changes.
- Whether the free Resolve can be scripted.
- Two Studio processes (`studio serve`, `studio mcp`) can lose one of two simultaneous edits to one collection: writes are atomic, not locked (032).
