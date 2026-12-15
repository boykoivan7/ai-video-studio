# 007 — Assets and unified jobs (phase 3, part 1)

- **Date:** 2026-12-13

## Repositories
| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | `feature/phase-3-service` | `15e2c0e` (merge of PR #5 into `main`, the end of iteration 006) → `b4b6c1b`. Code changes are in `a8e5529`, `a5280ad` and `b4b6c1b`; this file is added in a later commit. | 354 passed (was 337) |

Only UVA existed at this point; file paths below are relative to `universal-video-analyzer/`.

## Summary

The first part of phase 3 (service foundation):
- **videos became assets** of kind video, audio or image, with provenance;
- **processing state moved into one `jobs` table** with a shared lifecycle;
- **audio and image files are scanned and analyzed**.

This is the base the worker, cache and API (iterations 008–009) build on.

## Changes

### Rename videos → assets (`a8e5529`)
- `models/video.py` became `models/asset.py` (`Asset`, `AssetScanRoot`, `asset_is_missing`), and `analysis/video_analyzer.py` became `asset_analyzer.py`.
- Identifiers were renamed with a tokenize-based script, so strings and comments were left alone and reviewed by hand. The system `python3` is 3.9, where tokenize does not look inside f-strings, so names in f-string expressions were fixed separately.
- Migration `0005` renames:
  - the tables `videos` → `assets` and `video_scan_roots` → `asset_scan_roots`;
  - the column `video_id` → `asset_id` (plain `ALTER ... RENAME COLUMN`, because batch mode would recreate `transcript_segments` and drop its FTS triggers);
  - indexes and constraints (`DROP INDEX IF EXISTS`, because databases upgraded from before Alembic lack some indexes).

  SQLite rewrites foreign keys in other tables automatically.
- CLI: `list-assets` and `show-asset`; `list-videos` and `show-video` remain as hidden aliases.
- The transcript JSON keeps the key `"video_id"` for compatibility.

### Unified jobs (`a5280ad`)
- **`Job`** (`models/job.py`) has these fields:
  - `type`, `asset_id` (nullable), `status` (pending, running, completed, failed, cancelled), `params` (JSON);
  - `after_job_id` (a prerequisite job), `priority`, `progress`, `attempts`, `error_message`, `owner`;
  - `created_at`, `started_at`, `heartbeat_at`, `finished_at`.
- **`jobs/service.py`** holds the shared lifecycle:
  - `enqueue_job` and `claim_job` (atomic, respects `after_job_id`), plus `update_job_progress`, which also records a heartbeat;
  - `complete_job`, which **rolls back pending results if ownership was lost**;
  - `fail_job`, `release_job` (the interrupted attempt does not count), `cancel_job`, `retry_job`, `retry_failed_jobs` and `recover_stale_jobs` (judged by the heartbeat, not the start time);
  - the subqueries `latest_job` and `latest_job_status`, which use an alias so they do not auto-correlate with an outer query on `jobs`.
- **`jobs/types.py`** defines `METADATA_JOB` and `TRANSCRIPTION_JOB`.
- **Metadata analysis** runs as `metadata` jobs (`run_metadata_job`). The scanner enqueues one for new and changed files; moved files keep theirs, and changed files get a new job while the old one stays as history.
- **Transcriptions** keep their settings and results; their lifecycle is the job in `transcriptions.job_id`. The public service functions are unchanged, and `retry_transcription` checks the status **before** clearing results.
- **Migration `0006`:**
  - creates `jobs`;
  - moves statuses into it (`analyzed` → completed, `error` → failed, `processing` → pending; transcriptions keep status, progress, error and times);
  - drops the old status columns and adds `assets.kind`, `source` and `source_details`.

  Downgrade raises `NotImplementedError`, so restore the backup that `init-db` creates.
- **CLI:**
  - statuses are now job statuses (`running`/`failed` instead of `processing`/`error`);
  - `list-assets` shows kind and metadata status and accepts `--kind`;
  - `list-transcriptions` accepts `--asset`;
  - `show-transcription` shows the job, its attempts and its error;
  - `stats` counts by kind and metadata status.
- Bugs found by tests and fixed before the commit:
  - the latest-job subquery lost its FROM clause through auto-correlation;
  - `stats` counted one row because its subquery had no FROM.

### Audio and images (`b4b6c1b`)
- The scanner maps extensions to kinds:
  - video: mov, mp4, m4v, avi, mkv, mts, m2ts, webm, mpg/mpeg, 3gp;
  - audio: wav, mp3, m4a, aac, flac, ogg, opus, aif/aiff;
  - image: jpg/jpeg, png, heic/heif, tif/tiff, webp.

  Camera RAW is excluded because FFmpeg cannot decode it.
- `extract_metadata(path, kind)`:
  - images get no duration or frame rate (FFprobe reports 0.04 s at 25 fps);
  - cover art (`attached_pic`) is not treated as a video stream;
  - **tiled iPhone HEIC** photos take their size and rotation from the tile-grid stream group. Every tile stream reports 512×512; a real photo is 4032×3024 with rotation 270;
  - a rotation of 0 is kept.
- Images cannot be transcribed.

## Database schema

Migrations `0005` (rename) and `0006` (jobs, kind, source) are described above.

## Behavior changes

- Status names changed: metadata `analyzed` is now `completed`, `error` is now `failed`; transcription `processing` is now `running` and `error` is now `failed`. `--status` filters use the new names.
- The scanner imports audio and image files, so existing scan roots may grow on the next scan.

## Upgrade notes

`uva init-db` (backup, then migrations 0005 and 0006). The migration was checked on a copy of the real catalog: all 17 assets got a completed metadata job.

## Verification

- `pytest`: 354 passed. New files are `test_jobs.py` (20 lifecycle tests) and `factories.py` (shared helpers). Tests rewritten for jobs: `test_transcription.py`, `test_asset_analyzer.py`, the scanner, the pipeline and the CLI. New: a migration test that moves statuses into jobs, extractor tests for kinds, tiles and cover art, and a test that detects kinds.
- Migration `0006` on a synthetic 0005 database with every status: mapping correct, FTS triggers intact, foreign keys and integrity clean, `alembic check` clean.
- End-to-end on a copy of the real catalog: migrate with backup → list → scan and analyze a new file → real transcription → cancel rejected for a completed job. Then a mixed folder (video, wav, mp3 with cover, m4a, jpg, png, HEIC, a real iPhone HEIC) was scanned and analyzed with correct kinds and sizes.

## Known issues and next steps

- Capture dates of photos (EXIF) are not read yet; FFprobe does not expose them.
- The README still describes the old status names; it is updated at the end of phase 3.
- Next (008): background worker with per-drive scheduling, the processing pipeline, the SSD cache with proxies, thumbnails and waveforms, inbox folders, and offline-drive status.
