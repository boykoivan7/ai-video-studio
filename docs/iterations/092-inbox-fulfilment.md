# 092 — Inbox fulfilment (phase 16, iteration 7)

- **Date:** 2026-12-26
- **Goal:** A recording fulfils a request through a watched inbox folder: files dropped in a folder named by the request's inbox code link to that request and its project when UVA scans the folder. The Requests page shows the code and the watched inbox folders.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | iteration-092-inbox-fulfilment | c887c79 → edc9d17 | 593 passed |
| video-production-studio | iteration-092-inbox-fulfilment | 5480924 → 6e9206d | UI 156 passed |
| workspace | iteration-092-inbox-fulfilment | e56bc01 → this commit | — |

The VPS server is unchanged.

## Summary

Every request now has an **inbox code**: the first 8 characters of its
ID (`inbox_code`). A file placed in a folder named by that code (or by
the full request ID) inside a watched inbox source is linked to the
request and its project when UVA scans the source; an open request
becomes fulfilled. Only requests that accept a recording (`record`
among their sources) and are open or fulfilled take inbox files, so a
dismissed or library-only request is left alone. An already linked file
is not linked again, so a request the user reopens stays open until a
new file arrives in its folder. The file joins the request's project by
hand (when it is not already in the project's folder) so the episode
can use it. The scan job records the number of new links in its stats
(`request_links`).

The Requests page now shows, for requests that accept recordings, the
inbox folder code, and a "Recording into the inbox" card that lists the
watched inbox folders (from UVA's `/sources`) with an example path, or
says how to add one (`uva sources add <folder> --watch`).

## Changes by repository

### universal-video-analyzer

- `catalog/schemas.py`: `AssetRequest.inbox_code`.
- `catalog/asset_requests.py`: `INBOX_CODE_LENGTH = 8`,
  `inbox_code` in responses, `_inbox_codes` and
  `fulfil_from_inbox(session, root_path)`: matches folder names of an
  inbox source's files against the codes (or full IDs) of requests that
  accept `record` and are open or fulfilled; links new files, adds them
  to the request's project by hand, fulfils an open request, logs
  `requests.inbox_link`. Idempotent for already linked files.
- `jobs/handlers.py`: the scan handler calls `fulfil_from_inbox` after a
  whole scan of a watched source and stores `request_links` in the job
  stats when files were linked.
- `docs/openapi.json` regenerated.
- Tests: `tests/test_inbox_requests.py` (a file in the code folder and
  in the full-ID folder fulfils the request, joins the project and keeps
  the `inbox` source; other folders and library-only requests do not
  link; a dismissed request ignores files; a reopened request stays open
  on rescan until a new file arrives); `tests/test_requests.py` checks
  `inbox_code`.

### video-production-studio

- `src/api/schema.d.ts`: regenerated from UVA's OpenAPI.
- `src/api/client.ts`: type `Source`; `AssetRequest.inbox_code`.
- `src/api/queries.ts`: `useSources()`.
- `src/pages/projects/ProjectRequestsPage.tsx`: the "Recording into the
  inbox" card (watched inbox folders, drive state, example path, or how
  to add a watched source) and the inbox folder code on each request
  that accepts recordings.
- `src/test/server.ts`: `makeAssetRequest` has `inbox_code`; a default
  empty `/sources` handler.
- `src/pages/projects/ProjectRequests.test.tsx`: watched inbox folder
  and example path shown, unwatched sources hidden, the per-request
  inbox code shown, the "no watched inbox folder" note.

## Contract changes

UVA's `AssetRequest` gains `inbox_code`; UI types regenerated. No new
endpoints. `studio mcp` output unchanged (its request IDs already show
the same 8-character code).

## Verification

UVA pytest: 593 passed. UI `npm run lint`, `npm run typecheck`, 156 tests
and `npm run build` passed. No browser or real-inbox check: tests write
files into a temporary inbox and run the scan handler directly.

## Known issues and next steps

- Files dropped directly into the inbox root (not into a code folder)
  are imported as `inbox` assets but not linked to a request; the agent
  can link one with `resolve_request(assets=…)`. The Requests page can
  unlink files but not link them yet.
- The request code is derived from the ID; renaming a request keeps it.
- Next: 093 — free stock (choose a provider and licence tracking before
  adding an integration).
