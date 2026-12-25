# 081 — Series ident style and sting (phase 15, iteration 3)

- **Date:** 2026-12-25
- **Goal:** Configure the series title style and select its audio sting.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-081-series-style | b90c88e → c795071 | Server 107, UI 143 passed |
| workspace | iteration-081-series-style | 2044186 → this commit | — |

## Summary

The series page now previews the ident and sets its font, colours, size,
position, animation and duration. It searches the UVA audio library for a
sting and plays the selected proxy when available. Style notes remain separate.

## Changes by repository

### video-production-studio

- Added persisted ident settings and a validated audio asset reference.
- Added local font upload, content-addressed storage and a font endpoint.
  The shared React template loads the font in previews and renders. The
  renderer receives a local path and embeds the font in the browser.
- Added the series form and preview controls. Regenerated OpenAPI and UI types.

## Contract changes

Series responses include `ident_style` and `sting`. PATCH accepts both;
`sting: null` clears the selection. A font upload returns a reference for
`ident_style.font`.

## Verification

Server pytest: 107 passed. UI lint, typecheck, 143 tests and build passed.
A PNG was rendered locally with a system font through the font upload storage
and render wrapper. Resolve import from 079 remains unverified.

## Known issues and next steps

The series settings do not yet add clips to an episode. Next: 082, add the
title and sting at the playhead in the editor and through MCP.
