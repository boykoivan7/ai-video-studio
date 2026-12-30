# 116 — A file's summary covers every scene (phase 20, iteration 5)

- **Date:** 2026-12-30
- **Goal:** A video's summary lists every scene, not only the first (open item
  from 027: with many shots the one-sentence summary covered only the first).

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | iteration-116-file-summary | 3a6327d → 4d45ab6 | 642 passed (was 640) |
| video-production-studio | — (unchanged) | iteration-112-collection-lock | — |
| workspace | iteration-116-file-summary | see `git log -1` | — |

## Why and what was tried

The 3B model covers only the first scene when one request holds many shot
descriptions; a stronger prompt did not help (109). Measured on IMG_1516
(7 shots), IMG_0475 (3) and IMG_3957 (3) with the real model:

| Approach | Result |
|---|---|
| One request over all shots (old `SEEN`) | IMG_1516: only the first room |
| Chunk summaries per part, then a combine request | IMG_1516: combine dropped the last parts; some parts copied the descriptions |
| One request per shot for "what is shown and what is said" | Copied the descriptions and the Ukrainian speech |
| **One short phrase per shot, in requests over four shots, joined in code** | Every shot covered, in order; phrases short and accurate |

Speech is not mixed into these requests: `speech_summary` (`said()`) already
covers the whole transcript, in parts for long ones, and the summary section
shows both lines.

## Changes by repository

### universal-video-analyzer

- `vision/summary.py`:
  - `SHOTS` prompt (new): for each shot, one short English phrase of at most
    12 words; `SHOTS_PER_REQUEST = 4`; `SAME_VIEW = 0.6`;
  - `_phrases()` asks for phrases over groups of up to four shots, strips the
    numbering and drops a phrase that repeats the previous one (shares at
    least 60% of the shorter phrase's words — another take of the same bridge
    or platform);
  - `seen()` keeps a single shot's description as it is; more shots become
    one phrase each, joined in order with "; then " and ending with a period.
  - `said()` and `occasion()` are unchanged.
- `README.md`: the summaries section describes the per-shot phrases.
- Tests: `tests/test_summary.py` (a phrase per shot in order with requests
  over four shots; repeated phrases about the same view kept once; existing
  tests updated to the new prompt).

### video-production-studio

No change. The summary fields and their meaning are the same.

## Contract changes

None. No API, MCP, CLI or database change.

## Behavior changes

- A multi-shot video's `description` (what it shows) is now a list of short
  phrases, one per distinct view, in order, instead of a single sentence that
  often covered only the first scene. `speech_summary` is unchanged.
- A video whose shots all show the same view gets one short phrase (for
  example IMG_3957: "Person on red bridge in park with greenery and
  buildings.").
- A summary takes one request per four shots plus one for speech (was one per
  file for short videos).

## Upgrade notes

No migration. To refresh existing summaries: `uva jobs queue summary --again`
(or `--asset ID`); the dev library's five multi-shot videos were refreshed.

## Verification

- `python -m pytest -q`: 642 passed (was 640).
- Real model, dev library (titles shortened here; full text in the library):
  - IMG_1516 (7 shots): "Woman gestures towards staircase and bulletin board;
    then person in white coat looks at wall with notes and pictures; then
    woman in light coat stands in room with wooden walls; then traditional
    Japanese room with tatami mats and wooden furniture; then living room
    with flat-screen TV, coffee table, and couch." — the wooden room, the
    tatami room and the living room are all named (old: only the first room);
  - IMG_0475 (3 shots): the "Tokyo Tokyo Welcome!" sign, then the airport
    terminal, then the busy terminal with flight board;
  - IMG_3957 (3 shots of the same bridge): "Person on red bridge in park with
    greenery and buildings." (one phrase);
  - IMG_9565 (2 shots of the same platform): "Woman on train platform talking
    to camera.";
  - IMG_0465 (2 airplane-window shots): "Nighttime view from airplane window,
    city lights and wing visible."
- The dev library's five multi-shot videos got the new summaries through the
  summary stage. One job (IMG_0475) failed once with a transient HTTP 500 from
  `llama-server` while the machine was busy; a retry completed. No
  `llama-server` was left running.

## Known issues and next steps

- Phrases may mention clothes ("black jacket") although the prompt does not
  ask for them; the model keeps them from the shot descriptions.
- Views that look alike in words collapse into one phrase, which is right for
  another take of one view but can merge two similar rooms.
- Phase 20 is closed (112–116). No next phase is agreed; the next candidate
  named by the user is local voice-over and music (left from phase 16).
