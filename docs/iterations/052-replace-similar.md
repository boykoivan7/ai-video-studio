# 052 — Replace with similar (phase 10, iteration 3)

- **Date:** 2026-12-23
- **Goal:** The user replaces a clip in the plan with similar footage (D19). The search goes in tiers, and speech is decided by what is said (D13).

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | iteration-052-replace-similar (from `iteration-051-user-edits`) | 621b2cf → 4af55f2 | 570 (was 565) |
| video-production-studio | iteration-052-replace-similar (from `iteration-051-user-edits`) | 7d1d8b7 → 9f84b91 | UI 95 (was 92), server 68 (unchanged) |
| AI Video Studio (workspace) | iteration-052-replace-similar (from `iteration-051-user-edits`) | e36fa6c → this commit | — |

## Summary

**UVA: `GET /assets/{id}/similar?start&end&project=…&limit=12`.** It finds what could replace a time range of a video (`catalog/similar.py`), in three groups:
- **Other takes** (`occasion`):
  - shots of the same occasion (`taste.Candidate.same_occasion`) that look the same view (CLIP L/14 cosine ≥ 0.75 to the range's look);
  - pairs the user marked as different views are left out;
  - ranked with the clip by the best-take score (`takes.score_takes`, with the user's comparisons), with reasons ("you preferred it, steadier");
  - `take` says how the clip itself ranks ("take 5 of 5").
  
  The occasion ignores the project scope.
- **Alike shots** (`shots`):
  - every current shot in the projects given (none: the whole library), by cosine to the range's look, at least 0.6, best first;
  - the clip's own shots and the other takes are left out.
  
  The range's look is the mean of its shots' embeddings, weighted by how much of each shot the range covers.
- **Speech** (`spoken`, `speech`): when transcript lines cover at least 30% of the range:
  - lines with the same words (text similarity ≥ 0.75 after case and punctuation are dropped: another take of the line);
  - lines of similar meaning (E5 cosine ≥ 0.88);
  - `lead_ms` says how far into the clip its line started.

Each result has the file's `duration`, so a replacement can be fitted into the file. On the dev library a call took about 20 ms.

**UI: "Replace" on a clip row.** A panel opens under the clip:
- the clip's take rank;
- the scope (Project by default, Series when the project has one, Library);
- the words spoken in the clip;
- a preview that plays the chosen footage in a loop (with sound for speech);
- a grid of choices: other takes first (with reasons in green), then speech lines (same words, similar meaning), then alike shots with "% alike".

Keys: ←→ choose, Enter (or "Use this", or a double click) uses it, Esc closes.

**The chosen footage keeps the clip's duration:**
- a shot: around its middle;
- a line: starting as long before it as the old clip did before its line;
- in both cases moved back to fit inside the file.

The clip keeps its place, sound and note. The trim panel opens for it at once. A voice-over that started on the replaced clip stays as far into the clip.

## Changes by repository

### universal-video-analyzer
- `catalog/similar.py` (new): `similar()`, `_occasion()`, `_speech()`.
- `catalog/schemas.py`: `SimilarShot`, `SimilarLine`, `ClipTake`, `SimilarResults`.
- `api/app.py`: `GET /assets/{id}/similar`. A bad range is 400 (the `ValueError` handler). `docs/openapi.json` regenerated.
- Tests:
  - `tests/test_similar.py`: takes before alike shots, an occasion bounded by time, the project scope, the same words and meaning, a range check;
  - `tests/test_api.py`: the endpoint.

### video-production-studio
- `src/pages/studio/ReplacePanel.tsx` (new).
- `PlanEditor.tsx`: the Replace button and panel (one panel at a time with Trim); `project` and `seriesId` from the episode's context.
- `timeline.ts`: `replacement()`; `voiceAnchor` keeps the position into a replaced clip.
- `queries.ts`: `useSimilar`. `client.ts`: the new types.
- Tests:
  - `timeline.test.ts`: fitting a replacement, the voice-over on a replaced clip;
  - `EpisodePage.test.tsx`: replace with another take, with the project as the default scope.

## Contract changes (API, schemas)

UVA: `GET /api/v1/assets/{asset_id}/similar` → `SimilarResults {take, occasion[], shots[], spoken, speech[]}`.

## Behavior changes

None outside the editor.

## Verification

- UVA 570 tests. UI: lint, typecheck, 95 tests and the build pass.
- Real data (dev library, read-only):
  - IMG_0465 2–6 s: take 5 of 5, with four other takes (IMG_0463 "you preferred it, steadier", IMG_0462, IMG_0472, a later part of IMG_0465), then alike shots in the library;
  - tokyo-walk 1–4 s: its spoken lines found, and no other takes of them in this library.
- Headless Chrome on "Resolve check 018" (nothing saved):
  - the panel showed "take 5 of 5" and the four takes with reasons;
  - the preview played IMG_0463 in a loop;
  - Project scope gave 1 alike shot, Library 12.

## Known issues and next steps

- CLIP takes a theme for a view: IMG_0472 (an airport sign) was offered as a take of a night city view (84%). Marking such a pair "different" in Taste removes it, as for best takes.
- Thresholds (0.6 for alike shots, 0.75 for the same words, 0.88 for meaning) are rough. Re-check them on real series footage.
- The agent has no tool for this yet (it has `@similar`-like search through moments). Add one only if a session needs it, to keep tool definitions small (D3).
- Next: 053, insert between clips. A "+" between blocks opens the same panel with search: text, tags, place, similar to a neighbour.
