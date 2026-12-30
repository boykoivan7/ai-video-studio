# 072 — Whole files or any part (phase 14, iteration 1)

- **Date:** 2026-12-25
- **Goal:** Let the user add a whole file, a whole shot or the usual length, not only a piece of the plan's mean length (`bugs-ideas.txt`, question 2 and idea 3), in Insert, Overwrite, Append, Place, Audio only, the insert dialogs and Replace.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-072-whole-files | 1704fe0 → 87650c9 | UI 130 passed (was 125) |
| AI Video Studio (workspace) | iteration-072-whole-files | d7d4c8b → (see `git log -1`) | — |

UVA and the studio backend are unchanged. Both branches start from the previous iteration's branch (VPS `iteration-070-empty-fixes`, workspace `iteration-071-handoff`).

## Summary

**Phase 14 plan, agreed with the user at the start:**
- 072 whole files;
- 073 tracks with CapCut-like linked sound (decision A, agreed: refines D20, recorded in 073);
- 074 volume in dB;
- 075 overlay size and position;
- 076 project sources (single files, a file and folder dialog);
- 077 remove the series opening;
- 078 automatic reload and a visible track target.

The user decided that a separate opening is not worth it: it is 2–4 s, optional, and its text always differs; only the music and the style stay the same. So it becomes a series title (a Remotion template, phase 15) plus a series sting (an audio file), added with one command "Add series ident" as ordinary clips (title on V2, sting on a free A track). D17's opening project, opening file, "With opening" and its export go away in 077, where the new decision is recorded.

**The agent could always do this.** Plan clips are `start`–`end` seconds of a file, and shots are only units of analysis. The limit was the UI's: without marks it took the plan's mean length around the middle of a shot or a paused frame.

**Length switch.** It sits in the media panel and in every footage dialog, beside the scope. It decides how much a new clip takes when no in and out are marked:

| Choice | A shot or a take | A spoken line | A file from the grid | The monitor paused, no marks | A photo |
|---|---|---|---|---|---|
| the usual length (e.g. "3.0 s") | that long around its middle | whole, with 0.2 s air | that long around its middle | that long around the paused frame | that long |
| **Shot** (default when adding) | the shot whole | whole, with 0.2 s air | the whole file | the shot at the paused frame (the whole file without shots) | the usual length |
| Whole file | the whole file | the whole file | the whole file | the whole file | the usual length |

- Marked in and out always win.
- **Replace keeps the clip's length by default** ("Same length", D19). Its dialog has its own switch, so Shot or Whole file there does not change how clips are added.
- Dragging a file from the grid onto a track now gives the whole file, as in editors (no marks = the whole clip).
- The choice lasts while the episode page is open.

## Changes by repository

### video-production-studio
- `src/pages/studio/timeline.ts`: `Span` and `sized(found, span)`, which turns footage into an exact `range` (marks, 'typical' and photos pass through; a file without a shot is whole; a shot's range does not need the file's length).
- `src/pages/studio/FootagePicker.tsx`: `Footage.shot` (the shot at a paused frame); `SpanSwitch` (radiogroup "Length").
- `src/pages/studio/FootageDialog.tsx`: `span`, `typical`, `onSpan` props and the switch; the source monitor gives the shot at the paused frame from the asset's shots; its hint names Length.
- `src/pages/studio/MediaPanel.tsx`: the switch and the help line.
- `src/pages/studio/EpisodeEditor.tsx`: `span` (default `'shot'`) for adding, `replaceSpan` (default `'typical'`) for Replace; `clipOf` and `replaceWith` cut through `sized`; dialog descriptions name Length.
- `server/README.md`: Biome formatting of the configuration table (lint had failed on it since an earlier iteration).
- Tests: `sized` unit tests; Append with each Length from a paused monitor (usual length, the shot at the frame, the whole file); a file dropped from the grid is whole; the search insert now takes the 4–12 s shot whole.

## Contract changes (API, schemas)

None.

## Behavior changes

- Adding found footage takes the whole shot by default (before: the plan's mean length around its middle). Choose the usual length in Length for the old behaviour.
- A file from the grid (double click or drag) is added whole.

## Verification

- `npm run lint`, `npm run typecheck`, `npm test` (130 passed), `npm run build`.
- Not checked in a browser by hand.

## Known issues and next steps

- A long file added whole is as long as the file; trim it after.
- The choice is not remembered across page loads.
- Next: **073 (14.2)** — tracks: sound of V2+ clips shown as linked sound and heard (find out why the user hears none), moving clips between V1 and V2+, Extract audio to a free A track or a new one, the track target made visible; record decision A as a refinement of D20.
