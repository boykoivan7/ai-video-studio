# 079 — Local Remotion title rendering (phase 15, iteration 1)

- **Date:** 2026-12-25
- **Goal:** Establish a local title template and measure transparent renders.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-079-remotion | 6a4fd71 → 32cfe3d | Server 102 passed, UI 141 passed |
| workspace | iteration-079-remotion | 078 head → this commit | — |

## Summary

The user approved installing Remotion. The first template renders transparent
PNG stills and animated ProRes 4444 MOV files. It is a React component that
can also be used by the editor. The CLI exposes `studio render-title`.

## Changes by repository

### video-production-studio

- Added the pinned Remotion packages, a shared title component, composition
  registration and a local rendering script.
- Added a Python rendering wrapper and CLI command with error handling.
- Added a script to generate V1/V2 OTIO import checks and unit tests for the
  wrapper. The README records setup, licence terms and reproduction commands.

## Contract changes (API, schemas)

No HTTP or MCP contract changes.

## Verification

- Server pytest: 102 passed. UI lint, typecheck, 141 tests and build passed.
- Local 1920×1080, 30 fps renders succeeded. PNG is RGBA. MOV is ProRes 4444,
  `yuva444p12le`, 3 seconds.
- PNG: 5.33 s, maximum resident size 523,272,192 bytes.
- MOV: 21.30 s, maximum resident size 540,721,152 bytes.
- Measurements include bundling and use macOS `/usr/bin/time -l`. They do not
  measure aggregate Chrome process memory.

## Known issues and next steps

- The user must check the two generated OTIO files in free Resolve. Format
  selection remains provisional until that check. Samples are in
  `video-production-studio/server/data/remotion-check/`.
- Next: 080, titles on the timeline.
