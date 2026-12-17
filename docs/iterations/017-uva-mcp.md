# 017 — MCP server for AI agents (phase 5, iteration 2)

- **Date:** 2026-12-17
- **Goal:** The user's own AI agent (free Codex and Antigravity) can explore the library through tools, with few tokens.

## Repositories
| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | iteration-017-mcp (from `iteration-015-job-recovery`) | c821e5f → 05ab707 | 425 passed (was 408) |
| AI Video Studio (workspace) | main | 2128475 → this commit | — |

## Summary

`uva mcp` is a stdio MCP server with five read-only tools. The agent starts it from the full path in the repository's `.venv`; `activate.sh` and a particular working directory are not needed. Results are short plain text. The user connected it to Codex and to Antigravity, and both answered the test task correctly: describe the library, find the "fish market" moment, read that file's transcript.

## Changes by repository

**universal-video-analyzer**
- `pyproject.toml`: `mcp>=2.3,<3`, the official Python SDK.
  - Version 2 renamed `FastMCP` to `MCPServer`.
  - In version 2, a tool's plain exception reaches the agent only as "Error executing tool …".
- `mcp_server.py`:
  - Tools: `library_overview`, `search_clips(query, exact, limit)`, `list_assets(query, kind, limit, offset)`, `get_asset(asset_id)`, `get_transcript(asset_id, start, end)`.
  - Results are plain text, not JSON (`structured_output=False`): IDs are cut to 8 characters (tools accept them as prefixes), times are `m:ss.s`, one line per item.
  - Tools are annotated read-only; server instructions say where to start.
  - `_session()` checks the schema, opens a session per call and turns `ValueError` (unknown ID, no transcript) into `ToolError`, so the agent reads the message.
  - `get_transcript` returns at most 60 segments and says where to continue.
  - `get_asset` reports the segment count, or "no speech", so the agent skips an empty `get_transcript`.
- `cli/mcp.py`, `main.py`: `uva mcp`. It is in `COMMANDS_WITHOUT_DATABASE`: the startup schema check printed to stdout, which carries the protocol; the tools report an outdated database instead.
- `tests/test_mcp.py`:
  - every tool through an in-process MCP client;
  - errors reaching the agent and the outdated database;
  - the time format;
  - an end-to-end test that starts `uva mcp` as a subprocess over stdio.
- `README.md`: MCP section with the tools and configuration for Codex, Antigravity and Claude Code; roadmap item ticked. `CLAUDE.md`: rules for MCP tools. `docs/cli-reference.md` regenerated.

**Workspace**
- `docs/vision.md`: phase 5 MCP item ticked; the open question about agents answered for Codex and Antigravity.

**Local, not in git**
- `universal-video-analyzer/data/dev/`: a persistent dev library (`library.db`, `cache/`, `env.sh`) with the user's "Test Videos" and the generated samples from 016, fully processed. Agents and the UI use it; the real `data/analyzer.db` is untouched.

## Contract changes (API, schemas)

New: the MCP tool set above, with the text formats as described. The HTTP API is unchanged.

## Behavior changes

None for existing commands.

## Verification

- `pytest`: 425 passed.
- `uva mcp` started as an agent would (another working directory, minimal environment, only `UVA_DATABASE_URL`): overview and search answered.
- Output sizes on the dev library (about 4 characters per token for English text, fewer for Cyrillic):

  | Item | Characters | ≈ tokens |
  |---|---|---|
  | Tool definitions (once per session) | 2709 | 700 |
  | `library_overview` | 201 | 50 |
  | `list_assets` (20 files) | 934 | 250 |
  | `get_asset` | 184 | 50 |
  | `search_clips` (3 moments) | 264 | 70 |

- Real agents, same task, by the user:
  - **Codex**: answered in 14 s with the right file and time, and the transcript.
  - **Antigravity**: the first attempt ran in a conversation opened before the server was connected, so it had no tools. In a new conversation it answered with the right file and time, and the transcript.

  Config: `~/.gemini/config/mcp_config.json`; Antigravity caches the tool list in `~/.gemini/antigravity/mcp/uva/`.

## Known issues and next steps

- Token use per task was not read from the agents; measure it in 019 on a real editing task.
- Antigravity picks up a new MCP server only in a new conversation.
- The user's test videos contain no speech. Phase 5's first episode is built from transcripts, so a folder with talking footage is needed before 019.
- Next: 018 — VPS backend (Python, `video-production-studio/server/`): episodes, edit plan with a validating tool, OTIO export with plain paths (D11), and a VPS MCP server.
