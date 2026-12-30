# 094 — Stock offers in a request (phase 16, iteration 9)

- **Date:** 2026-12-26
- **Goal:** The user opened a request, saw only its status and asked to look at offers that can be added to the library. Give each request that accepts stock a stock search in the Requests page, with previews, and an Add to library button that downloads the chosen file into the project.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | iteration-094-request-stock | 1b529ef → e5622dc | 602 passed |
| video-production-studio | iteration-094-request-stock | e07a974 → 5de7bf2 | UI 159 passed |
| workspace | iteration-094-request-stock | dbb21b8 → this commit | — |

The VPS server and `studio mcp` are unchanged (the existing stock endpoints and tools already do the work).

## Summary

A request that accepts stock and is not dismissed now has a **Find stock** button on the Requests page. It opens a small search form prefilled with the request's description and an optional type (Any, Video, Photo, Audio). Search calls UVA's free stock search (Wikimedia Commons and Openverse, free licences only). Each offer shows a preview picture when the provider has one, the title, type, creator, licence, duration, provider and a link to the source page. **Add to library** downloads the file into the project's stock folder, records its licence and attribution, joins the project, links the file to the request and marks an open request fulfilled. The search panel closes and the request row shows the new file and its status.

UVA's stock search results now include `preview_url`: the Commons thumbnail (`thumburl`, asked at 480 px width) and the Openverse `thumbnail`. A work without a preview shows "No preview" in the UI.

## Changes by repository

### universal-video-analyzer

- `catalog/stock.py`: `StockResult.preview_url`; Commons results read `thumburl` and the search and item lookups pass `iiurlwidth=480`; Openverse results read `thumbnail`; `search` maps `preview_url` into `StockItem`.
- `catalog/schemas.py`: `StockItem.preview_url` (optional).
- `docs/openapi.json` regenerated.
- Tests: `tests/test_stock.py` checks the Commons preview URL, the Openverse thumbnail URL and a work without a preview (`None`).

### video-production-studio

- `src/api/schema.d.ts`: regenerated from UVA's OpenAPI.
- `src/api/client.ts`: `StockItem`, `StockResults`, `StockProvider` types.
- `src/api/queries.ts`: `useSearchStock` (UVA `GET /stock/search`, limit 8) and `useAddProjectStock` (UVA `POST /projects/{p}/stock` with provider, item ID and request ID; refreshes requests, projects and assets).
- `src/pages/projects/ProjectRequestsPage.tsx`: the Find stock / Hide stock button for requests that accept stock and are not dismissed; `StockFinder` with the query and type form, offers list (preview or "No preview", title, metadata line, source link, Add to library / Adding…), error alerts and an empty-result message. On success the panel closes.
- Tests: `src/pages/projects/ProjectRequests.test.tsx` checks the prefilled query, the search parameters (`q`, `kind`, `limit`), the offer details (preview image, metadata line, source link), the POST body, the refreshed fulfilled request with the linked file and the closed search; a recording-only request shows no Find stock button.

## Contract changes

`StockItem` in UVA's OpenAPI gains `preview_url` (optional string or null); the UI's generated types are updated. No new endpoints and no MCP tool changes. VPS's own HTTP API is unchanged.

## Verification

UVA pytest: 602 passed. UI `npm run lint`, `npm run typecheck`, 159 tests and `npm run build` passed. No browser check: the search and the add action were checked in tests with mocked UVA responses. Preview pictures come from Wikimedia Commons and Openverse and need network access in the browser.

## Known issues and next steps

- A stock download runs in one HTTP request; large files keep the Add button pending until the download and analysis queueing finish. The page shows "Adding…" and disables the other Add buttons meanwhile.
- The offer list shows at most 8 items and has no paging.
- Next: no iteration agreed yet (phase 17, or the later local generation item).
