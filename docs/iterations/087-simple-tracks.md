# 087 — Simpler tracks (phase 16, iteration 2)

- **Date:** 2026-12-25
- **Goal:** Items 1 and 3 of the editor feedback in `bugs-ideas.txt`, as agreed in D24: no click-to-target tracks; default tracks chosen by the editor; V1's clips show their own sound, with its mute and level on the V1 head.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-087-simple-tracks | 723da14 → 727967e | UI 150 passed (server unchanged) |
| workspace | iteration-087-simple-tracks | f3a79ce → this commit | — |

UVA and the studio backend are unchanged.

## Summary

The track names V1, V2…, A2… are plain labels again; clicking one no
longer chooses a target. Every command says where its footage goes:
Insert and Overwrite go to V1 at the playhead, "Place as overlay (Q)" and
the Overlay dialog go to the first free video track above V1 at the
playhead, and "Audio only" goes to the first free audio track (A2 and up).
Dropping footage on a lane still puts it on that lane. The separate A1
lane is gone: each V1 clip now draws its own sound inside its block
(CapCut-like, as V2+ do since 073), and the V1 head carries that sound's
mute button and level slider.

## Changes by repository

### video-production-studio

- `TimelineTracks.tsx`:
  - removed `targetVideo`, `targetAudio`, `onTarget` and the `TargetButton`;
    track heads show plain names;
  - `TrackHead` is now one component for V1 (label "V1", height `h-16`)
    and A2+ (label "A2"…, `h-10`, "drop here" while empty); its controls
    are named "Mute track V1", "Volume of track V1" (and A2… as before);
  - `ClipBlock` draws the sound strip (peaks, or grey/dashed with "no
    sound", "muted" or "V1 muted"), shows "sound extracted" in the name and
    no strip for extracted clips; the name label moved to the top, as on
    overlays; `ClipSound` and the A1 lane were removed;
  - the help line under the timeline describes the new layout.
- `EpisodeEditor.tsx`: target state removed; `place` and `audioOnly` start
  from V2 and A2 instead of a target; media panel actions are "Place as
  overlay (Q)" and "Audio only"; the Overlay dialog says it puts the title
  on the first free video track above V1.
- `MediaPanel.tsx`: the help text no longer mentions a target track.
- Tests updated for the new behaviour:
  the clip's sound inside the block (and "muted" after M); V1's head with
  "Mute track V1" and "Volume of track V1", and no "Target" buttons on the
  page; Q puts a first overlay on V2 and a second on V3 at the playhead;
  "Audio only" puts sound on A2, then A3.

## Contract changes

None. The plan stores the same clips, audio, overlays and tracks (V1's
sound is still track 1; the OTIO export is unchanged).

## Verification

UI: `npm run lint`, `npm run typecheck`, 150 tests and `npm run build`
passed. No browser check: the new V1 block layout (sound strip under the
thumbnail) and the V1 head should be looked at with `./dev.sh --restart`.

## Known issues and next steps

- The V1 head is 64 px high, as the V1 lane; the mute button and slider sit
  centred in it.
- The media panel still shows the Length switch; 088 removes it (D24).
- Next: 088 — adding and trimming footage (D24).
