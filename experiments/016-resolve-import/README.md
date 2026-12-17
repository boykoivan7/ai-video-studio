# 016 — Which timeline format does the free DaVinci Resolve import?

`make_timelines.py` builds one test timeline with OpenTimelineIO and writes it in three formats. Phase 5's export uses the format that imports best. Results go into `docs/iterations/016-resolve-import.md`.

## Generate

```bash
cd experiments/016-resolve-import
source env.sh            # isolated venv; same macOS workaround as UVA
python make_timelines.py # writes out/
```

The first time, create the venv: `python3.12 -m venv --without-pip .venv && source env.sh && python -m ensurepip && python -m pip install opentimelineio otio-fcpx-xml-adapter otio-fcp-adapter`.

## Files in `out/`

| File | Content |
|---|---|
| `uva-016-full.otio` | All cases A–F and VO, `file://` URLs |
| `uva-016-full-plain-paths.otio` | The same with plain paths |
| `uva-016-compat.otio` / `.fcpxml` / `.xml` | Cases A, D, E, F and VO, the subset every adapter can write |

The FCPXML adapter cannot write 29.97 or 120 fps sources, and the FCP7 XML adapter cannot write 120 fps. These are limits of the OTIO adapters, not of Resolve.

## Cases (full timeline, 30 fps)

| Clip | Timeline | Source | Tests |
|---|---|---|---|
| A | 0:00–0:04 | `Test Videos/IMG_0465.MOV` 2–6 s | iPhone 30 fps, variable frame rate, space in path |
| B | 0:04–0:06.5 | `IMG_8608.MOV` 0.5–3 s | 29.97 fps, rotated 180° |
| C | 0:06.5–0:09.5 | `IMG_0462.MOV` 1–4 s | 120 fps slow motion |
| D | 0:09.5–0:12.5 | `media/tokyo-walk.mp4` 1–4 s | 25 fps 1280×720; the on-screen counter shows 1 at the cut |
| E | 0:12.5–0:15.5 | `media/вертикальне відео.mp4` 2–5 s | vertical 1080×1920, Cyrillic file name; counter shows 2 |
| F | 0:15.5–0:18.5 | `media/hotel-view.jpg` | still image, 3 s |
| VO | 0:02–0:05.5, track A2 | `media/voice-note.m4a` | audio-only file on its own track |

Video clips have their camera audio under them on A1. A green marker "Intro: city walk" sits at 0:00.

In the compat timeline the clips are A, D, E, F back to back (0:00, 0:04, 0:07, 0:10, ending 0:13), with VO at 0:02.

## Checking in Resolve

New project (1920×1080, 30 fps), then **File → Import → Timeline…** for each file. Accept "automatically import source clips into media pool" if asked.

For each file, note:
1. Does it import, and are there errors or warnings?
2. Are any clips offline (red)?
3. Order and lengths as in the table?
4. Source in-points: D starts at counter 1, E at counter 2.
5. B upright or upside down? C in slow motion or at normal speed?
6. Vertical E: letterboxed or cropped?
7. Still F present for 3 s?
8. VO on its own audio track at 0:02; camera audio under the clips?
9. Marker present at 0:00, with its name?

## Results (2026-12-17, DaVinci Resolve 21.2.2, free)

| File | Result |
|---|---|
| `uva-016-full-plain-paths.otio` | **Works.** All clips found; order, lengths and in-points correct (D from counter 1, E from 2); B upright; C at normal speed (120 fps plays in real time in a 30 fps timeline); vertical E letterboxed; still F present; camera audio audible; voice-over on its own track from 0:02. |
| `uva-016-full.otio`, `uva-016-compat.otio` | Imports, but Resolve finds none of the media: it does not resolve `file://` URLs in OTIO. |
| `uva-016-compat.xml` (FCP7 XML) | Imports, media found (`file://` works here), video correct; audio tracks present but silent: the adapter writes audio clip items without `<sourcetrack>`, and D's and E's audio items are empty. |
| `uva-016-compat.fcpxml` | Fails: "Unable to find inherited value for key "library". Line 4." The adapter writes no `<library>`/`<event>` wrapper. |

Decision: D11 in `docs/vision.md` — export native OTIO with plain paths.
