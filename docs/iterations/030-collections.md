# 030 — Studio collections and selects (phase 7, iteration 3)

- **Date:** 2026-12-19
- **Goal:** Let the user and subscription agent collect reusable source ranges, then find and manage those selects in Studio.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-030-collections (from `iteration-029-studio-pages`) | 5be2b22 → 433403a | lint, typecheck, 57 UI tests, 34 server tests, build passed |
| AI Video Studio (workspace) | iteration-030-collections (from `iteration-029-studio-pages`) | 3a539dd → this commit | — |

## Summary

Collections now store reusable source ranges, called selects. The UI can save ranges from exact-word and semantic search results, browse collection contents, load more results, and remove selects. Studio MCP tools can create collections, add selects and read them in pages.

## Changes by repository

**video-production-studio**
- Added file-backed collections in `<episodes_dir>/_collections/<id>/`, with `collection.json` and `selects.json`.
- A select stores its collection, stable library asset ID, file name, media kind, source in/out times, note and creation time. Asset existence and duration bounds are checked through UVA's HTTP API.
- Added collection and select endpoints: create/list/read/delete collections, add/remove selects, and page through collection contents.
- Added MCP tools `create_collection`, `list_collections`, `get_collection` and `add_select`; `get_collection` is paginated and returns a compact result.
- Added a Collections page and detail page in Studio. Search results by exact words and meaning can be saved to a chosen collection. Selects link back to their source time; the detail page supports pagination and removal.
- Added server tests for persistence, range validation, pagination and MCP use; added UI tests for create, browse, pagination, removal and saving a search result.

## Contract changes (API, schemas)

- New endpoints under `/api/v1/collections` and `/api/v1/collections/{id}/selects`.
- `GET /api/v1/collections/{id}` accepts `offset` and `limit` (maximum 100) and returns `total`, `offset`, `limit`, the collection and that page's selects.
- `POST /api/v1/collections/{id}/selects` accepts `asset_id`, `start`, `end` and optional `note`. `DELETE` removes a select or collection.

## Behavior changes

- Collection records and selects persist as JSON files alongside episodes. They do not duplicate media; each select refers to an asset in UVA.
- Search-result notes default to the matched words or visual description.

## Upgrade notes

- The Studio server now requires FastAPI and Uvicorn as declared in `server/pyproject.toml`. Install the updated package before running `studio serve`.

## Verification

- `npm run lint`, `npm run typecheck`, `npm test` (14 files, 57 tests) and `npm run build` passed.
- `python -m pytest -q`: 34 passed; Python compilation check passed.
- Studio HTTP smoke check passed with temporary storage and a fake UVA asset, including the local UI CORS origin.

## Known issues and next steps

- The server `.venv` in this workspace still lacks FastAPI and Uvicorn. Installing updated requirements failed because PyPI could not be reached, so install them when package access is available before starting `studio serve`.
- Iteration 031: timeline preview and the edit-plan refinement/export loop.
