# 066 — Chat tool scope and one start command

- **Phase:** 12, chat in the app (completes it)
- **Date:** 2026-12-24
- **Repositories:** VPS, workspace

## Changes

- The chat's Codex turns disable Codex's own tools: shell, unified exec, view image, image generation, browser use, computer use, apps, plugins, subagents, tool suggestions, sleep and goals (`DISABLED_FEATURES` in `studio/codex.py`). Web search is off, the sandbox is read-only and approvals are never asked. New and resumed turns get the same flags; `exec resume` has no `--sandbox`, so the sandbox is set through `-c sandbox_mode`.
- `code_mode_host` stays on: in codex-cli 0.179 MCP tools are called through it, and with it off the agent could not call any tool.
- Every `UVA_*` variable of Studio's environment reaches `uva mcp`. Before, only four were forwarded, and only when `studio serve` had them: the running server had none, so the chat would have read the real `data/analyzer.db` while the UI showed the dev library.
- A chat turn stops after `STUDIO_CHAT_TURN_TIMEOUT` (900 s), so a hung Codex no longer locks the episode.
- Shell, file change and web search items are shown as chat activity if a Codex version brings them back.
- Workspace `dev.sh` starts `uva serve`, `studio serve` and the UI on the dev library with the same `UVA_*` variables. It refuses to start if `uva status` does not show `data/dev/library.db`, finds the Codex CLI bundled in the ChatGPT app, keeps servers already on their ports, writes logs to `.dev-logs/` and stops what it started on Ctrl+C. `--scratch` uses `server/data/episodes-scratch`.
- `server/README.md` documents the chat, its tool scope and the new settings.

## Verification

- Studio: 95 tests passed (new: flags on both commands, `UVA_*` forwarding, timeout, shell activity).
- Real Codex 0.179 turns with the dev library and a scratch episodes folder: the agent answered "NO SHELL" to `ls ~` and "NO FILE ACCESS" to `~/.zshrc`, called `library_overview` (24 files) and, on the resumed thread, `list_studio`. An `apply_patch` request was rejected by the read-only sandbox; no file was written.
- Its remaining built-in tools: `apply_patch` (no switch in 0.179; config key `include_apply_patch_tool` is unknown), MCP resource listing, the clock and `request_user_input` (rejected by `exec`).
- librosa beat detection checked on a real file for the first time: a 120 BPM click track gave 117.45 BPM, every beat within 34 ms of a click (the off-beat warning allows 0.10 s).
- `dev.sh` with UVA and Studio already running started only the UI; the UI and its UVA proxy answered; TERM stopped vite. Studio was restarted with the dev library and the bundled Codex.
- Branches 059–066 were fast-forwarded into `main` in all three repositories (not pushed).

## Next

Phase 13, filling gaps. Files analyzed before 059 have no beats: `uva jobs queue music`.
