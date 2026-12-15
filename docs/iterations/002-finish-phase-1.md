# 002 — Finish Phase 1 (backups, dry runs, symlinks)

- **Date:** 2026-12-11

## Repositories
| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | `feature/stabilize-core` | `9204bd1` (end of iteration 001) → the commit that adds this file. Code changes are in `91af996..94f8609`. | 205 passed (was 183) |

Only UVA existed at this point; file paths below are relative to `universal-video-analyzer/`.

## Summary

Closed the remaining Phase 1 items: backup and restore, `--dry-run` for retry and recovery commands, and a decision on symbolic links. Made `medium` the default Whisper model. Investigating scanner performance showed that the "slow first scan" reported in iteration 001 was a measurement error, so no scanner change was made for it.

## Changes by area

### Scanner performance: investigated, no change
- Iteration 001 reported a 31 s first scan of 5,000 files and blamed per-file commits. Profiling showed commits account for about 1.8 s of 13 s in-process. With a warm file cache the CLI first scan takes **7 s**; the 31 s figure came from reading freshly generated files from a cold cache.
- `PRAGMA synchronous=NORMAL` was tried and gave no measurable gain, so it was reverted. Batched commits were not added, because they would complicate per-file error handling (a rollback would discard the whole batch) for little benefit.
- The scan time is dominated by reading files for checksums and by per-file ORM queries.

### Symbolic links — `ingestion/scanner.py` (`91af996`)
- File symlinks are skipped, consistent with `followlinks=False` for folders. A new `skipped_symlinks` key is added to the scan stats and shown in `uva scan`.
- Before this change, a **broken** symlink raised during `stat()` and was counted as an error. That marked the whole run `failed` and skipped missing-file detection. A symlink to a file outside the root was registered under the target path, outside the scan root.
- A scan root given as a symlink is still resolved to its real path. This was already the case and is now covered by a test.

### Backup and restore — `database/backup.py` (new), `main.py` (`e86f053`)
- `create_backup(include_transcripts=False)` copies the database with `sqlite3.Connection.backup()` into `UVA_BACKUP_DIR/<YYYYmmdd-HHMMSS>/analyzer.db`. The copy is consistent with WAL and with open connections. It is followed by `PRAGMA integrity_check`. Optionally the transcripts are archived as `transcriptions.tar.gz` (stored relative to the output directory). A `-2`, `-3` suffix avoids timestamp collisions.
- `restore_backup(folder)` checks the backup's integrity, copies it over the live database with the backup API, and extracts transcripts into the output directory using `tarfile` `filter="data"`.
- `get_sqlite_path(url)` raises `ValueError` for non-SQLite or in-memory databases.
- New setting `backup_dir` (`UVA_BACKUP_DIR`, default `data/backups`).

### Dry runs — `analysis/video_analyzer.py`, `transcription/service.py`, `main.py` (`1717cbc`)
- `recover_stale_processing`, `recover_stale_transcriptions` and `retry_failed_transcriptions` accept `dry_run=True` and return a count. The count uses the same conditions as the real update.
- New `find_failed_videos(session)` returns failed videos that are not missing. These are the videos `retry_failed_videos` would process.
- **Bug fix:** stale recovery now uses `execution_options(synchronize_session="fetch")`. The default `"auto"` evaluates the WHERE clause in Python against objects already loaded in the session. SQLite returns naive datetimes while `cutoff` is timezone-aware, so it raised `TypeError`. This did not show up in the CLI, which uses a fresh session per command, but it would break on any reused session.

### Default model — `config.py` (`e5d207d`)
- `whisper_model_path` now defaults to `data/models/ggml-medium.bin`. This was the user's decision, based on earlier tests on Ukrainian samples.
- Existing jobs keep their stored model, so only new jobs are affected.

### CLI output (`94f8609`)
- `list-backups` prints plain paths with `typer.echo`. Backup and restore messages use `soft_wrap=True`. Rich used to wrap long paths across lines, which broke copied paths and `$(uva list-backups | tail -1)`. This was found during the end-to-end check.

## Database schema

None.

## CLI and configuration

New commands:
- `uva backup [--with-transcripts]`
- `uva list-backups`
- `uva restore <folder> [--yes]` asks for confirmation and backs up the current state first.

Changed commands:
- `uva init-db [--backup/--no-backup]` backs up the database first when the schema is `outdated`. Backups are skipped for non-SQLite databases.
- `--dry-run` was added to `retry-failed` (lists videos and their errors), `retry-failed-transcriptions`, `recover-stale` and `recover-stale-transcriptions`.
- `uva scan` shows a "Skipped symlinks" row.
- `backup`, `list-backups` and `restore` run even when the schema is not current.

New variable: `UVA_BACKUP_DIR`.

## Behavior changes

- Symlinked files are no longer registered. Videos registered earlier through a symlink keep their rows. If the target is not inside any scanned root, it will never be marked missing by later scans.
- New transcription jobs use `medium` unless `--model` is given.
- `retry-failed-transcriptions` passes `dry_run=False` to the service explicitly. Tests that mock the service must expect that keyword argument.

## Upgrade notes

- No migration is needed.
- If you relied on `small` being the default, set `UVA_WHISPER_MODEL_PATH=./data/models/ggml-small.bin` or pass `--model small`.
- `data/backups/` is under `data/`, so it is gitignored.

## Verification

- `pytest`: 205 passed. New tests: `tests/test_backup.py` (WAL consistency, transcripts round trip, collisions, CLI restore with safety backup and confirmation, init-db auto-backup, unwrapped `list-backups` output), symlink tests in `test_scanner.py`, and dry-run tests in `test_transcription.py`, `test_video_analyzer.py` and `test_cli_catalog.py`.
- End-to-end run with the real CLI on a scratch database:
  - a legacy minimal `videos` table: `init-db` created a backup and migrated it;
  - scan and analyze, followed by all dry runs;
  - `backup --with-transcripts`, deleting all videos, then `restore --yes`, which brought back 6 videos and created a safety backup;
  - `restore` without confirmation aborted with exit code 1.
- Profiling of the scanner with `cProfile` on a synthetic library of 5,000 files, as described above.

## Known issues and next steps

- Old backups are never pruned. A retention option may be needed.
- Backups do not include original media, which is by design.
- Phase 1 items still open: structured logging, and a CLI help/documentation pass.
- Next planned iteration (Phase 2): SRT/VTT export from the normalized JSON, FTS5 transcript search, and transcription progress and cancellation.
- `retry-failed` (video analysis) has no `--hours` or filter options. It always retries every failed video that is not missing.
