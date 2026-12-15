# 010 — UI contract and app shell (phase 4, iteration 1)

- **Date:** 2026-12-15
- **Goal:** Publish UVA's API contract and create the Library UI repository with an app shell that shows whether UVA is reachable.

## Repositories
| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | feature/ui-support | fa5c3c2 (merge of PR #6, end of phase 3) → ce3bbaa (code in eead1ec) | 401 passed (was 399) |
| video-production-studio | main | new repository → 76ca29b | 5 passed |

> Written before the workspace existed, as two logs: UVA's `010-ui-contract.md` and the UI repository's `001-app-shell.md`. Merged here in iteration 011 without changes to their content.

## Summary

Phase 4 builds the Library UI in a new repository, `video-production-studio`. In UVA, the only change is publishing the API contract the UI's TypeScript types are generated from. The UI repository is Vite + React + TypeScript with Tailwind CSS and shadcn/ui. The app has a sidebar with Library, Search, Processing and Sources (placeholder pages for now), and a live indicator showing whether UVA is reachable.

## Decisions (UI)

- Stack as agreed with the user: React 19, TypeScript, Vite, Tailwind CSS, shadcn/ui, TanStack Query, `openapi-fetch` with `openapi-typescript`, React Router, TanStack Virtual, Vitest + Testing Library + MSW, Biome, npm.
- **Node 24 LTS** installed with nvm (pinned in `.nvmrc`); the machine's default Node (20.18) is left unchanged for other projects.
- **TypeScript 5.9 instead of 7.0**: the Vite template now ships TypeScript 7 (the native Go compiler), but `openapi-typescript` requires TypeScript 5 because it uses the JavaScript compiler API, which TypeScript 7 does not have yet.
- **Biome instead of oxlint**: the template ships oxlint; Biome was agreed because it lints and formats with one tool. Configured to the template's style (2 spaces, single quotes, no semicolons).
- shadcn/ui now generates the `base-nova` style built on Base UI (not Radix). Components are copied into `src/components/ui` as usual.

## Changes by repository

**universal-video-analyzer**
- `uva api-schema [-o FILE]` (`cli/api_schema.py`) prints or saves the OpenAPI schema of the HTTP API. It needs no database.
- `docs/openapi.json` is the committed schema. `tests/test_api.py::test_committed_openapi_schema_is_up_to_date` fails when it differs from the API.
- `CLAUDE.md`: after changing the API, regenerate `docs/openapi.json` and the UI's types (`npm run api:types` in Video Production Studio).

**video-production-studio**
- `vite.config.ts`: Tailwind plugin, `@/` alias, dev proxy `/api` → `UVA_URL` (default `http://127.0.0.1:8765`), Vitest with jsdom.
- `src/api/client.ts`: `uva` client (`openapi-fetch`, typed by the generated `schema.d.ts`), `unwrap()` and `UvaError`. `fetch` is looked up per request: `openapi-fetch` captures `globalThis.fetch` at creation, which happened before MSW installed its interceptor, so test requests went to the real network.
- `src/api/queries.ts`: `useHealth()`, polled every 5 s.
- `src/components/layout/`: `AppLayout` (sidebar navigation with active state) and `ConnectionStatus` (connected with version and queue counts; "UVA is not running — start it with `uva serve`"; "database needs an upgrade — run `uva init-db`").
- `src/pages/PlaceholderPage.tsx` and routes: `/library` (default), `/search`, `/processing`, `/sources`; unknown paths redirect to the library.
- Tests: MSW server mocking UVA (`src/test/server.ts`). In MSW 3 the option `onUnhandledRequest` is now `onUnhandledFrame`.
- Template leftovers removed (demo page, images, `icons.svg`); new favicon.

## Contract changes (API, schemas)

- New: `docs/openapi.json` in UVA; the UI generates `src/api/schema.d.ts` from it with `npm run api:types`.

## Verification

- UVA: `pytest`, 401 passed.
- UI: `npm run lint`, `npm run typecheck`, `npm run build` (335 kB JS, 109 kB gzipped) and `npm test` (5 tests: default route and navigation, redirect of unknown paths, connected, not running, outdated schema) all pass.
- Live: `uva serve` on a scratch database plus `vite`; the page loaded, and `/api/v1/health` and `/api/v1/assets` went through the Vite proxy to UVA.

## Known issues and next steps

Phase 4, iteration 2: Sources and Processing — add folders and inbox folders, drive status, rescan; job progress per stage, failed jobs with errors, retry and cancel. UVA changes go into the same iteration if the UI needs them.
