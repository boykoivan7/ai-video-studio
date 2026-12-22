# 031 — Timeline preview and plan refinement (phase 7, iteration 4)

- **Date:** 2026-12-19
- **Goal:** Preview an episode's edit plan in Studio and let the user refresh an agent's revisions and download a newly generated Resolve timeline.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-031-timeline (from `iteration-030-collections`) | 433403a → 07ab5c5 | lint, typecheck, 57 UI tests, 34 server tests, build, HTTP smoke check |
| AI Video Studio (workspace) | iteration-031-timeline (from workspace 030) | 7772ae5 → this commit | — |

## Summary

Episode pages now show a proportional video timeline and a separate voice-over lane. After an agent saves an updated plan with `studio mcp`, the user can refresh the plan in the page and export it as a new downloadable OTIO file. Export warnings are surfaced in the UI. Export names include microseconds so repeated exports do not overwrite one another.

## Changes by repository

**video-production-studio**
- Added `POST /api/v1/episodes/{id}/export`, returning an OTIO download with its filename and up to ten JSON-encoded validation warnings in response headers.
- Added a browser download client and query mutation for exporting the latest saved plan.
- Added a refresh control to reload agent revisions without leaving the page.
- Replaced the plain clip list's leading presentation with a proportional timeline preview and a voice-over lane; retained the clip details below it.
- Made export filenames unique to microsecond precision.
- Documented the export endpoint and the agent refresh/export workflow.
- Added UI coverage for refreshing a revised plan and downloading its timeline, plus backend coverage that repeated exports get different filenames.

## Contract changes (API, schemas)

- `POST /api/v1/episodes/{id}/export` writes a new OTIO export and streams it as an attachment.
- `Content-Disposition` provides the generated filename; `X-Studio-Warnings` contains a JSON array capped at ten warnings, with a note if more remain.
- The CORS contract exposes both response headers to the local UI.

## Behavior changes

- The UI refresh action reloads the saved plan after an agent edits it. Export uses the current saved plan on the server and downloads the regenerated OTIO timeline.
- Voice-over clips are positioned by their timeline start time in a separate preview lane.

## Upgrade notes

- Reinstall the Studio server package when package access is available; the local server environment still lacks FastAPI/Uvicorn, as recorded in iteration 030.

## Verification

- `npm run lint`, `npm run typecheck`, `npm test` (14 files, 57 tests) and `npm run build` passed.
- `python -m pytest -q` (34 passed) and Python compilation passed.
- HTTP smoke check passed using a temporary OTIO file and the installed FastAPI environment; no UVA database or catalog was used.

## Known issues and next steps

- Studio server `.venv` still needs FastAPI/Uvicorn installed before `studio serve` can run locally.
- Phase 7 is complete. Phase 8 planning begins with iteration 032.
