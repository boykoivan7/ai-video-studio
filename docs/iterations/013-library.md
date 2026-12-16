# 013 — Library and asset pages (phase 4, iteration 3)

- **Date:** 2026-12-16
- **Goal:** Browse the whole library as a grid of previews and open a file to watch it, read its transcript and see how it was processed.

## Repositories
| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | iteration-013-library (from `iteration-012-sources-processing`) | 693fc28 → 16f5d17 | 404 passed (was 403) |
| video-production-studio | iteration-013-library (from `iteration-012-sources-processing`) | af8d4b9 → 2dc8443 | 28 passed (was 16) |

## Summary

The Library placeholder is replaced by a grid of every file with its poster, duration, size and problem badges. It is virtualized and loads in pages as it scrolls, so about 1,000 files per episode stay fast. A file opens an asset page that plays the cached proxy, with a filmstrip and transcript that jump to a moment. UVA gained one option: sorting the asset list.

## Changes by repository

**universal-video-analyzer**
- `catalog/queries.py`: `list_assets(sort=…)` with `ASSET_SORTS`: `added` (default, unchanged behavior for the CLI), `-added` (newest first), `name`.
- `api/app.py`: `GET /assets?sort=added|-added|name`; other values are rejected with 422.
- Test: sorting by name, rejected unknown sort. `README.md`: the option; limitations updated.

**video-production-studio**
- `src/api/client.ts`: `fileUrl()` turns UVA's file paths (`thumbnail_url`, `files`) into URLs against the configured UVA address.
- `src/api/queries.ts`: `useAssets` (infinite query, 200 per page), `useStats` (counts per kind for the filter), `useAsset` (polled every 3 s only while one of its jobs is queued or running), `useTranscript`, `useTranscribe`. Job actions now also refresh asset queries.
- `src/pages/library/`:
  - `LibraryPage`: the filter is read from and written to the URL, so returning from an asset restores it. It also shows a file count, the empty-library and no-match states.
  - `LibraryFilters`: search by file name (sent 300 ms after typing stops), kind chips with counts, a "Show" chip for failed, missing or duplicates, and sort (newest first by default, oldest first, name).
  - `AssetGrid`: rows virtualized with `useWindowVirtualizer`; the number of columns follows the width (cards at least 200 px). The next page loads when the last rendered row is within 3 rows of the end.
  - `AssetCard`: poster, thumbnail or waveform (an icon while there is none), duration, resolution and size, and badges for offline, missing, failed and duplicate.
- `src/pages/asset/`:
  - `AssetPage`: the back link returns to the previous library view.
  - `MediaPlayer`: the video proxy with its poster; audio with the waveform; the photo's thumbnail; "No preview yet" until processing finishes.
  - `Filmstrip`: 10 clickable frames that jump to the middle of each tenth.
  - `TranscriptPanel`: lines with timestamps that jump the player; the line being played is highlighted. It also shows the language and model. Without a transcript it shows the status, error and Transcribe.
  - `AssetInfo`: details, location with drive state, and the latest job of each stage with retry.
- `src/components/FilterChips.tsx`: extracted from the Processing job list and shared with the library.
- `src/lib/format.ts`: `formatDuration`, `formatBytes`.
- Tests: `src/test/setup.ts` stubs media playback, which jsdom lacks; fixtures `makeAsset` and `makeAssetDetail`. Library: cards, filters, debounced search, URL filter, paging on scroll, empty state. Asset page: player and details, transcript seek and highlight, filmstrip seek, Transcribe, failed stage retry, unknown asset.

## Contract changes (API, schemas)

- `GET /assets` accepts `sort` (`added`, `-added`, `name`). The default is unchanged.

## Behavior changes

None for existing clients.

## Verification

- UVA: `pytest`, 404 passed.
- UI: `npm run lint`, `npm run typecheck`, `npm run build` (437 kB JS, 139 kB gzipped), `npm test` with 28 passing tests.
- Live, on a scratch database and cache, with `uva serve` and Vite:
  - Generated media: a 5 s video with speech (macOS `say` over a test pattern), a voice note and a photo.
  - The full pipeline ran with the small Whisper model. The video got a proxy, poster, filmstrip and audio, and a 3-line English transcript ("Welcome to Tokyo." …). The audio got a waveform; the photo got a thumbnail.
  - Through the Vite proxy, the video proxy answered a range request with 206 (seeking works).
  - The filmstrip is 1600×90, which is 10 frames as the UI assumes.
  - The pages were not checked in a browser by the assistant.

## Known issues and next steps

- The filmstrip's frame count (10) is a constant shared by convention with UVA's `FILMSTRIP_FRAMES`, not part of the API.
- Photos show the 800 px cached thumbnail; the original is not served.
- No sorting by capture date yet: `creation_time` is a raw metadata string and photos' EXIF dates are not read (a known UVA limitation).
- Branches build on each other (012 → 013) and none is merged into `main` yet.
- Next: phase 4, iteration 4 — Search: transcript search with results as clips that play from the matching moment.
