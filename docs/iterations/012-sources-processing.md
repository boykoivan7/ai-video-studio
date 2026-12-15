# 012 — Sources and Processing pages (phase 4, iteration 2)

- **Date:** 2026-12-15
- **Goal:** Manage source folders and follow and control background jobs from the UI.

## Repositories
| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | iteration-012-sources-processing (from `feature/ui-support`) | 60fe89c → 693fc28 | 403 passed (was 401) |
| video-production-studio | iteration-012-sources-processing | d7644d7 → af8d4b9 | 16 passed (was 5) |

## Summary

The UI's Sources and Processing pages replace their placeholders. Sources adds folders by path, optionally as watched inboxes, and shows drive status, file counts and the last scan, with rescan. Processing shows job counts per stage and a filterable, paged job list with errors, progress, retry and cancel. Three UVA API changes were needed: jobs name what they work on, times carry a UTC offset, and health tells why a queue is not moving.

## Changes by repository

**universal-video-analyzer**
- `catalog/schemas.py`: `Job.target` — the asset's file name, or the source folder for a scan job. Filled in one batch query per list (`catalog/queries.py::_jobs`), also in the asset detail and single-job responses.
- `catalog/schemas.py`: every `*_at` field is `UtcDatetime`. SQLite returns naive datetimes stored in UTC; they now serialize as `…Z`, so a browser does not read them as local time.
- `api/app.py`: `Health.worker` — whether this API process runs a worker (`create_app(worker=thread)`, passed by `uva serve`). `Health.jobs_ready` — pending jobs whose prerequisite has completed (`dependency_met()`).
- Tests: job target for asset and scan jobs, the `Z` suffix, `jobs_ready` with a job behind a failed stage, `worker` true and false.
- `README.md`: the new fields; the limitations list now says the UI covers sources and processing.

**video-production-studio**
- `src/api/queries.ts`: `useSources` (polled every 5 s for drive status), `useAddSource`, `useScanSource`, `useJobSummary` and `useJobs` (every 3 s; the list keeps the previous page while the next loads), `useRetryJob`, `useCancelJob`, `useRetryFailed`. Job actions refresh jobs and health.
- `src/pages/sources/`: `AddSourceForm` (path, optional name, "Watch as inbox" switch; UVA's error such as "Directory does not exist" is shown and the path is kept for correction) and `SourceList` (name or folder name, path, Inbox badge, Connected/Offline, file count with missing files, last scan status and time, Rescan disabled while the drive is offline).
- `src/pages/processing/`: `StageOverview` (stages in pipeline order × running/queued/failed/cancelled/done, progress bar of done out of non-cancelled; a count is a button that filters the list), `JobList` (status and stage filters, 50 per page, file with error message for failed jobs, progress for running ones, attempt number, relative time, Retry/Cancel), "Retry N failed" in the header (scoped to the selected stage), and a queue hint.
- Shared: `PageHeader`, `StatusBadge` (pending reads "queued", completed "done"), `lib/format.ts` (`timeAgo`, `formatCount`), `lib/jobs.ts` (stages, labels, which actions a status allows).
- shadcn/ui components added: input, label, switch, progress, table.
- `src/test/server.ts`: default handlers for sources and jobs, `makeSource`/`makeJob` fixtures.
- `README.md`: a Pages section; formatted with Biome (it failed `npm run lint` before).

## Contract changes (API, schemas)

- `Job.target: string | null` (new).
- `Health.jobs_ready: int` and `Health.worker: bool` (new, required).
- All datetimes end in `Z`. Values are unchanged; clients that parsed them as local time now get the right moment.

## Behavior changes

- The queue hint on Processing:
  - jobs are ready but the API has no worker → explains `uva serve` without `--no-worker` or `uva worker`;
  - nothing is ready or running but jobs are queued → they wait for a stage that failed or was cancelled; retry it.
  A separate `uva worker` process is not visible to the API, so the first hint says to ignore it in that case.

## Verification

- UVA: `pytest`, 403 passed.
- UI: `npm run lint`, `npm run typecheck`, `npm run build`, `npm test` (16 tests: sources list, add, add error, rescan; stage counts as filters, failed job error and retry, cancel error, retry all failed, paging, both queue hints).
- Live, on a scratch database and cache: `uva serve` plus Vite. Added a folder through the Vite proxy (and a missing one: "Directory does not exist"), the worker scanned 5 files. The 3 corrupted test files failed metadata ("moov atom not found"), and their 9 later stages stayed queued — health reported `jobs_pending 9, jobs_ready 0, worker true`, which is the case the second hint describes. Rescan and "retry failed" worked. Pages were not checked in a browser by the assistant.

## Known issues and next steps

- Folders are added by pasting a path; a browser cannot read a picked folder's path. A folder browser served by UVA would need a new endpoint.
- Sources cannot be removed or edited from the UI (no API for it yet).
- A job waiting for an offline drive counts as ready; the hint does not explain that case.
- The UVA branch is based on `feature/ui-support`, which is not merged into `main` yet.
- Next: phase 4, iteration 3 — Library: asset grid with posters (TanStack Virtual for ~1,000 files), filters, and an asset page with the player, filmstrip and transcript.
