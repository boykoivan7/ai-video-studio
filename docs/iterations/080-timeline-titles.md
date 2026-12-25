# 080 — Editable timeline titles (phase 15, iteration 2)

- **Date:** 2026-12-25
- **Goal:** Store and edit transparent titles on video tracks with synchronized previews.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-080-timeline-titles | 32cfe3d → b90c88e | Server 105, UI 142 passed |
| workspace | iteration-080-timeline-titles | 583d2bf → this commit | — |

## Summary

A title has a template, text, video track, start time, length and optional
style. The first template is the series title from 079. The editor adds titles
at the playhead, moves them on the track and edits their values in a panel.
Remotion previews use the same component as the renderer. The preview code
loads on demand.

## Changes by repository

### video-production-studio

- Added title validation, overlap checks and change descriptions.
- Added title input and readback to MCP. Omitting titles preserves existing
  titles; an empty list removes them. Shortened the save tool's schema
  descriptions to stay within the 5,500-character budget.
- Added title blocks, editing controls, undo and save support, and a
  synchronized Remotion player.
- Regenerated the Studio OpenAPI schema and UI types.

## Contract changes

Plans accept a `titles` list. Older plans load with no titles. The title
style is an editor field and is omitted from the agent schema.

## Verification

Server pytest: 105 passed. UI lint, typecheck, 142 tests and build passed.
Tests cover track conflicts, MCP round trips and preservation, and UI title
creation and saving.

## Known issues and next steps

Export with titles is blocked until 083 so an export cannot silently omit
them. Resolve import remains unverified from 079. Next: 081, series style and
sting selection.
