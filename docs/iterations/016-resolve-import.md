# 016 — Timeline format for the free DaVinci Resolve (phase 5, iteration 1)

- **Date:** 2026-12-17
- **Goal:** Find a timeline file format the free Resolve imports completely, before building the export (vision phase 5, open question "OTIO or FCPXML").

## Repositories
| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| AI Video Studio (workspace) | main | 3b58dd8 → this commit | — (experiment) |

No product code changed.

## Summary

The experiment generated one test timeline with OpenTimelineIO and wrote it as native OTIO, FCPXML and FCP7 XML. The user imported the files into DaVinci Resolve 21.2.2 (free). **Native OTIO with plain file paths imported completely**; the other variants failed in different ways. Decision D11: phase 5 exports OTIO with plain paths.

## Changes by repository

**Workspace**
- `experiments/016-resolve-import/`:
  - `make_timelines.py` writes the full timeline (OTIO, with `file://` URLs and with plain paths) and a "compat" subset in all three formats.
  - `media/` holds generated test clips: an on-screen seconds counter, a vertical clip with a Cyrillic name, a still and a voice note.
  - `README.md` gives the cases, the checklist and the results.
  - `env.sh` sets up an isolated venv with the same macOS workaround as UVA.
- `docs/vision.md`:
  - D11 added;
  - the Timeline export contract updated;
  - the phase 5 checkbox for the format ticked;
  - the open question replaced by "is the free Resolve's scripting usable".

## Test timeline (30 fps)

| Clip | Source | Tests |
|---|---|---|
| A | iPhone `IMG_0465.MOV` 2–6 s | 30 fps, variable frame rate, space in path |
| B | `IMG_8608.MOV` 0.5–3 s | 29.97 fps, rotated 180° |
| C | `IMG_0462.MOV` 1–4 s | 120 fps |
| D | `tokyo-walk.mp4` 1–4 s | 25 fps 1280×720; counter shows the in-point |
| E | `вертикальне відео.mp4` 2–5 s | vertical, Cyrillic file name |
| F | `hotel-view.jpg` | still image, 3 s |
| VO | `voice-note.m4a` at 0:02 on A2 | audio-only file, second audio track |

The video clips' own audio sits under them on A1. A marker sits at 0:00.

## Results

| File | Result |
|---|---|
| `uva-016-full-plain-paths.otio` | ✅ Everything found. Order, lengths and in-points correct; B upright; C plays at real-time speed (120 fps in a 30 fps timeline); E letterboxed; F present; camera audio audible; voice-over on its own track from 0:02. |
| `uva-016-full.otio`, `uva-016-compat.otio` (`file://` URLs) | ⚠️ Imports, but Resolve finds no media: it does not resolve `file://` URLs in OTIO. |
| `uva-016-compat.xml` (FCP7 XML) | ⚠️ Imports, media found, video correct; audio tracks present but silent. The `otio-fcp-adapter` writes audio clip items without `<sourcetrack>`, and two of them empty. |
| `uva-016-compat.fcpxml` | ❌ "Unable to find inherited value for key "library". Line 4." The `otio-fcpx-xml-adapter` writes no `<library>`/`<event>` wrapper. |

Adapter limits found while writing:
- the FCPXML adapter fails on 29.97 and 120 fps sources (`frameDuration` parsing);
- the FCP7 XML adapter fails on 120 fps ("SMPTE timecode does not support this rate").

Typical iPhone footage therefore rules both out.

## Contract changes (API, schemas)

- Vision contract "Timeline export": OTIO with plain file paths (D11).

## Verification

- Manual import in DaVinci Resolve 21.2.2 (free) on this machine, checked by the user against the checklist in the experiment's README.
- Not confirmed: whether the marker at 0:00 kept its name. Check it when the export is built (018).

## Known issues and next steps

- The export in 018 builds OTIO with the core `opentimelineio` library only (no adapters) and writes plain paths. It must keep each source's own rate (29.97, 120, VFR) as the test did.
- 120 fps footage plays at real-time speed; slow motion would be an explicit speed change in the edit plan later.
- Timelines reference original paths, so the drive must be connected in Resolve (vision section 6).
- Next: 017 — UVA MCP server (`uva mcp`) and connecting it to Codex and Antigravity.
