# 109 — Summaries per occasion: one day in one place (phase 19, iteration 3)

- **Date:** 2026-12-28
- **Goal:** The agent reads a few lines per trip instead of one summary per file, so multi-file days are not described by their first scene only.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | iteration-109-occasions | 099 stack → 0e3b3c0 | 623 passed (was 615) |
| workspace | iteration-109-occasions | see `git log -1` | — |

`video-production-studio` is unchanged (nothing in the UI shows occasions yet).

## Why

Since 027 a file's summary is made from its shot descriptions, and with many
shots the model often covers only the first scene (IMG_1516: the room, not the
tatami room or the living room). A larger model does not fit in 8 GB. The user
remembers a trip as days and places, so the useful line is the day: eleven
files from 29 October in Kawasaki become one sentence.

## Changes by repository

### universal-video-analyzer

- `models/occasion.py` (new) and migration `0026_occasions`: `occasions`
  (id, day, place, files, summary, speech_summary, digest, updated_at), with
  an index on `day` and on `(day, place)`.
- `catalog/occasions.py` (new):
  - an occasion is the files' own date (the first day of `creation_time`, in
    the file's own time zone) and their place ("Kyoto, Japan"); a file
    without a date or a place groups under nothing;
  - `groups()` finds the files from that key, so a changed place or text
    moves a file to its occasion without a stored list; only files with a
    description or a speech summary count;
  - `build(refresh=False)` summarizes each changed occasion — what it shows
    from the files' descriptions, what is said from their speech summaries
    (two requests, as in 027), releases the vision model, and skips an
    occasion whose `digest` (its files and their texts) did not change; a day
    with one file keeps that file's own texts with no model call;
  - `list_occasions(project=…)` newest first, the file count over the
    project's files when a project is given.
- `vision/summary.py`: `occasion()` and `occasion_speech()` with their own
  prompts (at most 40 words for what the day shows, at most 30 for what is
  said).
- `catalog/schemas.py`: `OccasionItem`, `OccasionsReport`.
- `api/app.py`: `GET /api/v1/occasions` (`project`, `limit`).
- `cli/occasions.py` (new): `uva occasions list [--project] [--limit]` and
  `uva occasions build [--refresh]`, both with `--json`; `--json` prints what
  the agent needs. Registered in `uva --help` under Library.
- `mcp_server.py`: new tool `list_occasions(project, limit)` (one line per
  occasion, comments cut at 220 characters), and the instructions now say to
  read occasions first for a trip.
- `docs/openapi.json` and `docs/cli-reference.md` regenerated.
- Tests: `tests/test_occasions.py` (grouping by day and place, a day with one
  file needing no model call, one file without date or place, what is said
  summarized apart, unchanged occasions skipped, a changed file or a new file
  rebuilt, `--refresh`, the model released), `test_mcp.py` (the tool list and
  the lines, including the empty case), `test_api.py` (the endpoint).

## Contract changes

- New table `occasions` (migration `0026`): the dev library was migrated.
- New API endpoint `GET /api/v1/occasions`; new CLI command group
  `uva occasions`; new MCP tool `list_occasions`.

## Behavior changes

- Nothing existing changes; the new summaries are an extra layer above the
  files' own summaries. Building them is a separate step (`uva occasions
  build`), not part of the per-file pipeline: the occasion changes when any
  file of the day changes, so it is built on demand.

## Upgrade notes

Run `uva init-db` (migration 0026). Then `uva occasions build` once; it takes
about 30 s for seven occasions on the dev library (the model loads). Run it
again after a day's files get new summaries.

## Verification

- `python -m pytest -q`: 623 passed.
- Dev library (`data/dev/library.db`, migrated): `uva occasions build` made
  7 occasions in 27 s; a second run reported 0 built, 7 unchanged; a
  `llama-server` was left behind by neither run.
- `uva occasions list`, examples:
  - `2025-10-29, Kawasaki, Japan (11 files)`: "The day was about a journey
    from Tokyo International Airport to a modern urban area, covering scenes
    of an airport terminal, a restroom, and a high-rise building.";
  - `2025-10-29, Quan Phu Nhuan, Vietnam (3 files)`: the airport terminal and
    the two aircraft on the tarmac;
  - `2025-10-30, Tokyo, Japan (3 files)`: "…exploring a quiet urban street in
    Japan, featuring tall buildings, a cyclist, and a traditional Japanese
    building…".
- The idea to fix the per-file fault with a stronger prompt was measured and
  dropped: with "name the main places or rooms it shows, so the whole video
  is covered" the answers for IMG_1516 (7 shots), IMG_0475 (3) and IMG_9565
  (2) still covered the first scene, and two of the three grew filler
  sentences ("The woman is the main subject…"). `SEEN` stays as in 027.

## Known issues and next steps

- The per-file summary still often covers the first scene (027); the
  occasion line is the answer to it for trips of several files.
- Occasions are not shown in the studio UI yet; the Folders page or the
  library page could list them later.
- A day whose files carry no time at all becomes one "no date" occasion.
- Phase 19 continues with 110 (photos: EXIF date and place, found by search
  by meaning) and 111 (quieter warnings where the brief allows repeats).
