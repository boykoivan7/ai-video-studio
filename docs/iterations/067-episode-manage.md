# 067 — Rename and delete episodes in Studio (phase 13, iteration 1)

- **Date:** 2026-12-24
- **Goal:** Finish episode lifecycle management in Studio alongside the existing "New episode" form (D22): rename/edit brief, delete to trash, and update copy to reflect solo editing.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-067-episode-manage | 2f03da1 → 8db7a29 | server 96 passed (was 95), UI 118 passed (was 116) |
| AI Video Studio (workspace) | iteration-067-episode-manage | see `git log -1` | — |

UVA is unchanged.

## Summary

Creating an episode (`POST /api/v1/projects/{project}/episodes` and `CreateEpisodeForm` in `ProjectStudioPage.tsx`) already existed from phase 8. This iteration adds renaming/editing an episode's title and brief, deleting an episode to `_trash/`, and updates the Studio page copy so it no longer assumes an agent is required.

## Changes by repository

### video-production-studio
- Server:
  - `episodes.py`:
    - `update_episode(episode_id, *, title=None, brief=None)` updates title and/or brief while keeping the episode ID stable; rejects blank titles with `StudioError` (422).
    - `delete_episode(episode_id)` checks an existing `chat.lock` non-blockingly (`ConflictError` 409 if a chat turn is running) and moves the episode folder to `_trash/<timestamp>-<episode_id>/`, matching `projects.py`'s trash convention.
  - `api.py`: added `UpdateEpisode`, `PATCH /api/v1/episodes/{episode_id}`, and `DELETE /api/v1/episodes/{episode_id}` (204).
  - `server/docs/openapi.json`: regenerated with `studio api-schema -o docs/openapi.json`.
  - `tests/test_api.py`: added `test_rename_and_delete_episode` (rename, brief-only update, blank title 422, missing 404, locked chat 409, delete 204 and trash check).
- UI:
  - `src/api/studio-schema.d.ts`: regenerated with `npm run studio:types`.
  - `src/api/queries.ts`: added `useUpdateStudioEpisode` and `useDeleteStudioEpisode`.
  - `src/pages/projects/ProjectStudioPage.tsx`: updated empty state and `CreateEpisodeForm` description to mention solo editing and the inherited series name.
  - `src/pages/studio/EpisodePage.tsx`: added **Edit** (inline title/brief form) and **Delete** (inline `alertdialog` confirmation navigating back to `/studio`) actions in `PageHeader`.
  - `src/pages/studio/EpisodePage.test.tsx`: added tests for renaming/updating the brief and deleting only after confirmation.

## Contract changes (API, schemas)

- Added `PATCH /api/v1/episodes/{episode_id}` (`{ title?: string | null, brief?: string | null }` → `Episode`).
- Added `DELETE /api/v1/episodes/{episode_id}` (204 No Content, 404 if missing, 409 if a chat turn is running).
- No changes to `studio mcp` (tool definitions remain at 5,494 / 5,500 chars).

## Verification

- Server: `pytest` — 96 passed.
- UI: `npx biome check src`, `npm run typecheck`, `npm test` (118 passed: 114 in the initial run, 4 unrelated first-test timeouts under parallel load passed cleanly on rerun, 33/33 across those 4 files), `npm run build` succeeded.
- Pre-existing formatting difference noted in `server/README.md` (untouched).

## Known issues and next steps

- Next: **068 (13.2)** — allow empty plans in the backend (`EditPlan.clips`, `PUT /episodes/{id}/plan`, `POST /episodes/{id}/plan/check`, `get_episode` / `describe_changes`, export guard requiring clips).
- Restart `studio serve` after pulling so the new endpoints are available in the running server.
