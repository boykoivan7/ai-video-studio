# 036 — Projects in the library (phase 8, iteration 1)

- **Date:** 2026-12-22
- **Goal:** Let the library be worked on in projects (vision D14): a project is bounded by folders and single files, and searches, lists and agent tools can stay inside it.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | iteration-036-uva-projects (from `main`) | dc3e133 → fcdb60f | 526 passed (was 515) |
| video-production-studio | iteration-036-uva-projects (from `main`) | 97efcc7 → 85df551 | 60 UI tests passed; types only |
| AI Video Studio (workspace) | iteration-036-uva-projects (from `main`) | f0ffa68 → this commit | — |

## Summary

Before phase 8 the user and the assistant reviewed how the user works: a travel blog with episodes from different countries, mostly independent, sometimes reusing old footage (an intro from many episodes), plus videos that are not about travel. One shared library made every search cover everything; a collection per episode could not reach earlier footage. Decision D14 keeps one library (analysis once, ratings together) and adds projects that bound it. The roadmap gained phase 8, Projects; Filling gaps moved to phase 9.

This iteration builds the library side. A file belongs to a project when it lies in one of its folders (also files added later) or was added by hand. Asset lists, both searches, job lists and the MCP tools take `project`.

## Changes by repository

**universal-video-analyzer**
- `models/project.py`, migration `0017_projects`: `projects` (unique name), `project_folders` (path per project), `project_assets` (files added by hand).
- `catalog/projects.py`: create, rename, delete; add and remove folders and files; `in_project()` is the SQL condition on `Asset` (added, or `file_path` under a folder plus `/`, so `Thailand 2` is not inside `Thailand`). Projects are found by name in any case, ID or ID prefix; names are unique ignoring case. A folder must exist, or the library must already have files under it (a drive that is not plugged in).
- Scoped queries: `queries.list_assets`, `list_jobs`, `search_clips`; `semantic.search_moments` (both speech and shots); `transcription/search.search_transcripts` takes `asset_ids` (an expanding `IN`).
- API: `GET/POST /projects`, `GET/PATCH/DELETE /projects/{project}`, `POST/DELETE /projects/{project}/folders`, `PUT/DELETE /projects/{project}/assets/{asset_id}`; `project` on `/assets`, `/search`, `/moments`, `/jobs`.
- MCP: `project` on `find_moments`, `search_clips`, `list_assets`; `library_overview` lists projects with file counts; the instructions tell the agent to pass the project and to search the whole library only on purpose. Tools stay read-only.
- CLI: `uva projects list|show|create|rename|add-folder|remove-folder|add|remove|delete`; `--project` on `list-assets`, `search`, `jobs list`.
- `README.md` (projects, API, MCP, CLI, entities, roadmap numbers), `docs/openapi.json`, `docs/cli-reference.md`.
- Tests: `tests/test_projects.py` (10): folder bounds and a sibling folder, files added later, files added by hand, both searches, jobs, lifecycle and duplicate names, offline folders, unknown project, MCP tools, CLI.

**video-production-studio**
- `src/api/schema.d.ts` regenerated (`npm run api:types`). No UI change yet (iteration 038).

**workspace**
- `docs/vision.md`: D14; the "Produce an episode" workflow starts from a project; roadmap phase 8 Projects, Filling gaps is 9, Production readiness 10.
- `docs/status.md`: phase 8 handoff.

## Contract changes (API, schemas)

- New schemas `Project`, `ProjectRequest`, `ProjectUpdate`, `FolderRequest`; new `/projects` endpoints; optional `project` query parameter on four endpoints. Existing calls are unchanged.
- Errors: an unknown project is `404` ("Project not found: …"); a duplicate name, an unknown folder or removing a file that was not added by hand are `400`/`404` with a message.
- MCP definitions: 2,976 → 3,273 characters (+297) for the six UVA tools.

## Upgrade notes

- Run `uva init-db` (migration 0017). Done for the dev library (`data/dev/library.db`, backed up first); the real catalog is untouched.
- Restart a running `uva serve` and any agent's `uva mcp`.

## Verification

- `python -m pytest -q`: 526 passed. `alembic check` on a fresh scratch database: no differences between models and migrations.
- Dev library: project "Test trip" (`~/Downloads/Test Videos`, 20 files) and "Samples" (the 016 media folder, 4 files) created and kept for the next iterations. `find_moments("bridge", project="Test trip")` finds the red-bridge shots; `list_assets(project="test trip")` pages through 20 files; `library_overview` shows "Projects: Test trip (20 files)." The dev library has only these two sources, so a search that excludes footage was checked by the tests, not on real footage.
- UI: `npm run api:types`, `tsc -b`, 60 tests passed.

## Known issues and next steps

- The Sources, Processing, Library and Search pages do not use projects yet (038). The Taste page and `/shots` stay library-wide, by design: ratings are shared.
- Membership of a project's files is computed per query; for the transcript search the IDs are passed as a list. Fine for thousands of files; revisit if a project grows past SQLite's parameter limit (32,766).
- Next: 037, Studio projects (episodes and collections under a project, series optional, migration of existing series and standalone episodes).
