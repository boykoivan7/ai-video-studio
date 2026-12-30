# 071 — Handoff between the user and Codex (phase 13, iteration 5)

- **Date:** 2026-12-25
- **Goal:** Check D22's handoff with real Codex turns in the Chat tab (the user starts → Codex continues → the user edits → Codex sees the changes) and close phase 13.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| AI Video Studio (workspace) | iteration-071-handoff | b197226 → (see `git log -1`) | — |

No code changed: UVA and VPS are unchanged (VPS stays at 1704fe0 on `iteration-070-empty-fixes`).

## Setup

- A scratch `studio serve` on :8776 with the current code (`STUDIO_EPISODES_DIR` in the scratchpad, with copies of `_projects` and `_series`), started in a shell that sourced `data/dev/env.sh` (`uva status` showed `data/dev/library.db`), `STUDIO_CODEX_COMMAND` set to the ChatGPT app's Codex, now **codex-cli 0.180.0-alpha.5**. A Vite UI on :5173 with `VITE_STUDIO_URL` pointing at it; the user's servers were left alone.
- Headless Chrome driven over CDP from Node 24 (the script from 070), in project "Test trip" (21 files, fully analyzed), on a new empty episode.

## Result

| Step | What happened |
|---|---|
| A. The user starts | Empty editor → Insert of IMG_0462.MOV → "Save as version 1" → `Version 1 (your edit) · 1 clips`. |
| B. Codex continues | Prompt: keep my first clip, add 2–3 clips that fit the brief, save. The turn took 67 s (163 s in the first run). Codex read `get_episode`, searched with uva `list_assets`, `find_moments` and `get_asset` (UVA's `logs/app.log`), saved `Version 2 · 4 clips` with the user's clip first and unchanged. The editor reloaded to version 2 without a click. |
| C. The user edits | Delete clip 4 → Save → `Version 3 (your edit) · 3 clips`. |
| D. Codex sees it | "What did I change since your version?" → "You removed the fourth clip, IMG_0465.MOV (11.5–17.5 s), leaving three clips and shortening the plan to 14.1 seconds." No new version (the plan stayed at 3). |

## Findings

- **Codex 0.180 changed tool access.** MCP tools are no longer listed to the model up front: it finds them through a new `tool_call` item named `exec` (Codex's code mode), then the calls appear as usual `mcp_tool_call` items. Asked to list its tools without calling any, Codex said it could not see them. In the first run of B it wrote "the UVA search tools aren't exposed in this session", but UVA's log shows that it then called `library_overview`, `find_moments` (twice) and `list_assets`: a commentary written before it found them, not a failure. Disabling the new `mcp_lazy_stdio_startup` feature and naming the uva tools in the chat's prompt were both tried and reverted: neither changed whether uva was used (four direct runs called `uva.library_overview` both with and without the feature).
- **Re-check after the Codex update** (open item from 066): a turn asking for `ls ~` tried the `exec` tool twice and answered that no shell command tool is available. Nothing ran. `translate()` does not show the new `tool_call` items in the Chat activity (only MCP calls), which is acceptable.
- Codex 0.180 warns `-c/--config for web_search is deprecated. Use --web-search <MODE>` (both `exec` and `exec resume` accept the flag now). It still works; switch when convenient.
- In one run Codex's first `get_episode` failed (an error answer of 74 characters, with the reverted prompt wording) and it recovered through `list_studio`. Studio's MCP log keeps only the size of an answer, not the arguments.
- The repeat warning in B ("the opening repeats footage from another episode") came from the first test episode in the same project: expected.

## Verification

The four steps above, in the real UI with real Codex turns; scratch episodes only. UVA's log and Studio's MCP log were read to check which tools ran.

## Known issues and next steps

- Phase 13 is complete. `vision.md` gets the new **phase 14, editor improvements** (the user's `bugs-ideas.txt`) before titles, which become phase 15; filling gaps is 16, production readiness 17.
- The user's `studio serve` on :8766 is still the pre-068 one: `./dev.sh --restart`.
