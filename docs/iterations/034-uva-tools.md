# 034 — Compact library search for agents (phase 7, iteration 7)

- **Date:** 2026-12-22
- **Goal:** Cut the largest token cost found in 033, `find_moments`, and stop failed calls when the agent passes a file name.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | iteration-034-uva-tools (from `main`) | 3c1d471 → 6810389 | 515 passed (was 513) |
| AI Video Studio (workspace) | iteration-034-uva-tools (from workspace 033) | 307c87a → this commit | — |

## Summary

In the 033 run five `find_moments` calls returned 17,438 characters, 69 % of all UVA output. Two causes: moments that no signal ranked near the top (shown with empty reasons, `()`) filled the list up to the limit, and each shot description was cut at 140 characters, starting with "The frame shows". Both are fixed; the same query with `limit=20` on the dev library now returns 1,694 characters instead of 3,397. `get_asset` and `get_transcript` accept a unique file name, which the agent passed twice in 033.

## Changes by repository

**universal-video-analyzer**
- `mcp_server.py`:
  - `find_moments` leaves out moments without reasons. Shots show the first sentence of their description without filler (`_first_sentence`); every line's text is at most 120 characters.
  - `_asset_id()`: an argument that is not an ID but contains a dot is looked up as a file name. A unique match is used; several matches give a `ToolError` listing their IDs.
  - Instructions: get_asset and get_transcript also take a file name.
- `README.md`: the tools table.
- Tests: compact moments (with a stubbed search), get_asset and get_transcript by file name.

## Contract changes (API, schemas)

- MCP output only. The HTTP API (`/moments`) is unchanged; the UI still shows all moments.

## Verification

- `python -m pytest -q`: 515 passed.
- Dev library: "прибуття в Токіо, аеропорт, вокзал" at `limit=20`: 17 moments, 3,397 characters → 12 moments, 1,694; "чисті вулиці і порядок": 717 → 604. `get_asset("IMG_8627.MOV")` returns the file.

## Known issues and next steps

- The saving per episode is estimated (about half of `find_moments`' output, ~8k characters in 033's two conversations), not measured with an agent.
- Iteration 035: refinement from the UI.
