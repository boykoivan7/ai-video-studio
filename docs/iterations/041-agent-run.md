# 041 — Earlier episodes' pacing and an agent run in projects (phase 8, iteration 6)

- **Date:** 2026-12-22
- **Goal:** Give the agent the series' style from earlier episodes, and check phase 8 with a subscription agent: an episode in a project and an intro from the series' footage, with the tool cost measured as in 033.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-041-references (from 040) | 7b1bef4 → 1708916 | server 64 passed (was 62); UI 69 passed (was 68) |
| universal-video-analyzer | — (unchanged; stays on `iteration-040-removal`) | b504e0e | 536 |
| AI Video Studio (workspace) | iteration-041-references (from 040) | 1c082ca → this commit | — |

## Summary

The first version let the user mark **reference episodes** in a series, and `get_episode` showed their pacing. The user found the choice unclear: every episode is already made of the best shots, and episodes differ, so there is nothing obvious to pick. It was replaced, in the same iteration, by the **pacing of earlier episodes**: `get_episode` shows the latest five earlier episodes with a plan (the series', or the project's without a series): clips, length, average clip, muted clips, voice-over, and the summary. Nothing has to be chosen; the agent opens a full plan with `get_episode` when it wants one. The series page edits the style notes; the episode page shows the same pacing.

Then the user ran Codex in two conversations on the dev library and the migrated studio data.

## Changes by repository

**video-production-studio (`server/`)**
- `episodes.Pacing`, `ContextPack.earlier` (`EARLIER = 5`), `update_series(title, style)`; `PATCH /api/v1/series/{id}` (title, style).
- `get_episode`: "Series: <title> (<id>)" (the ID `list_used_clips` needs) and "Earlier episodes (keep their pacing; get_episode shows a full plan):" with one line per episode; summaries of earlier episodes without a plan follow. A title that contains ": " is matched by prefix, not split. Instructions name `list_used_clips` for footage of earlier episodes. Definitions stay at 5,143 characters.
- Tests: pacing lines (with muted clips and voice-over, a summary without a plan), the series context, editing the style.

**video-production-studio (UI)**
- Series page: style notes form; the episode list. Episode page: "Pacing of earlier episodes". `useUpdateStudioSeries`. Tests: saving the style, the pacing line.

## Contract changes (API, schemas)

- Studio: `Pacing`, `ContextPack.earlier`, `UpdateSeries`, `PATCH /series/{id}`. MCP `get_episode` output extended.

## Verification

- Server 64, UI 69 with lint, typecheck and build.
- Live run, user with Codex (new session, UVA on the dev library, studio data migrated in 039):
  1. **"Нічне місто" in "Test trip"**: 32.0 s, 3 clips of 9–13.5 s (night aerials of the city and the coast, a view from the plane), all files from the project, none used before in the series; exported and summarized. "Test trip" was not put in the series (that step was skipped), so `get_episode` gave no series context; the agent found the series through `list_studio`, called `list_used_clips` and opened both earlier plans itself. `save_edit_plan` pointed to steadier takes for clips 1 and 3, which the agent left as they were.
  2. **"Інтро серії" in "Японія"**: 13.5 s, 5 muted clips of 2.5–3 s from footage the series' episodes used (station, the Tokyo welcome sign, the terminal, a street, back to the station). The last clip nearly repeats the first (`IMG_9565.MOV` 0.5–3.0 s against 0.5–3.5 s). The repeat warnings were expected: the brief allowed repeats.
- Tool cost from the call logs (characters; definitions 5,143 studio + 3,273 UVA = 8,416 per session):

  | | Definitions | Studio calls | UVA calls | Total |
  |---|---|---|---|---|
  | 1. Episode in a project | 8,416 | 11 calls, 6,059 | 4 calls, 6,429 | 20,904 |
  | 2. Intro from series footage | 8,416 | 8 calls, 6,715 | 1 call, 948 | 16,079 |

  Comparable to 033's second conversation (21,193). `find_moments` is no longer dominant (3 calls, 3,977 characters, after 034); the largest single results are `list_assets` (3,054, the project's 20 files) and `get_episode` of an earlier episode (1,534). Both conversations opened the two earlier plans (2,361 characters each).

## Known issues and next steps

- A project outside the series gets no series context; the agent coped, but "Нічне місто" now does not count as used footage for "Японія". The user can put "Test trip" in the series.
- Repeat warnings are noise for an intro whose brief allows repeats; better-take warnings were ignored once.
- Earlier summaries can describe an older plan ("Тизер на 43,7 с" for a 30.2 s plan); the pacing line shows the current numbers.
- Phase 8 is complete; next: merge phase 8 into `main`, then phase 9 (Filling gaps).
