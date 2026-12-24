# 068 — Allow empty plans in the backend (phase 13, iteration 2)

- **Date:** 2026-12-24
- **Goal:** Let plans have no clips on V1 while an episode is being built (D22), emitting a warning instead of an error, while still requiring clips for OTIO export.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-068-empty-plans | 8db7a29 → 8503054 | server 99 passed (was 96); UI typecheck passed |
| AI Video Studio (workspace) | iteration-068-empty-plans | 8b14a9f → (see `git log -1`) | — |

UVA is unchanged.

## Summary

Removing `min_length=1` from `EditPlan.clips` and `UserPlan.clips` lets the user (and the studio editor in 069) save an empty or audio/overlay-first draft as version 1. `plan.check()` warns instead of rejecting, suppresses misleading "starts after the last clip ends (0 s)" warnings when V1 is empty, and still validates asset existence, kinds, ranges, and per-track overlaps. `episodes.export_timeline()` refuses plans without V1 clips with a clear message (422 in HTTP API, `ToolError` in MCP).

## Changes by repository

### video-production-studio
- Server:
  - `plan.py`:
    - `EditPlan.clips` default `[]` (removed `min_length=1`).
    - `check()` warns `"The plan has no clips on V1 yet; add clips before exporting."` when `plan.clips` is empty.
    - Suppressed `"starts after the last clip ends"` warnings for `audio` and `overlays` while `plan.clips` is empty.
  - `api.py`: `UserPlan.clips` default `[]` (removed `min_length=1`).
  - `episodes.py`: `export_timeline()` raises `StudioError("The plan has no clips yet; add at least one clip before exporting.")` when `not plan.clips`.
  - `server/docs/openapi.json`: regenerated (`minItems: 1` removed, `default: []` added for `EditPlan.clips` and `UserPlan.clips`).
  - Tests:
    - `tests/test_plan.py`: `test_empty_plan_warns_and_still_checks_other_tracks` (empty warning, audio+overlay validated without 0 s warnings, overlap still fails, `describe_changes` both ways).
    - `tests/test_api.py`: `test_user_can_save_empty_plan_but_export_requires_clips` (check 200, save v1 200, detail author `user`, export 422).
    - `tests/test_mcp.py`: `test_get_episode_and_export_handle_empty_user_plan` (`get_episode` lists 0 clips + A2, `export_timeline` errors clearly).
- UI:
  - `src/api/studio-schema.d.ts`: regenerated with `npm run studio:types`.

## Contract changes (API, schemas)

- `EditPlan.clips` and `UserPlan.clips` no longer require `minItems: 1`; they default to `[]`.
- `POST /api/v1/episodes/{id}/export` and MCP `export_timeline` return an error (422 / `ToolError`) when a saved plan has no V1 clips.
- No changes to `studio mcp` tool definitions (still within 5,500 chars).

## Verification

- Server: `pytest` — 99 passed (was 96).
- UI: `npm run studio:types` and `npm run typecheck` passed.

## Known issues and next steps

- Next: **069 (13.3)** — open `EpisodeEditor` on an empty timeline when `plan === null`, make Append/Insert/Overwrite/Place/Audio/drop work on an empty V1, allow adding audio and overlays first, and make the first Save create version 1.
- Restart `studio serve` after pulling so the running server accepts empty plans.
