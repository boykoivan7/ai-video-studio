# 001 — Stabilize the core

- **Date:** 2026-12-11

## Repositories
| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | `feature/stabilize-core` | `c8cbf28` (`init`, original code) → `2623ac1` (`stabilize the core`), plus a follow-up commit adding `CLAUDE.md` | 183 passed (was 134), coverage 89% |

Only UVA existed at this point; file paths below are relative to `universal-video-analyzer/`.

## Summary

Fixed bugs found during the initial review, introduced Alembic migrations with stricter schema constraints, made transcription jobs use the model they were created with, added CLI commands for browsing the catalog, and reworked how the scanner handles duplicates, moves and missing files.

## Changes by area

### Configuration — `config.py`
- Relative paths are resolved against `PROJECT_ROOT`, not the current directory. This applies to `database_url` (SQLite only), `whisper_models_dir`, `whisper_model_path` and `transcription_output_dir`. Previously `sqlite:///./data/analyzer.db` created a new database in whatever directory `uva` was started from.
- New settings: `ffmpeg_path`, `ffprobe_path`, `ffprobe_timeout` (30), `ffmpeg_timeout` (3600), `whisper_models_dir`, `whisper_timeout` (21600).
- Validation: `whisper_threads >= 1`, timeouts `> 0`, `log_level` must be a standard level and is normalized to upper case.

### Database connection — `database/connection.py`
- `create_app_engine(url)` builds the engine. For SQLite it creates the parent directory and sets `PRAGMA foreign_keys=ON`, `busy_timeout=5000` and `journal_mode=WAL` on every connection. Foreign keys were not enforced before.
- `check_same_thread` is passed only to SQLite, so other backends no longer break.

### Migrations — `database/init_db.py`, `database/migrations/`, `alembic.ini`
- The ad-hoc `ALTER TABLE` code in `init_database()` was replaced by Alembic.
- `0001_baseline` is **idempotent**. It creates missing tables, adds missing columns to old `videos` tables, and runs the old legacy backfills (moving the `missing` status into `video_scan_roots`). This lets it upgrade databases that predate Alembic and have no `alembic_version` table.
- `0002_stabilize_core` contains the schema changes listed below and uses batch mode because of SQLite.
- `init_database()` turns off `PRAGMA foreign_keys` on its own connection during migration, because batch mode recreates tables that other tables reference. It turns the pragma back on afterwards.
- `get_schema_state()` returns `current`, `outdated` or `uninitialized`.
- `alembic.ini` exists only for `alembic revision --autogenerate`. Migrations are applied with `uva init-db`.

### External tools — `process.py` (new)
- `run_command(command, timeout=...)` wraps `subprocess.run`.
- On failure it raises `ExternalCommandError`, a subclass of `CalledProcessError`, whose message includes the last 1000 characters of stderr. Previously `error_message` contained only "returned non-zero exit status 1".
- A missing executable raises `FileNotFoundError("Executable not found: ...")`.
- `metadata/extractor.py`, `transcription/audio.py` and `transcription/whisper_runner.py` now use it. `extract_audio` and `run_whisper` accept `timeout`, and `extract_audio` also accepts `ffmpeg_path`.

### Scanner — `ingestion/scanner.py`
- Hidden files and folders (names starting with `.`, which covers macOS `._*` AppleDouble files, `.Trashes` and `.Spotlight-V100`) and `$RECYCLE.BIN` / `System Volume Information` are skipped.
- Scan errors are written to `scan_status` / `scan_error_message` and no longer to the analysis `status` / `error_message`. Previously every rescan recomputed the checksum of videos with failed ffprobe analysis and reset them to `pending`.
- **Duplicates are registered** as separate `Video` rows with `duplicate_of_id` pointing to the first video with the same checksum. They are counted in `stats["duplicates"]`, not in `imported`. Previously they were only counted and never stored.
- **Moves:** `_is_safe_move` no longer requires the new root to lie inside the old root, so moves between roots are detected. A move still requires the old file to be gone while the old root is accessible. If the root is unavailable (e.g. an unmounted drive), the file is registered as a duplicate. On a move, associations with roots that do not contain the new path are deleted.
- An existing file whose content changed gets `status = pending`, and its `duplicate_of_id` is recalculated. If it was an original, the oldest of its duplicates becomes the new original (`_reassign_duplicates`).
- If only `scan_status` was `error` and the content did not change, the analysis status is kept.

