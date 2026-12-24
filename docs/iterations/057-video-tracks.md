# 057 — Video tracks (phase 10, follow-up)

- **Date:** 2026-12-24
- **Goal:** Video tracks V2, V3… with overlays above the magnetic V1 (decision D20). This completes the multi-track timeline the user asked for.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-057-video-tracks (from `iteration-056-audio-tracks`) | e57ca13 → b7e7f26 | UI 106 (was 104), server 77 (was 73) |
| AI Video Studio (workspace) | iteration-057-video-tracks (from `iteration-056-audio-tracks`) | b659c2c → this commit | — |

UVA is unchanged (`iteration-052-replace-similar`).

## Summary

**Plan format.** `overlays`: `{asset, track (2–9, default 2), at, start, end}`. An overlay is a video or a photo over V1 at its own time, without sound (to hear it, extract or add its audio separately); the top track shows.

**Checks, export, agent:**
- `check()` refuses an audio file as an overlay, an end before the start or past the file's end (photos have no end), and overlaps within one video track ("overlays[1]: overlaps overlays[0] on V2; move one to another track."). It warns about an overlay that starts after the last clip.
- The OTIO export writes V1, then V2, V3… (with gaps), then the audio tracks.
- `save_edit_plan` takes `overlays`. The tool definitions grew past the 5,500-character test (6,102), so their descriptions were shortened instead of raising the limit (D3), to just under it:
  - shorter field descriptions;
  - `audio` and `overlays` default to `[]` (no `anyOf null`);
  - no class description on `AudioClip` (a code comment says why);
  - shorter docstrings for `save_edit_plan`, `create_series`, `create_episode`.
- `get_episode` lists overlays ("V2 at 0:02.0: …"), and `describe_changes` names overlays added, removed, moved in time or between tracks, and trimmed.
- The files overlays use are kept, like the clips' (`used_assets`).

**Timeline UI:**
- Video lanes above V1: the highest track on top, plus an empty one ("drop here") for a new track.
- Overlay blocks (blue, with their frame):
  - drag in time and between video tracks (snapping to cuts and the playhead; a busy lane keeps the overlay where it was);
  - edge trims (the head moves in the source and on the timeline together);
  - warning marks.
- **Overlay at playhead**: O, a toolbar button (layers) or the right-click menu. It opens the footage dialog with "Like the clip under it", Search and Browse (with the source monitor's in and out).
  - The overlay is placed at the playhead on the lowest free video track.
  - Its length is the marked range, or the plan's typical clip length around the chosen frame or shot.
  - It is selected afterwards.
- Delete removes selected overlays too. Undo and redo cover them.

**Player.** An overlay layer over the two V1 elements shows the top overlay at the current time:
- a muted video kept in sync with the timeline (re-seeked when it drifts more than 0.25 s, played and paused with the timeline);
- or a photo.

## Changes by repository

### video-production-studio
- Server:
  - `plan.py`: `Overlay`, `EditPlan.overlays`, the overlay checks, `_overlay_changes`;
  - `export.py`: video tracks;
  - `episodes.py`: used assets;
  - `api.py`: `UserPlan.overlays`;
  - `mcp_server.py`: the `overlays` parameter, lines, shorter definitions;
  - tests for per-track overlay checks, overlay changes, the V2/V3 export and an agent saving and reading overlays;
  - `docs/openapi.json` regenerated.
- UI:
  - `studio.ts`: `StudioPlan.overlays`;
  - `timeline.ts`: `DraftOverlay`, `toDraftOverlays`, `planBody(…, overlays)`, `overlayAt`, `freeOverlayTrack`, `byClip(…, 'overlays')`;
  - `draft.ts`: overlays in the draft and in snapshots;
  - `TimelinePlayer.tsx`: `OverlayLayer`;
  - `TimelineTracks.tsx`: video lanes, `OverlayBlock`, `overlayDrag`;
  - `EpisodeEditor.tsx`: the overlay dialog and action, delete, edits, issues;
  - tests for the top overlay and the free track, and a page test (O, Browse, marks 2–4 s, the overlay on V2 at 0:00 selected and shown by the player, saved, then deleted).

## Contract changes (API, schemas)

- Studio `EditPlan` and `UserPlan`: `overlays[]`.
- MCP `save_edit_plan`: an optional `overlays` parameter. The descriptions of `save_edit_plan`, `create_series` and `create_episode` are shorter.

## Verification

- Server 77 tests. UI: lint, typecheck, 106 tests (twice) and the build pass.
- Headless Chrome with trusted input, `studio serve` on a scratch copy, "Resolve check 018":
  - O at 0:03 opened "Overlay at 0:03.0";
  - Browse in the project listed its six files, and IMG_0462 opened in the monitor;
  - "Use this" placed it on V2 at 0:03.0 (3.1 s);
  - while playing, its video ran in sync (1.40 s in), shown over the airport clip;
  - the save wrote `overlays`, and the export had V2 with a 3 s gap and the clip.

  The first run of the check script clicked the wrong button (its selector matched the clip list's "Show clip N"); this was fixed in the script. `studio serve` was then restarted on the real episodes.

## Known issues and next steps

- Overlays fill the frame. There is no picture-in-picture, no position or scale, and no transitions or opacity.
- Only the top overlay is decoded, and a new overlay loads when it starts (no preloading), so its first frame may come late on slow drives.
- Phase 10 is complete with its follow-ups (050–057). Next: phase 11, the series opening (D17).
