# 056 — Audio tracks (phase 10, follow-up)

- **Date:** 2026-12-24
- **Goal:** Several audio tracks as in video editors (decision D20, recorded in this iteration):
  - A2, A3… for voice-over, music and sound extracted from a clip;
  - "Extract audio";
  - mute and volume per track.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-056-audio-tracks (from `iteration-055-timeline-audio`) | 35d62ce → e57ca13 | UI 104 (was 101), server 73 (was 68) |
| AI Video Studio (workspace) | iteration-056-audio-tracks (from `iteration-055-timeline-audio`) | 0c23a90 → this commit | — |

UVA is unchanged (`iteration-052-replace-similar`).

## Summary

**Decision D20** (in `vision.md` section 2, with roadmap items in section 9):
- V1 stays magnetic, a gapless sequence with its sound on A1;
- tracks above and below are free;
- this iteration adds audio tracks A2+; video tracks V2+ follow in 057.

**Plan format.**
- `voiceover` became `audio`: clips `{asset, track (2–9, default 2), at, start, end}`.
- `tracks` lists the tracks that differ from full volume: `{track (1–9), mute, volume (0–1)}`; A1 is the clips' own sound.
- Plans saved before this iteration load with their voice-over on A2. The model converts `voiceover` when it reads a plan.

**Checks, export, agent:**
- `check()` refuses overlaps only within one track: "audio[1]: overlaps audio[0] on A2; move one to another track." Messages say `audio[i]`.
- The OTIO export writes V1, A1, then one track per plan track (`A2`, `A3`…, gaps between clips). A muted track has `enabled = false`, and a volume below 1 is kept in its metadata (`studio.volume`). Whether Resolve reads either is not tested yet.
- `save_edit_plan(episode_id, clips, audio)`, where `audio` is a list of `{asset, at, start, end, track}`. When the agent saves, the user's mix stays. The tool definitions stay under the 5,500-character test.
- `get_episode` lists audio per track ("A2 at 0:01.0: …") and the user's mix ("Mix (the user's): A3 50%").
- `describe_changes` names audio added, removed, moved in time or to another track, trimmed, and tracks muted or turned down.

**Timeline UI:**
- Lanes A2… as far as the highest used track, plus one empty lane ("drop here") to start a new track.
- Audio clips (amber, with their waveform):
  - drag one in time and to another lane; it snaps to cuts, the playhead and the end within 6 px, and a lane where it would overlap keeps it on its own;
  - drag its edges to trim: the head moves in the source and on the timeline together, and the tail stays inside the file;
  - a warning mark, as on clips.
- The track heads (now 7 rem wide) have the label, a mute button and a volume slider, for A1 too. A muted track is grey, and A1's waveforms turn grey with "A1 muted".
- **Extract audio**: E, a toolbar button or the right-click menu. Each target clip's sound becomes an audio clip at the same time and range on the lowest free track, the clip is muted, and the new audio clips are selected. A clip without sound, or one already muted, gives a notice.
- Delete removes the selected clips and audio clips. Undo and redo cover audio edits and the mix: one drag or one slider gesture is one step.
- The "picture moved" notice and its shift button now apply to every audio clip the user has not moved by hand ("Shift audio to …"). The Clips tab lists "Audio tracks" with their track.

**Player.** Every audio clip plays in its own element, kept in sync, at its track's volume or muted. A1's mute and volume apply to the picture's elements. A changed mix is heard at once, also while paused.

## Changes by repository

### video-production-studio
- Server:
  - `plan.py`: `AudioClip`, `TrackMix`, `EditPlan.audio` and `.tracks`, the `voiceover` loader, per-track overlaps, `_audio_changes`;
  - `export.py`: tracks per plan track;
  - `episodes.py`: the agent keeps the mix; pacing counts audio clips;
  - `api.py`: `UserPlan.audio` and `.tracks`;
  - `mcp_server.py`: the `audio` parameter, audio and mix lines;
  - tests for the old voice-over, overlaps on different tracks, audio and mix changes, the export of tracks, and the mix surviving the agent's save;
  - `docs/openapi.json` regenerated.
- UI:
  - `studio.ts`: `StudioTrackMix`, `StudioPlan.audio` and `.tracks`;
  - `timeline.ts`: `DraftAudio`, `toDraftAudio`, `planBody` with tracks, `mixOf`, `setMix`, `audioLength`, `freeTrack`, `extractAudio`, `byClip(…, 'audio')`;
  - `draft.ts`: audio and mix in the draft and in undo snapshots;
  - `TimelineTracks.tsx`: audio lanes, `AudioBlock`, `TrackHead`, `audioDrag` with snapping;
  - `TimelinePlayer.tsx`: the mix;
  - `EpisodeEditor.tsx`: extract, delete selection, audio edits, mix, audio issues;
  - `ClipList.tsx`: audio list, notices by key;
  - tests: extract and free tracks, the mix, and a page test (E on clip 2 → A2 at 0:04, mute A2, the saved body with audio and tracks, two undos).

## Contract changes (API, schemas)

- Studio `EditPlan` and `UserPlan`: `audio[]` (with `track`) in place of `voiceover[]`, plus `tracks[]`.
- MCP `save_edit_plan`: the `voiceover` parameter became `audio`. Plan files written from now on have `audio`; old files still load.

## Behavior changes

The voice-over is one of the audio tracks. Agents that send `voiceover` get a validation error and should send `audio`. The tool's schema says so.

## Verification

- Server 73 tests. UI: lint, typecheck, 104 tests (four runs in a row) and the build pass.
- Headless Chrome with trusted mouse and keys, `studio serve` on a scratch copy of the episodes, "Resolve check 018":
  - E on clip 3 put its sound on A2 next to the old voice-over;
  - dragging it down and right moved it to a new A3 at 0:07.1;
  - A1 muted, and the save wrote `audio` (the voice-over on A2, the extracted sound on A3), `tracks: [{track: 1, mute: true}]`, the clip muted and `author: user`;
  - the export had V1, A1 (disabled), A2 and A3 with gaps.

  `studio serve` was then restarted on the real episodes.

## Known issues and next steps

- Volume is 0–1 (an HTML media element cannot go louder). There are no fades and no keyframed levels.
- Whether Resolve honours a disabled track or the volume metadata in OTIO is not tested.
- An extracted sound is not linked to its clip any more: moving the clip leaves it in place, as after unlinking in editors.
- Next: 057, video tracks V2+ (overlays above V1). Then phase 11.
