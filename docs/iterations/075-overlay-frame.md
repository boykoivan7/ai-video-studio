# 075 — Overlay size and position (phase 14, iteration 4)

- **Date:** 2026-12-25
- **Goal:** The user's idea 2 (`bugs-ideas.txt`): resize and move pictures on V2 and higher, e.g. a part of a video or a photo in the bottom-right corner.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-075-overlay-frame | 886c7be → e004a52 | UI 140 passed (was 137), server 103 passed (was 101) |
| AI Video Studio (workspace) | iteration-075-overlay-frame | ea40522 → (see `git log -1`) | — |

UVA is unchanged.

## Summary

**Plan format.**
- `Overlay.transform` is `{x, y, scale}`: the box's left and top edges and its size, as fractions of the frame. The picture fits inside the box, as it does in the full frame.
- `None` fills the frame, so older plans are unchanged.
- It is hidden from the agent's schema, like `volume` (074), and the tool definitions do not grow.
- Limits: `x` and `y` from −1 to 1, `scale` from 0.05 to 1.
- The editor keeps at least a tenth of the box on screen and stores a full-size box as none (`frameBox`).

**What the agent reads:**
- `get_episode` lists a picture in picture as "V2 at 0:01.0: … PiP 35% bottom right".
- `describe_changes` names "in the frame: PiP 35% bottom right", or "full frame".

**Export.** A PiP overlay's box goes into its V2+ clip's OTIO metadata (`studio.transform`). Resolve does not take positions from OTIO metadata, so in Resolve the overlay will fill the frame until the box is set there by hand. Placing it automatically would need Resolve scripting (phase 17) or rendering. Not checked in Resolve.

**Player:**
- It shows every overlay at the time, lowest track first, each in its box.
- An overlay that fills the frame hides the tracks under it (only those are skipped). Before, only the top overlay was shown, which was right only while every overlay filled the frame.
- Each overlay has its own muted video element, kept in sync as before.

**Editor:**
- With overlays selected, the toolbar shows **Frame**: Full and the four corners (35 % of the frame, 3 % from the edges), plus a size slider (10–100 %) that grows and shrinks the box around its middle.
- In the picture, a selected overlay has a dashed frame. Drag it to move it, and drag its corner to resize it (the top-left stays). One drag is one undo step.

## Changes by repository

### video-production-studio
- `server/src/studio/plan.py`: `Transform`; `Overlay.transform`; `Overlay.in_frame()`; the frame in `_overlay_changes`.
- `server/src/studio/mcp_server.py`: overlays' lines name a PiP.
- `server/src/studio/export.py`: the box in a PiP overlay's metadata.
- `server/docs/openapi.json`: the `Transform` schema (regenerated); `src/api/studio-schema.d.ts` regenerated; `src/api/studio.ts`: `transform` on overlays, `StudioTransform`.
- `src/pages/studio/timeline.ts`: `Transform`, `FULL_FRAME`, `FRAME_PRESETS`, `boxOf`, `frameBox`, `overlaysAt`; `planBody` keeps `transform`.
- `src/pages/studio/TimelinePlayer.tsx`: `OverlayLayer` renders `OverlayPicture`s in their boxes; `Framing` (selected keys, `onFrame`) for dragging and resizing.
- `src/pages/studio/EpisodeEditor.tsx`: `setFrame`, `FrameControl`, `framing` passed to the player.
- Tests:
  - server: `in_frame`, the schema stays hidden, the change line, export metadata;
  - UI: `overlaysAt` (a full frame hides lower tracks, a PiP does not), `frameBox`; a page test where V3 fills the frame and hides V2, Bottom right puts it in the corner and shows V2, a drag moves it, the size slider grows it around its middle, and the save holds `{x: 0.445, y: 0.545, scale: 0.5}` only on V3.

## Contract changes (API, schemas)

- Plans may carry `transform` on overlays (not in the agent's schema). The OpenAPI schema gains `Transform`.
- Agent-visible text: overlays in part of the frame are named "PiP n% …".

## Verification

- Server `pytest` 103 passed. UI `npm run lint`, `npm run typecheck`, `npm test` 140 passed, `npm run build`.
- Headless Chrome (scratch studio on :8767, as in 073): selecting the overlay and clicking Bottom right gave `left: 62%; top: 62%; width: 35%`, and a mouse drag moved it to `left: 24.8%; top: 29%`. The screenshot shows the PiP over the V1 picture with its dashed frame and corner handle, and the Frame control in the toolbar.

## Known issues and next steps

- Resolve will not place the PiP from the OTIO file (metadata only); set it in Resolve's Inspector, or wait for scripting or rendering later.
- No crop, rotation, opacity or keyframed motion; the box keeps the frame's 16:9 shape.
- Several overlays showing at once each decode their own video, which is heavier on slow drives.
- Next: **076 (14.5)** — project sources: add single files, and pick files or folders in a dialog (a small UVA endpoint to browse drives; both repositories).
