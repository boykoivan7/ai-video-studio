# Status — start here

The handoff between chats. A new chat reads this file instead of earlier conversations or the whole iteration log. Update it at the end of every iteration; rewrite "Next phase" when a phase ends.

- **Updated:** 2026-12-22, after iteration 033.
- **Done:** phases 1–7; iterations 032–033 fixed what a review and a live agent run of phase 7 found. Phase 6 leftovers are listed under "Open items".
- **Next:** optional 034, a small UVA tool trim, merge phase 7, then phase 8, Filling gaps. Next iteration number: **034**.

## Where things are

| What | State |
|---|---|
| Branches | Iterations 020–027 are merged into `main` in both code repositories. VPS branch `iteration-033-agent-run` continues from `iteration-032-studio-hardening` and includes 028–033; none of them is merged into `main` yet. The workspace 033 branch continues from workspace 032. The workspace `AGENTS.md` (a Codex copy of `CLAUDE.md`) is untracked: decide whether to commit it and add `AGENTS.md` files to the code repositories. User preference: chain each iteration from its predecessor and merge the final phase branch. |
| UVA | Library engine: assets, jobs pipeline (metadata, proxy, audio, thumbnails, shots, describe, summary, transcription), HTTP API, `uva mcp`. 513 tests. |
| VPS UI | Pages: Sources, Processing, Library, Asset, Search, Taste (`/rate`), Studio (`/studio`) with series, episode and collection pages. Search results can be saved to collections. 59 UI tests. |
| VPS `server/` | Studio backend: file-backed series, episodes, collections and plans; OTIO export (D11); `studio mcp`; HTTP API (`studio serve`, port 8766). Selects are validated through UVA and paginated. Errors are 404/422/503; series plans warn about repeated footage. Its OpenAPI schema (`server/docs/openapi.json`) generates the UI's Studio types (`npm run studio:types`). `studio mcp` has 11 tools (4,956 characters of definitions). The server suite has 46 tests. |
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

A review (032) and a live Codex run (033) of phase 7 are done. Read `docs/iterations/033-agent-run.md` and `video-production-studio/server/README.md`. Code continues from `iteration-033-agent-run`.

- **034 (optional) — Refinement from the UI.** The user's notes on clips stored with the episode and read by the agent in `get_episode`; plan versions; a stale-summary mark; keyframes on the timeline preview and links to the asset at the clip's time.
- **UVA tool trim (small).** `find_moments` returned 69 % of UVA's tool output in 033 (about 3.5–4k characters per call): fewer default results or shorter lines. Let `get_asset` accept a unique file name.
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
- Tool cost per session (033): definitions 8.1k characters (studio 5.0k, UVA 3.2k), a whole episode about 21–28k characters with calls. Antigravity keeps old MCP servers running after code changes.
- Whether the free Resolve can be scripted.
- Two Studio processes (`studio serve`, `studio mcp`) can lose one of two simultaneous edits to one collection: writes are atomic, not locked (032).
