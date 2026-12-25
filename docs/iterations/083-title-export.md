# 083 — Render and export titles (phase 15, iteration 5)

- **Date:** 2026-12-25
- **Goal:** Export title clips as transparent media on their OTIO video tracks.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-083-title-export | bf03da2 → ab64955 | Server 117, UI 144 passed |
| workspace | iteration-083-title-export | cdcb416 → this commit | — |

## Summary

Static titles render to PNG and animated titles to ProRes 4444 MOV. The
persistent cache is keyed by template, text, style, duration and renderer
sources. Export places the rendered files at their planned times and reports
text that wraps or extends outside the frame.

## Changes by repository

### video-production-studio

- Added cached rendering and fit reports under the Studio episodes directory.
- Updated the Remotion composition to use each title's duration and measure
  text in the browser after font loading.
- Added title media to the existing video tracks in OTIO, using plain paths.
  Titles and footage overlays can share a track.

## Contract changes

Export now renders titles instead of refusing plans that contain them.
Warnings can include title text that needs a smaller size or another position.

## Verification

Server pytest: 117 passed. UI lint, typecheck, 144 tests and build passed.
Local PNG and MOV renders, cache reuse and an OTIO readback were checked.
A long title produced the expected fit warning.

## Known issues and next steps

Resolve import remains unverified from 079. The export format choice is
provisional until the user checks transparency and playback there.
Next: 084, place and caption titles inside an episode.
