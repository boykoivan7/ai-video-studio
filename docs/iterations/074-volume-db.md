# 074 — Volume in dB per clip and per track (phase 14, iteration 3)

- **Date:** 2026-12-25
- **Goal:** The user's idea 1 (`bugs-ideas.txt`): raise and lower the sound of videos and audio in dB, per clip and per track, up to louder than recorded.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-074-volume-db | 7592a26 → 886c7be | UI 137 passed (was 134), server 101 passed (was 99) |
| AI Video Studio (workspace) | iteration-074-volume-db | 1072b14 → (see `git log -1`) | — |

UVA is unchanged.

## Summary

**Plan format (backend).**
- `Clip`, `Overlay` and `AudioClip` have `volume`: the user's gain for the item's sound, on top of its track's. It runs from 0 to 4: 1 plays as recorded, 4 is +12 dB.
- Like `extracted`, `volume` is `SkipJsonSchema`. The agent never sends it, and the tool definitions do not grow (still under the 5,500-character test).
- `TrackMix.volume` goes up to 4 too (was 1).
- The UI's Studio types add `volume` by hand, as they do for `extracted`, because the field is not in the OpenAPI schema.

**What the agent reads, in dB** (`plan.decibels`: "-6 dB", "+6 dB", "-inf dB"):
- `describe_changes` names a level change on clips, audio clips and overlays ("clip 1 (…): volume -6 dB"), and an overlay muted or unmuted (it was not named before).
- Track changes read "A3 volume 0 dB → -6 dB". In `get_episode` the mix reads "A3 -6 dB" (was "50%").

**Export.** A clip's own level, and a track's, go into the OTIO metadata as `studio: {volume, volume_db}`: on A1 clips, on "Vn sound" clips, on A-track clips and on tracks. Whether Resolve reads it is still unknown (as in 056).

**Editor:**
- **Level** slider in the toolbar while something is selected: −40 dB (silence) to +12 dB in 0.5 dB steps, applied to every selected clip, overlay and audio clip. It shows the first one's level, and a double click returns to 0 dB. One gesture on the same selection is one undo step.
- **Track heads** (A1, A2…): the volume slider works in dB (−40 to +12), shows the level in its tooltip and returns to 0 dB on a double click.
- The clip list shows a level that differs ("· +6.0 dB").
- **Waveforms follow the sound:** A1 clips, A-track clips and the linked sound in overlays are drawn at their track's volume times their own level, clipped at full height.
- Extracting a sound, and moving a clip between V1 and V2+, keep its level.

**Player** (`gain.ts`):
- A media element's `volume` stops at 1. An element that needs more is routed once through a Web Audio `GainNode`, and stays routed.
- Elements that never need more than 1 keep using `volume`, so nothing changes for ordinary plans.
- The proxies come from the same origin through Vite's proxy, so the audio graph may read them.
- The audio context is resumed on Play.
- The level heard is the track's volume times the item's (V2+ sound follows A1, as before).

## Changes by repository

### video-production-studio
- `server/src/studio/plan.py`: `MAX_GAIN`, `volume` on `Clip`, `AudioClip` and `Overlay`; `TrackMix.volume` up to 4; `decibels()`; level lines in `describe_changes`, `_audio_changes` and `_overlay_changes` (which also names mute).
- `server/src/studio/export.py`: `_keep_volume()` on clips' sound, A-track clips and tracks.
- `server/src/studio/mcp_server.py`: the mix in dB.
- `server/docs/openapi.json`: `TrackMix.volume` maximum 4.
- `src/api/studio.ts`: `volume` on the plan's clip, audio and overlay types.
- `src/pages/studio/timeline.ts`: `MAX_GAIN`, `MIN_DB`, `toDb`, `fromDb`, `formatDb`; `planBody` keeps a level only when it is not 1; `liftClip`, `lowerOverlay` and `extractAudio` carry it.
- `src/pages/studio/gain.ts` (new): `setGain`, `resumeAudio`.
- `src/pages/studio/TimelinePlayer.tsx`: gains through `setGain` for V1's slots and every sound; `resumeAudio` on Play.
- `src/pages/studio/TimelineTracks.tsx`: dB track sliders; `peakPath(peaks, level)` for the three waveforms.
- `src/pages/studio/EpisodeEditor.tsx`: `setLevel`, `LevelControl`.
- `src/pages/studio/ClipList.tsx`: the level in a row.
- Tests:
  - server: `decibels`, the 4.0 limit, `volume` absent from the agent's schemas, change lines, export metadata; the mix and track-change strings are now in dB;
  - UI: dB conversion and `planBody`; a page test that sets clip 1 to +6 dB and A1 to −6 dB and saves `volume: 1.9953` and the track's `0.5012`, with no `volume` on the untouched clip.

## Contract changes (API, schemas)

- Plans may carry `volume` (0–4) on clips, audio clips and overlays (not in the schema, like `extracted`), and track volume may be up to 4. Older plans load as before (default 1).
- Agent-visible text: the mix and track volume changes are in dB, not percent.

## Verification

- Server `pytest` 101 passed. UI `npm run lint`, `npm run typecheck`, `npm test` 137 passed, `npm run build`.
  - One full run on the loaded machine had 5 unrelated tests time out (Library, Projects); they passed on the next two runs.
- Headless Chrome (scratch studio on :8767, as in 073) with a plan of A1 at +9.5 dB, a clip at +6 dB and an overlay at −6 dB:
  - V1 and the overlay's sound played in sync, routed through Web Audio (a second `createMediaElementSource` on them throws `InvalidStateError`);
  - the overlay's muted picture element stayed unrouted;
  - the A1 slider showed +9.5 dB and the clip list +6.0 dB.
  - The first load right after starting Vite showed the timeline still at 0; the next three loads played. Loudness itself was not measured.

## Known issues and next steps

- No fades and no keyframed levels; a level is per clip.
- V2+ sound has no track mix of its own (it follows A1).
- Whether Resolve reads the volume metadata or a disabled track is still untested; if not, export may need another form (Resolve's own clip volume is not in OTIO).
- Next: **075 (14.4)** — overlay size and position on V2+ (scale and place a picture-in-picture in the player and the export).
