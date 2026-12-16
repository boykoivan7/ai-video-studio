# 014 — Search page (phase 4, iteration 4)

- **Date:** 2026-12-16
- **Goal:** Find moments by what was said and play each from the matching moment.

## Repositories
| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | iteration-014-search (from `iteration-013-library`) | 16f5d17 → f2a1792 | 404 passed |
| video-production-studio | iteration-014-search (from `iteration-013-library`) | 2dc8443 → c440b45 | 36 passed (was 28) |

## Summary

The last placeholder is gone, which completes phase 4. The Search page queries all completed transcripts. Each result shows the video frame at the matching moment (taken from the filmstrip), the time range and the text with matches marked. A result opens the asset page, which now starts at a given time (`?t=`) and keeps the current transcript line in view. UVA's search clips gained the asset's kind and duration, which the frame needs.

## Changes by repository

**universal-video-analyzer**
- `transcription/search.py`: `SearchHit` has `kind` and `duration`, selected from the asset in the same query.
- `catalog/schemas.py`, `catalog/queries.py`: `Clip.kind` and `Clip.duration`. These are two short fields, so the agent-facing output stays compact.
- Test: the clip fields. `README.md`: the fields; limitations updated.

**video-production-studio**
- `src/api/queries.ts`: `useSearch({ q, exact, limit })`, which runs only with a query and keeps results on screen while more load.
- `src/lib/highlight.ts`: `parseHighlighted()` splits UVA's escaped `<mark>` text into parts and decodes entities, so no HTML is injected. It has unit tests.
- `src/lib/media.ts`: `FILMSTRIP_FRAMES` (10), shared by the asset page's filmstrip and search results; the comment points to UVA's constant.
- `src/pages/search/`:
  - `SearchPage`: query and exact phrase are kept in the URL. It shows "N moments in M files" and offers "Show more" in steps of 50, up to UVA's maximum of 200. It also has the empty and no-result states.
  - `ClipResult`: links to `/library/<id>?t=<seconds>`.
  - `ClipFrame`: for video, the filmstrip frame nearest the start, drawn ten times wider and shifted. Audio shows its waveform; an icon is shown when no preview exists.
- `src/pages/asset/`:
  - `AssetPage` reads `?t=`.
  - `MediaPlayer` seeks there once metadata is loaded.
  - `TranscriptPanel` marks that line at once and scrolls the panel (not the page) to keep the current line in view during playback.
- `src/App.tsx`: the Search route; `PlaceholderPage` is no longer used.
- Tests:
  - Search: results with links and marks, the frame index, exact phrase, show more, no results.
  - Asset page: opening at `?t=`.

## Contract changes (API, schemas)

- `Clip.kind: string` and `Clip.duration: number | null` (new, required). They are also in `uva search --json`.

## Behavior changes

None for existing clients beyond the two new fields.

## Verification

- UVA: `pytest`, 404 passed.
- UI: `npm run lint`, `npm run typecheck`, `npm run build` (442 kB JS, 141 kB gzipped), `npm test` with 36 passing tests.
- Live through the Vite proxy on the 013 scratch database:
  - "clean streets" found the video line, with both words marked.
  - "fish mark" found "fish market" (prefix matching).
  - "sunrise" found the voice note, with kind `audio`.
  - The exact phrase "streets clean" (wrong order) found nothing.
- The pages were not checked in a browser by the assistant.

## Known issues and next steps

- `PlaceholderPage.tsx` is now unused; it can be deleted or kept for future sections.
- Search results are not grouped by file; a file with many matches fills the list.
- The `FILMSTRIP_FRAMES` convention (see 013) now has two users in the UI.
- Phase 4 branches (`feature/ui-support` → 012 → 013 → 014 in UVA, 012 → 013 → 014 in the UI) are not merged into `main`. Merging them is the natural step before phase 5.
- Next: close phase 4 (merge, push, mark the roadmap), then phase 5 per `docs/vision.md`.
