# 004 — Transcript search, subtitle export, progress and cancellation

- **Date:** 2026-12-12

## Repositories
| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | `feature/phase-2-transcripts` | `dcaf444` (merge of PR #2 into `main`, the end of iteration 003) → the commit that adds this file. Code changes are in `53be3e0`, `c4d77e5` and `469f6a8`. | 296 passed (was 239) |

Only UVA existed at this point; file paths below are relative to `universal-video-analyzer/`.

## Summary

First half of Phase 2: full-text transcript search, SRT/WebVTT/text export, transcription progress, cancellation, Ctrl+C handling and single-job retry. Also fixed a test-isolation bug: one test made a backup of the real `data/analyzer.db` on every test run.

## Changes by area

### Streaming external commands — `process.py`, `transcription/whisper_runner.py` (`53be3e0`)
- `run_streaming_command(command, on_stderr_line, timeout)` uses `Popen`:
  - stderr lines are passed to the callback as they arrive and the last 50 are kept for `ExternalCommandError`;
  - stdout goes to `DEVNULL`, because whisper-cli prints the whole transcript there and a full pipe would block it;
  - the timeout is enforced by a `threading.Timer` that kills the process, and then `subprocess.TimeoutExpired` is raised;
  - any exception from the callback, including `KeyboardInterrupt`, kills the process and propagates.
- `run_whisper(..., on_progress=None)` adds `--print-progress` and parses `whisper_print_progress_callback: progress =  74%` from stderr. Whisper reports progress about once per 30 s of audio (checked on real files).
- `run_whisper` no longer uses `run_command`. Its tests patch `whisper_runner.run_streaming_command`.

### Schema — migration `0003_transcript_search`
- `transcriptions.progress` (INTEGER). `ck_transcriptions_status` now allows `cancelled`.
- `transcript_segments` table: `id`, `transcription_id` FK, `video_id` FK, `segment_index`, `start_ms`, `end_ms`, `text`, with a unique `(transcription_id, segment_index)` and indexes on both FKs. Model: `TranscriptSegment` in `models/transcription.py`.
- SQLite only: `transcript_segments_fts` is an external-content FTS5 table (`tokenize='unicode61 remove_diacritics 0'`). Three triggers (`transcript_segments_ai/ad/au`) keep it in sync. unicode61 folds Cyrillic case; diacritics are kept so that й/и and ї/і stay distinct.
- `migrations/env.py` has an `include_object` filter that hides `transcript_segments_fts*` from autogenerate, because the FTS tables are created with raw SQL.
- Downgrade turns `cancelled` jobs into `error` with the message "Cancelled".
- Existing completed transcripts are **not** indexed by the migration; run `uva reindex-transcripts`.

### Service — `transcription/service.py`
- `claim_transcription` sets `progress=0`; `complete_transcription` sets `progress=100`; failures, recovery and retries clear it.
- `complete_transcription` **rolls back** pending changes and returns False if the job is no longer owned. Before, it committed anyway, which would have kept the segments of a cancelled job.
- New functions:
  - `update_progress()` returns False when the job is no longer owned, which is how cancellation is detected;
  - `release_transcription()` returns the job to `pending` (used for Ctrl+C);
  - `cancel_transcription()` works for pending or processing jobs and raises `ValueError` otherwise;
  - `retry_transcription()` works for error or cancelled jobs.
- The fields reset on retry are shared in `_RESET_VALUES`.

### Pipeline — `transcription/pipeline.py`
- `process_transcription(..., on_progress=None)` takes a callback with `(stage, percent)`. The stages are "extracting audio" (percent None) and "transcribing".
- Each percentage is stored with `update_progress`. If that fails, `TranscriptionCancelled` is raised inside the Whisper stderr callback, which kills Whisper. The job stays `cancelled`, no transcript file is saved, and the `transcription.cancelled` event is logged.
- `KeyboardInterrupt` triggers a rollback, then `release_transcription`, then the `transcription.interrupted` event, and is re-raised.
- Segments are written with `replace_transcript_segments` in the same transaction as `complete_transcription`.

### Search — `transcription/search.py` (new)
- `build_match_query()` keeps only `\w+` words and quotes each one, so user input cannot inject FTS5 syntax (`NEAR`, `OR`, `-`, `*`). The default is `"word"*` (prefix, AND); `exact=True` builds a phrase.
- `search_transcripts()` queries completed jobs only, orders by `bm25`, and highlights matches with `\x02`/`\x03` markers, which the CLI turns into Rich styling after escaping the text.
- `reindex_transcripts()` rebuilds the segments from the JSON files and counts missing files.

### Export — `transcription/export.py` (new)
- `render_transcript(transcript, "srt" | "vtt" | "txt", max_chars=84)`.
- A segment longer than `max_chars` is split using word timings when every word has its own timing. A missing `timestamp_source` counts as `word`, for transcripts written before that field existed. The split aims for **equal-length** chunks, and a chunk may end after a sentence. The first greedy version produced a lone "комфорт." subtitle on a real file.
- Each subtitle is broken into at most two lines at the space nearest its middle. `textwrap` was tried first and produced three-line subtitles.
- Every cue lasts at least 500 ms, and overlaps are trimmed.

### CLI — `main.py`
- New "Search and export" panel: `search`, `export`, `reindex-transcripts`.
- New transcription commands: `cancel-transcription`, `retry-transcription`.
- `transcribe` and `transcribe-pending` show a Rich progress bar, report cancelled jobs, and exit with code 130 on Ctrl+C. `transcribe` now accepts an ID prefix.
- `list-transcriptions` shows `processing 45%`.
- New setting `export_dir` (`UVA_EXPORT_DIR`, default `data/exports`).
- Bug found by tests: `cancel-transcription` and `retry-transcription` read `transcription.id` after the session had committed and closed (`DetachedInstanceError`). The ID is now read inside the session.

### Test isolation — `tests/conftest.py` (`c4d77e5`)
- `test_init_db_runs_without_current_schema` (iteration 002) simulated an outdated schema, so `init-db` made an automatic backup of the **real** `data/analyzer.db` on every test run. This was found when a test failed inside a git worktree, where the real database does not exist.
- A new autouse fixture, `isolated_paths`, points `database_url`, `backup_dir`, `export_dir`, `log_dir` and `transcription_output_dir` at `tmp_path` for every test.

## Database schema

Migration `0003` is described above.

## CLI and configuration

New commands: `search`, `export`, `reindex-transcripts`, `cancel-transcription`, `retry-transcription`.

New variable: `UVA_EXPORT_DIR`.

## Behavior changes

- Ctrl+C during transcription returns the job to `pending` instead of leaving it in `processing` until `recover-stale-transcriptions`.
- `transcribe-pending` reports a "Cancelled" count.
- `find_videos_to_transcribe` treats a cancelled job as existing, so `create-transcriptions` does not re-create jobs the user cancelled.

## Upgrade notes

1. Run `uva init-db` (it creates a backup and applies migration 0003).
2. Run `uva reindex-transcripts` to make existing transcripts searchable.
3. `data/backups/` contains about 21 backups made by test runs in iterations 002–003, all copies of the real catalog. They can be deleted; check whether any of them is a manual `uva backup` you want to keep.

## Verification

- `pytest`: 296 passed. New test files:
  - `test_search.py`: query safety, Cyrillic case, prefix and exact matching, filters, index updates and reindexing;
  - `test_export.py`: exact SRT, VTT and TXT output, balanced splitting, two-line limit and overlap fixes;
  - `test_cli_transcripts.py`: the CLI on a migrated database, including exit code 130 on Ctrl+C.
  Tests were also added to `test_process.py` (streaming, kill on callback error, timeout), `test_pipeline.py` (progress, indexing, cancellation stops processing, lost ownership leaves no segments, Ctrl+C releases the job) and `test_transcription.py` (cancel and retry).
- Migration: applied to a copy of the real database and to a fresh one. FTS triggers checked on insert, update and delete, followed by downgrade to 0002 and upgrade again.
- End-to-end run with real tools on a scratch database, using the 20 test videos in `~/Downloads/Test Videos`:
  - scan and analyze;
  - two Ukrainian transcriptions with `small`;
  - `search японці` and `--exact "живуть японці"` found the right segment at 0:00;
  - `export --all --format srt`.
- Cancellation with `medium` on a 43 s video: cancelled from another command, worker exited after 10 s, no whisper-cli process left, job `cancelled`, no transcript.
- Ctrl+C: SIGINT to `uva transcribe` gave exit code 130, whisper-cli was stopped, and the job returned to `pending`. Note: a background process started from a non-interactive shell ignores SIGINT, so the test had to restore Python's default handler.
- A commit-by-commit check in a temporary git worktree is what revealed the test-isolation bug.

## Known issues and next steps

- `data/transcription-test-input/` contains **symbolic links** to `~/Downloads/Test Videos`, which the scanner has skipped since iteration 002. An opt-in `--follow-symlinks` option for `scan` may be worth adding.
- Cancellation latency is up to one Whisper progress interval (about 30 s of audio). Very long single chunks could delay it further.
- Prefix search does not handle Ukrainian stem changes (for example "рука" and "руці"). Stemming or semantic search is Phase 4 work.
- Search returns every completed transcription of a video, so a video transcribed with two models shows up twice.
- Remaining Phase 2 items (iteration 005): language selection and detection, configurable audio preprocessing, and word timestamp quality.
