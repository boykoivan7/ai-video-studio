# 103 — The frame in the editor (phase 18, iteration 3)

- **Date:** 2026-12-28
- **Goal:** D26 reaches the editor: the player shows the episode's frame, the title previews compose at its size, and title sizes are measured for a 1080 short side.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-103-frame-in-editor | ac4723b → 75ce6f1 | UI 166 passed (was 162) |
| workspace | iteration-103-frame-in-editor | see `git log -1` | — |

UVA and the studio server are unchanged.

## Summary

The player's picture box now has the episode's aspect ratio instead of a
fixed 16:9, so a vertical episode plays in a tall box with black around
the picture, as an editor shows it. Overlay and title dragging already
worked in fractions of the picture box, so they need no change: the same
fractions now mean fractions of the vertical frame. A title preview is
composed at the episode's width and height, and `SeriesTitle` scales its
font, icon and spacing from a 1080 short side, so one title looks the same
in a 1080p, a 4K and a vertical frame.

## Changes by repository

### video-production-studio

- UI `src/lib/frame.ts`: new `FrameSize` and `DEFAULT_FRAME`
  (1920×1080); `FramePreset` extends `FrameSize`; `frameSize` returns
  `FrameSize`; new `titleScale(width, height)` —
  `min(width, height) / 1080`.
- UI `src/titles/TitlePreview.tsx`: takes `frame` (default
  `DEFAULT_FRAME`), composes the Remotion Player at that width and height,
  and wraps the player in a `data-testid="title-preview"` element with
  `data-frame="<w>x<h>"`.
- UI `src/titles/SeriesTitle.tsx`: `unit = titleScale(width, height)` from
  `useVideoConfig()`; the text size and every fixed pixel value
  (rules, box and badge padding, bar gap, slide and drop travel, the
  letter rise) go through `px()`; `Letters` takes the rise distance.
  Sizes stored in a plan stay in pixels of a 1080 frame; only the preview
  and the render scale them.
- UI `src/pages/studio/TimelinePlayer.tsx`: new `frame` prop (default
  `DEFAULT_FRAME`); the picture box has
  `aspect-ratio: <w> / <h>`, `max-width: calc(40vh * ratio)` and
  `data-testid="player-frame"`, `data-frame`; `OverlayLayer` and
  `TitlePreview` get the frame.
- UI `src/pages/studio/EpisodeEditor.tsx`: new `frame` prop (default
  `DEFAULT_FRAME`), passed to the player.
- UI `src/pages/studio/EpisodePage.tsx`: the editor and the read-only
  player of an earlier version get `{width, height}` from the episode.
- Tests: new `src/lib/frame.test.ts` (naming, presets with another size
  first, `titleScale` 1 for 1920×1080 and 1080×1920, 2 for 3840×2160);
  `EpisodePage.test.tsx` (`shows the episode frame in the player and in the
  title previews`: a 1080×1920 episode gives a player box with
  `data-frame="1080x1920"` and `aspect-ratio: 1080 / 1920`, and a title
  preview with `data-frame="1080x1920"`).

## Contract changes

None: no API, schema or MCP change. `FrameSize` is a UI type only.

## Behavior changes

- A vertical episode's player is tall, with black on the sides; the
  picture keeps its own aspect ratio inside (`object-contain`).
- A title in a preview is composed at the episode's size: in a
  1080×1920 frame the text is 88 px at the default size (a 1080 short
  side), the same relative size as in 1920×1080. A 4K frame doubles it.
- The series page's style preview has no episode, so it keeps a 16:9
  frame at 1920×1080.
- The editor's Trim and Footage dialogs still show source footage in a
  16:9 box: they show a file, not the episode.

## Upgrade notes

The export still renders titles and the OTIO at the frame of an earlier
iteration: that is 104.

## Verification

`npm run lint`, `npm run typecheck`, `npm test` (166 passed) and
`npm run build` passed. In the browser (`./dev.sh --scratch --restart`,
episode `shadcn-check-0ddc` set to 9:16 in 102): the picture box was
180×321 px with `aspect-ratio: 1080 / 1920` and
`max-width: calc(22.5vh)`; after "Add title at playhead" the title
preview reported `data-frame="1080x1920"` and the title text had
`font-size: 88px`. The 4K title size (×2) is covered by the unit test
only; the Format list did not change its value through the script's
keyboard input in this run, and 102 already checked that control with the
mouse.

## Known issues and next steps

- `SourceSwitch` (`components/project/SourceSwitch.tsx`) is still the
  hand-made switch (D27 debt).
- Next: 104 — the frame in the export (title render size and cache key,
  PiP values in the episode's pixels, the OTIO frame size for Resolve).
