# 051 — The user's edits (phase 10, iteration 2)

- **Date:** 2026-12-23
- **Goal:** The user edits the agent's plan in the episode page (D19): delete, reorder, trim (handles, frame steps, the audio waveform), with the agent's checks, saved as their own versions that the agent sees.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | iteration-051-user-edits (from `iteration-047-library-refinements`) | f2beebb → 621b2cf | 565 (was 564) |
| video-production-studio | iteration-051-user-edits (from `iteration-050-timeline-playback`) | df6759a → 7d1d8b7 | UI 92 (was 89), server 68 (was 64) |
| AI Video Studio (workspace) | iteration-051-user-edits (from `iteration-050-timeline-playback`) | c19ffc1 → this commit | — |

## Summary

**Editing in the episode page.** The current plan is a draft that the player plays as it changes. Each clip row has these controls:
- a drag handle (drag to reorder);
- Move up / Move down;
- Mute / Unmute;
- Trim;
- Delete (not the last clip).

A click on the clip number shows it in the player. While the draft differs from the saved plan, a sticky bar shows "Unsaved changes · Save as version N+1 · Discard". ⌘S/Ctrl+S saves. Leaving the page asks first.

**Trimming.** The panel shows the file's waveform from 3 s before to 3 s after the clip, with the parts outside the clip greyed:
- in and out handles: drag them, or click near one;
- on a focused handle, ←/→ move it one frame, Shift+←/→ ten frames;
- −1f/+1f buttons for both edges;
- the length;
- "Play from in" plays the draft from that clip.

Times snap to the file's frames (`fps`), and at least one frame is kept. A photo has "Shown for" ±0.5 s instead.

**Checks while editing.** The draft is checked 400 ms after each change (`POST /plan/check`): the same `check()` the agent's plans pass, plus repeats in the series.
- Problems block saving.
- Warnings appear under the clip they name, without the `clips[N]` prefix: mid-speech cuts, shaky seconds, better takes, repeats.
- Warnings that name no clip appear above the list.
- The saved plan is checked too, so its warnings are visible without editing.

**Voice-over.** It stays at its timeline time. For each voice-over, the editor remembers the frame it started on in the saved plan (clip and source time):
- if the edits move that frame, it warns and offers "Shift voice-over to m:ss.s";
- if that clip was deleted, it says so and leaves the voice-over where it is.

**Saving and versions.**
- `PUT /episodes/{id}/plan` saves through the same checks, as a new version with `author: "user"`.
- `base` is the version the edits started from: a newer one refuses the save (409) instead of overwriting the agent's newer plan.
- The user's edits do not mark their notes as addressed; only the agent's plans do.
- Restoring an old version is now the user's version too.
- The version menu shows "you" or "agent", and the header says "(your edit)".

**What the agent sees.** `get_episode` reads "Plan v5, edited by the user: …" and lists the changes since the agent's last version, at most 20:

```
The user's changes to your v1 (keep them unless a note says otherwise):
- clip 1 (was 2, 8a6188c8 IMG_8608.MOV): trimmed 0.5–3 → 0.57–2 s
- removed was-clip 1: db73c5d1 IMG_0465.MOV 2–6 s
```

How clips are matched:
- the same range first, then the same file with the most overlap;
- "moved" marks clips outside the longest run that kept its order;
- voice-overs are matched by file and range.

**Waveform peaks (UVA).** `GET /assets/{id}/peaks?start&end&count` returns the loudest sample of `count` equal parts of the range (0–1). It reads the cached 16 kHz WAV (the `audio` derivative from the quick analysis), clips the range to the file, and allows at most 600 s and 2,000 peaks. It answers 404 without audio. A 9 s range took 25 ms.

## Changes by repository

### universal-video-analyzer
- `media/peaks.py` (new): `read_peaks` (stdlib `wave` and numpy).
- `catalog/schemas.py`: `Peaks`. `api/app.py`: `GET /assets/{id}/peaks`. `docs/openapi.json` regenerated.
- `tests/test_api.py`: peaks of a written WAV, a range clipped to the file, 422 and 404.