### Analysis — `analysis/video_analyzer.py`
- Videos missing from **every** scan root are skipped and stay in their current status. A new `skipped_missing` key appears in the returned stats.
- `models/scan.py:video_is_missing()` is a reusable SQL condition (the video has associations and all of them are `is_missing`).

### Transcription
- `transcription/whisper_models.py` (new) contains `resolve_model(name_or_path)`, `list_available_models()` and `model_name_from_path()`. A name such as `medium` maps to `whisper_models_dir/ggml-medium.bin`, and anything containing `/` or ending in `.bin` is used as a path.
- `pipeline.py`:
  - Uses the job's `model_path`. For older jobs without it, the path is resolved from `model_name`. **Previously the pipeline always used the configured default model**, regardless of the model stored with the job.
  - `_run_transcription(video_path, language, model_path)` now returns only the parsed data.
  - `_get_engine_version()` is cached and returns `None` on failure instead of failing a finished transcription.
  - The output JSON `model.name` is the job's `model_name`.
  - `parameters` = `{engine, engine_version, model_path, language, threads}` is stored on both success and failure.
- `service.py`: `create_transcription(..., model_path=None)`; `complete_transcription` / `fail_transcription` accept `parameters`; `retry_failed_transcriptions` resets `parameters`. A new `find_videos_to_transcribe(model_name, language_requested)` selects analyzed videos that have audio, are not duplicates, are not missing, and have no job yet for that model and language (failed jobs count as existing).
- `whisper_parser.py`: `"text": null` in a segment no longer crashes.

### Shared queries — `database/queries.py` (new)
- `find_by_id_prefix(session, Model, value)` accepts a full ID or a unique prefix of at least 4 characters. It raises `ValueError` when the ID is not found or the prefix is ambiguous.

### Diagnostics — `diagnostics.py` (new)
- `run_checks()` checks for ffmpeg, ffprobe and whisper-cli, the default model file, a writable output directory, and the database schema state.

### CLI — `main.py`
- `configure_logging()` moved from module import into the Typer callback.
- The callback refuses to run commands when the schema is not `current` and points to `uva init-db`. The exceptions are `version`, `status`, `init-db`, `doctor` and `list-models`.
- `version` reads the version from package metadata.
- See "CLI and configuration" below for new commands.

### Other
- `pyproject.toml`: added `alembic>=1.13` and `sqlalchemy>=2.0`, removed the unused `pillow`, and added package data for `migrations/script.py.mako`.
- Deleted the stray root-level `test_extractor.py`, an outdated copy of `tests/test_extractor.py`.
- `.env.example` lists all settings.
- `README.md` documents the new commands, configuration, migrations and roadmap checkboxes.
- `CLAUDE.md` holds instructions for AI assistants, and `docs/iterations/` holds this iteration log.

## Database schema

Migration `0002`:

| Table | Change |
|---|---|
| `videos` | + `scan_status` VARCHAR(20) NOT NULL DEFAULT `'ok'`, CHECK in (`ok`, `error`) |
| `videos` | + `scan_error_message` |
| `videos` | + `duplicate_of_id` FK → `videos.id` (`fk_videos_duplicate_of_id_videos`), indexed |
| `videos` | `file_size`, `bitrate` → BIGINT |
| `videos` | − `scan_root_id`, `last_seen_scan_id`, `status_before_missing`, index `ix_videos_scan_root_id` (superseded by `video_scan_roots`) |
| `videos` | CHECK `status` in (`pending`, `processing`, `analyzed`, `error`); index `(status, created_at)` |
| `transcriptions` | + `model_path`, + `parameters` (JSON) |
| `transcriptions` | CHECK `status` in (`pending`, `processing`, `completed`, `error`); index `(status, created_at)` |
| `scan_runs` | CHECK `status` in (`running`, `completed`, `failed`) |

