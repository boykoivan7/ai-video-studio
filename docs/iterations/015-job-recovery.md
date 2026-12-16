# 015 — Jobs stuck in "running" after the worker stopped (bug fix)

- **Date:** 2026-12-16
- **Goal:** Jobs must never stay "running" when no worker runs them.

## Repositories
| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | iteration-015-job-recovery (from `iteration-014-search`) | f2a1792 → c821e5f | 408 passed (was 404) |

## Summary

While testing Processing with real videos, the user saw three jobs "running" for more than 15 minutes with no progress. They had been claimed by a `uva serve` process that was then stopped with `kill` (the assistant restarted the server for the 014 check). The process died before its worker returned the jobs to the queue. The new worker started 17 seconds later; it recovered stale jobs only at startup, when they were not yet stale, and never checked again. Two fixes: termination signals now run the normal shutdown, and workers keep recovering jobs of dead workers while they run.

## Diagnosis

- No `ffmpeg` or `whisper-cli` process existed; `heartbeat_at` equalled `started_at` for all three jobs.
- In `logs/app.log`, the previous worker took the jobs at 18:30:01–05 (local time) and never logged "Worker stopped". The new worker started at 18:30:18.
- `sample` of the live process showed the worker loop polling normally and the job threads idle, so no thread was running those jobs.
- uvicorn 0.57 (`Server.capture_signals`) re-raises a captured SIGTERM after its shutdown with `signal.raise_signal`. Python's default action for SIGTERM ends the process, so the `finally` block in `uva serve` that stops the worker never ran. `uva worker` handled only Ctrl+C (SIGINT) as well. A SIGHUP from a closed terminal behaves the same in both.

## Changes by repository

**universal-video-analyzer**
- `process.py`: `interrupt_on_termination()` makes SIGTERM and SIGHUP raise `KeyboardInterrupt`, like Ctrl+C. Called by `uva serve` (`cli/serve.py`) and `uva worker` (`cli/jobs.py`).
- `jobs/worker.py`: `_recover_orphans()` runs every 60 s in the worker loop (`RECOVER_SECONDS`). It replaces the one-time recovery at startup; the first round of the loop still does it at once. It skips the worker's own running jobs. Otherwise a late heartbeat, for example after the computer slept, would hand them to another run.
- `jobs/service.py`: `recover_stale_jobs(exclude_ids=…)`.
- `config.py`: `job_stale_minutes` default 10 → 5. Heartbeats come every 30 s, so a job is stale only after 10 missed heartbeats.
- Tests:
  - a dead worker's job is requeued while the worker's own late job and a fresh job are kept;
  - recovery repeats after a minute;
  - a child process stopped with SIGTERM or SIGHUP runs its `finally` block and exits 0.
- `README.md`: stopping and recovery behavior, the new default.

## Contract changes (API, schemas)

None.

## Behavior changes

- `kill`, closing the terminal, or stopping a background `uva serve`/`uva worker` returns running jobs to the queue, as Ctrl+C did. These commands now exit with code 0 on SIGTERM and SIGHUP instead of being killed by the signal.
- Jobs of a worker that died without cleanup (crash, `kill -9`, power loss) return to the queue within about 6 minutes while any worker runs, instead of waiting for a restart.
- `UVA_JOB_STALE_MINUTES` defaults to 5.

## Verification

- `pytest`: 408 passed.
- Live, on the scratch database with the user's test videos:
  - Starting the fixed server logged "Recovered 3 stale job(s)", and the three stuck jobs completed within 5 s.
  - A medium-model transcription of the largest video was then started and the server was stopped with `kill`. The log showed "transcription released" and "Worker stopped … released=1", `whisper-cli` was stopped, and the server exited with code 0.
  - After a restart, the job ran again (attempts still 1) and completed in 14 s.

## Known issues and next steps

- The UI does not flag a running job whose heartbeat is late. With these fixes such jobs return to the queue on their own, so this is left out.
- The fix is on its own branch on top of 014. Open a PR `iteration-015-job-recovery → main` after the phase 4 PR, or point the phase 4 PR at this branch instead.
