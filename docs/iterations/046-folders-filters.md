# 046 — Folders and saved filters (phase 9, iteration 4)

- **Date:** 2026-12-23
- **Goal:** Decision D16 rules out virtual folders, so this iteration organizes Library in two other ways: by the project's real subfolders, and by filters saved in the project. This is the last iteration of phase 9.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | iteration-046-folders-filters (from `iteration-045-places`) | 9347d7b → 02a6d7f | 564 passed (was 560) |
| video-production-studio | iteration-046-folders-filters (from `iteration-045-places`) | 9f99652 → 39084ab | UI 79 (was 77), server 64 (unchanged) |
| AI Video Studio (workspace) | iteration-046-folders-filters (from `iteration-045-places`) | d5e2cfa → this commit | — |

The user decided that UVA stores the saved filters: UVA has the projects and the filters of `/assets`, and deleting a project deletes its filters with it.

## Summary

**Subfolders (UVA).**
- `GET /projects/{project}/subfolders` lists the project's folders (`parent` null) and every folder with files inside them. Each entry has the number of files in it and below it.
- The list is built from the library's file paths, not the disk, so it works with the drive unplugged. A folder without files is not listed.
- `/assets`, `/asset-ids` and `uva list-assets --folder` take `folder`, which keeps the files in that folder and below it. `projects._under` became the public `projects.under`.

**Saved filters (UVA).**
- Migration 0021 adds the table `saved_filters (id, project_id, name, filter JSON, created_at)`, with a unique name per project.
- The filter is `AssetFilterSpec`: the fields of `/assets`, namely `kind`, `status`, `missing`, `duplicates`, `q`, `tag`, `place`, `folder` and `sort`. Only the fields that differ from the defaults are stored.
- Endpoints:
  - `GET /projects/{project}/filters` lists the filters by name.
  - `POST /projects/{project}/filters` saves a filter. A name that already exists (in any case) replaces that filter, and spaces in names are trimmed.
  - `DELETE /projects/{project}/filters/{id}` deletes one.
- Deleting a project deletes its saved filters.
- The agent gets no new tool (D3): saved filters help the user browse, and the agent already filters by tag and place.

**UI.**
- When the project has more than one folder to choose from, Library shows a "Folders" tree on wide screens, beside the grid in its own column.
  - The tree has "All folders" and each folder indented under its parent, with file counts. It is kept in the URL (`?folder=`).
  - It is shown only for "This project". Switching to another source drops the chosen folder.
- A "Saved" row under the filters:
  - each saved filter is a chip that applies it, with × to delete it;
  - the chip of the filter in use is highlighted;
  - "Save this filter" appears while the filter is not empty and not saved yet, and asks for a name.

## Changes by repository

**universal-video-analyzer**
- `models/project.py`: `SavedFilter`. Migration `0021_saved_filters`.
- `catalog/projects.py`: `under`, `subfolders`, `list_filters`, `save_filter`, `delete_filter`.
- `catalog/removal.py`: deletes the filters of a deleted project.
- `catalog/queries.py`: the `folder` filter.
- `catalog/schemas.py`: `Subfolder`, `AssetFilterSpec`, `SavedFilterRequest`, `SavedFilter`.
- `api/app.py`: the endpoints, and `folder` on `/assets` and `/asset-ids`.
- `main.py`: `list-assets --folder`.
- Tests: `tests/test_folders_filters.py` (4 tests).
- README, `docs/openapi.json`, `docs/cli-reference.md`.

**video-production-studio**
- `api/queries.ts`: `folder` in the filter, `useSubfolders`, `useSavedFilters`, `useSavedFilterChange`. `api/client.ts`: the `Subfolder` type.
- `pages/library/FolderTree.tsx` and `SavedFilters.tsx` (both new), and `LibraryPage.tsx` (layout and `?folder=`).
- `components/project/SourceSwitch.tsx`: switching the source drops the chosen folder.
- Tests: `pages/library/FoldersAndFilters.test.tsx` (2 tests). The mock server answers `/subfolders` and `/filters`.
- README.

## Verification

- UVA: 564 passed.
- UI: lint, typecheck, 79 tests and the build pass.
- Dev library migrated to 0021 (with a backup), and `uva serve` restarted.
- Live: `subfolders` of "Samples" and "Test trip" each return one folder (4 and 20 files). The dev folders have no subfolders, so the tree is hidden there. A filter saved in "Samples" came back with all its fields, and deleting it returned 204.
- The UI was checked by tests only, not by hand in the browser.

## Known issues and next steps

- The tree lists every folder with files. A deep tree of hundreds of folders would be long, because it does not collapse.
- Saved filters belong to a project and keep the folder as an absolute path. A filter for a folder the project later loses finds nothing.
- Phase 9 is complete. Next is phase 10, the series opening (vision D17).
