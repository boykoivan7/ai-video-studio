# 098 — Cache limits (phase 17, iteration 3)

- **Date:** 2026-12-27
- **Goal:** The caches grew without limit: Studio's title and photo renders under the episodes folder, and UVA's SSD cache on the internal drive.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | iteration-098-cache-limits | d09dec8 → 634edb4 | 615 passed (12 new) |
| video-production-studio | iteration-098-cache-limits | c3c80f3 → 4d2c521 | Server 159 passed (6 new; UI unchanged) |
| workspace | iteration-098-cache-limits | (see `git log -1`) | — |

## Summary

**UVA SSD cache.** `UVA_CACHE_MAX_BYTES` (20 GB by default) limits the cache directory. When it is over the limit, the least recently used **proxies and extracted audio** (`proxy`, `audio`) are removed: they are the big files and are rebuilt from the original. Posters, filmstrips, thumbnails, waveforms, profiles and shot keyframes stay, so the library stays browsable while a drive is offline. Files used within `UVA_CACHE_MIN_AGE_HOURS` (24), files of assets with queued or running jobs, and anything the caller names in `keep` are never removed. Removing a file also removes its `derivatives` row, so the UI shows the asset without a proxy instead of a broken player.

- When is it used: the worker checks every 5 minutes in its loop (`uva worker`, `uva serve`); a one-off `uva worker --once` does not prune.
- "Last used": `derivative_file()` updates a cached file's time when it is read (at most once an hour, so reads do not write every time). The API file endpoint and asset details go through it.
- **CLI:** `uva cache show [--json]` prints size, limit and bytes by role; `uva cache prune [--limit-mb N] [--dry-run]` prunes by hand; `uva cache rebuild [--dry-run]` queues proxies and audio again for assets whose stage had completed, whose cached file is gone and whose original is online.
- Limits chosen by the assistant (the open question in `docs/vision.md` asked how much space to allow): 20 GB for UVA, 2 GB for titles and 512 MB for photo clips. All three are settings and can be changed with the environment.

**Studio caches.** `_title_cache/` and `_still_cache/` under the episodes folder are pruned after each export against `STUDIO_TITLE_CACHE_MAX_BYTES` (2 GB) and `STUDIO_STILL_CACHE_MAX_BYTES` (512 MB). The least recently used entries go first; a title's `.json` report goes with its PNG or MOV; the files of the current export are always kept. Reusing a cached render resets its time.

## Changes by repository

### universal-video-analyzer

- `config.py`: `cache_max_bytes` (20 GB, `UVA_CACHE_MAX_BYTES`), `cache_min_age_hours` (24, `UVA_CACHE_MIN_AGE_HOURS`).
- `media/cache.py`: `EVICTABLE_ROLES`, `mark_used`, `cache_size`, `PruneReport`, `prune_cache(session, max_bytes=None, *, keep, dry_run)`, `rebuild_missing(session, *, dry_run)`; `derivative_file` marks a file used.
- `jobs/worker.py`: `_prune_cache` every 5 minutes in the worker loop (not with `--once`); failures are logged, not fatal.
- `cli/cache.py`: `uva cache show|prune|rebuild` (panel "Backup and recovery").
- `main.py`: registers the `cache` command group. `docs/cli-reference.md` regenerated.
- `README.md`: cache paragraph and the two new variables.
- Tests: `tests/test_cache.py` (oldest first, stops at the limit, busy/recent/keep protections, dry run, use resets the time, rebuild after eviction and its skips, CLI); `tests/test_config.py` rejects the new invalid values.

### video-production-studio

- `server/src/studio/config.py`: `title_cache_max_bytes` (2 GB, `STUDIO_TITLE_CACHE_MAX_BYTES`), `still_cache_max_bytes` (512 MB, `STUDIO_STILL_CACHE_MAX_BYTES`).
- `server/src/studio/cache.py`: `mark_used`, `prune(folder, max_bytes, keep)`: entries are grouped by file stem (render and report together), oldest use first, `keep` protects the current export.
- `server/src/studio/title_render.py`: `cached_titles` marks reuses and prunes after the render, keeping its own outputs and reports.
- `server/src/studio/stills.py`: `still_clip` marks reuses; `as_clips` prunes after making the clips, keeping the ones it returns.
- `server/README.md`: the two new variables in the configuration table.
- Tests: `server/tests/test_cache.py` (prune order with report, keep and limit, missing folder, title cache pruned after render, reuse within the limit); `server/tests/test_stills.py` (old clip pruned, current kept, reuse resets the time).

## Contract changes

None: no API or MCP changes; `docs/openapi.json` and the UI types are unchanged.

## Verification

- UVA `python -m pytest -q`: 615 passed (12 new).
- Server `python -m pytest -q`: 159 passed (6 new).
- UI was not changed and its checks were not run again.

## Known issues and next steps

- After an evicted proxy or audio is gone, the asset plays no proxy until `uva cache rebuild` (and the worker) makes it again; the UI does not queue it when a file is missing.
- A title or photo still needed in Resolve after a prune must be rendered again from the episode's plan (export); pruning never removes the current export's files.
- Next: **099** — releases and documentation (CHANGELOG, version tags, recovery documentation, README updates; no deployment).
