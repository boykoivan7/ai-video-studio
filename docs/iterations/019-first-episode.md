# 019 — First episode built by an agent (phase 5, iteration 4)

- **Date:** 2026-12-17
- **Goal:** An agent on a free subscription builds a real episode from transcripts, with whole sentences, and we measure what our tools cost it in tokens. This closes phase 5.

## Repositories
| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | iteration-019-first-episode (from `iteration-018-studio-server`) | be3918d → 40149da | 426 passed (was 425) |
| video-production-studio | iteration-019-first-episode (from `iteration-018-studio-server`) | 9144da6 → e8a5a49 | server 27 passed (was 20); UI unchanged |
| AI Video Studio (workspace) | main | a23d4f6 → this commit | — |

## Summary

Two problems from 018's agent test were fixed in the edit plan:
- the voice note played over camera speech: clips now take `sound: false`;
- a clip was cut mid-sentence: saving now warns when a cut splits a spoken segment, with the segment's times.

Both MCP servers now log every tool call with the size of its result.

With the brief "Японія за 30 секунд", Codex and Antigravity each built a 4-clip teaser from the Ukrainian travel footage (36.2 s and 41.6 s) with whole sentences. Both timelines opened in Resolve. Our tools cost Codex about 4–4.5k tokens for the whole episode.

## Changes by repository

**video-production-studio (`server/`)**
- `studio/uva.py`: `get_transcript()` reads segments from UVA's `/assets/{id}/transcript`. It returns an empty list when there is no transcript (400) or no speech.
- `studio/plan.py`:
  - `Clip.sound` (default true);
  - `_cuts_in_speech()` warns when a clip with sound starts or ends more than 0.2 s inside a segment (`CUT_TOLERANCE`), quoting the segment's times and start of text. It is a warning, not an error.
- `studio/export.py`: a muted clip gets a gap on A1.
- `studio/mcp_server.py`:
  - the instructions and the `save_edit_plan` description tell the agent to cut at segment times and mute clips under a voice-over;
  - `get_episode` marks muted clips;
  - each tool call is logged as `tool=… chars=… error=… duration_ms=…`.
- `studio/cli.py`, `studio/config.py`: `studio mcp` logs to `server/data/logs/studio.log` (`STUDIO_LOG_FILE`), not to stderr.
- Tests: mid-speech warnings and their tolerance, muted clips (check and export), transcript client, the warning through MCP, the call log.
- `server/README.md`: the plan options, the log file, restarting servers in Antigravity.

**universal-video-analyzer**
- `mcp_server.py`: `_logged()` wraps every tool and logs `event=mcp.tool` with `tool`, `chars`, `error` and `duration_ms` to `logs/app.log`. The tool schemas are unchanged (`functools.wraps`).
- Test for the log; `README.md`: the log and the Antigravity note.

**Workspace**
- `docs/vision.md`: the phase 5 first-episode item ticked with the measurement.

## Contract changes (API, schemas)

- Studio edit plan: `clips[].sound` (optional, default true). `save_edit_plan` may return `Warning:` lines about cuts in speech.

## Behavior changes

- Saving a plan reads the transcripts of its clips from UVA, one request per asset.

## Verification

- Tests: UVA 426, studio 27.
- Codex's 018 plan, re-checked with the new code, warned about exactly the two cuts the user had heard as cut off. IMG_3957 at 3.55 s was inside 0.06–6.2 s, and IMG_9565 at 3.95 s inside 0.54–7.58 s.
- The user gave both agents, each in a new conversation, the brief: a 30–45 s Ukrainian teaser of the trip, covering the intro, order and cleanliness, the busiest station and the guest house, with sentences kept whole.

  | | Codex | Antigravity |
  |---|---|---|
  | Plan | 4 clips, 36.2 s, no problems or warnings | 4 clips, 41.6 s, no problems or warnings |
  | Clips | IMG_3957 0.1–6.2 and 6.2–10.7, IMG_9565 0.5–16.4, IMG_1516 0.5–10.2 | IMG_3957 36.9–42.3 and 0.1–10.7, IMG_9565 0.5–16.4, IMG_1516 0.5–10.2 |

  In Resolve both opened, sentences were whole and the teaser read coherently. The user notes the footage itself has no connecting story. Both plans also pass the new check.

- Token measurement (Codex, from the two call logs):

  | | Characters | ≈ tokens |
  |---|---|---|
  | Tool definitions, sent once per session (UVA 2709 + studio 4375) | 7084 | ~2000 |
  | 38 calls (1 overview, 13 searches, 1 list, 23 transcripts; 4 studio calls) | 5801 | ~1.7–2.5k |
  | **Our tools in total** | **~12,900** | **~4–4.5k** |

  The agent's own reasoning and answer are not included; neither agent showed its token use.

## Known issues and next steps

- **Antigravity keeps MCP servers running across conversations.** Its run used servers started at 21:50, before this iteration's code: no call log and no speech warnings. After updating the code, restart the servers in Antigravity's MCP settings. Its token use is therefore not measured. Codex starts servers per session.
- Codex read the transcript of every file: 17 of its 23 `get_transcript` calls returned "No speech in this range." `list_assets` could mark files with and without speech, saving those round trips, which also count against free tiers' request limits.
- The studio's tool definitions (4375 characters) are larger than UVA's, mostly from the nested plan schema; they could be trimmed.
- Whisper small misrecognizes some words ("Україну" for "Японію", "Кестхаус"); a larger model or a glossary would help the agent's choices.
- Phase 5 is complete. Still open from it: whether the free Resolve can be scripted.
- The branch chains (UVA `feature/ui-support` → … → 019, VPS 012 → … → 019) are not merged into `main`; the user will merge them now.
- Next per the vision: phase 6, understanding video (shots, keyframes, local visual descriptions, semantic search).
