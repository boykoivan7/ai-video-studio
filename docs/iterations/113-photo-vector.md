# 113 — Photos in search: picture vector and ranking (phase 20, iteration 2)

- **Date:** 2026-12-30
- **Goal:** Photos in search by how they look, ranked with shots (open item from
  110: photos had only a description vector, no picture embedding).

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | iteration-113-photo-vector | b75eb34 → 185b3e3 | 631 passed (was 628) |
| video-production-studio | — (unchanged) | iteration-112-collection-lock | — |
| workspace | iteration-113-photo-vector | see `git log -1` | — |

No new model: the CLIP B/32 image model already installed for the shots'
search embeddings (`data/models/aesthetic/`) is used.

## Changes by repository

### universal-video-analyzer

- `models/asset.py` and migration `0028_photo_vector`: `assets.search_embedding`
  (CLIP B/32 image embedding, float16 bytes), the same space as the shots'
  `search_embedding` and the multilingual CLIP text encoder.
- `jobs/handlers.py`: the describe handler gives a photo its picture vector at
  once from its thumbnail, when CLIP B/32 is installed.
- `catalog/semantic.py`:
  - `index()` fills `search_embedding` for photos that lack it, from their
    thumbnail (`counts["pictures"]`); a photo without a thumbnail is skipped;
  - `visuals()` ranks photos by picture next to the shots (the `"picture"`
    signal), so a photo is a moment at 0:00 of itself in the same list; photos
    are loaded when they have either a picture vector or a description vector.
- `cli/index.py`: the message names photo pictures too.
- `README.md` and `docs/cli-reference.md`: search and index notes.
- Tests: `test_semantic.py` (a photo found by how it looks, ranked with a shot
  that looks alike; `index` adds a photo's picture vector from its thumbnail;
  counts include `pictures`), `test_describe.py` (the describe stage stores a
  photo's picture vector).

### video-production-studio

No change. The API shape is unchanged (`Moment` already allowed a photo
without a time range or keyframe).

## Contract changes

New column `assets.search_embedding` (migration `0028`). The API shape is
unchanged; `docs/openapi.json` is unchanged.

## Behavior changes

- After `uva init-db`, `uva index` fills the picture vectors of photos that
  have a thumbnail (their descriptions are not needed).
- Search by meaning now finds photos by how they look too: the result lists
  the reason `picture` next to `description`.

## Upgrade notes

`uva init-db` (migration 0028), then `uva index` for existing photos. New
and described photos get their vector in the describe stage when CLIP B/32
is installed.

## Verification

- `python -m pytest -q`: 631 passed (was 628). The run took 857 s because the
  machine was busy.
- Dev library (migrated to 0028): `uva index` added picture vectors for 4
  photos ("4 photo pictures"). Search then found `hotel-view.jpg` next to
  shots: "кольорова таблиця" returned it with the reason `picture` only;
  "тестова таблиця з кольорами" with `description` and `picture`.
- I did not run a whole describe pass over the user's photo library; `uva
  index` fills the picture vectors of already-described photos.

## Known issues and next steps

- The photo picture vector is made from the cached thumbnail (a photo has no
  shots), so it sees the whole photo, not a crop.
- `uva index` still requires the text models (E5) to run at all; the picture
  vectors need CLIP B/32.
- Phase 20 continues with 114 (translate Ukrainian queries to English before
  search by meaning).
