# 063 — Codex CLI bridge

- **Phase:** 12, chat in the app
- **Date:** 2026-12-24
- **Repositories:** VPS, workspace

## Changes

- Studio launches `codex exec --json` with the local UVA and Studio MCP servers. It uses the installed Codex subscription login.
- The episode stream endpoint accepts a message and optional thread ID. It streams thread IDs, messages, tool activity, errors and completion as NDJSON.
- A resumed turn uses `codex exec resume`. Closing the stream stops the child process. The CLI emits messages at its own event granularity.
- Executable paths can be configured through Studio settings. The UI types and OpenAPI contract were regenerated.

## Verification

- Real Codex CLI 0.179.0 called `library_overview` and `list_studio`, then resumed the same thread successfully.
- A second real run created one episode in a temporary Studio directory using a dev project. No real Studio episode was created.
- UVA's dev database was selected and verified before the smoke tests. Resume initially rejected an argument; the command was corrected and retested.
- Studio: 86 tests passed. UI lint, typecheck, tests and build passed.
- The Studio server was restarted with the new endpoint.

## Next

064 adds the episode chat panel and persists its conversation and thread ID.
