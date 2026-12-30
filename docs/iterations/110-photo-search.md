# 110 — Photos keep their date and place, and are found by meaning (phase 19, iteration 4)

- **Date:** 2026-12-28
- **Goal:** Close the two photo gaps from phase 6: no EXIF date or place, and no photos in search by meaning.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | iteration-110-photo-search | b75eb34 → (see `git log -1`) | 628 passed (was 623) |
| video-production-studio | iteration-110-photo-search | 7dd48f2 | UI 168 passed (was 167) |
| workspace | iteration-110-photo-search | see `git log -1` | — |

## Why

Photos had no date and no place in the library, because ffprobe reads no EXIF
from a photo (`format_tags` holds only the container tags). Search by meaning
used only shot vectors, and a photo has no shots, so its description was never
searched. Occasion summaries (109) need the date, and search needs the vector.

## Changes by repository

### universal-video-analyzer

- `config.py`: `exiftool_path` (`UVA_EXIFTOOL_PATH`, default `exiftool`).
- `metadata/extractor.py`: for photos only, `_exif()` reads `DateTimeOriginal`,
  `OffsetTimeOriginal` and `GPSLatitude`/`GPSLongitude` with ExifTool
  (`-j -n`). The date becomes `creation_time` (`2025-07-25T15:30:14+02:00`,
  the offset when the file has one), and the location fills
  `latitude`/`longitude` unless the container had one. A missing ExifTool, a
  failed call, an empty date or a coordinate off the earth is not an error:
  the fields stay empty. Videos never call ExifTool.
- `models/asset.py` and migration `0027_photo_search`: `assets.description_vector`
  (E5 of a photo's description).
- `jobs/handlers.py`: the describe handler gives a photo its vector at once
  (as it already did for shots).
- `catalog/semantic.py`:
  - `index()` also fills `description_vector` for photos with a description
    (`counts["photos"]`);
  - `visuals()` searches photos by their description next to the shots, and
    returns each photo as a moment at 0:00 of itself (`start_ms` 0,
    `end_ms` 0, no keyframe), so `find_moments` and `GET /moments` include
    photos.
- `cli/index.py`: the message names photo descriptions too.
- `mcp_server.py`: a moment without a time range (a photo) prints without
  "0:00.0–0:00.0".
- `README.md`: ExifTool in Requirements (optional) and in the settings table.
- `docs/cli-reference.md` regenerated.
- Tests: `test_extractor.py` (EXIF date and place, an empty or wrong EXIF, a
  missing ExifTool, videos never calling it), `test_semantic.py` (a photo
  found by its description, as a moment at 0:00; the index counts photos).

### video-production-studio

- UI `src/pages/search/MomentResults.tsx`: a moment with no time range shows
  no "0:00.0–0:00.0" (a photo), and the section is called "Shots and photos".
- Test: a photo result without an image and without a range.

## Contract changes

- New column `assets.description_vector` (migration `0027`); the API shape is
  unchanged (`Moment` already allowed `start_ms` 0 and a null `keyframe_url`).

## Behavior changes

- After `uva init-db`, reading a photo's metadata again fills its date and
  place: `uva jobs queue metadata --again`, then `uva places locate`.
- Photos appear in search by meaning once indexed (`uva index`, or at once
  when the describe stage runs with the text models installed).

## Upgrade notes

`uva init-db` (migration 0027), then `uva jobs queue metadata --again` for
photos (their EXIF date and place), `uva places locate`, and `uva index`.

## Verification

- `python -m pytest -q`: 628 passed. UI: lint, typecheck, 168 tests and the
  build pass.
- Real photo with EXIF (`IMG_1493.JPG`, 5712×4284): `extract_metadata(…,
  "image")` gives `creation_time 2024-11-06T19:09:42+02:00`, latitude
  49.7905, longitude 24.0108 next to the technical fields.
- Dev library (migrated to 0027): `uva index` filled the one photo with a
  description (`hotel-view.jpg`, a colour test pattern). Search by meaning
  then found it: "тестова таблиця з кольорами" and "color test chart" return
  `hotel-view.jpg` with the reason `description`, no time range. The other
  three photos of the dev library have no description yet, so nothing to
  index (and the two JPEGs there carry no EXIF at all).
- I did not run a whole metadata pass over the user's photo library; the user
  should do it when convenient.

## Known issues and next steps

- ExifTool is an extra tool; without it photos keep no date or place (no
  error, no date). On this machine it is installed (`13.66`).
- Photos still have no ranking and no picture embedding (only their
  description is searched); a CLIP photo vector would allow "looks like"
  search for photos too.
- Phase 19 continues with 111 (quieter warnings where the brief allows
  repeats).
