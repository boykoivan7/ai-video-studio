# 028 — Studio series, context packs and HTTP API (phase 7, iteration 1)

- **Date:** 2026-12-19
- **Goal:** Add series, compact episode context and used-clip tracking to Studio, with an HTTP API for the local UI and MCP tools for subscription agents.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-028-studio-api (from `main`) | aa48645 → c2b34a5 | Not run (not requested) |
| AI Video Studio (workspace) | iteration-028-studio-api (from `main`) | b400e6a → this commit | — |

## Summary

The Studio backend now stores series alongside episodes, exposes a localhost HTTP API for the future UI, and gives agents a compact context pack with series style, previous episode summaries and clips used in earlier episodes. Existing standalone episodes remain readable.

## Changes by repository

**video-production-studio**
- Added `studio serve` on `127.0.0.1:8766`, with a versioned FastAPI API and CORS access for the local Vite ports.
- Added file-backed series (`title`, `style`) and optional `series_id` and `summary` fields on episodes. Existing episode files load with defaults.
- Added endpoints to list and create series and episodes, retrieve episode plans and context, save episode summaries, and page through used clips.
- Used clips are derived from saved edit plans, avoiding duplicated tracking state. The context response includes previous summaries and at most 20 earlier used clips; the API and MCP offer pagination for the full list.
- Added MCP tools for series, context packs, summaries and used clips. Added FastAPI and Uvicorn dependencies and documented the API and storage.

## Contract changes (API, schemas)

- New Studio HTTP API under `/api/v1`; its OpenAPI document is served at `/openapi.json`.
- Episode records accept optional `series_id` and `summary`; old files remain valid.
- New MCP tools: `create_series`, `list_series`, `get_context_pack`, `save_episode_summary`, and `list_used_clips`. `create_episode` accepts optional `series_id`.

## Behavior changes

- Saved plans are the source of truth for used-clip tracking. Only episodes earlier than the current episode appear in its context pack.
- Episode summaries are stored with episode metadata for later context packs.

## Upgrade notes

- Reinstall the Studio server package so FastAPI and Uvicorn are installed, then start the API with `studio serve`. It listens on port 8766 by default.

## Verification

- `git diff --check` passed.
- Automated tests and live API checks were not run, as requested by the workspace instructions for this chat.

## Known issues and next steps

- Iteration 029: connect the web UI to the new API and add series and episode pages.
- A later iteration will add selects, collections and timeline preview, followed by the plan refinement and export loop.
