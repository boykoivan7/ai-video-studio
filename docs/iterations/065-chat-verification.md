# 065 — Chat integration verification

- **Phase:** 12, chat in the app
- **Date:** 2026-12-24
- **Repositories:** VPS, UI, workspace

## Verification

- A real Codex turn used UVA and Studio MCP to save a one-clip edit plan in a temporary episode. A resumed turn retrieved the plan. The thread and four chat messages were saved.
- The dev library was selected and verified before the run. No real Studio episode was modified.
- Tests cover CLI failure, child-process termination when a stream closes, partial reply persistence, restart recovery, and resuming the saved thread.
- The UI test covers Stop and display of the saved partial reply.
- Studio: 92 tests passed. UI: lint, typecheck, 116 tests and build passed.

## Remaining limitation

The current CLI bridge exposes read-only built-in Codex tools alongside the two MCP servers. The MCP-only scope in D15's roadmap remains outstanding. Phase 12's chat is functional with this limitation.

## Next

Review the remaining D15 scope before marking phase 12 complete. Phase 13 is next in the roadmap.
