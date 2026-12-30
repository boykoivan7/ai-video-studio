# 091 — Requests in the UI (phase 16, iteration 6)

- **Date:** 2026-12-26
- **Goal:** List and manage a project's asset requests (090) in the UI: a Requests page in the project with creation, status changes, inline editing, linked files and deletion. The UI talks to UVA's request API directly, as the other Library screens do.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-091-requests-ui | da4b7a8 → 5480924 | UI 156 passed |
| workspace | iteration-091-requests-ui | 7ba79bf → this commit | — |

UVA and the studio server are unchanged.

## Summary

A project now has a **Requests** page in the main navigation
(`/p/<project>/requests`). It lists the project's asset requests, newest
last as UVA returns them, with a status badge, description, purpose,
length, accepted sources and linked files (each opens the file's library
page). Status buttons filter the list (All, Open, Fulfilled, Dismissed).
A form above the list creates a request: what is needed, purpose, length
in seconds and the accepted sources (Library, Stock, Record, Generate;
all on by default). Each request can be edited inline, marked fulfilled,
dismissed or open again, unlinked from a linked file and deleted after an
inline confirmation. Errors from UVA show as alerts.

## Changes by repository

### video-production-studio

- `src/api/client.ts`: types `AssetRequest`, `RequestSource`,
  `RequestStatus` from the generated schema.
- `src/api/queries.ts`: `useProjectRequests`, `useCreateProjectRequest`,
  `useUpdateProjectRequest`, `useDeleteProjectRequest`,
  `useUnlinkProjectRequestAsset`; changes refresh the project's requests,
  projects and assets.
- `src/pages/projects/ProjectRequestsPage.tsx`: the page: `RequestForm`
  shared by creation and inline editing (fixed source order, validation
  for description, sources and positive length), status filter fieldset,
  request rows with status actions, linked files with Unlink, delete
  confirmation and error alerts.
- `src/components/layout/AppLayout.tsx`: main navigation link **Requests**
  (Inbox icon) between Search and Studio.
- `src/App.tsx`: route `requests`.
- `src/test/server.ts`: `makeAssetRequest()` and a default empty handler
  for `GET /projects/:project/requests`.
- `src/pages/projects/ProjectRequests.test.tsx`: listing, status filter,
  linked file link and unlink, status changes; creating a request
  (sources order and cleared form), editing a request, deleting after
  confirmation.

## Contract changes

None: UVA's request endpoints from 090 are used as they are; the VPS
server's API is unchanged.

## Verification

UI `npm run lint`, `npm run typecheck`, 156 tests and `npm run build`
passed. No browser check: the page was checked in tests only.

## Known issues and next steps

- Linking a library file to a request from the UI is not offered yet;
  the agent's `resolve_request` links files, and 092 links imported inbox
  files. The page can unlink a file.
- Next: 092 — inbox fulfilment (link imported files to requests and
  projects).