Before adding constraints, `0002` normalizes invalid values: unknown video statuses become `pending`, unknown transcription statuses become `error`, unknown scan run statuses become `failed`, and a NULL `created_at` is set to the current time.

The models declare `Float` explicitly for `modified_at`, `duration` and `fps`, so autogenerate does not report a Float/Double difference. `alembic check` is clean on a fresh database. On older databases it reports harmless SQLite type-affinity differences (DOUBLE/TEXT).

## CLI and configuration

New commands:
- `uva doctor` checks the environment and exits with 1 if any check fails.
- `uva list-videos [--status S] [--missing] [--duplicates] [--search TEXT] [--limit N]`
- `uva show-video ID` shows metadata, scan roots (with missing flags) and transcriptions.
- `uva list-transcriptions [--status S] [--video ID] [--limit N]`
- `uva show-transcription ID`
- `uva list-models`
- `uva create-transcriptions [--language L] [--model M] [--dry-run]` creates jobs for the whole library.

Changed commands:
- `create-transcription` has a new `--model` option and accepts an ID prefix. `--language` must be `auto` or a 2–3 letter code, and `auto` is stored as NULL. The command fails if the model file does not exist.
- `analyze-pending` / `retry-failed` show a "Skipped (missing)" row.
- `stats` shows processing, missing, duplicate and scan-error counts.
- `status` shows the Whisper configuration.
- `init-db` creates or upgrades the database through migrations.

New `UVA_*` variables: `FFMPEG_PATH`, `FFPROBE_PATH`, `FFPROBE_TIMEOUT`, `FFMPEG_TIMEOUT`, `WHISPER_MODELS_DIR`, `WHISPER_TIMEOUT`.

## Behavior changes

- Duplicate files now appear in the catalog, and `list-videos` shows a "duplicate of" flag.
- Rescans no longer reset videos with failed analysis to `pending`. Use `uva retry-failed` for those.
- Moving files between scan roots keeps the same `Video` row and its analysis results.
- Commands fail with a message until `uva init-db` has been run on an outdated database.
- Transcription output JSON: `model.name` comes from the job, and `model.version` may be `null`.

## Upgrade notes

1. Back up `data/analyzer.db`.
2. `pip install -e ".[dev]"` (adds Alembic).
3. Run `uva init-db`. It upgrades pre-Alembic databases through the idempotent baseline and then `0002`.
4. Run `uva doctor`.

The working `data/analyzer.db` (17 analyzed videos) is **already migrated to `0002`**. This happened by accident during manual testing: a failed command broke an `&&` chain before the scratch-database export ran. The data was restored from a copy taken before the test run. `CLAUDE.md` now describes how to isolate manual runs.

## Verification

- `pytest`: 183 passed. New test files: `test_process.py`, `test_config.py`, `test_whisper_models.py`, `test_cli_catalog.py` (CLI against a real temporary SQLite database) and `conftest.py`, which patches the schema check and logging for CLI tests.
- Migrations were tested on a copy of the real database, on a fresh database, on a minimal legacy `videos` table, and with downgrade to `0001` followed by upgrade to `head`.
- End-to-end run with real tools on a scratch database: scan, `analyze-pending` (ffprobe stderr appears in `error_message`), and `create-transcription --model medium` + `transcribe-pending` (the medium model was used and `parameters` were stored).
- Synthetic library of 5,000 files: first scan 31 s, incremental rescan 3 s, `--verify-checksums` 17 s. 99 duplicates were registered, a renamed folder produced 100 moves, a deleted file was marked missing, and AppleDouble files and `.Trashes` were ignored.

## Known issues and next steps

- The scanner commits after every file, which makes the first scan of a large library slow. Batching commits is the obvious fix.
- Symbolic link handling is still not validated (`followlinks=False`, but file symlinks are resolved).
- Word timestamps are not clamped to segment bounds.
- Not done yet from the review: dry-run for `retry-*` / `recover-*`, a backup command, SRT/VTT export, FTS transcript search, transcription progress and cancellation.
- When the original file changes, the metadata of the old content stays on the row until it is re-analyzed (`status = pending` signals this).
