# Status — start here

The handoff between chats. A new chat reads this file instead of earlier conversations or the whole iteration log. Update it at the end of every iteration; rewrite "Next phase" when a phase ends.

- **Updated:** 2026-12-23, after iteration 045 (phase 9, iteration 3).
- **Done:** phases 1–8. Phases 1–7 are merged into `main`; phase 8 (036–041) waits on its branches. Phase 6 leftovers are listed under "Open items".
- **Next:** phase 9, Library organization (D16, D18), continues: 042–045 are done; next iteration number: **046** (subfolders and saved filters, the last of phase 9). Phase 8 is still not merged into `main`; the user chose to keep chaining branches.

## Where things are

| What | State |
|---|---|
| Branches | Phase 9 continues the chain: all three repositories are on `iteration-045-places` (from `iteration-044-tags-selection`, which comes from `iteration-043-analysis-levels`; UVA and workspace 043 from `iteration-042-whisper-medium`, VPS 043 from `iteration-041-references`); start 046 from there. Phase 8 is chained on branches: VPS and workspace `iteration-036-uva-projects` → `037-studio-projects` → `038-ui-projects` → `039-project-only` → `040-removal` → `041-references` (final); UVA ends at `iteration-040-removal` (unchanged in 041). Merge VPS `iteration-041-references`, and UVA and workspace `iteration-042-whisper-medium` (042 continues from them; it only changed UVA and docs) into `main`. The workspace `AGENTS.md` (a Codex copy of `CLAUDE.md`) is untracked: decide whether to commit it and add `AGENTS.md` files to the code repositories. |
| UVA | Library engine: assets, jobs pipeline (metadata, proxy, audio, thumbnails, shots, describe, summary, transcription), HTTP API, `uva mcp`. 560 tests. Places (045): `reverse_geocoder` (offline GeoNames, with scipy) in the metadata stage; `place_name/region/country/source` (gps, nearby within two hours, manual); `place` filter, `GET /places`, `uva places locate/list`, `place` in `PATCH /assets`; MCP `@place` / `@~place` and `list_assets(place=)`. User tags and notes (044): `asset_tags` table and `assets.note`; `PATCH /assets` (bulk), `GET /tags`, `GET /asset-ids` (all matching), `tag` filter, `q` also matches tags and notes; `POST /projects/{p}/assets` (bulk add/remove); `project` repeatable on lists and searches (series material); `uva tags`; MCP `list_assets(tag=)` and `[tags] note:` in lines. Analysis levels (043): new files get only quick stages; `uva projects analyze-fully` / `POST /projects/{p}/analyze-fully` puts a project in full mode (transcription, describe, summary for its files and later ones, at the project's job priority, newest first); `Project.analysis` = `{mode, quick, full, failed}`; `UVA_FULL_ANALYSIS=true` analyzes everything fully. Removal of projects and folders forgets the files no project needs (040). Projects (036): bounds by folders and files; `project` on `/assets`, `/stats`, `/search`, `/moments`, `/jobs`, `/jobs/summary`, the MCP tools and the CLI (`uva projects`); an asset's detail lists its projects (038). Dev library projects: "Test trip", "Samples", and those migrated from studio data ("Японія" in the series "Японія", "Японія за 30 секунд", "Tokyo teaser", "Resolve check 018"). |
| VPS UI | Library (044): checkboxes with Shift-range and select all, a bulk bar (tags, note, add/remove project), tag chips, tags on cards, tags and note on the file page; source "Series material" in Library and Search with project chips (`useSourceScope`). 77 UI tests. Places (045) on cards and asset details, a Place menu (country or place), Set place in the bulk bar and on the file page. Folders shows the analysis (quick and full n of m, failed) with "Analyze fully" / "Move to the front" (043). All work in projects (039): `/projects` lists projects and series; `/p/<project>/…` has Library and Search (this project, series footage, whole library with "+ Add"), Studio, Taste, Processing and Folders (folders are sources, with drive and scan state; removing a folder or the project after a preview). Series page edits the style; the episode page shows earlier episodes' pacing (041). 69 UI tests. |
| VPS `server/` | Studio backend: projects (037: the studio keeps each UVA project's series; episodes and collections belong to a project; `/projects` endpoints; `studio migrate-projects`, run on the real `server/data/episodes` in 039 with a backup in `server/data/episodes-backup-20261222-before-projects`), file-backed series, episodes, collections and plans; OTIO export (D11); `studio mcp`; HTTP API (`studio serve`, port 8766). Selects are validated through UVA and paginated. Errors are 404/422/503; series plans warn about repeated footage. Its OpenAPI schema (`server/docs/openapi.json`) generates the UI's Studio types (`npm run studio:types`). `studio mcp` has 11 tools (5,143 characters of definitions); `create_episode` and `create_collection` take a project, `get_episode` gives the project ID for the uva tools, the series ID, and the pacing of the latest five earlier episodes (041). Plans are versioned; the user's notes reach the agent in `get_episode`. Removal keeps files plans and collections use and moves a deleted project's episodes to `_trash/` (040). The server suite has 64 tests. |
| Agents | Codex and Antigravity (free tiers) use `uva mcp` and `studio mcp`. |

## Running it

- Dev library (never the real `data/analyzer.db`): `source universal-video-analyzer/data/dev/env.sh`, check `uva status | grep Database` shows `data/dev/library.db`, then `uva serve` (API on :8765; its worker runs jobs).
- UI: `cd video-production-studio && . ~/.nvm/nvm.sh && nvm use && npx vite --port 5199 --strictPort` → http://localhost:5199.
- Studio pages also need `studio serve` from `video-production-studio/server` (port 8766), run alongside `uva serve` and the UI. For manual tests export a scratch `STUDIO_EPISODES_DIR` first. Note that `data/dev/env.sh` changes into the UVA folder.
- After changing UVA code, restart `uva serve`: an old worker fails jobs of new types.
- Installed models (`universal-video-analyzer/data/models/`, not in git):
  - Whisper small and medium, with Silero VAD; medium is the default, also for the dev library (`data/dev/env.sh`, 042);
  - `vision/qwen25vl3b` (descriptions and summaries, through llama-server);
  - `aesthetic/` (CLIP B/32 and L/14 with LAION heads);
  - `text/` (multilingual E5 small, multilingual CLIP text).

  Ask the user before downloading anything new, and delete models that lose a comparison.

## Next phase: 9 — Library organization

Phase 8 (Projects, vision D14) is complete: all work happens in a project; a project's folders are its sources; Library and Search can also look at the series' footage and the whole library to add files; removing a folder or project removes the files nothing needs (never the originals); the agent works in a project and sees the series' style and the pacing of earlier episodes. Logs: 036–041 (`docs/iterations/041-agent-run.md` has the latest agent run and its cost).

The user merges phase 8 into `main` (see Branches) and starts phase 9 from `main`; check `git log main` first.

After phase 8 the user asked for (decisions D15–D18, roadmap reordered on 2026-12-22). The user's material: about 20 countries, ~1,000 files each, episodes per country (sometimes several), all in one travel-blog series, plus an optional series opening cut to a theme tune (phase 10):
- **Two analysis levels** (D18): quick analysis (metadata, proxy, poster, filmstrip, shots with picture embeddings) for everything; full analysis (transcription, descriptions, summaries) only after a project's "Analyze fully" button, which also covers files that join the project later; an opening project is in full mode from the start; job priority (the `jobs.priority` column already exists and the worker orders by it). Full analysis of everything would take about two weeks here. The user will create the ~20 country projects early, in the series.
- **Select many files** in Library and give them shared **tags** or a note; add them to or remove them from the project at once. Tags belong to the file (not a project); the agent sees them.
- **Place for every clip** where GPS exists (13 of 24 dev files have it; UVA stores `latitude`/`longitude`, shown today only as coordinates on the asset page, not to the agent): offline reverse geocoding with `reverse_geocoder` (approved by the user); approximate place for files without GPS from files filmed nearby in time.
- **No virtual folders** (a file would sit in one folder; tags cover several groups): browse the project's real subfolders, and saved filters.
- **"Series material"** as a Library and Search source: all files of the series' projects, filterable by project; the opening project (phase 10) is filled by choosing from it.
- Phase 10: a **series opening** (D17): an opening project per series (created from the series page), cut by the agent on the music's beats, rendered in Resolve, chosen as the series' opening file; "With opening" per episode, off by default. The user's "intro" tags from phase 9 are how candidates are picked, so phase 9 comes first.
- Phase 11: a chat panel in the app through `codex exec` (D15), as an alternative to the agents' own apps, which stay supported. Phase 12 is Filling gaps (asset requests, free stock, recording inbox), phase 13 production readiness.

Iterations (confirmed by the user on 2026-12-23):
0. **042 Whisper medium — done** (`docs/iterations/042-whisper-medium.md`): the dev library uses medium, its 23 files were transcribed again, and search indexes only the newest transcript of a file.
1. **043 Analysis levels — done** (`docs/iterations/043-analysis-levels.md`): quick stages for every file, full ones per project after "Analyze fully" (also for later files) with job priority; progress in Folders; `library_overview` tells the agent which files lack transcripts. Measured on dev clips: quick ≈0.6 s and full ≈1.3 s of work per second of video.
2. **044 Selection, tags and series material — done** (`docs/iterations/044-tags-selection.md`).
3. **045 Places — done** (`docs/iterations/045-places.md`). The nearest GeoNames town is coarse at airports and city edges (Haneda → Kawasaki).
4. **046 Folders and saved filters:** the project's real subfolder tree in Library; saved filters per project.

For 046 read `vision.md` sections 2 (D16) and 9, `docs/iterations/045-places.md` and `044-tags-selection.md`, UVA's `catalog/queries.py` (`asset_query`) and `catalog/projects.py` (folders), and the UI's `pages/library/` (`LibraryPage.tsx`, `LibraryFilters.tsx`). Saved filters are per project: decide with the user whether UVA or the studio stores them (UVA has the filters; the studio has per-project data). Then phase 9 ends: rewrite "Next phase" for phase 10 (series opening). Keep MCP output compact (D3): tags and place add a few words per line.

Running servers: the last chat (045) restarted `uva serve` (dev library, migrated to 0020, places located) and `studio serve` runs from 043; restart them if they are gone.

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
