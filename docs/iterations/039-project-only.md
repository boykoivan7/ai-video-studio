# 039 — All work in projects (phase 8, iteration 4)

- **Date:** 2026-12-22
- **Goal:** After the user's review of 038, remove the separate "whole library" place: everything is done in a project, a project's folders are its sources, and files from the series' footage or the whole library are added from inside the project with one click.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-039-project-only (from 038) | 668a519 → 5a9f79d | UI 66 passed; server 60 passed |
| universal-video-analyzer | iteration-039-project-only (from 038) | 35e48ff → c9fd151 | 532 passed (was 528) |
| AI Video Studio (workspace) | iteration-039-project-only (from 038) | 65e8f7e → this commit | — |

## Summary

The iteration started with the user: the servers were restarted with the 036–038 code (they had been started before 036), the real studio data was backed up (`server/data/episodes-backup-20261222-before-projects`, ignored by git) and migrated with `studio migrate-projects` (series "Японія" and five standalone episodes into six projects; the second run found nothing). The user checked the 038 UI: projects, a narrowed library and search, Studio and Folders worked. Two problems: adding a file to a project (one file page at a time, choosing the project) was awkward, and the whole library's Studio, Sources and Processing made no sense.

Decisions with the user (D14 refined in `vision.md`):
- All work happens in a project; outside one there are only the projects and their series.
- Travel episodes from different countries are different projects in one series; the series gives the style, earlier episodes and their footage.
- A project's folders are its sources. A source no project needs is not kept; removing it is iteration 040, with one confirmation and exceptions for files another project needs.

## Changes by repository

**universal-video-analyzer**
- `catalog/projects.py`: adding a folder that no source covers (and that exists) adds it as a source and queues a scan; a folder inside a source is not scanned again. `Project.folder_status` (per folder: covering source, drive connected, files, scan queued or running, last scan). `asset_ids_of()`.
- API: `GET /projects/{project}/asset-ids`; `project` on `/comparisons/next`, `/comparisons/ranking`, `/shots`, `/jobs/retry-failed`; `JobSummary.others_waiting` (queued or running jobs of other files and scans, with a project).
- `catalog/taste.py`: `next_pair` and `ranking` take the asset IDs. `jobs/service.retry_failed_jobs(asset_ids=)`.
- Tests (4): a new folder becomes a scanned source, a folder inside a source is not scanned, asset IDs, retry and other work, Taste in a project.

**video-production-studio (UI)**
- Routes: `/projects`, `/series/:id`, and everything else under `/p/:project` (library, asset, search, studio with collections and episodes, taste, processing, folders). Removed the root library pages, the Studio root page (series moved to Projects as `SeriesSection`) and the Sources pages.
- Sidebar: the project switcher ("Choose a project…" outside one); a project's sections are Library, Search, Studio, Taste, Processing, Folders.
- `components/project/SourceSwitch`: Library looks at "This project / Series footage / Whole library" (series only when the project is in one), Search at "This project / Whole library"; kept in the URL (`from=`). `AddToProject`: "+ Add" or "✓ In project" from `useProjectAssetIds`. Library cards, transcript results and moments show it in the whole library; `SeriesFootage` lists what the series' episodes used, paged, with adding.
- Asset page: "Add to <project>", or "In this project's folders" / "Added by hand" with removal, and "Also in …".
- Folders: each folder's drive, files, scan state, Rescan; adding a folder no longer asks about sources; the project polls while a folder is scanned.
- Processing: retry failed for the project; a note on other work in the shared queue. Taste pages ask for the project's pairs, ranking and shots.
- `api/queries.ts`: `useProjectAssetIds`, `useSeriesUsedClips`; Taste and retry hooks take the project; `useSources`, `useAddSource` removed.
- Tests: `Projects.test.tsx` rewritten (11); the other page tests open pages inside a project.

**video-production-studio (`server/`)**
- `ProjectSummary.folder_status` passed through from UVA.

**workspace**
- `docs/vision.md`: D14 refined; phase 8 items for 040 (removal) and 041 (reference episodes, agent run).

## Contract changes (API, schemas)

- UVA: `FolderStatus`, `Project.folder_status`, `JobSummary.others_waiting`, `/projects/{project}/asset-ids`, and the `project` parameters above.
- Studio: `FolderStatus`, `ProjectSummary.folder_status`.

## Verification

- UI `lint`, `typecheck`, `test` (66), `build`; server 60; UVA 532.
- Live, against the restarted servers (dev library, real studio data): `/projects/056bb8d6` reports "Test trip"'s folder as online with 20 files and its last scan; `/jobs/summary?project=` counts only its jobs; the UI page `/p/056bb8d6/library` answers. The user has not looked at the 039 UI yet.

## Known issues and next steps

- Series footage is a list of the moments the episodes used, not searchable; Search looks at the project or the whole library.
- Transcript results in the whole library show "+ Add" instead of "Save select" (selects belong to the project's files).
- Projects made by the migration have no folders, only the files their plans used.
- Next: 040, removing a project or folder and its files from the library; 041, reference episodes and an agent run.
