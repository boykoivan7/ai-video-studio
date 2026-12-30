# 108 — Overlays in part of the frame come as frame-sized files (phase 19, iteration 2)

- **Date:** 2026-12-28
- **Goal:** Remove the last manual step of a PiP in Resolve: no Inspector values to type, and the overlay sits exactly where the player shows it.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-108-pip-render | af297e1 → bd59075 | server 166 passed (was 164); UI 167 passed (was 168) |
| workspace | iteration-108-pip-render | see `git log -1` | — |

UVA is unchanged.

## Why

In 106 a PiP on a vertical timeline did not land where the marker's values said
(X 0, Y 0 is the frame's centre; Y 1000 moved about a quarter up; Y 1920 was
near the top edge). Free Resolve reads no size or position from OTIO, so the
values had to be typed by hand and did not match for every frame. The plan's
fallback is now the main path: the overlay itself is rendered where the plan
puts it, so Resolve needs no values.

## Changes by repository

### video-production-studio

- Server `src/studio/pips.py` (new): `pip_key(asset, start, end, box, size,
  fps)`, `pip_clip(...)` and `rendered(plan, assets, size, fps)`. An overlay
  with `transform` and `scale < 1` is rendered with FFmpeg into `_pip_cache/`
  as ProRes 4444 with alpha at the episode's `width`×`height`: the picture
  fitted into its `scale` cell and centred in it (as the player shows it,
  107), the rest transparent, silent, at the timeline rate. `scale >= 1` or
  no transform: nothing to render, the clip keeps its own file (it already
  fills the frame).
- Server `src/studio/config.py`: `pip_cache_max_bytes` (4 GB; the files are
  large — the test PiP is 9.5 MB for 3 s). The cache is pruned after each
  export like the other two.
- Server `src/studio/export.py`: `build_timeline(..., pip_files=None)` — an
  overlay with a rendered file becomes a clip of that file, the whole file at
  the timeline rate, on its track (V2, V3…), with no marker; the plan's
  `transform` stays in its `studio` metadata for other readers. `pip_values`
  and the old PiP marker are gone. Titles and rendered overlays share
  `_frame_clip`.
- Server `src/studio/episodes.py`: `export_timeline` renders the overlays
  after `as_clips` (a photo PiP renders from its still clip, so it lasts its
  length) and passes the files to `build_timeline`.
- Server `src/studio/mcp_server.py`: the export answer adds that overlays in
  part of the frame are already rendered at the frame's size with
  transparency, so no Inspector values are needed.
- UI `src/pages/studio/EpisodeEditor.tsx`: the frame control no longer shows
  `Resolve: Zoom … · X … · Y …`; it says "rendered at the episode's size in
  the export". `pipValues` is removed from `timeline.ts` (nothing to type any
  more).
- Tests: `tests/test_pips.py` (new, with real FFmpeg: a red clip becomes a
  1080×1920 ProRes file with alpha, 30 fps, 60 frames; the pixel in the box is
  opaque and the corners are clear; cached per box and size; only overlays in
  part of the frame are rendered), `tests/test_export.py` (an overlay with a
  rendered file points at it with no marker; a full-frame overlay keeps its
  own file), `timeline.test.ts` and `EpisodePage.test.tsx` follow the new
  hint.

## Contract changes

None in the plan or the API. The OTIO changes:

- a PiP overlay clip points at a rendered file in `_pip_cache/` (a whole
  frame, the whole file is the clip) instead of the library file;
- no PiP marker with Inspector values is written. Other readers still find
  the box in the clip's `metadata.studio.transform`.

## Behavior changes

- No Inspector values for PiP overlays: in Resolve a PiP comes in place, at
  Zoom 100% and X 0, Y 0, in full quality, with its own sound still on the
  `V{n} sound` track from the original file.
- The first export with a PiP takes a few seconds longer (one FFmpeg pass per
  box; later exports reuse the file).
- An old export still works the old way (its marker and library file).

## Upgrade notes

Nothing to migrate. An existing episode's next export uses the new path on
its own. The rendered files live in the shared `_pip_cache/` and are pruned
when over 4 GB (least recently used first; the current export's files stay).

## Verification

`python -m pytest -q` (166 passed), `npm run lint`, `npm run typecheck`,
`npm test` (167 passed) and `npm run build` passed.

Real export of the dev episode "Vertical check" (1080×1920, a 16:9 PiP at
55%/5%, size 35%, 3 s) through the studio API: the OTIO's V2 clip points at
`_pip_cache/ea985870….mov`, 90 frames at 30 fps. `ffprobe`: `prores`,
`yuva444p12le`, 1080×1920, 30/1, 90 frames, 9.5 MB. Pixels of the first
frame: `(783, 432)` and `(783, 330)` opaque (the picture), `(783, 320)`,
`(783, 540)`, `(10, 10)` and `(500, 200)` clear — the band sits at
y 325–538, in the middle of its cell, exactly where the player shows it.

I did not import this export into Resolve; the user should check one
vertical episode there.

## Known issues and next steps

- Check one export with a PiP in free Resolve (the user's manual check). The
  expectation: the overlay is in place at the player's position; no marker
  and no Inspector values.
- `SourceSwitch` (`components/project/SourceSwitch.tsx`) is still the
  hand-made switch (D27 debt).
- Phase 19 continues with 109 (summaries per occasion, photos in search) and
  110 (quieter warnings).
