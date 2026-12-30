# 070 — Fixes on empty timelines (phase 13, iteration 4)

- **Date:** 2026-12-25
- **Goal:** Fix two bugs the user found while building an episode from scratch (`bugs-ideas.txt`, bugs 1 and 5), let a timeline without V1 clips play, and make a stale server visible in `dev.sh`.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-070-empty-fixes | be6ef75 → 1704fe0 | UI 125 passed (was 122), server 99 passed |
| AI Video Studio (workspace) | iteration-070-empty-fixes | 0f5bb55 → (see `git log -1`) | — |

UVA is unchanged. Both branches start from `iteration-069-empty-editor` (stacked: 067 → 068 → 069 → 070).

## Summary

**Bug 5: after the first save the plan showed "Save as version 2", and Discard emptied the timeline.** The save mutation invalidates the episode and waits for the refetch before its per-call `onSuccess` (`markSaved`) runs. When the reloaded plan (version 1) rendered first, `usePlanDraft` saw a newer version while the draft was still dirty against the empty saved state, kept the draft, and never looked at `markSaved` again. The draft stayed dirty on base 0, so Discard went back to the empty plan. Reproduced in headless Chrome (driven over CDP from Node, no installs) against a scratch studio: it happened only with the studio server from before 068 that was still running on :8766. Its 422 answers to the empty plan check shifted the timing; the current server happened to answer in the other order. The fix makes the order irrelevant: the own save is applied whenever its version equals the current version and the draft's base is behind, whichever arrives first.

**Bug 1: undoing the first clip left the playhead mid-timeline and the sound playing.** When V1 lost its last clip, the player's clip effect did nothing: the video element kept playing and the time was not clamped. Now both video slots are paused and unloaded (`src` removed), and the playhead is clamped to the new length (0 on an empty timeline). Playback stops on its own when nothing is left to play.

**Play without V1** (069's known issue): `play()` needs only a length now, and `tick()` drives audio tracks and overlays on the wall clock while V1 is empty.

**Stale servers:** `dev.sh` kept the old studio because it leaves busy ports alone. It now warns when a running uva or studio server started before the newest `.py` file of its code, and `./dev.sh --restart` stops the servers on the three ports first.

## Changes by repository

### video-production-studio
- `src/pages/studio/draft.ts`: `usePlanDraft` applies `ownSave` outside the "plan changed" branch (`draft.base !== version`), and only resets to a fresh draft when the new version is not the user's own save.
- `src/pages/studio/TimelinePlayer.tsx`: clip effect unloads both videos and clamps the time when V1 is empty; `play()` checks `total`, not V1; `tick()` has a wall-clock branch without V1.
- `src/test/setup.ts`: stubs `HTMLMediaElement.prototype.load` (jsdom).
- Tests: new `src/pages/studio/draft.test.ts` (own save with the reload first / the answer first, Discard after saving; two fail on the old code). `EpisodePage.test.tsx`: after the first save no "Save as version 2" or Discard; playing, then deleting the last clip leaves Play, position 0 and no `src` (fails on the old code); audio alone plays.

### AI Video Studio (workspace)
- `dev.sh`: `--restart`, options in any order, stale-server warning (`ps -o lstart` → `touch -t` → `find -newer`).

## Contract changes (API, schemas)

None.

## Verification

- `npm run lint`, `npm run typecheck`, `npm test` (125 passed, the full suite), `npm run build`; server `pytest` 99 passed.
- Headless Chrome on a scratch episodes folder: first save with the pre-068 server now ends "Saved as version 1" (twice); with the current server unchanged. Add a clip → Play → Undo: both videos paused without `src`, position 0, Play shown.
- `./dev.sh` with all ports busy: uva not reported (last code change 059), studio reported stale (PID started 2026-12-24 17:24, before 068).

## Known issues and next steps

- The user's `studio serve` on :8766 is still the pre-068 one: restart it (`./dev.sh --restart`, not run here so as not to stop the user's session). `--restart` itself is untested.
- Next: **071 (13.5)** — round-trip handoff check with a real Codex turn in the Chat tab (user starts → Codex continues → user edits → Codex sees the changes), then close phase 13.
- The other items of `bugs-ideas.txt` (tracks, single files, whole clips, the opening on the timeline, volume, overlay size) go to an editor-improvement phase before titles, to be planned with the user.
