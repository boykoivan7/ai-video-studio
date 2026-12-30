# 082 — Add the series ident (phase 15, iteration 4)

- **Date:** 2026-12-25
- **Goal:** Add the series title and sting at a chosen timeline time.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-082-series-ident | c795071 → bf03da2 | Server 113, UI 144 passed |
| workspace | iteration-082-series-ident | e9414ea → this commit | — |

## Summary

The editor's **Add series ident** button uses the episode title and copies
the series style. The title goes on the first free video track above V1 and
the sting on the first free audio track above A1. Both remain ordinary clips.
If no sting is configured, the command adds the title alone.

## Changes by repository

### video-production-studio

- Added shared track selection and a draft proposal endpoint.
- Added the editor button with a single undo step and the
  `add_series_ident(episode_id, at)` MCP tool, which saves a new version.
- Added tests for occupied tracks, missing series, optional sting, MCP and
  editor save and undo.

## Contract changes

The Studio API has a series-ident proposal endpoint. MCP exposes one new
tool. The tool definitions remain within the 5,500-character budget.

## Verification

Server pytest: 113 passed. UI lint, typecheck, 144 tests and build passed.

## Known issues and next steps

Title export remains blocked until 083. Resolve import checks from 079 are
still pending. Next: render titles, cache them and place them in OTIO.
