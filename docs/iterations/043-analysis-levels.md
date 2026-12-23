# 043 — Quick and full analysis (phase 9, iteration 1)

- **Date:** 2026-12-23
- **Goal:** Decision D18. Every file gets a quick analysis. Full analysis (transcription, descriptions, summaries) runs only after a project's "Analyze fully", also for files that join the project later, with job priority and progress in Folders.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | iteration-043-analysis-levels (from `iteration-042-whisper-medium`) | 788b035 → 7194d58 | 544 passed (was 537) |
| video-production-studio | iteration-043-analysis-levels (from `iteration-041-references`) | 1708916 → 16811aa | UI 70 (was 69), server 64 |
| AI Video Studio (workspace) | iteration-043-analysis-levels (from `iteration-042-whisper-medium`) | 15d9474 → this commit | — |

Phase 8 is still not merged into `main`. The user chose to keep chaining branches.

## Summary

**Stage times.** Measured on the existing dev clips, as the user asked, not on real-length footage. Seconds of work per second of video, newest completed job per file, 22 videos, 251 s, M1 8 GB, Whisper medium:

| Quick | s/s | Full | s/s |
|---|---|---|---|
| metadata | 0.01 | describe | 0.95 |
| proxy | 0.13 | transcription | 0.31 |
| audio | 0.01 | summary | 0.08 |
| thumbnails | 0.03 | | |
| shots (with picture vectors) | 0.44 | | |
| **total** | **≈0.6** | **total** | **≈1.3** |

The description time grows with the number of shots, not with the length of the video. Long, calm takes will cost less per second than these short clips. Quick analysis of ~1,000 files of about 30 s each takes roughly 5 hours. Full analysis of the same takes about 11 hours more.

**Pipeline.**
- `enqueue_pipeline` queues only the quick stages: metadata, proxy, audio, thumbnails and shots. Shots also compute the picture vectors, so search by look works right away.
- The full stages are queued only when the file belongs to a project in full mode, or when `UVA_FULL_ANALYSIS=true` (a library without projects; the tests of the full pipeline use it).
- `queue_full_analysis(asset, priority)` queues each full stage the file never had, after its input. Stages that ran before, even failed or cancelled ones, are not queued again. It also raises the file's pending jobs to the priority, so that project's quick stages go first too.

**Projects.**
- Migration 0018 adds `projects.analysis` (`quick` or `full`) and `analysis_priority`.
- `analyze_fully` sets the project to full mode and gives it the highest priority yet. The project analyzed fully most recently goes first, and pressing the button again moves a project back to the front.
- Files that join a full-mode project later are analyzed fully too:
  - scanned into its folders: the scanner's `enqueue_pipeline` finds the project;
  - added by hand;
  - already in a folder added to the project.
- `Project.analysis` reports `{mode, quick, full, failed}`: how many files finished their quick stages and their full stages, and how many have a failed stage. Each is computed from the newest job per file and stage.
- The analysis is available as the API endpoint `POST /projects/{project}/analyze-fully` and the CLI command `uva projects analyze-fully`. `uva projects list` and `show` show the progress.
- The agent has no tool to start full analysis: D18 leaves that to the user.

**Agent.** `library_overview` prints "fully analyzed N" for each project. When a project has files that are not fully analyzed yet, it adds that search by what was said misses them and that the agent should find them by look (`find_moments`).

**Studio and UI.**
- The studio's `ProjectSummary` passes UVA's `analysis` through.
- Folders has a new "Analysis" section:
  - a badge for quick or full mode;
  - "Quick: n of m files: previews, shots, search by look" and "Full: n of m files: speech, shot descriptions, summaries";
  - the number of failed files, with a link to Processing;
  - the "Analyze fully" button, which becomes "Move to the front" once the project is in full mode.
- The page polls while files still wait for the analysis of their mode.

## Changes by repository

**universal-video-analyzer**
- `jobs/pipeline.py`:
  - `quick_stages`, `full_stages`, `full_priority`, `queue_full_analysis`;
  - `enqueue_pipeline(full=)`, with the quick stages at the project's priority.
- `config.py`: `UVA_FULL_ANALYSIS` (default false). `UVA_AUTO_TRANSCRIBE` now means that full analysis includes transcription.
- `models/project.py` and migration `0018_analysis_levels`.
- `catalog/projects.py`: `analyze_fully` and `_analysis`. `add_asset` and `add_folder` queue full analysis for full-mode projects.
- `catalog/schemas.py`: `ProjectAnalysis` and `Project.analysis`.
- `api/app.py`: `POST /projects/{project}/analyze-fully`.
- `cli/projects.py`: `analyze-fully`, and an Analysis column and line.
- `mcp_server.py`: `library_overview`.
- Tests: new `tests/test_analysis_levels.py` (7 tests). The full-pipeline tests now set `full_analysis`. The scanner test checks that only the quick stages are queued.
- README (quick and full analysis, measurements, options), `.env.example`, `docs/openapi.json`, `docs/cli-reference.md`.

**video-production-studio**
- `server/studio/uva.py` and `projects.py`: `analysis` in `UvaProject` and `ProjectSummary`. Regenerated `server/docs/openapi.json`.
- UI:
  - `src/api/queries.ts`: `useAnalyzeProjectFully`, `analyzing()`, and polling in `useProject`;
  - `ProjectFoldersPage.tsx`: the `AnalysisSection`;
  - regenerated types, fixture and test;
  - README.

## Verification

- UVA: `python -m pytest -q`, 544 passed.
- Studio server: 64 passed.
- UI: lint, typecheck, 70 tests and the build pass.
- Dev library: migrated (`uva init-db`, with a backup). Every project reports quick and full analysis done for all its files, because they were analyzed fully before.
- End to end on a scratch database, with the real worker, Whisper medium and Qwen2.5-VL:
  1. The projects Japan and Peru each got one dev clip (19 s and 28 s). Scanning queued only quick stages: 12 jobs, with no transcription or description.
  2. "Analyze fully" was pressed for Peru, then for Japan, and the worker ran with one thread. Japan (priority 2) ran describe, transcription and summary first; Peru (priority 1) came after. Both projects showed full 1 of 1, and llama-server stopped afterwards.
  3. A new clip copied into Japan's folder and rescanned got all 8 stages at priority 2.
- `studio serve` returns `analysis` for each project through the UI's API.

## Known issues and next steps

- The measurements come from ~10–30 s clips. Real takes of minutes will change the share of shots and descriptions; re-measure on the first real country.
- A project's progress is computed on every `GET /projects` (one window query per project). At about 20 projects of ~1,000 files that should still be fine, but it has not been measured.
- A file moved by a rescan into a full-mode project's folder is not queued for full analysis. Pressing "Move to the front" queues it.
- There is no way back from full to quick mode. Cancelling jobs on Processing stops the work.
- Phase 10's opening project starts in full mode: it only needs `analyze_fully` when it is created.
- Next: 044, selection, tags and series material.
