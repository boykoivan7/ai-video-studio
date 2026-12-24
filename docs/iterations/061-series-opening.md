# 061 — Series opening project

- **Phase:** 11, series opening
- **Date:** 2026-12-24
- **Repositories:** VPS, workspace

## Changes

- The series page creates one opening project per series and links to its studio. The project has kind `series opening` in the Studio project record. Creation puts it in full analysis mode through UVA.
- The series page selects or clears a rendered video from that project's files. The server validates project membership and media kind. Opening references are cleared when the project is deleted.
- Opening episodes are excluded from series history, repeat warnings and pacing. Series material browsing excludes opening projects. The opening project remains available directly.
- Studio's agent context points to `get_beats` when working on an opening.
- Regenerated the Studio OpenAPI contract and UI types.

## Verification

- Studio server: 80 tests passed, including uniqueness, full analysis, file validation and history exclusion.
- UI: lint, typecheck, 113 tests and build passed. The series page test covers creation and saving a file.
- Restarted Studio and verified the new routes in its live OpenAPI response. No real opening project was created during testing.

## Next

062 adds the per-episode With opening option to export.
