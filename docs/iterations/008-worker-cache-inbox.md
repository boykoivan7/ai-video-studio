# 008 — Worker, pipeline, cache and inbox folders (phase 3, part 2)

- **Date:** 2026-12-13

## Repositories
| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | `feature/phase-3-service` | `bbab64c` (end of iteration 007) → code in `389103a`; this file is added in a later commit. | 385 passed (was 354) |

Only UVA existed at this point; file paths below are relative to `universal-video-analyzer/`.

## Summary

The library now processes itself. A background worker runs a pipeline of jobs for every new asset:
- metadata;
- a browser-playable proxy;
- previews (poster, filmstrip, thumbnail or waveform);
- 16 kHz audio and an automatic transcription.

Generated files go into an SSD cache, so assets stay browsable when their drive is unplugged. Watched inbox folders import new files automatically.

## Changes

### Pipeline — `jobs/pipeline.py`, `jobs/types.py`
- New job types: `scan`, `proxy`, `audio`, `thumbnails` (next to `metadata` and `transcription`).
- `enqueue_pipeline(session, asset)` queues the stages with `after_job_id` dependencies:
  - video: metadata → proxy → thumbnails (poster and filmstrip from the proxy); metadata → audio → transcription;
  - audio: metadata → proxy; metadata → audio → waveform and transcription;
  - image: metadata → thumbnails.
- Only `scan`, `metadata`, `proxy`, `audio` and image thumbnails read originals (`SOURCE_READING_TYPES`); all later stages use the cache.
- Automatic transcription (`UVA_AUTO_TRANSCRIBE`, default on) uses the default model and language, and never runs for duplicates. An audio job on an asset without audio cancels the waiting transcription with the reason "The asset has no audio."
- The scanner calls `enqueue_pipeline` for new and changed assets; assets imported from a watched source get `source = "inbox"`.

### Runner and handlers — `jobs/runner.py`, `jobs/handlers.py`
- `execute_job(session, job_id, owner, handlers=..., stop_event=...)` gives every job one lifecycle. It returns `completed`, `failed`, `cancelled` (`JobCancelled`, raised when progress finds the job no longer owned) or `released` (`CommandStopped`, `KeyboardInterrupt`, or any error after the stop event, because a Ctrl+C also kills child processes and they exit with an error).
- `JobContext.progress()` throttles database writes: it writes when the percentage changes or every 15 s as a heartbeat.
- The transcription handler calls `process_transcription(..., owner_id, stop_event)`, which finishes the job itself, and reports the outcome through `JobDone(outcome)`.

### Worker — `jobs/worker.py`, `uva worker`
- A thread pool (`UVA_WORKER_THREADS`, default 3) that claims jobs by priority and age, subject to:
  - at most `UVA_WORKER_READS_PER_DRIVE` (default 1) original-reading jobs per physical drive (`st_dev`);
  - one transcription at a time;
  - jobs whose original is unavailable wait instead of failing.
- On start it recovers jobs without a heartbeat for `UVA_JOB_STALE_MINUTES` (10). It sends heartbeats for running jobs every 30 s and queues scans of online watched sources every `UVA_WATCH_INTERVAL_SECONDS` (60).
- Stopping sets the stop event: `run_streaming_command(stop_event=...)` kills the child process, and running jobs return to the queue with their attempt not counted.
- `--once` exits when nothing can run; `--type` limits the job types.

### Cache — `media/cache.py`, `media/derive.py`, `models/derivative.py`
- `UVA_CACHE_DIR` (default `data/cache`) has the layout `<id[:2]>/<id>/`:
  - `proxy.mp4`: H.264 with `h264_videotoolbox` when available, otherwise libx264; at most `UVA_PROXY_HEIGHT` (540) pixels high, upright, AAC audio, faststart;
  - `proxy.m4a`: AAC audio proxy;
  - `poster.jpg`, `filmstrip.jpg` (10 frames);
  - `thumbnail.jpg`: up to 800 px wide; tiled HEIC is assembled with `-filter_complex [0:g:0]`, which also rotates it upright;
  - `waveform.png`;
  - `audio.wav`: 16 kHz mono.
