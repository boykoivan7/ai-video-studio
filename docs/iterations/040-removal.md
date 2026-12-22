# 040 — Removing projects and folders (phase 8, iteration 5)

- **Date:** 2026-12-22
- **Goal:** Removing a project or one of its folders removes the files no project needs from the library, after one confirmation, keeping files another project or an episode uses and never touching the originals (D14 as refined in 039).

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | iteration-040-removal (from 039) | c9fd151 → b504e0e | 536 passed (was 532) |
| video-production-studio | iteration-040-removal (from 039) | 5a9f79d → 7b1bef4 | UI 68 passed (was 66); server 62 passed (was 60) |
| AI Video Studio (workspace) | iteration-040-removal (from 039) | 9029990 → this commit | — |

## Summary

UVA had no deletion at all. `catalog/removal.py` plans and carries out a removal:
- **Folders removed:** the one given, or all of the project's.
- **Sources dropped:** those no remaining project folder overlaps (either holds the other).
- **Files that leave:** those in the removed folders, those added to a deleted project by hand, and those of dropped sources; minus files another project still bounds, files a kept source scans, and files in `keep`.
- **What is deleted for them:** transcript segments (the FTS index follows through its triggers), transcriptions and the transcript files the library wrote, ratings, comparisons, shots, derivatives and the cache folder, project links, source links, jobs (with `after_job_id` references cleared) and the asset rows (`duplicate_of_id` references cleared). Originals stay.

The studio knows what episodes use, so removal goes through it: it passes UVA every asset any saved plan version or collection uses (except those of the project being deleted), and moves a deleted project's episodes, collections and record to `data/episodes/_trash/<time>-<project>/`. The Folders page asks once, after a preview in words.

## Changes by repository

**universal-video-analyzer**
- `catalog/removal.py` (new): `preview`, `remove`, `forget_assets`.
- API: `POST /projects/{project}/removal` (`folder`, `keep`, `dry_run`) → `RemovalReport` (`files`, `kept`, `sources`, `folders`, `done`). Removed `DELETE /projects/{project}` and `DELETE /projects/{project}/folders`, and `projects.delete_project` / `remove_folder`, so nothing can remove bounds without cleaning up.
- CLI: `uva projects remove-folder` and `delete` show the numbers and ask (`--yes` skips); they warn that episodes' plans are not checked there.
- README, `docs/openapi.json`, `docs/cli-reference.md`.
- Tests (4 + lifecycle): a removed folder's file leaves (search, cache, source) while its original stays; files another project bounds or `keep` lists stay; unknown folder; the CLI asks.

**video-production-studio**
- `server/`: `episodes.used_assets()`, `selects.selected_assets()`, `projects.remove()` with the trash, `uva.remove_from_project()`; `POST /api/v1/projects/{project}/removal` → `RemovalReport` (also `episodes`, `collections`). Tests: what is kept, the trash.
- UI: `components/project/RemoveControl` (preview, then one confirm; says how many files leave and stay, and for a project that its episodes and collections go to the trash); Folders page: "Remove folder" per folder, "Delete project" at the bottom (then back to Projects); `useProjectRemoval` replaces `useRemoveProjectFolder`. Tests: folder removal with the preview text and the confirmed request; project deletion.
- READMEs.

## Contract changes (API, schemas)

- UVA: `RemovalRequest`, `RemovalReport`, the removal endpoint; two DELETE endpoints removed.
- Studio: `RemoveRequest`, `RemovalReport`, the removal endpoint.

## Verification

- UVA 536, server 62, UI 68 with lint, typecheck and build.
- On copies of the dev library and the real studio data (UVA on 8775 with an empty scratch cache and transcript folder, so nothing real could be deleted; Studio on 8776):
  - deleting "Tokyo teaser" kept its 6 files (they lie in "Test trip"'s folder) and moved its 2 episodes and project record to the trash;
  - deleting "Samples" dropped its source but kept its 4 files (the "Resolve check 018" plan and other projects use them);
  - the preview of removing "Test trip"'s folder: 8 files leave, 12 stay.
- On a copy, `uva projects remove-folder "Test trip" …` (no studio keep list) forgot 11 files. Afterwards `PRAGMA foreign_key_check` was clean, `transcript_segments` and its FTS table both had 23 rows, search worked, and all 20 originals were on disk.
- Nothing was removed from the real dev library or studio data.

## Known issues and next steps

- The studio's trash is not emptied or restorable from the UI; restoring means moving the folders back by hand.
- Removing through the CLI does not know the studio's plans.
- A long removal (thousands of files) runs in one request; fine for the expected ~1,000 files per project.
- Next: 041, reference episodes of a series for the agent and an agent run through a project.
