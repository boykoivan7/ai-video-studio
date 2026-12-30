# 100 — Manual Resolve checks and phase close (phase 17, iteration 5)

- **Date:** 2026-12-27
- **Goal:** Check the Resolve hand-off by hand (the 079 title samples, PiP markers, the final OTIO read back), fix what the checks find, and close phase 17.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | — (no change; stays on `iteration-099-releases`) | 52bbfdc | 615 passed (in 099) |
| video-production-studio | iteration-100-phase-close | 5cc60de → fa77436 (`c75c4b3`, then `fa77436`) | Server 160, UI 161 passed; lint, typecheck, build |
| workspace | iteration-100-phase-close | (see `git log -1`) | — |

## Summary

**Manual checks in DaVinci Resolve (done by the user).**
- 079 samples: `check-png.otio` keeps PNG transparency; `check-mov.otio` keeps MOV transparency; the MOV plays smoothly on V2 over V1. The format choice (PNG for stills, MOV for animation) stays.
- PiP marker: Resolve imports the clip marker with the ready Inspector values (the user found the markers on the clips).
- Final edit: an OTIO timeline exported from Resolve was recorded on the user's intro episode. The stored `final.json` showed two defects in the 097 code, fixed below.

**Export bug fixed: `React is not defined`.** Exporting a plan with a title that uses the new designs or icons (095) failed in Remotion's bundle with `ReferenceError: React is not defined` (the module-level `ICON_PATHS` JSX in `SeriesTitle.tsx` ran before Remotion's React shim). Remotion's esbuild loader used the classic JSX runtime because the root `tsconfig.json` had no `jsx` setting. Changes:
- `title-renderer/render.mjs`: the bundle gets a `webpackOverride` (`automaticJsx`) that sets `jsx: 'automatic'` on the esbuild loader options. The loader reads the root `tsconfig.json` without webpack tracking it as a dependency, so a stale webpack cache kept the broken bundle; the changed loader options change the config hash and cache folder, so old caches are bypassed.
- `tsconfig.json`: `"jsx": "react-jsx"` in the root solution config (the app config already had it).
- `server/src/studio/title_render.py`: `SOURCES` includes `tsconfig.json`, so the render cache key changes with it.
Checked: PNG (icon star and glow) and MOV (letters and pin icon) render on Node 24, PNG on Node 20; `studio render-title <file> --title "Kyiv"` works under Node 20.

**Final edit counts fixed.** Resolve's OTIO writes the linked audio copy of every video clip as a clip on the A1 track, and a photo overlay points at its converted clip in `_still_cache/…mov`, not at the library photo. The 097 code counted every clip on every track and matched only plain paths, so the user saw "10 clips, 2 not in the library" for 5 picture clips, 3 unique files, 1 title and 1 photo. Changes:
- `server/src/studio/episodes.py`: `record_final` leaves out clips on audio tracks and audio assets, keeps each `(asset, start, end)` once across tracks, and matches a clip path against the still cache clips of the episode's plan photos (`_still_files`, which uses `still_key` of the photo, its longest use in the plan and the timeline rate) before asking UVA by path. A photo overlay therefore counts as its library photo; the rendered title stays unmatched.
- `server/src/studio/stills.py`: new `still_key(asset, seconds, fps)` (the cache name), used by `still_clip` and by the match above.
- `src/pages/studio/EpisodePage.tsx`: the status line shows the number of library files: "Final edit recorded: N clips · F files from the library, M not in the library".
- `CHANGELOG.md`: both fixes listed under 1.0.0 (`Fixed`).

**Phase 17 closed.** All items are done; see `docs/vision.md` phase 17 and `docs/status.md`.

## Changes by repository

### universal-video-analyzer

- No change.

### video-production-studio

- `title-renderer/render.mjs`, `tsconfig.json`, `server/src/studio/title_render.py`: automatic JSX runtime for title renders (`c75c4b3`).
- `server/src/studio/episodes.py`, `server/src/studio/stills.py`: unique picture files, no audio tracks, still cache photos matched back to their library asset.
- `src/pages/studio/EpisodePage.tsx`: the status line with clip and file counts.
- Tests: server `test_api.py` (the A1 copy is left out; a converted photo in the still cache counts as the library photo and as used footage) — 160 tests; UI `EpisodePage.test.tsx` (two clips of one file show 2 files) — 161 tests.
- `CHANGELOG.md`.

### workspace

- `docs/iterations/100-phase-close.md`, `docs/iterations/README.md`, `docs/status.md`, `docs/vision.md`.

## Contract changes

- None.

## Verification

- Server `python -m pytest -q`: 160 passed.
- UI `npm run lint`, `npm run typecheck`, `npm test` 161 passed, `npm run build`.
- Render check: PNG and MOV titles with icons and designs render (Node 24), PNG and the CLI render on Node 20 (the user's PATH node).
- In Resolve by the user: 079 samples, PiP marker import, one real OTIO export from Resolve recorded.
- Not checked: the new "clips · files" line on a fresh recording in the browser (the server tests and the UI test cover it; the user's stored `final.json` was made by the old code).

## Known issues and next steps

- A recorded final edit replaces the plan's used clips for later episodes and repeat warnings; the episode page shows one summary line, not the list of files.
- The stored final edit of the user's intro episode was recorded before these fixes; record the same Resolve OTIO again to get the new counts.
- Phase 17 is closed. No next phase is planned; write it in a new chat.
