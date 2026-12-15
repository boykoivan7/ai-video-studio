# 009 — HTTP API v1 and JSON output (phase 3, part 3)

- **Date:** 2026-12-15

## Repositories
| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | `feature/phase-3-service` | `50704b8` (end of iteration 008) → the commit that adds this file. Code is in `4b9fd5b`. | 399 passed (was 385) |

Only UVA existed at this point; file paths below are relative to `universal-video-analyzer/`.

## Summary

Completes phase 3 (service foundation). UVA now exposes its library through a localhost HTTP API (`uva serve`, which also runs the worker), and the main read commands accept `--json`. Both use one shared layer of queries and schemas, so the future Library UI, AI agents and scripts see the same compact data.

## Changes

### Shared read layer — `catalog/`
- `catalog/schemas.py` defines the Pydantic response models: `Page`, `AssetSummary` (with `availability` and `thumbnail_url`), `AssetDetail` (roots, cached `files` by role with URLs, jobs, transcriptions), `Job`, `JobSummary`, `Transcription`, `Clip` (asset + time range + text + `highlighted` with `<mark>`), `Transcript`, `Source`, `LibraryStats`.
- `catalog/queries.py` holds the queries behind them. Lists gather availability and previews with a few batch queries, not one query per asset. Transcripts can be limited to a time range, and word timings are only included on request, to save tokens.
- `catalog/output.py` holds `echo_json()` and the shared `--json` option.

### HTTP API — `api/app.py`, `uva serve`
| Method | Path | Purpose |
|---|---|---|
| GET | `/api/v1/health`, `/stats` | status, schema state, queue counts; library statistics |
| GET | `/assets` | filters: `kind`, `status`, `missing`, `duplicates`, `q`; `limit`/`offset` |
| GET | `/assets/{id}` | details, roots, cached files, jobs, transcriptions |
| GET | `/assets/{id}/files/{role}` | cached proxy (Range requests, so seeking works), poster, filmstrip, thumbnail, waveform, audio |
| GET | `/assets/{id}/transcript` | `from_ms`, `to_ms`, `words`, `transcription_id` |
| POST | `/assets/{id}/transcriptions` | `model`, `language`, `audio_preset`, `audio_track` |
| GET | `/search` | `q`, `exact`, `asset_id`, `limit` → clips |
| GET | `/transcriptions`, `/jobs`, `/jobs/summary`, `/jobs/{id}` | lists and details |
| POST | `/jobs/{id}/retry`, `/jobs/{id}/cancel`, `/jobs/retry-failed` | queue management |
| GET/POST | `/sources`, `/sources/{id}/scan` | add (optionally watched) and scan sources |

- IDs accept unique prefixes. A `ValueError` containing "not found" returns 404; other errors return 400.
- Settings: `UVA_API_HOST` (127.0.0.1) and `UVA_API_PORT` (8765). CORS allows only localhost origins (`UVA_API_CORS_ORIGIN_REGEX`), so the Studio UI on another port can call the API. There is no authentication.
- Interactive documentation is at `/api/v1/docs`.
- `uva serve [--host] [--port] [--worker/--no-worker]` runs uvicorn and, by default, the worker in a background thread. Ctrl+C stops both, and running jobs return to the queue.

### `--json`
Added to `list-assets`, `show-asset`, `stats`, `search`, `list-transcriptions`, `jobs list`, `jobs summary` and `sources list`.

### Dependencies
`fastapi`, `uvicorn`; `httpx` (dev, for `TestClient`).

### Documentation
- README: the introduction, features (library and ingestion, processing pipeline and jobs, HTTP API), architecture, entities, processing/cache/API settings, CLI (assets, `--json`, sources, worker, serve, jobs), typical workflow, limitations, and phase 3 marked complete.
- `.env.example` and `CLAUDE.md` (how to add job types, cache-first stages, the shared catalog layer).

## Behavior changes
None for existing commands, apart from the new `--json` options.

## Upgrade notes
1. Run `pip install -e ".[dev]"` (adds FastAPI and uvicorn).
2. Run `uva init-db`. The working catalog is at revision 0004 and needs 0005–0007; the command creates a backup first.

## Verification
- `pytest`: 399 passed. The new `tests/test_api.py` (13 tests, `TestClient` on a migrated database) covers health, asset filters and previews, invalid filters (400), detail with a prefix, an unknown asset (404), a proxy Range request (206 with the exact bytes), a missing cached file (404), transcript ranges and optional words, search clips with `<mark>`, job list/retry/cancel/summary, creating a transcription, sources add and scan, and CORS limited to localhost.
- End-to-end with `uva serve` on the iteration 008 scratch database (real iPhone videos):
  - health, asset list with poster URLs, transcript of a Ukrainian video limited to 8 s;
  - a 206 Range response from a real proxy (`video/mp4`), the poster image, the docs page;
  - `search?q=станції` found two clips with time and `<mark>`;
  - `uva search станції --json` printed the same structure;
  - SIGINT stopped the API and the worker cleanly.

## Phase 3 summary (iterations 007–009)
- Assets of kind video, audio and image, with provenance.
- A unified job model.
- A background worker with per-drive scheduling, pipelines and an SSD cache.
- Inbox folders and offline-drive status.
- HTTP API v1 and `--json`.

All seven phase 3 items in the README roadmap are done.

## Known issues and next steps
- Starlette warns that `TestClient` with `httpx` is deprecated in favour of `httpx2`; this only affects tests.
- No authentication. The API must stay on localhost until it has authentication.
- The cache has no size limit or cleanup; photo EXIF dates are not read.
- Next is phase 4: the Library UI in the Video Production Studio repository, built on this API. The first step is creating that repository.
