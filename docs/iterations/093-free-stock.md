# 093 — Free stock (phase 16, iteration 8)

- **Date:** 2026-12-26
- **Goal:** Requests can be filled with free stock, with licence and attribution tracking (vision phase 16). Agreed with the user before code: providers **Wikimedia Commons and Openverse** (both need no API key; Pexels and Pixabay issue no new keys), and the studio MCP definition limit raised from 7,000 to 8,000 characters.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | iteration-093-free-stock | edc9d17 → 1b529ef | 602 passed |
| video-production-studio | iteration-093-free-stock | 6e9206d → e07a974 | Server 146, UI 158 passed |
| workspace | iteration-093-free-stock | c50436d → this commit | — |

## Summary

UVA can search free stock on **Wikimedia Commons** (video, photos, audio) and **Openverse** (photos, audio; no video) without an API key, and download a chosen file into the project's stock folder (`UVA_STOCK_DIR`, default `data/stock/<project ID>`). Only licences a finished video can use with credit are offered: **CC0, public domain, CC BY, CC BY-SA** (no NonCommercial, no NoDerivatives). Each download becomes a library asset with source `stock`, is analyzed like any other file, joins the project by hand, and can fill a project request (the request must accept `stock`; an open request becomes fulfilled).

Every stock file keeps its licence in a new `stock_licences` table: provider, provider item ID, title, creator, licence name and URL, source page URL, a ready credit line, whether attribution is required, whether share-alike applies, and when it was downloaded. The licence is part of the asset's details in UVA's API.

The agent gets three new `studio mcp` tools: `search_stock` (compact result lines with provider, ID, kind, duration, licence, title and creator), `add_stock` (download into a project, optionally fulfilling a request) and `list_credits` (credit lines for the stock files an episode's plan uses). All 18 tool definitions cost 7,982 characters of the raised 8,000 limit. The Requests page's stock source and the existing request tools complete the flow.

In the UI, a stock file's page shows a **Stock licence** section (provider, title, creator, licence link, source link, credit line, terms), and an episode page lists **Stock credits** for the stock files its plan uses, with "credit not required" and "share-alike" notes. The studio API also exposes them at `GET /api/v1/episodes/{id}/credits`.

## Changes by repository

### universal-video-analyzer

- `models/stock.py` and migration `0025_stock_licences.py`: `stock_licences` table (`asset_id` primary key and foreign key, provider, provider_id, title, creator, licence, licence_url, source_url, attribution, attribution_required, share_alike, downloaded_at).
- `config.py`: `stock_dir` (`data/stock`), `stock_max_bytes` (1 GiB) and `stock_user_agent`.
- `catalog/stock.py`: Commons search and item metadata (MediaWiki API, `extmetadata` licences, file types filtered to supported media), Openverse search and item metadata (`/v1/images/` and `/v1/audio/`, licence filter `cc0,pdm,by,by-sa`, HTML attribution cleaned), `search` (providers alternate when `all`), `add_stock` (download to a `.part` file, SHA-256 check to reuse an identical asset, asset with source `stock` and pipeline jobs, licence row, project link, request link and fulfilment), `StockError` for unreachable/rate-limited providers.
- `catalog/schemas.py`: `StockLicenceInfo`, `StockItem`, `StockResults`, `StockImportRequest`, `StockImport`; `AssetDetail.licence`.
- `catalog/queries.py`: asset detail includes its stock licence.
- `catalog/removal.py`: forgetting a file deletes its `stock_licences` row.
- `api/app.py`: `GET /api/v1/stock/search` (`q`, `provider` = all/commons/openverse, `kind` = video/image/audio, `limit`), `POST /api/v1/projects/{project}/stock` (`provider`, `item_id`, `request_id`), `StockError` → 502 with its message.
- `tests/test_stock.py`: Commons and Openverse parsing and licence filtering, alternating providers and bad queries, Commons import with licence, project join and request fulfilment, Openverse import without a request, identical file reused, refused imports (dismissed/non-stock request, missing item, wrong project, unknown provider, provider unreachable), a provider error payload is reported instead of looking like an empty search, removal cleans the licence.
- `docs/openapi.json` regenerated; README updated.

### video-production-studio

- Server `studio/uva.py`: `search_stock`, `add_stock`; `Asset.licence` from asset details; 502 responses come through as `StudioError` with UVA's message.
- Server `studio/credits.py`: `Credit` and `episode_credits(episode_id)` (unique assets of clips, audio and overlays, licence read through UVA).
- Server `studio/mcp_server.py`: tools `search_stock`, `add_stock`, `list_credits` (read-only: search, credits; write: add); instructions mention free stock; descriptions of several tools shortened to fit the limit.
- Server `studio/api.py`: `GET /api/v1/episodes/{episode_id}/credits`.
- Server tests: `test_mcp.py` (search/add stock with request fulfilment, stock errors, credits with and without stock files, tool definitions under 8,000), `test_uva.py` (stock endpoints and bodies, 502 detail), `test_api.py` (credits endpoint), `conftest.py` (stock asset, `FakeStock`).
- Server README: three tools, 7,982 characters of 8,000, stock endpoints.
- Server `docs/openapi.json` and UI `src/api/studio-schema.d.ts` regenerated.
- UI `src/api/client.ts`, `studio.ts`, `queries.ts`: `StockLicence`, `StudioCredit`, `useStudioCredits`; `src/api/schema.d.ts` regenerated.
- UI `src/pages/asset/AssetInfo.tsx`: Stock licence section.
- UI `src/pages/studio/EpisodePage.tsx`: Stock credits card when the plan uses stock files.
- UI tests: `AssetPage.test.tsx` (licence section), `EpisodePage.test.tsx` (credits card), `server.ts` (credits handler returning none by default).

## Contract changes

- UVA API: `GET /api/v1/stock/search`, `POST /api/v1/projects/{project}/stock`; `AssetDetail.licence` (`StockLicenceInfo`); 502 for provider failures; migration 0025.
- Studio API: `GET /api/v1/episodes/{episode_id}/credits`.
- `studio mcp`: `search_stock`, `add_stock`, `list_credits`; definition limit 8,000.

## Verification

UVA pytest: 602 passed. Server pytest: 146 passed. UI `npm run lint`, `npm run typecheck`, 158 tests and `npm run build` passed. Live provider checks from the UVA environment (read-only searches, no database writes): Wikimedia Commons returned video results with CC BY-SA 4.0 / CC BY 4.0 and creators; Openverse returned images (CC BY, CC BY-SA) and audio (CC BY) after adding its licence filter. Downloading a real file through the app and the UI in a browser were not checked.

## Known issues and next steps

- Wikimedia Commons rate-limits bursts of anonymous searches (HTTP 429); the user sees "The stock provider is rate limited; try again in a minute." Normal searches are far below that.
- Commons files are not a curated stock library: quality is mixed and filenames are long.
- Forgotten stock assets leave their downloaded file in `data/stock/<project>` (originals are never deleted); clean it by hand if needed.
- Share-alike is recorded and shown, but the app does not remind the user in the exported episode's description beyond the credits card and `list_credits`.
- Next: no iteration agreed yet (phase 17, or the later phase 16 item: locally generated voice-over and music with free models only).
