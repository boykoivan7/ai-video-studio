# 055 — Timeline audio and trim transport (phase 10, follow-up)

- **Date:** 2026-12-24
- **Goal:** The user's remarks after 054:
  - the trim dialog has no playhead, and playing needs better buttons;
  - dragging clips on the timeline "does not work";
  - the timeline should show audio.

  This iteration fixes the first two and shows each clip's sound. More audio tracks, extract audio and video tracks are planned next (056, 057).

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-055-timeline-audio (from `iteration-054-timeline-editor`) | 72b3a4b → 35d62ce | UI 101 (was 100), server 68 (unchanged) |
| AI Video Studio (workspace) | iteration-055-timeline-audio (from `iteration-054-timeline-editor`) | 9e8babe → this commit | — |

UVA is unchanged (`iteration-052-replace-similar`).

## Summary

**Dragging clips.** With real (trusted) mouse events over the DevTools protocol, the 054 drag did move a clip. But the block stayed in place and only a thin line marked where it would go, so a short drag looked like nothing happened. Now:
- the clip follows the pointer (raised, half transparent);
- the other clips slide to make room where it will land (animated).

**A1, the clips' own sound.** A lane under V1 draws each clip's waveform. It uses UVA peaks for the clip's range, 200 per clip, stretched to its width.
- A muted clip is grey and dashed, marked "muted".
- A file without sound (a photo, or no `audio_codec`) is marked "no sound".
- A click selects the clip, as on V1.

The lane follows clips while they are dragged. A label column (V1, A1, A2) sits left of the scrolling tracks.

**Trim dialog transport:**
- a red playhead over the waveform that runs while the viewer plays;
- a click on the waveform seeks, and dragging scrubs; the handles trim (8 px around them);
- buttons: go to in, one frame back, Play/Pause (large), one frame forward, go to out, "Play the clip" (in to out, then stops), the playhead time, "Set in (I)" and "Set out (O)" at the playhead;
- keys, with the focus in the dialog when it opens: Space plays or pauses, I and O set the edges at the playhead, ←→ step a frame (Shift: 10); on a focused handle, ←→ move that edge;
- clicking the video plays or pauses it.

## Changes by repository

### video-production-studio
- `TimelineTracks.tsx`: drag preview (`drag` state, `lefts` from `moveClip`), the `ClipSound` lane, track labels.
- `TrimDialog.tsx`: `VideoTrim` rewritten with the transport and the playhead; `initialFocus` on the dialog.
- `EpisodePage.test.tsx`: a test for A1 "muted" after M, and in the trim dialog ←← I → in 0.08 s, Play/Pause, go to out.

## Contract changes (API, schemas)

None.

## Verification

- UI: lint, typecheck, 101 tests and the build pass.
- Headless Chrome with trusted mouse input on "Resolve check 018":
  - mid-drag, clip 1 was drawn under the pointer (x 301 → 695) while clip 2 moved to the start; on release it became the third clip;
  - A1 drew the waveforms, and the photo showed "no sound";
  - in the trim dialog, Play moved the playhead (2.42 s → 3.23 s).
- The user should check the drag with their mouse or trackpad again. If it still fails, tell which browser and input device.

## Known issues and next steps

The user chose a magnetic V1 (gapless, as now) with free tracks above and below it, and wants all of these:
- **056 audio tracks:**
  - A2, A3… for voice-over, music and extracted sound;
  - "Extract audio" detaches a clip's sound onto a track, to move and trim it apart from the picture (J/L cuts); the clip is then muted;
  - per-track mute and volume.

  This changes the plan format (the voice-over becomes audio tracks), `check()`, the OTIO export (D11), `save_edit_plan` and `get_episode` (keep them compact, D3), and the player. Record it as decision D20.
- **057 video tracks V2+:** overlays above V1; the top one shows.
- Phase 11 (series opening) starts at 058.
