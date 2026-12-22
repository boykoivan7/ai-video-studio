# 032 — Studio API hardening (phase 7, iteration 5)

- **Date:** 2026-12-22
- **Goal:** Fix what a review of phase 7 found: wrong error codes, a 500 on export, no warning for repeated footage, no HTTP API tests and hand-written UI types.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-032-studio-hardening (from `iteration-031-timeline`) | 07ab5c5 → 2160fb3 | lint, typecheck, 59 UI tests, 43 server tests, build, live check |
| AI Video Studio (workspace) | iteration-032-studio-hardening (from workspace 031) | 4624197 → this commit | — |

## Summary

Phase 7 was reviewed after it was built in other chats. Tests passed, but a live run against the dev library found that the Studio API returned `404` for every error, an export of a plan that no longer passed the check crashed with `500`, and a series episode could reuse another episode's footage without a word. This iteration fixes these, adds the missing HTTP API tests and generates the UI's Studio types from the server's OpenAPI schema, as the UI already does for UVA.

## Changes by repository

**video-production-studio**
- `studio/uva.py`: `NotFoundError` and `UvaUnavailableError` subclass `StudioError`. The API maps them to `404`, `503`, and any other `StudioError` to `422`.
- An export whose saved plan fails the check (`PlanError`) returns `422` with `detail` and `problems`; the UI shows the message ("ask the agent to fix them: …").
- In a series, saving and exporting warn when a clip overlaps footage that another episode of the series uses (`clips[0] repeats IMG_8608.MOV 0.5–3 s from 'Episode 1'; …`). Standalone episodes are not checked.
- Used clips carry `file_name`; the context pack and `list_used_clips` show it, and the episode page shows it instead of an ID prefix.
- `studio/files.py`: every JSON file is written to a temporary file and replaced.
- `studio api-schema -o docs/openapi.json` writes the schema (committed as `server/docs/openapi.json`); `npm run studio:types` generates `src/api/studio-schema.d.ts`, and `src/api/studio.ts` uses it. The plan's `file` fields are added by hand because the schema hides them from agents.
- The timeline preview sizes a voice-over without an `end` by its file's duration from UVA (it was always 2 s).
- Export downloads keep a non-ASCII name: Starlette sends only `filename*=utf-8''…`, which the old parser ignored.
- `tests/test_api.py` (9 tests, FastAPI `TestClient`): status codes, export headers and CORS, plan problems, context pack, repeats. Two UI tests: voice-over width and a Cyrillic export name; an export error.

## Contract changes (API, schemas)

- Error status codes: `404` unknown IDs only; `422` fixable requests (were `404`); `503` UVA down (was `404`); export of a failing plan `422` with `problems` (was `500`).
- `UsedClip.file_name` (optional) in `/context` and `/used-clips`.
- New committed schema `server/docs/openapi.json`; new CLI command `studio api-schema`.

## Behavior changes

- Plan and export warnings now include repeats within a series. MCP tool definitions did not change.

## Verification

- `npm run lint`, `npm run typecheck`, `npm test` (14 files, 59 tests), `npm run build` passed.
- `python -m pytest -q`: 43 passed.
- Live, with `uva serve` on the dev library and `studio serve` on a scratch episodes folder: `503` with UVA stopped, `404` for an unknown episode, the repeat warning from MCP and in `X-Studio-Warnings`, the file name in the context pack, `422` with problems for a broken plan, no leftover temporary files.
- FastAPI and Uvicorn are now installed in `server/.venv`.

## Known issues and next steps

- Two processes (`studio serve` and `studio mcp`) can still lose one of two simultaneous edits to the same collection; writes are atomic, not locked.
- MCP tool definitions are about 7.6k characters for 14 tools (4.4k in 019): iteration 033 measures an agent session and trims them.
- Iteration 033: a live agent run of a two-episode series with context pack, collections, a revision and Resolve import.
