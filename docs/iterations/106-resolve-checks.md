# 106 — Manual Resolve checks and phase close (phase 18, iteration 6)

- **Date:** 2026-12-28
- **Goal:** Check a vertical episode in free Resolve by hand (frame, titles, PiP) and close phase 18.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-106-resolve-checks | a19f6ef → 80d88dc | Server 164, UI 166 passed; lint, typecheck, build |
| workspace | iteration-106-resolve-checks | see `git log -1` | — |

UVA is unchanged.

## Summary

**Checks in free Resolve (done by the user).** The test episode is
"Vertical check" in the "Test trip" project of the dev library (1080×1920,
two clips, a PiP overlay on V2, a caption title on V3).

- **Frame:** Resolve kept the project's size (the Load OTIO window showed
  3840×2160) and did not read the OTIO metadata. After typing 1080×1920 in
  that window the timeline was vertical. The metadata stays as information
  for other readers; the size is typed at import.
- **Titles:** a still PNG title came in **offline** although the path in
  the Media Pool was correct and the file (1080×1920 RGBA PNG) existed. A
  MOV title of the same episode came in online and showed at the size of
  the app's preview. Fixed: titles are always rendered as ProRes 4444 MOV
  now, whatever the animation.
- **PiP:** the clip marker comes in and the placement is centered at X 0,
  Y 0. On a vertical timeline the values in frame pixels do not put the
  box where the preview shows it: with Y 1000 the box rose about a quarter
  of the frame, with Y 1920 it was near the top edge, and Y 1580 did not
  match the preview. Measurements through chat were inconsistent, so no
  formula was settled. This is an open defect for a follow-up iteration.

**Also found:** `./dev.sh` starts the studio without Node on its `PATH`
(this machine's Node 24 comes from nvm), so every title render failed with
`Could not start Remotion: [Errno 2] … 'node'`. Start it as
`export STUDIO_NODE_COMMAND=~/.nvm/versions/node/v24.24.0/bin/node && ./dev.sh`
or from a shell with Node 24. Not changed in code: a developer note.

**Phase 18 closed.** 101–105 are done and 106 checked the result by hand;
the PiP placement on a vertical timeline is the one open item.

## Changes by repository

### video-production-studio

- Server `title_render.py`: `cached_titles` writes `.mov` always (the PNG
  still title came in offline in Resolve); the docstring says why.
- UI `EpisodePage.tsx`: the Format hint adds "In Resolve's Load OTIO window
  type this size: Resolve keeps the project's size."
- Tests: `test_title_render.py` expects `.mov` in the cache (still renders
  are rendered as MOV now); renamed the design test.

### workspace

- `docs/iterations/106-resolve-checks.md`, the index, `docs/status.md`
  (phase 18 closed, phase 19 proposed), `docs/vision.md` (phase 18 marked,
  the PiP defect recorded).

## Contract changes

None.

## Behavior changes

- Every title render is a ProRes 4444 MOV with alpha. The title cache
  grows (about 7 s per second of title); the 2 GB limit still applies.
  Old PNG entries stay until the cache is pruned.

## Upgrade notes

- The stored plan and the OTIO are unchanged; the next export renders the
  titles as MOV.
- A vertical timeline cannot take the frame size from the OTIO: type it in
  the Load OTIO window.

## Verification

Server `pytest`: 164 passed. UI `npm run lint`, `npm run typecheck`, 166
tests and `npm run build` passed. Export of the test episode produced
`timeline.metadata["studio"] = {width: 1080, height: 1920, frame_rate: 30}`,
a PiP marker `PiP: Zoom 0.35 · X +243 · Y +528 (1080×1920)`, and a title
file `prores,1080,1920,yuva444p12le`. The user imported the exported OTIO
in free Resolve: vertical after typing the size, MOV title visible and of
the right size, PiP marker present but its placement not reproduced.

## Known issues and next steps

- **PiP position on a vertical timeline** does not match the preview when
  the source keeps another aspect ratio (open; next phase). Options: a
  precise measurement of Resolve's Position unit on one timeline, or
  export the PiP as a composited overlay file (frame-sized, transparent)
  so no transform is typed at all.
- `SourceSwitch` (`components/project/SourceSwitch.tsx`) is still the
  hand-made switch (D27 debt).
- Next phase: see `docs/status.md` "Next phase".
