# 058 — Media panel and adding as in editors (phase 10, follow-up)

- **Date:** 2026-12-24
- **Goal:** The user's remarks after 057:
  - clips on V2+ need their own sound, as in every editor;
  - adding went only to one video track and only after the current clip; it should work like the best editors;
  - an extracted sound should leave no sound on the clip (not "muted", which can be switched back on);
  - a muted clip should reach DaVinci Resolve as muted sound, not as no sound.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-058-media-panel (from `iteration-057-video-tracks`) | b7e7f26 → f16f686 | UI 111 (was 106), server 77 (unchanged count) |
| AI Video Studio (workspace) | iteration-058-media-panel (from `iteration-057-video-tracks`) | 201530b → this commit | — |

UVA is unchanged (`iteration-052-replace-similar`).

## Summary

**Overlays have sound.**
- `Overlay.sound` defaults to true.
- The player plays every overlay's sound that covers the playhead, also under a higher track's picture, at A1's mix (the pictures' own sound).
- M mutes an overlay, and E extracts its sound to an audio track.
- The export writes a "V2 sound" (…) audio track under each video track that has sound.

**Extracted sound is gone, not muted.** Extracting sets `extracted` on the clip or overlay. This field is hidden from the agent's schema, like `file`.
- On A1 nothing is left under the clip.
- The list says "sound extracted", and its mute button is disabled. M gives a notice ("mute that one instead").
- The export puts a gap there.

**Muted sound stays, switched off.** A muted clip (or overlay) is exported with its audio clip present and `enabled = false`, which should show in Resolve as a muted clip. Before, it was a gap. Whether Resolve 21 reads clip-level `enabled` from OTIO is still to be confirmed on import.

**Media panel** (`MediaPanel.tsx`), beside the player on wide screens and under it on narrow ones:
- tabs Browse (every file in the project, series or library, filters, the source monitor with I/O marks), Search, and Similar (to the clip under the playhead when the tab opens);
- each source (the monitor, the search and similar previews) has the editors' commands as buttons;
- files, candidates and the monitor's "Drag to the timeline" handle can be dragged onto a track.

**Track targeting**, as in Premiere: a click on a track's name (V1, V2…, A2…) makes it the target, shown highlighted. The defaults are V2 and A2.

**Commands:**

| Command | Key | What it does |
|---|---|---|
| Insert | `,` | at the playhead: the clip under it is split there (on a frame) and the rest moves later |
| Overwrite | `.` | over V1 from the playhead for the footage's length: both ends are split and what was there is cut out, so V1 keeps no gap |
| Place on V<target> | `Q` | an overlay at the playhead on the target video track, or the next free track above it; the target V1 overwrites |
| Audio on A<target> | — | the sound only, at the playhead, on the target audio track or the next free one above |
| Append | — | at the end of V1 |

`,` `.` and `Q` also work while the focus is in the monitor, right after marking in and out.

**Drag and drop:**
- dropping on V1 inserts at the nearest cut (a line shows where);
- dropping on V2+ (or the empty lane above) makes an overlay at the drop time on that track;
- dropping on A2+ adds the sound only.

The lane under the pointer is highlighted.

**Other changes:**
- I opens "Insert at m:ss" (Like the clip here, Search, Browse): an insert at the playhead with a split, then the trim dialog, as before.
- O places on the target video track.
- Commands from the panel do not open the trim dialog.
- Save is no longer disabled while the plan is being checked. Only known problems block it, and the server checks the plan again. In a browser check, a save right after an edit had been a silent no-op.
- The plan header counts audio clips and overlays (it said "voice-over tracks").

## Changes by repository

### video-production-studio
- Server:
  - `plan.py`: `Overlay.sound`, the hidden `Clip.extracted` and `Overlay.extracted`;
  - `export.py`: `_sound()` (playing, disabled, or a gap), "Vn sound" tracks following A1's mix;
  - `mcp_server.py`: "muted" on overlay lines;
  - shorter descriptions, so the tool definitions are exactly at the limit (the test passes at 5,494 of 5,500; there is almost no headroom left);
  - export tests for a muted clip (disabled), an extracted one (gap) and the overlay sound track.
- UI:
  - `MediaPanel.tsx` (new), `dnd.ts` (new);
  - `FootagePicker.tsx`: `FootageAction`, action buttons, draggable options;
  - `FootageDialog.tsx`: the panes exported with `actions` and `register`, the monitor's commands and drag handle, draggable files;
  - `TimelinePlayer.tsx`: `aside`, overlay sounds;
  - `TimelineTracks.tsx`: drop zones and lines, `TargetButton`, nothing on A1 under extracted clips, the overlay mute mark, `secondsAt` guarded;
  - `timeline.ts`: `extractAudio` for overlays with `extracted`, `insertAt` (split) and `overwriteAt` via the actual cut, and `planBody` sending `extracted` and overlay `sound`;
  - `EpisodeEditor.tsx`: commands, targets, keys `,` `.` `q`, drop handling, the media panel, mute and extract for overlays, Save while checking;
  - `ClipList.tsx`, `EpisodePage.tsx`;
  - tests: insert with a split, overwrite on frames (3.5 s at 25 fps lands on 3.52), extract with the flag; page tests for the media panel commands and targets, a drop on V2, and an extracted clip that cannot be unmuted.

## Contract changes (API, schemas)

- Studio `Overlay.sound` (default true).
- Plan files may hold `extracted: true` on clips and overlays.
- MCP: the descriptions of `save_edit_plan`, `create_collection` and some fields are shorter.

## Verification

- Server 77 tests. UI: lint, typecheck, 111 tests (twice) and the build pass.
- Headless Chrome with trusted input, `studio serve` on a scratch copy, "Resolve check 018":
  - IMG_0462 chosen in the panel and dragged by the monitor's handle (a real HTML5 drag through DevTools drag interception) onto V2 at 5 s became an overlay there;
  - at 1 s, `,` split IMG_0465 into 1.0 + 3.0 s around the new clip;
  - M on one clip and E on another, then Save: the plan has `extracted: true` on the extracted clip and overlays with `sound`;
  - the export had the muted clips' sound on A1 as disabled clips, a gap under the extracted one, and a "V2 sound" track.
- Two bugs found and fixed during the check:
  1. Save was silently disabled while checking.
  2. `planBody` did not send `extracted`: a script's replacement had not applied, and the test expected the old body. The test now expects it.
- The real "Resolve check 018" has a version 2 the user saved at 10:56 (an overlay, a muted clip whose sound they had extracted before this flag existed). It was left as it is.

## Known issues and next steps

- Whether Resolve shows a clip-level `enabled = false` as muted needs an import check. If it does not, fall back to a muted volume.
- The agent's tool definitions are at the 5,500 limit. The next parameter needs a decision: shorter descriptions, or a higher limit agreed with the user (D3).
- Overlays still fill the frame (no picture-in-picture or transforms).
- Phase 11 (series opening) starts at 059.
