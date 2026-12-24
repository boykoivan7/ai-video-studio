# 044 — Tags, selection and series material (phase 9, iteration 2)

- **Date:** 2026-12-23
- **Goal:** Decisions D16 and D18. The user's tags and notes on files, which the agent sees. Selecting many files in Library to tag them, set a note, or add them to the project or remove them. A "Series material" source in Library and Search.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | iteration-044-tags-selection (from `iteration-043-analysis-levels`) | 7194d58 → 855f126 | 553 passed (was 544) |
| video-production-studio | iteration-044-tags-selection (from `iteration-043-analysis-levels`) | 16811aa → 6ef9a1f | UI 75 (was 70), server 64 |
| AI Video Studio (workspace) | iteration-044-tags-selection (from `iteration-043-analysis-levels`) | 8ca0668 → this commit | — |

## Summary

**Tags and notes (UVA).**
- Migration 0019 adds the table `asset_tags (asset_id, tag)` and the column `assets.note`.
- `Asset.tags` already held the vision model's topics, so the user's tags live apart and are called `user_tags` in the API.
- Tags are stored in lower case with single spaces, so "Intro" and "intro" are one tag. They belong to the file, not to a project.
- Changing many files:
  - `PATCH /assets` (`asset_ids`, `add_tags`, `remove_tags`, `note`) adds and removes tags on many files at once. A note of `""` clears it, and `null` leaves it unchanged.
  - `POST /projects/{project}/assets` (`add`, `remove`) adds many files and removes many files that were added by hand. It reports how many stay because they lie in the project's folders. Files added to a project in full mode are queued for full analysis, as in 043.
- Finding files:
  - `GET /tags` lists tags with their file counts, optionally within projects.
  - `/assets` filters by `tag` (repeated tags must all match). `q` now matches the file name, a tag or the note.
  - `GET /asset-ids` returns the IDs of every file matching the same filter, for "select all".
- `project` may be repeated on `/assets`, `/asset-ids`, `/stats`, `/tags`, `/search` and `/moments` to mean files in any of several projects. `projects.scope()` takes a list. UVA does not know series (the studio owns them), so the UI passes the series' projects.
- `AssetSummary` and `AssetDetail` gain `user_tags` and `note`.
- Removing a project or folder forgets the tags of the files that leave the library.
- CLI: `uva tags edit <ids…> --add/--remove/--note`, `uva tags list [--project]`, and `uva list-assets --tag`. The table shows `#tag`. `list-assets` now uses the API's filter query, `queries.asset_query`, instead of its own copy.

**Agent.**
- Each `list_assets` line ends with `[intro; нічне місто] note: <first sentence, up to 80 characters>` before what the file shows.
- `list_assets(tag=…)` keeps files with that tag, and `query` also matches tags and the note.
- `get_asset` has the lines "User's tags: …" and "User's note: …".
- The agent cannot change tags: they are the user's.

**UI.**
- Library cards have a checkbox. It shows on hover and stays visible while selected; a selected card gets a ring.
- Shift+click selects the range from the last card clicked, in the grid's order.
- The bar at the bottom of the page appears while files are selected. It has:
  - "N files selected", with "Select all M", which fetches `/asset-ids` with the current filter, and "Clear";
  - a tag field with suggestions from `/tags` and the buttons "Add tag" and "Remove tag";
  - "Set note" (an empty note clears it);
  - "Add to project", or "Remove from project" when looking at the project itself, which reports how many files stay because they lie in the project's folders.
- The selection is cleared when the filter or the source changes.
- Tags show as `#intro #evening` on the card's preview. Tag chips (the 20 most used) filter the grid, and every chosen tag must match. The tags stay in the URL (`?tag=`).
- A file's page shows its tags with ×, a field to add one, and its note with "Save note".
- New source "Series material" in Library and Search (shown when the project is in a series): every file of the series' projects. When the series has several projects, chips narrow it to one of them (`?in=<project id>`). Files outside the project get "+ Add". The `useSourceScope()` hook turns the source into UVA's project list and waits until the series' projects are known.

