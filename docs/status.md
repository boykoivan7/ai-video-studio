# Status — start here

The handoff between chats. A new chat reads this file instead of earlier conversations or the whole iteration log. Update it at the end of every iteration; rewrite "Next phase" when a phase ends.

- **Updated:** 2026-12-22, after iteration 041 (phase 8 complete).
- **Done:** phases 1–8. Phases 1–7 are merged into `main`; phase 8 (036–041) waits on its branches. Phase 6 leftovers are listed under "Open items".
- **Next:** with the user's go-ahead, merge phase 8 into `main`; then phase 9, Filling gaps. Next iteration number: **042**.

## Where things are

| What | State |
|---|---|
| Branches | Phase 8 is chained on branches: VPS and workspace `iteration-036-uva-projects` → `037-studio-projects` → `038-ui-projects` → `039-project-only` → `040-removal` → `041-references` (final); UVA ends at `iteration-040-removal` (unchanged in 041). Merge VPS and workspace `iteration-041-references` and UVA `iteration-040-removal` into `main`. The workspace `AGENTS.md` (a Codex copy of `CLAUDE.md`) is untracked: decide whether to commit it and add `AGENTS.md` files to the code repositories. |
| UVA | Library engine: assets, jobs pipeline (metadata, proxy, audio, thumbnails, shots, describe, summary, transcription), HTTP API, `uva mcp`. 536 tests. Removal of projects and folders forgets the files no project needs (040). Projects (036): bounds by folders and files; `project` on `/assets`, `/stats`, `/search`, `/moments`, `/jobs`, `/jobs/summary`, the MCP tools and the CLI (`uva projects`); an asset's detail lists its projects (038). Dev library projects: "Test trip", "Samples", and those migrated from studio data ("Японія" in the series "Японія", "Японія за 30 секунд", "Tokyo teaser", "Resolve check 018"). |
| VPS UI | All work in projects (039): `/projects` lists projects and series; `/p/<project>/…` has Library and Search (this project, series footage, whole library with "+ Add"), Studio, Taste, Processing and Folders (folders are sources, with drive and scan state; removing a folder or the project after a preview). Series page edits the style; the episode page shows earlier episodes' pacing (041). 69 UI tests. |
| VPS `server/` | Studio backend: projects (037: the studio keeps each UVA project's series; episodes and collections belong to a project; `/projects` endpoints; `studio migrate-projects`, run on the real `server/data/episodes` in 039 with a backup in `server/data/episodes-backup-20261222-before-projects`), file-backed series, episodes, collections and plans; OTIO export (D11); `studio mcp`; HTTP API (`studio serve`, port 8766). Selects are validated through UVA and paginated. Errors are 404/422/503; series plans warn about repeated footage. Its OpenAPI schema (`server/docs/openapi.json`) generates the UI's Studio types (`npm run studio:types`). `studio mcp` has 11 tools (5,143 characters of definitions); `create_episode` and `create_collection` take a project, `get_episode` gives the project ID for the uva tools, the series ID, and the pacing of the latest five earlier episodes (041). Plans are versioned; the user's notes reach the agent in `get_episode`. Removal keeps files plans and collections use and moves a deleted project's episodes to `_trash/` (040). The server suite has 64 tests. |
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

## Next phase: 9 — Filling gaps

Phase 8 (Projects, vision D14) is complete: all work happens in a project; a project's folders are its sources; Library and Search can also look at the series' footage and the whole library to add files; removing a folder or project removes the files nothing needs (never the originals); the agent works in a project and sees the series' style and the pacing of earlier episodes. Logs: 036–041 (`docs/iterations/041-agent-run.md` has the latest agent run and its cost).

First, with the user's go-ahead, merge phase 8 into `main` (see Branches). Then start phase 9 from `main`.

Phase 9 from `vision.md` (section 4 "Fill the gaps", roadmap section 9), now per project:
- The agent creates **asset requests** for an episode in a project (what is needed, duration, purpose, acceptable sources: library, stock, record, generate); the project's pages show them.
- **Free stock** providers with license and attribution tracking (the asset's provenance `source=stock` with license details already exists in UVA's model).
- **Recording** requests fulfilled through an inbox folder of the project, with automatic linking of the new file to the request (UVA has watched sources; in a project, an inbox is a folder).
- Locally generated voice-over and music later (free models only).

Read `vision.md` sections 2 (D14), 4 ("Fill the gaps") and 9, `docs/iterations/041-agent-run.md` and `039-project-only.md`, and `video-production-studio/server/README.md`. Propose a short iteration plan before implementation; new technology (a stock provider's API) needs the user's choice: ask which free providers (for example Pexels, Pixabay) and whether their API keys are acceptable under decision D1/D2 (keys for stock are not LLM keys).

Running servers: the last chat left `uva serve` (dev library) and `studio serve` running from its own session; restart them if they are gone.

## Open items

- Query translation uk→en for search by meaning: "міст" reads as "cities" (vision, phase 6 roadmap; log 026).
- Summaries per occasion (day or place); multi-shot summaries often cover only the first scene (log 027).
- Thresholds for alternatives and search are rough; re-check them as the user's marks grow (logs 025, 026).
- Photos: no EXIF GPS or date, no ranking, not found by search by meaning.
- Tool cost per session (041): definitions 8.4k characters (studio 5.1k, UVA 3.3k); an episode in a project about 21k characters with calls, an intro from series footage 16k. Antigravity keeps old MCP servers running after code changes.
- Repeat warnings are noise when a brief allows repeats (an intro); the agent ignored a better-take warning once (041).
- "Test trip" is not in the series "Японія", so its episode "Нічне місто" does not count as used footage there; the user can set it.
- Whether the free Resolve can be scripted.
- Two Studio processes (`studio serve`, `studio mcp`) can lose one of two simultaneous edits to one collection: writes are atomic, not locked (032).
