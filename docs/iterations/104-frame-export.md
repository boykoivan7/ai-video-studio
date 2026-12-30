# 104 — The frame in the export (phase 18, iteration 4)

- **Date:** 2026-12-28
- **Goal:** D26 reaches the export: titles render at the episode's width×height, the PiP values use those pixels, and the OTIO carries the size.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-104-frame-export | 75ce6f1 → this commit | Server 164 passed (was 162), UI 166 passed |
| workspace | iteration-104-frame-export | see `git log -1` | — |

UVA is unchanged.

## Summary

A title now renders into the episode's own frame: the Remotion composition
takes its width and height from the export, and the size is part of the
cache key, so a vertical and a landscape render of the same text are two
files. The PiP marker for Resolve gives one pair of X and Y values in the
episode's pixels (it used to give 1080p and 4K pairs), and the editor shows
the same text. The OTIO's timeline metadata records the frame size and
rate, and `export_timeline` in the MCP server tells the agent the size to
check in Resolve's Load OTIO window.

## Changes by repository

### video-production-studio

- `title-renderer/index.tsx`: `calculateMetadata` returns `width` and
  `height` from the props (1920×1080 by default) beside the rate and the
  length, so the composition has the episode's frame.
- Server `title_render.py`: `cached_titles(titles, cache, fps, size=(1920,
  1080))` puts `width` and `height` in the props, so they reach the renderer
  and the cache key.
- Server `episodes.py`: `export_timeline` passes `(episode.width,
  episode.height)` to `cached_titles` and `build_timeline`.
- Server `export.py`: `pip_values(box, size=(1920, 1080))` gives
  `PiP: Zoom 0.35 · X +319 · Y −566 (1080×1920)` — one frame, the episode's;
  `build_timeline(..., size=...)` writes
  `timeline.metadata["studio"] = {"width", "height", "frame_rate"}` and
  passes the size to the marker.
- Server `mcp_server.py`: `export_timeline` adds
  `Frame: 1080×1920 at 30 fps — check it in Resolve's Load OTIO window and
  type it if the timeline comes in at 1920×1080.`
- UI `src/pages/studio/timeline.ts`: `pipValues(box, frame = DEFAULT_FRAME)`
  gives the same text as the marker, in the episode's pixels;
  `EpisodeEditor.tsx` passes the frame (`FrameControl` takes it).
- UI `src/titles/SeriesTitle.tsx`: `lib/frame` is imported relatively
  (`../lib/frame`). Iteration 103 imported it as `@/lib/frame`, which the
  title renderer's webpack build cannot resolve, so every real title render
  failed with `Can't resolve '@/lib/frame'`. The UI tests mock the renderer,
  so they did not see it; a real `render.mjs` run did. Fixed here.
- Tests: server `test_export.py` (`the_timeline_carries_the_episodes_frame_and_its_pixels`:
  metadata and a vertical PiP marker; the title-export test now sets the
  episode to 1080×1920, checks the size passed to `cached_titles` and the
  metadata in the written file; the marker test expects one frame),
  `test_title_render.py` (`cache_keys_include_the_episodes_frame_size`);
  UI `timeline.test.ts` (default frame and 1080×1920) and
  `EpisodePage.test.tsx` (the new text).

## Contract changes

None. The OTIO gains a `studio` entry in the timeline metadata; no API,
schema or MCP tool parameter changed (the MCP answer gains one line).

## Behavior changes

- A vertical episode exports vertical title files (1080×1920 with the 9:16
  preset); a 4K frame exports 4K titles.
- Title fonts and spacing follow the 1080 short side from 103, so a 4K
  title has twice the pixels and looks the same.
- The PiP marker gives one pair of values, for the episode's frame, instead
  of the 1080p and 4K pairs.
- Whether free Resolve takes the size from this OTIO metadata is not known
  yet; the MCP answer names the size to type, and 106 checks it with a real
  Resolve import.

## Upgrade notes

The title cache from earlier iterations stays valid for 16:9 titles
(1920×1080 is the same props), so nothing has to be cleared. Title files
rendered by 103 are missing anyway because of the import error; they are
re-rendered on the next export.

## Verification

Server `pytest`: 164 passed (without a running UVA). UI: `npm run lint`,
`npm run typecheck`, 166 tests and `npm run build` passed. A real render
through `node title-renderer/render.mjs png … {"width":1080,"height":1920}`
produced a 1080×1920 PNG and reported `{"lines":1,"outside":false}`; this
run also found and confirmed the fix for the `@/lib/frame` import. No full
export from the UI and no Resolve import were run in this iteration.

## Known issues and next steps

- `SourceSwitch` (`components/project/SourceSwitch.tsx`) is still the
  hand-made switch (D27 debt).
- Next: 105 — previews on the Folders page; 106 — manual Resolve checks of
  a vertical episode and the phase close.
