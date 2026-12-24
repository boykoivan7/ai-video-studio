# 064 — Episode chat

- **Phase:** 12, chat in the app
- **Date:** 2026-12-24
- **Repositories:** VPS, workspace

## Changes

- The episode page has a Chat tab with a message composer, streamed replies, tool activity and Stop. Switching editor tabs keeps the chat mounted.
- Studio saves messages and the Codex thread ID in the episode's `chat.json`. The next turn resumes that thread.
- One turn can run per episode. A disconnected stream saves the partial reply as stopped. A history read recovers interrupted turns after a process restart.
- Episode data is refreshed after a turn so changes made through Studio tools appear in the editor.
- Added chat history and streaming types to the Studio API client.

## Verification

- Studio: 88 tests passed, including history, resume, concurrent turns and partial replies.
- UI: lint, typecheck, 115 tests and build passed.
- Two real Codex turns ran against a temporary episode with the dev library. The stored thread and four messages were verified.
- Studio was restarted and both live chat routes were checked.

## Next

065 verifies failure and restart behavior and the full MCP workflow. The current CLI bridge also exposes Codex's read-only built-in tools; the intended MCP-only scope still needs verification.