## Changes by repository

**universal-video-analyzer**
- `models/asset.py`: `Asset.note` and `AssetTag`. Migration `0019_user_tags`.
- `catalog/tags.py` (new): `normalize`, `tagged`, `matching`, `tags_of`, `list_tags`, `edit_assets`.
- `catalog/queries.py`: `asset_query` (the shared filter), `list_asset_ids`, `user_tags` and `note` in lists and the detail.
- `catalog/projects.py`: `scope()` takes several projects, and the new `change_assets`.
- `catalog/removal.py`: deletes the tags of forgotten files.
- `catalog/schemas.py`: `TagCount`, `AssetEditRequest`, `AssetEdit`, `ProjectAssetsRequest`, `ProjectAssetsChange`, and the new fields.
- `api/app.py`: the new endpoints, plus `project` as a list and `tag`.
- `cli/tags.py` (new) and `main.py` (`list-assets --tag`, using the shared query).
- `mcp_server.py`: `list_assets(tag=)`, and tags and the note in its lines and in `get_asset`.
- Tests: `tests/test_user_tags.py` (8 tests).
- README, `docs/openapi.json`, `docs/cli-reference.md`.

**video-production-studio**
- `src/api/queries.ts`: `project` as a list, `tag`, `useTags`, `useEditAssets`, `fetchAssetIds`, `useChangeProjectAssets`, and `useAssets(filter, enabled)`.
- `components/project/SourceSwitch.tsx`: the `material` source, `useSourceScope`, `sourceParams`, `SeriesProjectFilter`.
- `pages/library/`:
  - `LibraryPage.tsx`: sources, tags in the URL, selection;
  - `selection.ts` (new) and `BulkBar.tsx` (new);
  - `AssetCard.tsx` and `AssetGrid.tsx`: checkbox, ring, tags;
  - `LibraryFilters.tsx`: tag chips and the search label.
- `pages/search/SearchPage.tsx` and `MomentResults.tsx`: the series material source.
- `pages/asset/TagsAndNote.tsx` (new), used on the asset page.
- Tests: `pages/library/Selection.test.tsx` (4 tests) and an asset page test. The fixture gains `user_tags` and `note`, and the mock server answers `/tags`.
- README.

## Verification

- UVA: `python -m pytest -q`, 553 passed.
- Studio server: 64 passed.
- UI: lint, typecheck, 75 tests and the build pass.
- Dev library migrated to 0019 (with a backup), and `uva serve` restarted.
- Live checks against `uva serve`:
  - `PATCH /assets` tagged two files of "Японія" with `Intro` (stored as `intro`) and `нічне місто`, with a Cyrillic note;
  - `/tags` counted them, `/assets?tag=intro` returned both with their tags and note, `q=нічне` found the tagged file, and `/stats` with two `project` values counted the files of both projects.
  - The first PATCH in the session returned 404 once, right after the restart. It could not be reproduced after a fresh restart, and every later call returned 200.
- MCP against the dev library: `list_assets(tag="intro")` printed `… 1920x1080 [intro; нічне місто] note: Перевірка 044 — A quiet urban street…`, and `get_asset` printed both lines for the user's tags and note. The test tags and notes were removed afterwards.
- The UI was checked by tests only, not by hand in the browser.

## Known issues and next steps

- In `q`, SQLite matches non-ASCII letters in notes and file names only in the same case ("Перевірка" finds the note, "перевірка" does not). Tags are not affected, because they are stored in lower case.
- "Select all" loads every matching ID (about 36 KB for 1,000 files). Bulk calls send all IDs in one request: fine for the expected ~1,000 files per country.
- The selection keeps files that stop matching after an action, for example after removing the tag being filtered on, until the filter changes.
- Tag chips show the 20 most used tags. Other tags are found by typing in the search.
- The filter chips render project names with capitalized words (the shared `FilterChips` style).
- Next: 045, places from GPS.
