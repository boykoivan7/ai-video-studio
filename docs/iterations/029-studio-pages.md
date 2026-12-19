# 029 — Studio series and episode pages (phase 7, iteration 2)

- **Date:** 2026-12-19
- **Goal:** Connect the web UI to the Studio API and let the user create and browse series and episodes, including their edit plan and context.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-029-studio-pages (from `main`, includes iteration 028) | aa48645 → 5be2b22 | lint, typecheck, 53 UI tests, 29 server tests, build passed |
| AI Video Studio (workspace) | iteration-029-studio-pages (from `main`, includes docs from iteration 028) | b400e6a → this commit | — |

## Summary

The UI now has a Studio section for series and episode workflows. It uses the Studio HTTP API through its own client, separate from UVA's generated API client. Following the workspace branch rule, this branch now includes the preceding iteration 028 API changes, so merging iteration 029 brings in both the API and UI.

## Changes by repository

**video-production-studio**
- Added a Studio navigation item and pages at `/studio`, `/studio/series/:seriesId`, and `/studio/episodes/:episodeId`.
- The Studio page lists and creates series and standalone episodes. A series page shows its style notes and episodes, and creates new episodes with a brief.
- The episode page shows its saved edit plan, series style, previous episode summaries, earlier used clips, and lets the user save a short summary for future context.
- Added a separate typed Studio HTTP client and TanStack Query hooks for the endpoints from iteration 028. UVA's API client and generated types remain unchanged.
- Added MSW-backed tests for listing and creating series, creating an episode in a series, viewing episode context and plan, saving a summary, and navigating to Studio.

## Contract changes (API, schemas)

- No API contract changes. The UI consumes the Studio API documented in iteration 028 at `http://127.0.0.1:8766` by default; tests use `VITE_STUDIO_URL` to mock it.

## Behavior changes

- The Studio UI can create and browse series and episodes. Episode summaries saved here become available in later context packs.
- The UI reports how to start `studio serve` when the Studio API cannot be reached.

## Verification

- `npm run lint` passed.
- `npm run typecheck` passed.
- `npm test`: 12 files, 53 tests passed.
- Studio server tests: 29 passed.
- `npm run build` passed.
- UI tests use MSW. A live API check was not possible: FastAPI is not installed in the server environment, and the environment could not reach PyPI to install the new dependencies.

## Known issues and next steps

- To run the pages end to end after merging this branch, install the server dependencies from `server/pyproject.toml` and start `studio serve` alongside `uva serve`.
- Iteration 030: selects and collections. A later iteration will add the timeline preview and refinement/export loop.