### video-production-studio
- `server/src/studio/plan.py`:
  - `EditPlan.author` (hidden from the schema, like `file`; none means the agent's);
  - `describe_changes(before, after)`.
- `server/src/studio/episodes.py`:
  - `save_plan(…, author=, base=)`: the old `address_notes` became `author == "agent"`;
  - `check_plan`, `user_changes`;
  - `PlanVersion.author`;
  - the "summary describes an earlier plan" warning only for the agent.
- `server/src/studio/uva.py`: `ConflictError`, mapped to 409.
- `server/src/studio/api.py`:
  - `PUT /episodes/{id}/plan` (`UserPlan` → `SavedPlan`; 422 with `problems`);
  - `POST /episodes/{id}/plan/check` (`PlanCheck`);
  - `EpisodeDetail.author`;
  - CORS allows PUT.
- `server/src/studio/mcp_server.py`: `get_episode` shows the author and the user's changes. Tool definitions are unchanged.
- UI:
  - `src/pages/studio/PlanEditor.tsx` (new): `usePlanDraft`, `PlanEditor`, the clip rows, `VideoTrim` and `StillTrim`, `Wave`, `VoiceOverList`;
  - `timeline.ts`: `DraftClip`, `toDraft`, `planBody`, `moveClip`, `snap`, `byClip`, `voiceAnchor`;
  - `TimelinePlayer.tsx`: `controls` (seek, playFrom), reloads its slots when the clips change, leaves keys to `[data-own-keys]`, `capture()` for pointer capture;
  - `EpisodePage.tsx`: the editor for the current plan, the read-only list for earlier versions, authors in the version menu;
  - `queries.ts`: `useSaveStudioPlan`, `useStudioPlanCheck`, `usePeaks`;
  - types regenerated (`api:types`, `studio:types`).

## Contract changes (API, schemas)

- UVA: `GET /api/v1/assets/{asset_id}/peaks` → `Peaks {start, end, peaks[]}`.
- Studio:
  - `PUT /api/v1/episodes/{id}/plan` (body `{clips, voiceover, base}`; 200 `{version, warnings}`, 409, 422 `{detail, problems}`);
  - `POST /api/v1/episodes/{id}/plan/check` → `{problems, warnings}`;
  - `EpisodeDetail.author`, `PlanVersion.author`;
  - plan files may hold `"author": "user" | "agent"`.

## Behavior changes

- The episode page's clip list is the editor. Clip notes for the agent are hidden while there are unsaved edits, because the clip numbers would not match the saved plan.
- A restored version counts as the user's.

## Verification

- UVA: 565 tests. Server: 68 tests: `describe_changes`, a user save with check/409/422, versions and authors, notes left open, a check warning, `get_episode` with the user's changes. UI: lint, typecheck, 92 tests and the build pass. New UI tests cover:
  - the edit helpers;
  - an edit session in the episode page: delete, an inline warning, the voice-over shift, move, trim by a frame, the saved body with `base`.
- During one full run, two Projects-page tests timed out while servers restarted in parallel. Two reruns passed.
- Real browser (headless Chrome over CDP, dev library). `uva serve` was restarted for the new endpoint. `studio serve` ran on a scratch copy of the episodes (`STUDIO_EPISODES_DIR`), then was restarted on the real folder. On "Resolve check 018":
  - deleting clip 1 showed the inline warnings (shake, better take, mid-speech) and "the clip it started on was deleted" for the voice-over;
  - the waveform drew; two +1f steps moved the in point 0.5 → 0.567;
  - dragging moved the out point;
  - the save created `plans/2.json` with `"author": "user"`, and `get_episode` printed the changes shown above.

## Known issues and next steps

- The trim window does not follow the handles. Reopen Trim to centre it again on the new range.
- Drag-and-drop reorder uses HTML5 drag events (mouse only). The move buttons are the keyboard way.
- The voice-over can only be shifted to keep its frame; there is no free drag of the voice-over yet.
- Next: 052, replace a clip with similar ones (UVA shots similar to a time range; tiers: same occasion → project → series → library; same words or meaning for speech).
