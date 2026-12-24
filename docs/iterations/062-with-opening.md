# 062 — With opening export

- **Phase:** 11, series opening
- **Date:** 2026-12-24
- **Repositories:** VPS, workspace

## Changes

- Each episode stores a With opening preference, off by default. The episode page offers it for series episodes and points to the series page when no file is selected.
- OTIO export prepends the selected opening video and its sound. All episode tracks retain their relative positions after the opening. Opening sound remains independent of the episode's A1 mix.
- Export reports a missing opening file when the preference is on. An offline opening produces a warning.
- Regenerated the Studio API schema and UI types.

## Verification

- Studio server: 83 tests passed, including export order, track offsets, sound mix, per-episode persistence and missing opening validation.
- UI: lint, typecheck, 114 tests and build passed.
- Restarted Studio and checked the live OpenAPI route. No real episode was modified during testing. Resolve import with an opening remains to be checked manually.

## Phase handoff

Phase 11 is complete. The optional file-by-path work is deferred until needed. Phase 12 covers the Codex CLI chat spike and episode chat panel.
