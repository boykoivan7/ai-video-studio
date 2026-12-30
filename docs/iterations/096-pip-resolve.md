# 096 — PiP values for Resolve (phase 17, iteration 1)

- **Date:** 2026-12-26
- **Goal:** The user asked whether a Resolve Python or Lua script after the OTIO import can place a picture in picture, or whether to stay on OTIO. Chosen with the user: stay on OTIO and put the ready Inspector values on a marker of each PiP clip.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-096-pip-resolve | d317e2d → 2fbf095 | Server 149, UI 160 passed |
| workspace | iteration-096-pip-resolve | (see `git log -1`) | — |

UVA is unchanged.

## Summary

**Resolve scripting checked.** DaVinci Resolve 21.1 release notes: "Advanced scripting now requires DaVinci Resolve Studio"; external scripting (Local/Network) and Python scripting are Studio only. The free edition keeps Lua in the Console, and access differs between builds. A Studio-only call from the free edition also shows an upsell window that breaks later API calls. So a script after the import is not a reliable feature for the free Resolve (D4), and the plan stays on OTIO (D11).

**Marker with ready values.** A PiP overlay's clip on V2+ now carries a marker:
`PiP: Zoom 0.35 · X +566 · Y −319 (1080p) · X +1133 · Y −637 (4K)`
- Zoom is the box's `scale` (trailing zeros dropped).
- X, Y are the box's middle in pixels from the frame's middle: X = (x + scale/2 − 0.5) × W, Y = (0.5 − (y + scale/2)) × H, rounded to whole pixels, for a 1920×1080 and a 3840×2160 timeline.
- The marker goes at the clip's in-point, is blue, and is added only when the overlay is smaller than the frame.
- The box stays in the clip's metadata as before.

**Editor.** The Frame control shows the same values beside the size while the overlay is smaller than the frame ("Resolve: …"), with a tooltip that says to type them into the clip's Inspector in Resolve.

## Changes by repository

### video-production-studio

- `server/src/studio/export.py`: `pip_values(Transform)`; a PiP clip gets a blue OTIO marker with that text.
- `server/tests/test_export.py`: PiP marker text; no marker on a full-frame overlay.
- `src/pages/studio/timeline.ts`: `pipValues(box)` (same text as the server).
- `src/pages/studio/EpisodeEditor.tsx`: the Resolve values in `FrameControl`.
- `src/pages/studio/timeline.test.ts`: `pipValues` for bottom right and top left.
- `src/pages/studio/EpisodePage.test.tsx`: the text shows beside Frame after Bottom right.
- `server/README.md`: Biome table reflow (it failed `npm run lint` before).

## Contract changes

None. No API change; the OTIO file gains a marker on PiP clips.

## Verification

- Server `python -m pytest -q`: 149 passed.
- UI `npm run lint`, `npm run typecheck`, `npm test` 160 passed, `npm run build`.
- Not checked in the browser or in Resolve: whether Resolve imports OTIO clip markers, and whether typing the values gives the same box as the editor.

## Known issues and next steps

- Resolve may not import clip markers from OTIO; the user should check one export by hand.
- The pattern of the box is the only shape; no crop, rotation or opacity.
- Next: **097** — read the final edit back from an OTIO exported by Resolve.