- FFmpeg writes to a temporary file that replaces the target only on success, and reports progress through `-progress pipe:2`.
- The `derivatives` table (migration `0007`) stores the role, the path relative to the cache, the size and the **source checksum**. `derivative_file()` ignores a derivative whose checksum no longer matches the asset.
- Transcription uses the cached audio when the preset is `none` and the track is 0 (`TranscriptionOptions.cached_audio`), so the original is not read again.

### Sources — `ingestion/sources.py`, `uva sources`
- New `scan_roots` columns: `watch`, `asset_source` and `label`.
- `uva sources add PATH [--watch] [--label] [--scan/--no-scan]`, `uva sources list` (drive online/offline, asset and missing counts, last scan) and `uva sources scan ID|PATH` (queued for the worker; a scan already waiting is not queued again).
- `scan_directory(min_age_seconds=...)` skips files modified more recently than `UVA_INBOX_SETTLE_SECONDS` (30) in watched sources. A known file that is being rewritten keeps its association, so it is not marked missing.
- `availability(session, asset)`:
  - `online`;
  - `offline`: none of its sources is reachable;
  - `missing`: a source is reachable but the file is gone.

  `list-assets` flags offline assets, and `show-asset` shows the availability, cached files and all jobs of the asset.

### Jobs CLI — `cli/jobs.py`
- `uva jobs list|summary|show|retry [ID|--failed --type]|cancel|recover [--minutes] [--dry-run]`.
- New package `cli/` keeps the new command groups out of `main.py`. Help for command groups no longer needs the database.

### Fixed during end-to-end runs
- **Audio without speech failed transcription.** With VAD, language detection reports nothing for music or silence, and this raised "did not report a detected language". `detect_language` now returns None, the job runs with the first expected language (`language_detection.source = "no_speech"`), produces an empty transcript, and stores no language. Whisper's default `en` for an empty result is discarded.
- `transcribe-pending` only takes transcriptions whose prerequisite is met; automatic ones wait for their audio job.

## Database schema

Migration `0007`: the `derivatives` table, plus `scan_roots.watch`, `asset_source` and `label`. The downgrade is implemented.

## Behavior changes

- `uva scan` and the worker's scans queue the full pipeline, including automatic transcription. Set `UVA_AUTO_TRANSCRIBE=false` to turn transcription off.
- `analyze-pending` still runs metadata jobs inline; all other stages need `uva worker`.
- Assets on unreachable sources show as `offline`, not `missing`.

## Verification

- `pytest`: 385 passed. New test files:
  - `test_worker.py`: dependency order, at most one reader per drive with three threads, waiting while a drive is unavailable, failure stopping dependents, stopping returning the job to the queue, watched-source scans;
  - `test_media_pipeline.py`: **real FFmpeg** on generated media, checking derivatives per kind, the proxy codec and height, a video without audio cancelling its transcription, invalidation by checksum, and the runner outcomes;
  - `test_cli_processing.py`: jobs, sources, `worker --once`, offline flags.

  Also new: scanner tests for the pipeline per kind, duplicates and recent files, and a test that `stop_event` kills a running command.
- End-to-end with real files (two iPhone videos, a tiled HEIC photo, a WAV tone, an MP3 with cover art; Whisper `small`, `UVA_EXPECTED_LANGUAGES=uk,en`):
  - `sources add` + `worker --once`: 20 jobs in 19 s; three transcriptions without speech failed and were fixed by the change above, after which all four completed;
  - transcriptions used the cached audio; the cache for this set takes 8.1 MB;
  - moving the media folder away: source `offline`, all 5 assets flagged offline, the queued scan waited; after moving it back the scan completed;
  - inbox: with the worker running, a video copied into a watched folder was imported (`source = inbox`) and fully processed in about 11 s; Ctrl+C stopped the worker cleanly.
- Proxy speed: a 43.7 s iPhone video took 4.2 s with VideoToolbox.

## Known issues and next steps

- The cache has no size limit or cleanup yet (open question in `docs/vision.md`).
- Transcriptions with a non-default audio preset or track still read the original.
- Photo capture dates (EXIF) are not read yet.
- Next (009): HTTP API v1 and `--json` output.
