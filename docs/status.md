# Status — start here

The handoff between chats. A new chat reads this file instead of earlier conversations or the whole iteration log. Update it at the end of every iteration; rewrite "Next phase" when a phase ends.

- **Updated:** 2026-12-22, after iteration 032.
- **Done:** phases 1–7; iteration 032 fixed what a review of phase 7 found. Phase 6 leftovers are listed under "Open items".
- **Next:** finish the phase 7 follow-ups (033, optional 034), then phase 8, Filling gaps. Next iteration number: **033**.

## Where things are

| What | State |
|---|---|
| Branches | Iterations 020–027 are merged into `main` in both code repositories. VPS branch `iteration-032-studio-hardening` continues from `iteration-031-timeline` and includes 028–032; none of them is merged into `main` yet. The workspace 032 branch continues from workspace 031. The workspace `AGENTS.md` (a Codex copy of `CLAUDE.md`) is untracked: decide whether to commit it and add `AGENTS.md` files to the code repositories. User preference: chain each iteration from its predecessor and merge the final phase branch. |
| UVA | Library engine: assets, jobs pipeline (metadata, proxy, audio, thumbnails, shots, describe, summary, transcription), HTTP API, `uva mcp`. 513 tests. |
| VPS UI | Pages: Sources, Processing, Library, Asset, Search, Taste (`/rate`), Studio (`/studio`) with series, episode and collection pages. Search results can be saved to collections. 59 UI tests. |
| VPS `server/` | Studio backend: file-backed series, episodes, collections and plans; OTIO export (D11); `studio mcp`; HTTP API (`studio serve`, port 8766). Selects are validated through UVA and paginated. Errors are 404/422/503; series plans warn about repeated footage. Its OpenAPI schema (`server/docs/openapi.json`) generates the UI's Studio types (`npm run studio:types`). The server suite has 43 tests. |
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

## Next: phase 7 follow-ups, then phase 8 — Filling gaps

A review of phase 7 (2026-12-22) led to iteration 032 and two more before phase 8. Read `docs/iterations/032-studio-hardening.md` and `video-production-studio/server/README.md`. Code continues from `iteration-032-studio-hardening`.

- **033 — Live agent run (like 019).** Codex or Antigravity builds a two-episode series with `uva mcp` and `studio mcp`: context pack, a collection of selects, a plan, a revision after the user's feedback, export and import into the free Resolve. Measure tokens, then trim the studio tool definitions (now about 7.6k characters for 14 tools; 4.4k in 019), for example by merging list tools and shortening docstrings.
- **034 (optional) — Refinement from the UI.** The user's notes on clips stored with the episode and read by the agent in `get_episode`; plan versions; keyframes on the timeline preview and links to the asset at the clip's time.
- Then merge the phase 7 branches into `main` in VPS and the workspace.

Phase 8 from `vision.md` section 9:
- Agent-created asset requests shown in the UI.
- Free stock providers with license and attribution tracking.
- Fulfill recording requests through an inbox folder and link the new media automatically.
- Keep locally generated voice-over and music for a later phase.

Start each by proposing a short plan before implementation.

## Open items

- Query translation uk→en for search by meaning: "міст" reads as "cities" (vision, phase 6 roadmap; log 026).
- Summaries per occasion (day or place); multi-shot summaries often cover only the first scene (log 027).
- Thresholds for alternatives and search are rough; re-check them as the user's marks grow (logs 025, 026).
- Photos: no EXIF GPS or date, no ranking, not found by search by meaning.
- From 019: the studio's tool definitions are large (about 7.6k characters after phase 7; see 033); Antigravity keeps old MCP servers running after code changes.
- Whether the free Resolve can be scripted.
- Two Studio processes (`studio serve`, `studio mcp`) can lose one of two simultaneous edits to one collection: writes are atomic, not locked (032).
