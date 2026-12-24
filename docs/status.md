# Status — start here

The handoff between chats. A new chat reads this file instead of earlier conversations or the whole iteration log. Update it at the end of every iteration; rewrite "Next phase" when a phase ends.

- **Updated:** 2026-12-24, after iteration 058 (phase 10 follow-up: media panel, editors' add commands, overlay sound); phase 10 is complete.
- **Done:** phases 1–10. Phases 1–7 are merged into `main`; phases 8 (036–041), 9 (042–049) and 10 (050–058) wait on their branches. Phase 6 leftovers are listed under "Open items".
- **Next:** phase 11, the series opening (D17); next iteration number: **059**. Phases 8–10 are not merged into `main`; the user chose to keep chaining branches.

## Where things are

| What | State |
|---|---|
| Branches | Phases 8 and 9 are one chain of branches, not merged into `main`. VPS and the workspace: `iteration-058-media-panel` holds everything; UVA: `iteration-052-replace-similar` (unchanged in 053–058) (058 ← 057 ← 056 ← 055 ← 054 ← 053 ← 052 ← 051; UVA's 051 continues from `iteration-047-library-refinements`, unchanged in 048–050) (051 ← 050 ← 049 ← 048 ← 047 ← 046 ← 045 ← 044 ← 043 ← 042 ← phase 8; in VPS, 043 continues from `iteration-041-references`). Merge those branches into `main`, or start 050 from them. The workspace `AGENTS.md` (a Codex copy of `CLAUDE.md`) is untracked: decide whether to commit it and add `AGENTS.md` files to the code repositories. |
| UVA | Library engine: assets, jobs pipeline (metadata, proxy, audio, thumbnails, shots, describe, summary, transcription), HTTP API, `uva mcp`. 570 tests. Similar footage (052): `GET /assets/{id}/similar?start&end&project` (`catalog/similar.py`): other takes of the occasion ranked by best take, alike shots (CLIP ≥ 0.6) in projects or the library, same words / similar meaning for speech. Waveform peaks (051): `GET /assets/{id}/peaks?start&end&count` from the cached 16 kHz WAV (`media/peaks.py`). Notes are a list (047): `asset_notes`, `add_note` in `PATCH /assets`, `DELETE /assets/{id}/notes/{note_id}`. Subfolders and saved filters (046): `GET /projects/{p}/subfolders` (from file paths), `folder` filter, `saved_filters` table with `GET/POST/DELETE /projects/{p}/filters`. Places (045): `reverse_geocoder` (offline GeoNames, with scipy) in the metadata stage; `place_name/region/country/source` (gps, nearby within two hours, manual); `place` filter, `GET /places`, `uva places locate/list`, `place` in `PATCH /assets`; MCP `@place` / `@~place` and `list_assets(place=)`. User tags and notes (044): `asset_tags` table and `assets.note`; `PATCH /assets` (bulk), `GET /tags`, `GET /asset-ids` (all matching), `tag` filter, `q` also matches tags and notes; `POST /projects/{p}/assets` (bulk add/remove); `project` repeatable on lists and searches (series material); `uva tags`; MCP `list_assets(tag=)` and `[tags] note:` in lines. Analysis levels (043): new files get only quick stages; `uva projects analyze-fully` / `POST /projects/{p}/analyze-fully` puts a project in full mode (transcription, describe, summary for its files and later ones, at the project's job priority, newest first); `Project.analysis` = `{mode, quick, full, failed}`; `UVA_FULL_ANALYSIS=true` analyzes everything fully. Removal of projects and folders forgets the files no project needs (040). Projects (036): bounds by folders and files; `project` on `/assets`, `/stats`, `/search`, `/moments`, `/jobs`, `/jobs/summary`, the MCP tools and the CLI (`uva projects`); an asset's detail lists its projects (038). Dev library projects: "Test trip", "Samples", and those migrated from studio data ("Японія" in the series "Японія", "Японія за 30 секунд", "Tokyo teaser", "Resolve check 018"). |
| VPS UI | Media panel (058, `MediaPanel.tsx`): Browse / Search / Similar beside the player; Insert `,` (split at the playhead), Overwrite `.`, Place on the target V track `Q`, Audio on the target A track, Append; drag onto tracks; track targeting by clicking a track's name; overlays have sound; extracted sound leaves nothing on A1. 111 UI tests. Video tracks (057): lanes V2+ above V1 with overlays (drag, trims), Overlay at playhead (O) through the footage dialog; the player shows the top overlay. 106 UI tests. Audio tracks (056): lanes A2+ (plus an empty one), audio clips dragged in time and between tracks with snapping, edge trims, track heads with mute and volume (A1 too), Extract audio (E); the player mixes them. 104 UI tests. Timeline audio (055): clips follow the pointer while dragged; A1 lane with each clip's waveform (muted / no sound); trim dialog transport (playhead, play/pause, frame steps, Set in/out, Space/I/O/arrows). 101 UI tests. Timeline editor (054, `EpisodeEditor.tsx`, `TimelineTracks.tsx`, `draft.ts`): full-width player and timeline (ruler, V1 clips, A2 voice-over, zoom); click/Shift-click select, drag to move, drag edges to trim, right-click menu, S split, Delete, M, T, R, I; undo/redo over every edit (also after saving); trim, replace and insert in dialogs, with Browse (all files in scope, source monitor with I/O marks); clip list, notes, context and summary in tabs. 100 UI tests. Insert between clips (053, `InsertPanel.tsx`): a + between rows; search by meaning, tags and places, or like the clip before/after; the new clip takes the plan's mean length (a line whole) and opens Trim; replace and insert share `FootagePicker.tsx`. 97 UI tests. Replace on a clip (052, `ReplacePanel.tsx`): takes, speech lines and alike shots, scope Project/Series/Library, looping preview, keys; the choice keeps the duration and opens Trim. 95 UI tests. Episode page edits the plan (051, `PlanEditor.tsx`): a draft the player plays; delete, move/drag, mute, trim over the waveform with frame steps; checks while editing, warnings under their clips; voice-over shift offers; Save (⌘S) as the user's version, Discard. 92 UI tests. It plays the plan from the proxies (050): `TimelinePlayer` with two alternating videos, stills on a wall clock, voice-over in sync; a playhead, press/drag to seek, Space, ↑↓ cuts, ←→ frames; helpers in `src/pages/studio/timeline.ts`. 89 UI tests. Library (044): checkboxes with Shift-range and select all, a bulk bar (tags, note, add/remove project), tag chips, tags on cards, tags and note on the file page; source "Series material" in Library and Search with project chips (`useSourceScope`). 85 UI tests. Tag autocomplete everywhere (`TagCombobox`: existing tags with counts, Create #…); Quick Look edits tags and notes (T, N) (049). Finder-like selection (Cmd/Ctrl+click; a click toggles while selecting, double click opens; a frame from anywhere replaces, adds with Shift, inverts with Cmd) and Quick Look (Space, arrows, X selects, Enter opens) (048). Frame selection by dragging over the grid, "Find a tag" search over all tags, notes listed and added one by one (047). Folder tree beside the grid and saved filter chips (046). Places (045) on cards and asset details, a Place menu (country or place), Set place in the bulk bar and on the file page. Folders shows the analysis (quick and full n of m, failed) with "Analyze fully" / "Move to the front" (043). All work in projects (039): `/projects` lists projects and series; `/p/<project>/…` has Library and Search (this project, series footage, whole library with "+ Add"), Studio, Taste, Processing and Folders (folders are sources, with drive and scan state; removing a folder or the project after a preview). Series page edits the style; the episode page shows earlier episodes' pacing (041). 69 UI tests. |
| VPS `server/` | Studio backend: projects (037: the studio keeps each UVA project's series; episodes and collections belong to a project; `/projects` endpoints; `studio migrate-projects`, run on the real `server/data/episodes` in 039 with a backup in `server/data/episodes-backup-20261222-before-projects`), file-backed series, episodes, collections and plans; OTIO export (D11); `studio mcp`; HTTP API (`studio serve`, port 8766). Selects are validated through UVA and paginated. Errors are 404/422/503; series plans warn about repeated footage. Its OpenAPI schema (`server/docs/openapi.json`) generates the UI's Studio types (`npm run studio:types`). `studio mcp` has 11 tools (5,143 characters of definitions); `create_episode` and `create_collection` take a project, `get_episode` gives the project ID for the uva tools, the series ID, and the pacing of the latest five earlier episodes (041). Plans are versioned; the user's notes reach the agent in `get_episode`. Removal keeps files plans and collections use and moves a deleted project's episodes to `_trash/` (040). User edits (051): `PUT /episodes/{id}/plan` (author user, `base` → 409), `POST /episodes/{id}/plan/check`, `PlanVersion.author`/`EpisodeDetail.author`; `get_episode` lists the user's changes since the agent's version (`plan.describe_changes`). Audio tracks (056, D20): `EditPlan.audio` `{asset, track 2–9, at, start, end}` replaces `voiceover` (old plans load it on A2), `tracks` the user's mix (kept when the agent saves); per-track overlap check; OTIO track per plan track (muted = disabled); `save_edit_plan(…, audio)`. Overlays (057): `EditPlan.overlays` `{asset, track 2–9, at, start, end}`, per-track check, OTIO V2+; `save_edit_plan(…, overlays)` (tool definitions trimmed to stay < 5,500 characters). Overlay sound and extracted flags (058): `Overlay.sound`; hidden `extracted` on clips and overlays; export: muted → disabled audio clip, extracted → gap, "Vn sound" tracks. Tool definitions are at the 5,500 limit. The server suite has 77 tests. |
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

## Next phase: 11 — Series opening (D17)

Phase 10 (Studio editing, D19, D20) is complete, logs 050–058. The episode page is a multi-track editor:
- the player over the full width;
- V2+ overlays above a magnetic V1, A1 with the clips' waveforms, and A2+ audio (voice-over, music, extracted sound) with mute and volume per track;
- drag, trim edges, split, extract audio, insert, replace and overlay;
- a media panel beside the player (Browse with a source monitor, Search, Similar) with Insert, Overwrite, Place on a target track, Audio only, Append and drag and drop onto tracks; dialogs for trim, replace, insert;
- undo and redo;
- checks while editing;
- saved as the user's version, which the agent sees in `get_episode`.

Its plan, from `vision.md` section 9 (confirm the iterations with the user first):
1. Music analysis in UVA: tempo and beats (choose a free offline library with the user), a compact agent tool, warnings for cuts off the beat, beats on the timeline.
2. The opening project (kind "series opening", from the series page, one per series), and the opening file. Its episodes are left out of used footage, repeats and pacing.
3. "With opening" per episode in the export.
4. If needed: add single files to a project by path.

Read:
- `vision.md` sections 2 (D4, D11, D13, D17, D19, D20) and 9;
- `docs/iterations/058-media-panel.md` (the latest editor; 054–057 for its parts);
- VPS: `server/src/studio/plan.py`, `episodes.py`, `export.py`, `mcp_server.py`, and in the UI `src/pages/studio/EpisodeEditor.tsx`, `TimelineTracks.tsx`, `TimelinePlayer.tsx`, `draft.ts`, `timeline.ts`.

Keep MCP output compact (D3).

Running servers: `uva serve` (dev library, restarted in 052), `studio serve` (the real `server/data/episodes`; use a scratch `STUDIO_EPISODES_DIR` for saving tests). The UI runs with `npx vite --port 5199`.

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
