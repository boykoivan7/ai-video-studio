# 084 — Place and caption titles (phase 15, iteration 6)

- **Date:** 2026-12-25
- **Goal:** Add in-episode title templates and suggest places from footage GPS.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-084-place-captions | ab64955 → 08d1dc9 | Server 121, UI 145 passed |
| workspace | iteration-084-place-captions | f244d9f → this commit | — |

## Summary

Place and caption titles are ordinary editable video-track clips. The place
button proposes a name from GPS or nearby metadata at the playhead. Users can
edit it or request another suggestion. MCP can request the same information
with `get_episode(place_at=...)`.

## Changes by repository

### video-production-studio

- Added place and caption React templates with distinct default styles.
- Added GPS lookup through UVA's HTTP API, preferring the visible overlay
  footage and falling back to V1. Manual place labels are excluded from GPS
  suggestions.
- Added editor controls and a draft suggestion endpoint. The renderer and cache
  include the selected template.

## Contract changes

Title templates accept `series`, `place` and `caption`. The Studio API exposes
a place suggestion endpoint. MCP tool definitions remain under 5,500 characters.

## Verification

Server pytest: 121 passed. UI lint, typecheck, 145 tests and build passed.
Both new templates rendered locally to PNG. Tests cover GPS selection,
template defaults, MCP and editor saving.

## Known issues and next steps

Phase 15 implementation is complete. Resolve import checks from 079 remain
open. Next: phase 16, filling gaps. Start a new chat from `docs/status.md` and
approve the proposed phase plan before work begins.
