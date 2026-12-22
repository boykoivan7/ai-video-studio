# Status — start here

The handoff between chats. A new chat reads this file instead of earlier conversations or the whole iteration log. Update it at the end of every iteration; rewrite "Next phase" when a phase ends.

- **Updated:** 2026-12-22, after iteration 037.
- **Done:** phases 1–7, merged into `main` in all three repositories. Phase 6 leftovers are listed under "Open items".
- **Next:** phase 8, Projects (D14): 036–037 done, next **038** (UI in a project); then phase 9, Filling gaps.

## Where things are

| What | State |
|---|---|
| Branches | Phase 7 is merged into `main` everywhere. Phase 8: `iteration-036-uva-projects`, then `iteration-037-studio-projects` (from 036) in UVA, VPS and the workspace; chain 038 from 037 and merge the final phase branch. The workspace `AGENTS.md` (a Codex copy of `CLAUDE.md`) is untracked: decide whether to commit it and add `AGENTS.md` files to the code repositories. |
| UVA | Library engine: assets, jobs pipeline (metadata, proxy, audio, thumbnails, shots, describe, summary, transcription), HTTP API, `uva mcp`. 527 tests. Projects (036): bounds by folders and files; `project` on `/assets`, `/search`, `/moments`, `/jobs`, the MCP tools and the CLI (`uva projects`). Dev library has projects "Test trip" and "Samples". |
| VPS UI | Pages: Sources, Processing, Library, Asset, Search, Taste (`/rate`), Studio (`/studio`) with series, episode and collection pages. Search results can be saved to collections. The episode page has plan versions, notes for the agent and keyframes. 60 UI tests. |
| VPS `server/` | Studio backend: projects (037: the studio keeps each UVA project's series; episodes and collections belong to a project; `/projects` endpoints; `studio migrate-projects`, not yet run on the real `server/data/episodes`), file-backed series, episodes, collections and plans; OTIO export (D11); `studio mcp`; HTTP API (`studio serve`, port 8766). Selects are validated through UVA and paginated. Errors are 404/422/503; series plans warn about repeated footage. Its OpenAPI schema (`server/docs/openapi.json`) generates the UI's Studio types (`npm run studio:types`). `studio mcp` has 11 tools (5,143 characters of definitions); `create_episode` and `create_collection` take a project, `get_episode` gives the project ID for the uva tools. Plans are versioned; the user's notes reach the agent in `get_episode`. The server suite has 60 tests. |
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

## Next phase: 8 — Projects

Decided with the user on 2026-12-22 (vision D14, roadmap phase 8). How the user works: a travel blog with episodes from different countries, sometimes several from one country, mostly independent; sometimes old footage is needed, for example an intro made of moments from many episodes; and independent videos that are not about travel. One shared library made searches noisy, and a collection per episode could not reach earlier footage.

The model:
- **Library** stays one: analysis once, ratings together.
- **Project** = one trip, topic or independent video. Its bounds: folders (new files join automatically), single files, or "footage used in series X". A file may be in several projects. UVA stores the bounds, because agents search through UVA.
- **Series** = a show (the blog): style and the history of used footage. A project may belong to one; a project without a series is an independent video.
- **Episodes and collections** belong to a project. Collections are picks inside a project, not a way to bound material.
- **UI** opens in a project (`/p/<project>/…`, two projects are two tabs); Sources, Processing, Library, Search and Studio are narrowed to it; "Whole library" is a separate mode that can add a file to the project.
- **Agent:** `get_episode` includes the project; UVA's search tools take `project`; the whole library only on purpose.

Iterations:
1. **036 UVA projects — done** (`docs/iterations/036-uva-projects.md`).
2. **037 Studio projects — done** (`docs/iterations/037-studio-projects.md`).
3. **038 UI in a project (next):** project picker and `/p/<project>/…` routes; narrowed pages; "Whole library" with "add to project".
4. **039 Series footage as bounds and an agent run:** the intro case; measure tool cost as in 033. Open design point: used-footage history lives in Studio, so either Studio syncs used ranges into the UVA project, or such a project is a list of asset ranges.

Read `docs/iterations/037-studio-projects.md`, `docs/iterations/036-uva-projects.md`, `docs/iterations/035-refinement.md`, `docs/iterations/033-agent-run.md` (how an agent run is measured), `video-production-studio/server/README.md`, and vision D14. For 038: the UI reads projects from Studio's `/projects` (bounds, series, counts) and edits bounds through UVA's `/projects/{project}/folders` and `/assets/{id}`; pages pass `project` to UVA's `/assets`, `/search`, `/moments`, `/jobs`. After 038, remove Studio's old series-episode and standalone-episode endpoints. Before using the real studio data, restart `uva serve` and run `studio migrate-projects` with the user.

Phase 9 (Filling gaps) follows: asset requests per project, free stock with licenses, recording through the inbox, generated audio later. Not yet tried end to end: the user writes notes in the episode page and an agent addresses them (035).

## Open items

- Query translation uk→en for search by meaning: "міст" reads as "cities" (vision, phase 6 roadmap; log 026).
- Summaries per occasion (day or place); multi-shot summaries often cover only the first scene (log 027).
- Thresholds for alternatives and search are rough; re-check them as the user's marks grow (logs 025, 026).
- Photos: no EXIF GPS or date, no ranking, not found by search by meaning.
- Tool cost per session (033): definitions 8.1k characters (studio 5.0k, UVA 3.2k), a whole episode about 21–28k characters with calls. Antigravity keeps old MCP servers running after code changes.
- Whether the free Resolve can be scripted.
- Two Studio processes (`studio serve`, `studio mcp`) can lose one of two simultaneous edits to one collection: writes are atomic, not locked (032).
