# 069 — Empty timeline editor in the UI (phase 13, iteration 3)

- **Date:** 2026-12-24
- **Goal:** Open `EpisodeEditor` on an empty timeline when an episode has no plan yet (D22), let users add audio/overlays/V1 clips in any order, allow deleting the last V1 clip, and save version 1 as the user's edit.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-069-empty-editor | 8503054 → be6ef75 | UI: `timeline.test.ts` (16/16) and `EpisodePage.test.tsx` (22/22) passed; 122 total |
| AI Video Studio (workspace) | iteration-069-empty-editor | 36c2b4b → (see `git log -1`) | — |

UVA is unchanged.

## Summary

`EpisodePage` now mounts `EpisodeEditor` even when `detail.data.plan` is `null` (using an empty plan `{ clips: [], audio: [], overlays: [], tracks: [] }` with `version={0}`), so a user can build an episode completely from scratch with the media panel, tracks, and undo/redo. The first save sends `base: 0` and creates version 1 marked as the user's edit.

## Changes by repository

### video-production-studio
- UI:
  - `src/pages/studio/EpisodePage.tsx`:
    - Added `EMPTY_PLAN` and always mount `EpisodeEditor` when viewing the current version (`viewing === null`).
    - Updated empty-plan description to invite adding footage or asking the agent in Chat.
    - Disabled **Export latest OTIO** when `plan.clips.length === 0` with a tooltip explaining why.
    - Renamed header **Delete** button to **Delete episode** so it does not collide with the editor toolbar's clip Delete button.
  - `src/pages/studio/EpisodeEditor.tsx`: removed the `"A plan needs at least one clip."` block in `actions.remove` so the last V1 clip can be deleted.
  - `src/pages/studio/ClipList.tsx`: enabled deleting the last clip (`disabled={count === 1}` removed) and added a short empty-V1 helper line.
  - `src/pages/studio/TimelinePlayer.tsx`:
    - When `segments` is empty, compute `total` from audio/overlay extents so A2+/V2+ clips placed before V1 are scaled and scrubbable.
    - Show `"No clips on V1"` instead of `"Clip 1 of 0"`, allow `show(t)` to move the playhead without V1 clips, and show a subtle empty-timeline prompt in the preview box when nothing is active.
  - `src/pages/studio/TimelineTracks.tsx`: use a 10 s default `rulerSpan` when `total === 0` so the ruler and drop targets span naturally before any clips are added.
  - Tests:
    - `src/pages/studio/timeline.test.ts`: `insertAt` and `overwriteAt` work on an empty `[]` clip list.
    - `src/pages/studio/EpisodePage.test.tsx`: added tests for opening an empty editor → adding audio on A2, overlay on V2, and first clip on V1 → saving v1 with `base: 0`; deleting the last clip on V1; disabling export for a saved empty plan. Updated the delete-episode test to click **Delete episode**.

## Contract changes (API, schemas)

None.

## Verification

- `npx biome check src`, `npm run typecheck`, `npm run build` passed.
- `npx vitest run src/pages/studio/timeline.test.ts src/pages/studio/EpisodePage.test.tsx` — 38 passed (16 + 22; 4 new tests).

## Known issues and next steps

- Playback (`Play`) stays a no-op when V1 has no clips (scrubbing works over audio/overlay duration).
- Next: **070 (13.4)** — verify the round-trip handoff between the user and Codex in the Chat tab on a scratch episodes folder (user starts from scratch → Codex continues → user edits → Codex sees changes), and finish phase 13.
