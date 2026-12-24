# 053 — Insert between clips (phase 10, iteration 4)

- **Date:** 2026-12-23
- **Goal:** The user inserts a clip between two, found by search (text, tags, place) or by looking like a neighbour. This is the last item of phase 10 (D19).

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-053-insert-clips (from `iteration-052-replace-similar`) | 9f84b91 → 5f7e534 | UI 97 (was 95), server 68 (unchanged) |
| AI Video Studio (workspace) | iteration-053-insert-clips (from `iteration-052-replace-similar`) | eb8a4a8 → this commit | — |

UVA is unchanged: it stays on `iteration-052-replace-similar`. The panel uses existing endpoints: `/moments`, `/assets` with `tag` and `place`, `/tags`, `/places`, and `/assets/{id}/similar` from 052.

## Summary

**A "+" between the clip rows**, and before the first and after the last, opens the insert panel at that position. It has four ways to find footage:
- **Search:** what is said or shown, by meaning (`/moments`: shots and spoken lines). The field keeps the focus while typing (400 ms debounce).
- **Tags and places:** a tag and/or a place (with file counts) lists the matching videos and photos.
- **Like the clip before / after:** other takes first, then alike shots and lines (the replace search of 052).

All of them use the same scope as replacing: Project by default, then Series and Library.

The chosen footage is inserted as a new clip, and the trim panel opens for it:
- **a spoken line** is taken whole, with 0.2 s on each side;
- **a shot or a file** gets the plan's typical length (the mean clip length, or 3 s), around its middle; a shot shorter than that is used whole;
- **a photo** is shown for that length.

The new clip has sound, and clips after it move later. A voice-over over them gets the shift offer from 051.

**One picker for replace and insert.** `FootagePicker.tsx` holds what both panels use:
- `Footage` (one shape for takes, alike shots, lines, search moments and files) and its converters;
- `useFootageScope` and `ScopeSwitch`;
- the looping preview and the keyboard grid (←→, Enter, Esc, double click, "Use this").

It fills in the file's length from the asset detail when the footage lacks it (search moments). `ReplacePanel` was rewritten on it, and its behavior is unchanged.

## Changes by repository

### video-production-studio
- `src/pages/studio/FootagePicker.tsx` (new), `InsertPanel.tsx` (new). `ReplacePanel.tsx` now uses the shared picker.
- `PlanEditor.tsx`: insert slots (`slot(position)`) around the rows; one panel at a time.
- `timeline.ts`: `insertion()`, `typicalLength()`.
- `queries.ts`: `useAsset` waits for an ID.
- Tests:
  - `timeline.test.ts`: new clips from a shot, a short shot, a line and a photo; the typical length;
  - `EpisodePage.test.tsx`: "Like the clip before" asks for its neighbour, then a search inserts `night.mov` between two clips, 3 s around the middle of its shot, with the trim open.

## Contract changes (API, schemas)

None.

## Behavior changes

None outside the editor.

## Verification

- UI: lint, typecheck, 97 tests and the build pass.
- Headless Chrome on "Resolve check 018" (dev library, nothing saved):
  - a search for "night city" kept the focus in the field and found IMG_0462 and IMG_0465 shots;
  - "Like the clip before" listed the four other takes of IMG_0465;
  - the second of them was inserted as clip 2 (3.1 s, the plan's mean), and its trim opened with the waveform;
  - "Unsaved changes · Save as version 2" appeared.

## Known issues and next steps

- Search by meaning still misreads some Ukrainian queries (the open item about translating queries).
- Tags and places list at most 60 files (the first pages).
- Phase 10 is complete. Next: phase 11, the series opening (D17); see `status.md`.
