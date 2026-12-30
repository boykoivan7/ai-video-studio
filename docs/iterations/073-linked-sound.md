# 073 — Linked sound on V2+ and moving clips between tracks (phase 14, iteration 2)

- **Date:** 2026-12-25
- **Goal:** The user's bugs 2 and 3 and idea 6 (`bugs-ideas.txt`): V2+ videos seemed to have no sound, clips could not move between V1 and V2+, and a video with its sound should be one block, as in CapCut. Decision A (agreed in 072) is recorded here.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-073-linked-sound | 87650c9 → 7592a26 | UI 134 passed (was 130) |
| AI Video Studio (workspace) | iteration-073-linked-sound | 31ef316 → (see `git log -1`) | — |

UVA and the studio backend are unchanged.

## Summary

**Decision A, a refinement of D20** (recorded in `vision.md`):
- A video clip and its own sound are one block on every video track. On V1 the sound stays in the A1 lane under the clips, linked to them as before. On V2+ it is drawn in the lower part of the overlay block.
- Separate A tracks hold only sound that stands alone: music, voice-over, extracted sound.
- V1 stays magnetic; V2+ stay free.

**Why the user heard no V2 sound.** It plays in the current code. In headless Chrome against the dev library, with a scratch studio on :8767 and a muted V1 clip under a V2 overlay, the overlay's `<audio>` element played unmuted and in sync with the timeline. The user's notes were written before 070, when a timeline could not play without V1 clips, and the user's `studio serve` was older still. Nothing on the timeline showed that an overlay had sound, which made the problem look real.

**Linked sound on V2+.**
- Overlay blocks show the frame in their upper 60 % and their own sound below it.
- The sound part is an emerald waveform, or grey and dashed when the overlay is muted (M).
- It is hidden when the file has no sound or the sound was extracted.

**Moving between V1 and V2+.**
- **Up:** drag a V1 clip onto a video track above V1. It becomes an overlay at the block's time, on that track or the next free one above, and keeps its sound state. V1 closes up.
- **Down:** drag an overlay onto V1. It becomes a clip at the nearest cut (the drop line shows where).
- While dragging, the lane under the pointer is highlighted.
- One drag is one undo step.

**Already there:**
- Extract audio (E) already put the sound on the lowest free A track, or on a new one when all are busy (`freeTrack`, 056).
- The export already wrote a "V2 sound" track for overlays (058).

**Track target.** It is now explained in place: each track name's tooltip says what the target does (Place `Q` and Overlay at playhead `O` for video tracks, "Audio on An" for audio tracks), and so does the line under the timeline. The highlight is unchanged. Automatic reload remains for 078.

## Changes by repository

### video-production-studio
- `src/pages/studio/timeline.ts`: `liftClip` (a V1 clip to an overlay on a free track from the chosen one up) and `lowerOverlay` (an overlay to a clip at `cutIndexAt`); both keep the file, range, `sound` and `extracted`.
- `src/pages/studio/TimelineTracks.tsx`:
  - the `move` gesture has `y`, `lift` and `id`; the overlay gesture has `lower`;
  - `videoLaneAt(clientY)` finds the lane under the pointer; drop hints reuse `dropHint`;
  - `onLift` and `onLower` props;
  - `OverlaySound` (peaks under the picture);
  - target tooltips and the help line.
- `src/pages/studio/EpisodeEditor.tsx`: `onLift` and `onLower` edit clips and overlays in one step, with the drag's undo group.
- Tests: unit tests for `liftClip` and `lowerOverlay` (sound kept, busy track, nearest cut); a page test that drags `b.mov` from V1 up to V2 (its sound strip shown, V1 closed up), back down before `a.mov`, and undoes the lowering in one step. jsdom has no layout, so the video tracks' rectangle is stubbed.

## Contract changes (API, schemas)

None.

## Verification

- `npm run lint`, `npm run typecheck`, `npm test` (134 passed), `npm run build`.
- Headless Chrome over CDP (script in the session scratchpad, not committed) against `uva serve` on the dev library, a scratch `studio serve --port 8767` and Vite on :5199:
  - V2 sound plays unmuted and in sync under a muted V1 clip;
  - dragging V1's second clip up made "Overlay IMG_8685.MOV on V2 at 0:08.0" and left one V1 clip;
  - dragging an overlay at 0:02 down onto V1 put it first.
- The servers were stopped afterwards. The user's own `studio serve` on :8766 was left running; it is from before 068, so restart it with `./dev.sh --restart`.

## Known issues and next steps

- Lifting the last V1 clip puts the overlay after V1's new end, where it is not played; the plan check warns about it ("starts after the last clip").
- V2+ sound follows A1's mute and volume, and there is no per-track mix for video tracks. 074 adds volume per clip and per track.
- Several selected clips are not moved together between tracks: only the dragged one moves.
- Next: **074 (14.3)** — volume in dB per clip and per track (A1 too), Web Audio gain above 0 dB, the waveform following it.
