# 018 — Studio backend: episodes, edit plans, OTIO export (phase 5, iteration 3)

- **Date:** 2026-12-17
- **Goal:** An AI agent turns its clip choices into an edit plan that code checks, and exports a timeline the free DaVinci Resolve opens.

## Repositories
| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | iteration-018-studio-server (from `iteration-017-mcp`) | 05ab707 → be3918d | 425 passed |
| video-production-studio | iteration-018-studio-server (from `iteration-014-search`) | c440b45 → 9144da6 | UI 36 passed; server 20 passed (new) |
| AI Video Studio (workspace) | main | 749f7a9 → this commit | — |

## Summary

The user chose to keep the studio backend in the VPS repository (decision D7, option A, over moving it into UVA or a third repository). It is a Python package in `video-production-studio/server/`.

- Episodes are plain files.
- An edit plan lists the agent's decisions: clips in order, a voice-over, notes. It is checked against the library through UVA's HTTP API.
- The export writes OTIO the way Resolve accepted in 016 (D11).
- `studio mcp` gives the agent five tools.

While building the export, UVA turned out to report the *average* frame rate (28.2 for 120 fps slow motion), which would shift cut points. It now also reports the nominal one.

Both agents completed a teaser task end to end, and Resolve opened their timelines.

## Changes by repository

**universal-video-analyzer**
- `catalog/schemas.py`, `catalog/queries.py`: `AssetDetail.frame_rate`, the nominal rate as a fraction (`"30000/1001"`, `"120/1"`) from the stored `r_frame_rate`. `fps` stays the average. `docs/openapi.json` regenerated; the test fixture covers both.

**video-production-studio**
- `server/` (new): Python 3.12, its own `.venv` and `activate.sh` (the macOS workaround as in UVA).
- `studio/uva.py`: reads assets from UVA's HTTP API (`/assets/{id}` accepts ID prefixes).
  - Answers: 404 means "no asset"; a 400, such as an ambiguous prefix, passes UVA's message on.
  - If UVA is unreachable: "Ask the user to start `uva serve`".
- `studio/plan.py`: `EditPlan` with:
  - `clips` (asset, start, end, note) back to back on V1;
  - `voiceover` (asset, at, start, end) on A2.

  `check()` resolves ID prefixes and file names and reports every problem with its place:
  - unknown asset;
  - end after the source's end;
  - end before start;
  - audio in clips;
  - photo or silent video as voice-over;
  - overlapping voice-overs.

  It warns about offline drives and a voice-over that starts after the last clip. The `file` fields are filled on save and hidden from the agent's schema.
- `studio/export.py`:
  - OTIO with plain paths;
  - each source at its nominal rate (photos at the timeline rate);
  - cut points on whole frames;
  - camera sound on A1, or a gap under photos and silent clips;
  - voice-over on A2 with gaps;
  - notes as markers.
- `studio/episodes.py`: `<episodes_dir>/<id>/episode.json`, `plan.json` (only valid plans are saved), `exports/<id>-<time>.otio`. Episode IDs are slugs of the title plus 4 hex digits; IDs that point outside the folder are rejected.
- `studio/mcp_server.py`:
  - tools `create_episode`, `list_episodes`, `get_episode` (plan one line per clip), `save_edit_plan`, `export_timeline` (path plus how to import);
  - plan problems are returned as one `ToolError` listing them all;
  - quiet logs.
- `studio/cli.py`: `studio mcp`, `studio episodes`, `studio export <id>`.
- Tests: the plan check, the export (rates, whole frames, plain paths, sound under picture, voice-over gap, markers), the MCP tools through a real client, and the UVA client. `src/api/schema.d.ts` regenerated and the UI fixture given `frame_rate` (typecheck caught it).
- `README.md`, `CLAUDE.md`, `server/README.md`.

**Workspace**
- `docs/vision.md`: phase 5 VPS item ticked. `CLAUDE.md`: the studio backend and the dev library environment.

## Contract changes (API, schemas)

- UVA `AssetDetail.frame_rate: string | null` (new).
- New studio MCP tools and the edit plan JSON (see `server/README.md`).

## Behavior changes

None for existing commands.

## Verification

- UVA 425, studio server 20, UI 36 tests; UI lint, typecheck and build.
- `studio mcp` over stdio from another folder, as an agent starts it: an invalid plan was rejected with "clips[0]: end (30) is after the end of IMG_8608.MOV (4.00 s)". The 016 cases saved and exported. The export matched the 016 file Resolve had accepted (rates 30, 29.97, 120, 25; paths; tracks; markers), apart from whole-frame rounding.
- The user imported that export into Resolve: everything worked, including the marker names (open since 016).
- Both agents got the task "Tokyo teaser, 15 s: tokyo-walk where they talk about clean streets and the fish market, two other videos, hotel photo for 3 s, voice note over the start".
  - **Codex** built a 4-clip, 15 s plan with no problems reported, using IMG_3957 and IMG_9565, which have Ukrainian speech.
  - **Antigravity** did the same with IMG_8611 and IMG_8646.
  - Both exported timelines opened in Resolve.

## Known issues and next steps

Found in the agents' results:
- The voice note plays over the camera speech in tokyo-walk. The plan cannot yet turn off or lower a clip's own sound.
- Codex cut IMG_3957 in the middle of a sentence ("…перевернула наше уявлення про п…"). The plan check knows the transcript and could warn when a cut falls inside a spoken segment, and suggest the segment's boundary.

Other:
- The user's "Test Videos" do contain Ukrainian speech (IMG_3957, IMG_9565); 017 wrongly said they had none.
- Token use per task is still unmeasured.
- Next (019): the first real episode built by an agent from transcripts, with the two plan improvements above and token measurement.
