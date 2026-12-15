# 011 — Workspace (phase 4, between iterations 1 and 2)

- **Date:** 2026-12-15
- **Goal:** Put UVA and the UI into one workspace folder and keep a single iteration log for both, while each stays a separate git repository.

## Repositories
| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| AI Video Studio (workspace) | main | — → initial commit | — |
| universal-video-analyzer | feature/ui-support | ce3bbaa → 9796e0e | 401 passed |
| video-production-studio | main | 76ca29b → f9ebc22 | 5 passed |

## Summary

New folder `Video AI Projects/AI Video Studio/` holds both repositories plus a small workspace repository for shared documents: the product vision, the shared `CLAUDE.md` and this iteration log. Claude Code is opened at the workspace root so one session sees both projects.

## Changes by repository

**Workspace (new repository)**
- `README.md`: what lives here and how to run both projects.
- `CLAUDE.md`: shared rules — layout, API contract flow, iteration branches, working style, environment, the scratch-database rule.
- `docs/vision.md`: moved from UVA; adds decision D10 (one workspace, separate repositories).
- `docs/iterations/`: the single log. Iterations 001–009 were moved here from UVA unchanged; UVA's `010-ui-contract.md` and the UI's `001-app-shell.md` describe the same iteration and were merged into `010-ui-contract-and-app-shell.md`. Each of 001–009 got a "Repositories" table (UVA only) in place of its Branch/Base/Head/Tests lines, so every file shows which repository changed.
- `.gitignore`: ignores the two repository folders so the workspace repository never tracks them.

**universal-video-analyzer**
- `docs/vision.md` is now a pointer to the workspace copy.
- `README.md` and `CLAUDE.md` link to the workspace vision and iteration log; `docs/iterations/` removed (moved to the workspace). `benchmarks/word_timestamps.py` points to the moved 005 log.

**video-production-studio**
- `README.md` and `CLAUDE.md` link to the workspace documents; `docs/iterations/001-app-shell.md` removed (now part of 010).

## Contract changes (API, schemas)

None.

## Behavior changes

None. Both repositories moved on disk; their code is unchanged.

## Upgrade notes

- Repositories moved from `Video AI Projects/<repo>` to `Video AI Projects/AI Video Studio/<repo>`. `whisper.cpp` stays in `Video AI Projects/`; UVA uses the Homebrew `whisper-cli` and models under its own `data/models`, so nothing depends on the old location.
- The UVA virtual environment stores absolute paths. After the move they were rewritten in place (`.venv/bin/*`, `pyvenv.cfg`, the editable-install `.pth`), keeping `.venv/patches`.
- Claude Code history is keyed by folder path. The old history was copied to the workspace key, so `/resume` works when Claude Code is opened in `AI Video Studio/`.
- From now on, an iteration that touches a repository uses a branch `iteration-NNN-slug` in that repository, and its log goes here.

## Verification

- `uva version` and the UVA test suite after the move.
- `npm test` in the UI after the move.

## Known issues and next steps

- `transcriptions.transcript_path` and derivative paths are stored as absolute paths. The local database has none under the project folder yet (it is still at migration 0003 and has no transcriptions), but a database created before a future move would need those paths rewritten.
- The local `data/analyzer.db` is at migration 0003; run `uva init-db` before using it with the API or UI.
- Branches are not pushed: UVA `feature/ui-support`, the UI repository has no remote, the workspace repository has no remote.
- Next: phase 4, iteration 2 — Sources and Processing pages in the UI.
