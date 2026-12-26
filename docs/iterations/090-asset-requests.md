# 090 — Asset requests (phase 16, iteration 5)

- **Date:** 2026-12-26
- **Goal:** Requests for material a project lacks (vision section 4 "Fill the gaps"): a request is created by the agent for a project, stored and filled by linked files. With the user: the `studio mcp` definition limit was raised from 5,500 to 7,000 characters to fit the request tools.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | iteration-090-asset-requests | c8f0007 → c887c79 | 588 passed |
| video-production-studio | iteration-090-asset-requests | 4384897 → da4b7a8 | Server 140, UI 154 passed |
| workspace | iteration-090-asset-requests | 4c0bc70 → this commit | — |

## Summary

UVA now owns **asset requests** per project. A request says what is
missing (description), why (purpose), the wanted length in seconds
(`duration`, optional), which sources are acceptable (`library`, `stock`,
`record`, `generate`; all by default) and its status (`open`, `fulfilled`
or `dismissed`). Library files that fill it are linked to the request;
linking adds a file from outside the project to the project by hand, so
the episode can use it. Requests are reached only through their project
(project boundaries); removing a project drops its requests, removing a
folder or forgetting a file drops only the links to it.

The agent creates, lists and resolves requests through three new
`studio mcp` tools, which call UVA's HTTP API (`studio/uva.py`). The
definitions of all 15 tools cost 6,989 characters; the limit was raised
from 5,500 to 7,000 (+1,500, about 27 %).

## Changes by repository

### universal-video-analyzer

- `models/project.py`: `AssetRequest` (`projects` FK, description, purpose,
  duration, sources JSON, status, created/updated) and `RequestAsset`
  (request + asset links).
- Migration `0024_asset_requests.py`: tables `asset_requests` and
  `request_assets` with their project and asset indexes.
- `catalog/schemas.py`: `RequestSource`, `RequestStatus`, `RequestFile`,
  `AssetRequest`, `RequestCreate`, `RequestUpdate`.
- `catalog/asset_requests.py`: list (optional status filter), get, create,
  update (omitted fields stay; `purpose` and `duration` can be cleared,
  `sources` null means all), delete, link and unlink an asset. Descriptions
  are trimmed and must not be empty; duration must be positive; sources
  and status are checked. Linking a file already in the project's folders
  does not add it by hand.
- `catalog/projects.py`: `_link` is now public `link_asset`.
- `api/app.py`: `GET/POST /api/v1/projects/{project}/requests`,
  `GET/PATCH/DELETE .../requests/{request_id}`,
  `PUT/DELETE .../requests/{request_id}/assets/{asset_id}` (422 for an
  unknown source or status in the body, 400 for bad catalog values, 404
  for a request of another project).
- `catalog/removal.py`: removing a project deletes its requests and links;
  forgetting a file deletes its request links.
- `docs/openapi.json` regenerated.
- Tests: `tests/test_requests.py` (lifecycle and defaults, invalid
  create/update/filter values, project boundaries, linking and unlinking,
  cleanup on project and folder removal).

### video-production-studio

- Server `uva.py`: `UvaRequest` and calls `list_requests`,
  `create_request`, `update_request`, `link_request_asset`, through
  UVA's API.
- Server `mcp_server.py`: tools `create_request(project, description,
  purpose?, duration?, sources?)`, `list_requests(project, status?)` (read
  only) and `resolve_request(project, request_id, status?, assets?)`;
  `INSTRUCTIONS` mentions missing material. Definitions: 15 tools,
  6,989 characters (limit raised to 7,000 in `tests/test_mcp.py`).
- Server README: the three tools and the new limit.
- UI `src/api/schema.d.ts` regenerated from UVA's OpenAPI (`npm run
  api:types`); no UI code uses requests yet.
- Tests: `tests/test_mcp.py` (agent creates, lists, resolves and links
  files; project boundaries and error messages), `tests/test_uva.py`
  (encoded project names, bodies and paths of the request calls),
  `tests/conftest.py` (`FakeRequests`).

## Contract changes

UVA's API gains the request endpoints above; `AssetRequest` is in UVA's
OpenAPI and the UI's generated types. `studio mcp` gains
`create_request`, `list_requests` and `resolve_request`; the tool
definition limit rises to 7,000 characters. VPS's own HTTP API is
unchanged.

## Verification

UVA pytest: 588 passed. Server pytest: 140 passed. UI `npm run lint`,
`npm run typecheck`, 154 tests and `npm run build` passed. No manual API
or browser check (there is no requests screen yet).

## Known issues and next steps

- The requests UI (list and manage in the project) is iteration 091.
- Linking happens by hand for now; the inbox (092) will link imported
  files to requests and projects automatically.
- The studio has no HTTP endpoint for requests; the UI will talk to UVA
  directly as the other Library screens do (to confirm in 091).
- Next: 091 — requests in the UI.
