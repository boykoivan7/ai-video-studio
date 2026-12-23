# 050 — Timeline playback (phase 10, iteration 1)

- **Date:** 2026-12-23
- **Goal:** Play an episode's edit plan in the episode page from the proxies, with a playhead, seeking and keys (D19). This is the first step before the user edits the plan.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-050-timeline-playback (from `iteration-049-quick-tagging`) | 39e1b97 → df6759a | UI 89 (was 85), server 64 (unchanged) |
| AI Video Studio (workspace) | iteration-050-timeline-playback (from `iteration-049-quick-tagging`) | 13ce843 → this commit | — |

UVA is unchanged: it stays on `iteration-047-library-refinements`. Its `GET /assets/{id}/files/proxy` already answers range requests (206), which is what video seeking needs.

## Summary

The episode page has a player above the strip of clips. It renders nothing: it plays the plan straight from the cached proxies.

- **Two video elements take turns.** While one plays a clip, the other has already loaded the next clip at its in-point, so cuts do not wait for the network. Clips marked without sound play muted.
- **Stills** (an image clip, or a clip whose proxy is not ready) show the thumbnail and hold for their duration on a wall clock.
- **Voice-over** plays in its own `<audio>` per track. It is placed by `at`/`start`/`end` (no end: to the end of its file), and moved back in sync when it drifts more than 0.25 s from the picture.
- **The picture is the clock.** While the next clip loads or seeks, timeline time holds instead of running ahead.
- **Playhead and seeking:**
  - a red playhead on the strip and on the voice-over lane;
  - press or drag on the strip to seek;
  - the current clip's block is highlighted.
- **Controls:** buttons for the previous cut, play/pause and the next cut, the time (`0:12.5 / 0:18.5`) and "Clip 5 of 6". Keys work anywhere on the page except in text fields:

  | Key | Action |
  |---|---|
  | Space | Play or pause |
  | ↑ / ↓ | Previous / next cut (as in Resolve) |
  | ← / → | One frame back / forward (the clip's fps) |
  | Shift+← / → | One second |
  | Home / End | Start / end of the timeline |

- Playing from the end starts again from the beginning. An earlier version shown read-only plays too.

## Changes by repository

### video-production-studio

- `src/pages/studio/timeline.ts` (new): pure timeline helpers, unit-tested in `timeline.test.ts`:
  - `segmentsOf`, `totalOf`, `segmentAt`;
  - `cutsOf`, `nearestCut`;
  - `voicePosition`;
  - `formatTime`.
- `src/pages/studio/TimelinePlayer.tsx` (new):
  - the player engine: refs, a `requestAnimationFrame` loop, `show(t)`, `advance()`, voice sync;
  - `TimelineStrip` (a `role="slider"` around the existing strip), `Playhead`;
  - `ClipFrame` and `VoiceOverBlock`, moved from the episode page.
- `src/pages/studio/EpisodePage.tsx`: the strip and voice-over lane are replaced by `<TimelinePlayer key={version} plan={plan} />`. The clip list uses `segmentsOf`.
- `src/api/queries.ts`: `useAssetDetails(ids)`, a `useQueries` over the same cache entries as `useAsset`.

## Contract changes (API, schemas)

None.

## Behavior changes

The episode page's timeline preview is now a player. The strip keeps its labels and `aria-label`.

## Verification

- UI: lint, typecheck, 89 tests and the build pass. New tests:
  - the timeline helpers;
  - the episode page: the first clip loaded and the next clip preloaded and muted in the other element, ↓/↑ between cuts, the slider value, Play/Pause.
- Real browser (headless Google Chrome 158 driven over the DevTools protocol, against the dev library, `uva serve` and `studio serve`), episode "Resolve check 018" (6 clips: 4 iPhone videos, a vertical clip, a still; a voice-over at 0:02):
  - clips played in order, and the elements swapped at each cut;
  - the voice-over started at 0:02.0 and stopped at the end of its 3.5 s file;
  - Space paused, ↓ jumped to the next cut;
  - a press at 80% of the strip seeked to 0:14.8;
  - the still held for 3 s, and playback stopped at 0:18.5 with the button back to Play.
- The first play after loading the page waited about 4 s before the picture moved (a cold proxy). Later starts took 29 ms. The user should check it in Chrome too.

## Known issues and next steps

- A cut waits if the next proxy has not buffered yet. Time holds, so the voice-over is re-synced after the wait.
- Cuts land within about one animation frame (≈17 ms) of the out-point. This is a preview, not a render: Resolve renders (D4).
- No volume control and no per-clip audio levels.
- Next: 051, the user's edits:
  - a plan-saving HTTP endpoint (`author: user`);
  - delete, reorder, and trim with handles, frame steps and UVA waveform peaks;
  - voice-over warnings and shifting.
