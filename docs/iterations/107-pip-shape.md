# 107 — The PiP box takes the picture's shape (phase 19, iteration 1)

- **Date:** 2026-12-28
- **Goal:** An overlay's box in the player follows the picture's own aspect ratio, so a horizontal video in a vertical frame is dragged as a band, with no black edges inside the selection.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-107-pip-shape | 80d88dc → af297e1 | UI 168 passed (was 166) |
| workspace | iteration-107-pip-shape | see `git log -1` | — |

UVA and the studio server are unchanged.

## Summary

The overlay box used to be square: `scale` of the frame in both width and
height, with the picture fitted inside it. A horizontal video in a 9:16
episode therefore had black bars inside its selection, and dragging moved
the invisible square, not the picture. The box now has the picture's shape:
the picture is fitted inside a `scale`-sized cell of the frame, and the box
is that picture. Dragging, resizing and the arrow keys move what is seen.

The frame buttons had the same fault: they placed a square cell of `scale`
of the frame, so "Fill the frame" left a horizontal video at the top of a
9:16 episode and the bottom buttons put it a little below the middle. They
now place the picture itself: full is the middle, and each corner is one
margin (3%) from the frame's edge on the picture's own sides.

## Changes by repository

### video-production-studio

- UI `src/pages/studio/timeline.ts`: new `pictureBox(box, frame, source)`
  — returns `x`, `y` and `width`, `height` as fractions of the frame, from
  the source's `width`/`height` when the asset has them (photos and videos
  both do), else the box's cell. The picture is centred in its cell, as
  `object-contain` did, so a full box stays in the middle.
- UI `src/pages/studio/timeline.ts`: `FRAME_PRESETS` are now `FramePreset`
  (`scale` + `across` + `down`), and new `presetBox(preset, frame, source)`
  places the picture. `full` returns the stored "no transform" box.
- UI `src/pages/studio/TimelinePlayer.tsx`: `OverlayPicture` gets the
  `frame` and sizes its box with `pictureBox`; the picture fills it exactly
  (`object-contain`).
- UI `src/pages/studio/EpisodeEditor.tsx`: `FrameControl` hands the preset
  to the editor, and `setFrame` computes `presetBox` for each selected
  overlay from its own asset's size.
- Tests: `timeline.test.ts` (`puts the picture in the box by its own
  shape, not the frame’s`: a horizontal video in a vertical frame is a
  35%×11.1% band in the middle of its cell, a vertical video in a
  horizontal frame is a 31.6%×100% band, and a source without a size keeps
  the cell; `places a preset on the picture, not on a square cell`: full is
  {0, 0, 1}, and each corner puts the picture 3% from the frame's edges at
  the top and at the bottom, while a same-shape frame keeps the old
  numbers); `EpisodePage.test.tsx` (the 103 frame test now has an overlay:
  a full-frame overlay in a 1080×1920 episode is 100%×31.64% at top 34.18%,
  and "Bottom right" moves it to left 61.99%, top 85.94%, height 11.07% —
  bottom edge at 97%).

## Contract changes

None: the plan still stores `x`, `y` and `scale` with the same meaning for
the cell. The visible difference is that the picture now fills the box.
Stored plans keep their boxes; an overlay's picture shows a little larger
where it used to sit inside a square.

## Behavior changes

- The selection frame, the corner handle and the drag area are exactly the
  picture: no black edges inside the box.
- A "Fill the frame" overlay in a frame of another aspect is a band in the
  middle: as wide as the frame (or as tall), as before. Its box no longer
  covers the whole frame.
- The frame buttons put the picture itself in place. A horizontal video in
  a 9:16 episode: full = middle, top corners = 3% from the top, bottom
  corners = 3% from the bottom.
- The Resolve marker text is unchanged (`Zoom` = `scale`, X and Y from the
  picture's middle), because the middle of the cell and of the fitted
  picture are the same point.

## Upgrade notes

The editor shows existing overlays with a larger picture in the same
position. Nothing must be re-saved; a save writes the same numbers.

## Verification

`npm run lint`, `npm run typecheck`, `npm test` (168 passed) and
`npm run build` passed. In the browser (dev library, episode "Vertical
check", 1080×1920, a horizontal PiP at 1–4 s): at 0:02.4 the overlay box
was 63×36 px inside a 180×321 px frame with `left: 55%`, `top: 16.96%`,
`width: 35%`, `height: 11.07%`, and the video filled it exactly — no black
edges, and the band sat in the middle of its cell.

The frame buttons were checked with the player test on a 1080×1920
episode and a horizontal asset: "Fill the frame" gives top 34.18% (the
middle), and "Bottom right" gives left 61.99%, top 85.94%, height 11.07%
(bottom edge at 97%). I could not click the buttons in the browser: the
overlay clip did not select from the timeline block in the running app. The
drag and arrow-key paths are covered by the existing editor tests.

## Known issues and next steps

- Resolve's PiP placement on a vertical timeline is still unconfirmed after
  this change (values unchanged). Next: an import check; if it still does
  not match, export the PiP as a frame-sized transparent overlay file.
- `SourceSwitch` (`components/project/SourceSwitch.tsx`) is still the
  hand-made switch (D27 debt).
