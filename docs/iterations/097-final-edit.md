# 097 — Read the final edit back (phase 17, iteration 2)

- **Date:** 2026-12-26
- **Goal:** The user refines the timeline in DaVinci Resolve. Record what the final edit really uses, so later episodes of the series see it as footage already used.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | iteration-097-final-edit | e5622dc → d09dec8 | 603 passed |
| video-production-studio | iteration-097-final-edit | 2fbf095 → c3c80f3 | Server 153, UI 161 passed |
| workspace | iteration-097-final-edit | (see `git log -1`) | — |

## Summary

**Workflow.** After the edit in Resolve: File → Export Timeline → OTIO. Then on the episode page click **Record final OTIO from Resolve** and choose that file (or run `studio record-final <episode> <file>`). The studio reads the OTIO and matches each clip's path (also `file://` URLs) to a library file through UVA.

**What is stored.** `<episode>/final.json`: recorded time, file name, matched clips (track, asset, file name, kind, source start and end), and how many clips did not match a library file (rendered titles, for example). A new import replaces the previous final edit.

**What changes for later episodes.** Once a final edit is recorded, the episode's **used clips** (`used_clips`, `list_used_clips`, the context pack and the repeat warnings) come from the final edit instead of the plan: picture files of video tracks and photos, without duplicates and without audio-track copies. Removal of project files keeps the final edit's files too. An episode without a final edit works as before (plan clips).

**Errors.** A file that is not OTIO, or an OTIO with no clip matching the library, gives a 422 with a short instruction.

**No new MCP tool:** the tool definitions are at the 8,000-character limit (7,982). The agent sees the effect through `list_used_clips` and `get_episode`.

## Changes by repository

### universal-video-analyzer

- `catalog/queries.py`: `asset_query` and `list_assets` take `path` (exact `file_path`).
- `api/app.py`: `GET /api/v1/assets` gains the query parameter `path`.
- `docs/openapi.json` regenerated; UI `src/api/schema.d.ts` regenerated.
- `tests/test_folders_filters.py`: a file is found by its exact path; a folder path finds none.

### video-production-studio

- `server/src/studio/uva.py`: `get_asset_by_path(path)` asks `/assets?path=…&limit=1`, also with the resolved path (`/private/tmp` for `/tmp`).
- `server/src/studio/episodes.py`: `FinalClip`, `FinalEdit`; `record_final` (parse OTIO, walk tracks and stacks, match paths, count unmatched), `get_final`; `used_clips` and `used_assets` read `final.json` first.
- `server/src/studio/api.py`: `POST /api/v1/episodes/{id}/final` (`{filename?, content}`) and `GET /api/v1/episodes/{id}/final` (record or null).
- `server/src/studio/cli.py`: `studio record-final <episode> <file>`.
- `server/docs/openapi.json` and UI `src/api/studio-schema.d.ts` regenerated; `src/api/studio.ts`: `StudioFinalEdit`; `src/api/queries.ts`: `useStudioFinal`, `useRecordStudioFinal`.
- `src/pages/studio/EpisodePage.tsx`: the Record final OTIO control beside Export, a status line ("Final edit recorded: N clips[, M not in the library]") and the error message.
- Tests: server `test_api.py` (final replaces plan's used clips; unmatched count; no match and broken file refused), `test_uva.py` (path lookup); UI `EpisodePage.test.tsx` (upload, request body, status line).

## Contract changes

- UVA: `GET /api/v1/assets` gains `path`.
- Studio: new endpoints `GET`/`POST /api/v1/episodes/{id}/final`; new schemas `FinalClip`, `FinalImport`, `FinalEdit`. MCP definitions unchanged.

## Verification

- UVA `python -m pytest -q`: 603 passed.
- Server `python -m pytest -q`: 153 passed.
- UI `npm run lint`, `npm run typecheck`, `npm test` 161 passed, `npm run build`.
- Not checked in Resolve: whether Resolve's OTIO export writes the same paths and source ranges this parser expects; the tests use a hand-made OTIO timeline. Check one real export by hand.

## Known issues and next steps

- Only the latest final edit is kept; there is no history of final edits.
- Used clips from a final edit carry no note.
- Next: **098** — cache limits (studio title and photo caches, UVA SSD cache).
