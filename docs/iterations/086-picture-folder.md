# 086 — Photo overlays over lower tracks, smaller Folders fixes (phase 16, iteration 1)

- **Date:** 2026-12-25
- **Goal:** The picture and folder items of the user's editor feedback (items 2, 4, 6 and 11 of the "new" list in `bugs-ideas.txt`).

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | iteration-086-picture-folder | e0d5797 → c8f0007 | 578 passed |
| video-production-studio | iteration-086-picture-folder | 7cdc12f → 723da14 | UI 150 passed (server unchanged) |
| workspace | iteration-086-picture-folder | 6ce0238 → this commit | — |

## Summary

A full-frame image overlay had a black background that hid the tracks
below it and made a transparent PNG show as a black square (items 4 and
11 have one cause). The overlay picture now has no background, so only the
canvas is black and the space around the picture stays transparent. An
overlay picture is no longer natively draggable, so its box follows the
pointer. The Folders page lists the files added by hand, with Remove; UVA
gets an `added` filter for it.

## Changes by repository

### universal-video-analyzer

- `catalog/projects.py`: `added_by_hand()` is the SQL condition for files
  linked to a project by hand (`ProjectAsset` rows).
- `catalog/queries.py`: `asset_query` and `list_assets` take `added`; with
  `project` it narrows to the files added to that project.
- `api/app.py`: `GET /assets` and `GET /asset-ids` take `added=true`
  (description in the schema). `uva list-assets` takes `--added`.
- `docs/openapi.json` and `docs/cli-reference.md` regenerated.
- Test `test_added_filter_lists_files_added_by_hand`: the filter with and
  without a project, the ID list, and that a file only in the project's
  folder is not counted.

### video-production-studio

- `TimelinePlayer.tsx`: the overlay's image lost `bg-black` when its box
  fills the frame (the canvas behind it stays black), and an overlay's
  video and image have `draggable={false}`. A `dragstart` handler was
  dropped: Biome refuses a handler on a plain image, and `draggable=false`
  is what stops the browser's drag.
- `ProjectFoldersPage.tsx`: a new "Added by hand" section lists the
  project's hand-added files (name links to the file, Remove takes it out
  of the project). It reads `GET /assets?project=…&added=true` through
  `useAssets` (`AssetFilter.added`).
- `src/api/schema.d.ts` regenerated from UVA's OpenAPI (`npm run api:types`).
- Tests: the Folders page lists added files with the `added=true` query and
  removes one (`DELETE /projects/{p}/assets/{id}`); a full-frame photo
  overlay renders as an image without `bg-black` and with
  `draggable="false"`.

## Contract changes

`GET /assets` and `GET /asset-ids` take an optional `added` boolean
(default false); nothing else changes. `studio mcp` definitions are
unchanged (12 tools, 5,443 characters).

## Verification

UVA: the focused files (projects, API, CLI catalog, logging) passed first
(122 tests), then the whole suite: 578 passed. UI: `npm run lint`,
`npm run typecheck`, 150 tests and `npm run build` passed. The Studio
server is not changed. Nothing was checked in a browser: the overlay
transparency over V1 and the drag in the picture should be tried by hand
with `./dev.sh --restart`.

## Known issues and next steps

- A PNG overlay drawn by the user is transparent in the player; an overlay
  video file keeps whatever black bars the file itself has.
- The added-files list has no preview thumbnails and no paging control:
  `useAssets` loads more pages as the library grid scrolls, but the list
  is short in practice.
- Next: 087 — simpler tracks (D24).
