# 033 — A series built by an agent; smaller studio tools (phase 7, iteration 6)

- **Date:** 2026-12-22
- **Goal:** Check phase 7 end to end with a subscription agent (series, context, collections, a revision, export into Resolve), measure what the tools cost, and trim the studio's tool definitions.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-033-agent-run (from `iteration-032-studio-hardening`) | 2160fb3 → 877b21e | server 46 (was 43); UI 59, lint, typecheck unchanged and passing |
| AI Video Studio (workspace) | iteration-033-agent-run (from workspace 032) | 22fce61 → this commit | — |

## Summary

The studio's MCP tools shrank from 14 to 11 and from 7,031 to 4,956 characters. Codex then built a two-episode series "Японія" on the dev library in two conversations, revised episode 1 on the user's feedback, and all three timelines opened in the free Resolve. Episode 2 used the series context and did not repeat episode 1's footage. The run found two gaps, fixed here: a revision lost nearly all speech without the agent noticing, and the episode summary kept describing the first plan.

## Changes by repository

**video-production-studio (`server/`)**
- `list_studio` replaces `list_series`, `list_collections` and `list_episodes`.
- `get_episode` now carries the context pack (series style, earlier summaries, the first 20 clips used in the series marked "avoid repeats"); `get_context_pack` is removed. The HTTP `/context` endpoint is unchanged.
- `create_server()` strips pydantic's schema `title`s and folds descriptions to one line (`_compact`); docstrings, instructions and `Clip`/`VoiceOver` field descriptions are shorter. A test keeps the definitions under 5,500 characters.
- `plan.speech_seconds()`: `save_edit_plan` answers `Saved: 5 clips, 0:30.2, speech 0:02.0.`
- `save_plan` warns when the episode already has a summary: it describes an earlier plan and should be updated.
- README tool table and the regenerated `server/docs/openapi.json` and UI types (shorter field descriptions).

## Contract changes (API, schemas)

- MCP: tools `list_series`, `list_collections`, `list_episodes`, `get_context_pack` removed; `list_studio` added; `get_episode` output extended. Agents need a new session (Antigravity: restart the server).
- HTTP API: unchanged apart from field descriptions.

## Verification

- Server tests 46 passed; UI checks unchanged and passing.
- Live run, user with Codex, UVA on the dev library, studio data in `server/data/episodes`:
  1. Conversation 1: series with style «Українською, спокійний темп, цілі речення, без повторів кадрів між епізодами», collection «Японія — найкраще» with 6 selects, episode 1 «Токіо: перше враження» of 43.7 s, exported, summary saved. Feedback "shorten to ~30 s and end on the busiest place": a 30.2 s plan of 5 clips, re-exported.
  2. Conversation 2 (new): episode 2 «Вокзал і гестхаус», 34.1 s, 3 clips. The agent read the series context and used clips, repeated nothing from episode 1's final plan, fixed a first plan after a warning, exported and saved a summary.
  3. The user imported all three timelines into Resolve: all opened. The first version of episode 1 had speech about the platforms; the shortened one is "just different shots, no words" (measured afterwards: 2.0 s of speech in 30.2 s); episode 2 has two speaking clips (27.7 s of speech in 34.1 s).
- Tool cost from the call logs (characters; definitions are 4,956 studio + 3,166 UVA per session):

  | | Definitions | Studio calls | UVA calls | Total | ≈ tokens |
  |---|---|---|---|---|---|
  | Conversation 1 (episode + revision) | 8,122 | 18 calls, 4,788 | 9 calls, 14,855 | 27,765 | ~9k |
  | Conversation 2 (episode 2) | 8,122 | 9 calls, 2,734 | 7 calls, 10,337 | 21,193 | ~7k |

  019 spent ~12.9k characters on one transcript-only episode. Here `find_moments` dominates: 5 calls returned 17,438 characters, 69 % of all UVA output. Two `get_asset` calls failed because the agent passed a file name (`IMG_8627.MOV`) instead of an ID.

## Known issues and next steps

- UVA: make `find_moments` results more compact (fewer default results or shorter lines), and let `get_asset` accept a unique file name. A small UVA iteration.
- The episode summary is still the agent's job; the warning only reminds it. The UI does not show that a summary is stale.
- Next: optional 034 (refinement from the UI), then merge phase 7 into `main`.
