# 060 — Beat timeline and cut warnings

- **Phase:** 11, series opening
- **Date:** 2026-12-24
- **Repositories:** VPS, workspace

## Changes

- The editor shows amber beat markers on the timeline ruler for analyzed audio clips. The Beats button toggles them.
- Source beats are mapped through each clip's trim and timeline placement. Muted or zero-volume tracks contribute no markers.
- Plan checks warn when an internal V1 cut during analyzed music is more than 0.10 seconds from the nearest beat. Warnings appear on the following clip and in agent plan checks. They do not block saving.
- The Studio backend reads beat times through UVA's HTTP API.

## Verification

- Studio server: 78 tests passed.
- UI: lint, typecheck, 112 tests and build passed.
- Tests cover trimmed audio, track mute, beat placement and off-beat cuts.
- The user installed librosa 0.11.0 after 059; its import was verified. Real beat accuracy has not been checked against a music file.

## Next

061 creates the series opening project and allows choosing its rendered file.
