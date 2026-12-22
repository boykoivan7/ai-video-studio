# 037 — Studio episodes and collections in projects (phase 8, iteration 2)

- **Date:** 2026-12-22
- **Goal:** Put Studio's episodes and collections into the UVA projects of 036, make the series a property of the project, give the agent the project to search in, and move older studio data into projects.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-037-studio-projects (from 036) | 85df551 → a543ab9 | server 60 passed (was 50); UI 60 passed |
| universal-video-analyzer | iteration-037-studio-projects (from 036) | fcdb60f → 88f15e5 | 527 passed (was 526) |
| AI Video Studio (workspace) | iteration-037-studio-projects (from 036) | fef65e6 → this commit | — |

## Summary

UVA keeps a project's name and bounds; the studio keeps what belongs to production: `_projects/<UVA id>/project.json` with the series the project is in (and a copy of the name for display). Episodes and collections store the UVA project ID, so a rename in the library does not break them. An episode's series is now its project's. Earlier summaries, the used-footage list and repeat warnings come from the series' episodes across all its projects, or, for a project without a series, from the project's own episodes. `get_episode` tells the agent the project and the ID to pass to UVA's tools. `studio migrate-projects` moves data made before projects.

The end-to-end check found a UVA bug: SQLite's `lower()` changes only ASCII letters, so "Японія за 30 секунд" was not found by name and creating it again failed with a 500.

## Changes by repository

**video-production-studio (`server/`)**
- `studio/uva.py`: project calls (`get_project`, `list_projects`, `create_project`, `add_project_asset`) through one `_call()` that maps 404 → `NotFoundError`, 400 → `StudioError` with UVA's message, other errors → `StudioError` ("UVA failed (500) on POST /projects; see its log"), and no connection → `UvaUnavailableError`. Names are URL-encoded.
- `studio/projects.py` (new): the studio's project record, created on first use and renamed when UVA reports a new name; `resolve`, `list_projects`/`get_project` (bounds from UVA plus series, episode and collection counts), `create_project` (in UVA, with folders and series), `set_series`.
- `studio/episodes.py`: `Episode.project_id`; `series_id_of()` (the project's series; the episode's own `series_id` only for data before projects); `create_episode(..., project=)`; `list_project_episodes`; `_related()` feeds the context pack and repeat warnings; `ContextPack.project`.
- `studio/selects.py`: `Collection.project_id`; `create_collection(..., project=)`; `list_collections(project_id=)`; `set_project`.
- `studio/migrate.py` (new) and `studio migrate-projects`: each series becomes a project in it, each standalone episode a project of its own (episodes with the same title share one); the files their plans use are added to those projects by hand; a collection moves to the project whose episodes use most of its files. Only data without a project is touched, so a second run reports "Nothing to migrate".
- API: `GET/POST /projects`, `GET/PATCH /projects/{project}` (`series_id`, null for none), `GET/POST /projects/{project}/episodes`, `GET/POST /projects/{project}/collections`. The old series and standalone episode endpoints stay until the UI opens projects (038).
- MCP: `create_episode(title, project, brief?)` and `create_collection(title, project, description?)` require a project; `create_series(title, style, project?)` joins the project to the new series; `list_studio` groups episodes and collections by project; `get_episode` adds "Project: <name>; pass project=<id> to the uva tools." Instructions updated. Definitions 4,956 → 5,143 characters (test limit 5,500).
- `server/README.md`: projects in the file layout, migration, API and tool tables; Biome formatting of the tables (lint failed on it before this iteration). `server/docs/openapi.json`; `src/api/studio-schema.d.ts` regenerated.
- Tests: a fake UVA project store in `conftest.py`; `test_projects.py` (6: API, creation in UVA, rename, project without series, series across projects, migration and its rerun); MCP tests use projects; `test_uva.py` (3: encoded names, errors, a UVA 500).

**universal-video-analyzer**
- `catalog/projects.py`: names compared with `casefold()` in Python for lookup, uniqueness and sorting. Test with Cyrillic names in any case.

## Contract changes (API, schemas)

- Studio: `Episode.project_id`, `Collection.project_id`, `ContextPack.project`, `ProjectSummary`, and the `/projects` endpoints above. The old endpoints are unchanged.
- MCP (studio): `create_episode` and `create_collection` need `project`; `create_episode` lost `series_id` (a series comes from the project). Agents' earlier calls without a project now fail with a message.
- UVA: no schema change.

## Upgrade notes

- Restart `uva serve` (the 036 and 037 code), then run `studio migrate-projects` once in `video-production-studio/server` for the existing studio data. Not run on the real `server/data/episodes`: it was checked on copies (below). Projects made by the migration have no folders, only the files their plans use; add folders in the UI (038) or with `uva projects add-folder`.
- Restart agents' `studio mcp`.

## Verification

- Server `python -m pytest -q`: 60 passed; UVA 527 passed; UI `npm run lint`, `typecheck`, `test` (60), `build` pass.
- End to end on copies: the dev library (`sqlite3 .backup`) served by `uva serve --port 8775 --no-worker`, and a copy of `server/data/episodes`. The migration moved the series "Японія" (2 episodes) and 5 standalone episodes into 4 projects (two pairs of episodes share a title), added 20 used files, and put the collection "Японія — найкраще" into "Японія"; the second run said "Nothing to migrate". `list_studio` showed the projects (713 characters for 7 episodes); `create_episode(project="test trip")` created an episode in "Test trip". The first attempt found the Cyrillic name bug above and left the copy half migrated; the rerun after the fix completed it, which also showed the migration can resume.

## Known issues and next steps

- The UI still shows the old Studio pages (series and episodes); it gains the project picker and project routes in 038, and then the old endpoints can go.
- An agent cannot join a project to an existing series through MCP (only `create_series(project=)`); the user does it in the UI or with `PATCH /projects/{project}`.
- The migration is not atomic; after a failure, fix the cause and run it again.
- Next: 038, the UI in a project.
