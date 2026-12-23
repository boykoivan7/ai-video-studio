# 045 — Places (phase 9, iteration 3)

- **Date:** 2026-12-23
- **Goal:** Decision D16. Every file gets a place where GPS allows. Files without GPS get an approximate place from files filmed near them in time. The user can filter and search by place, sees the place on cards, can set a place by hand, and the agent sees it too.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | iteration-045-places (from `iteration-044-tags-selection`) | 855f126 → 9347d7b | 560 passed (was 553) |
| video-production-studio | iteration-045-places (from `iteration-044-tags-selection`) | 6ef9a1f → 9f99652 | UI 77 (was 75), server 64 (unchanged) |
| AI Video Studio (workspace) | iteration-045-places (from `iteration-044-tags-selection`) | f35aaf2 → this commit | — |

## Summary

**Library.**
- `reverse_geocoder` 1.5.1 was approved in D16. It brings `scipy` (98 MB installed) and its own GeoNames data of places with 1,000 people or more (7.5 MB).
- Loading the data takes 0.75 s per process. The first run ever took 12 s while the files were compiled and cached. Queries are instant.
- It runs in one process (`mode=1`) and prints nothing (`verbose=False`), because `uva mcp` talks over stdout.
- GeoNames gives only a country code. `places/countries.py` maps the codes to English names. It was generated from the public-domain `iso3166.tab` of the tz database, with common short names (United Kingdom, South Korea, Czechia and others). "Kiev" is renamed "Kyiv".

**Places in UVA.**
- Migration 0020 adds `assets.place_name`, `place_region`, `place_country` (indexed) and `place_source`, which is `gps`, `nearby` or `manual`.
- The metadata stage calls `places.locate` after it reads GPS:
  - A file with GPS is geocoded.
  - A file without GPS takes the place of the file with GPS filmed closest in time, within two hours (the same window as alternatives in D13). Such a place is marked `nearby` (approximate).
  - Files without GPS that were filmed within two hours of a new file are updated too. Candidates are found by the date prefix of `creation_time` (that day and the days on either side), then compared exactly.
- A place set by hand (`PATCH /assets` with `place`: "name", "name, country" or "name, region, country") wins over GPS. An empty value returns the file to its place from GPS or from its neighbours.
- When the user corrects the place of a file with GPS, its neighbours without GPS follow the correction. The tests found this question: before, the neighbours kept the geocoded name.
- Filtering and listing:
  - `/assets` and `/asset-ids` take `place`, which matches a place, region or country (ASCII letters in any case).
  - `q` also matches places.
  - `GET /places` returns places with file counts, sorted by country and then by count.
- `uva places locate [--again]` locates an existing library. `uva places list`, `uva list-assets --place` and `uva tags edit --place` work as their names say.

**Agent.**
- A `list_assets` line carries `@Kyoto, Japan`, or `@~Kyoto, Japan` when the place is approximate.
- `list_assets(place="Japan")` keeps the files filmed there, and `query` also matches places.
- `get_asset` adds a line such as "Place: Kawasaki, Kanagawa, Japan (approximate: a file with GPS filmed within two hours)."

**UI.**
- A card's details line starts with the place: "~Kyoto, Japan" when approximate.
- The asset page's Details show the place with its region and its source.
- A "Place" menu in Library's filters lists the countries ("All of Japan (16)") and the places in each, with file counts. It is kept in the URL (`?place=`).
- The bulk bar and the asset page have a place field with suggestions of known places. On the asset page the button reads "Back to GPS" when a place that was set by hand is cleared.

## Changes by repository

**universal-video-analyzer**
- `pyproject.toml`: `reverse_geocoder>=1.5`.
- `places/` (new): `geocode.py` (`lookup`) and `countries.py`.
- `catalog/places.py` (new): `locate`, `locate_all`, `parse`, `set_place`, `matching`, `list_places`.
- `models/asset.py` and migration `0020_places`.
- `jobs/handlers.py`: the metadata stage locates the file.
- `catalog/queries.py`: the `place` filter, places in `q`, and `place` on assets.
- `catalog/tags.py`: `edit_assets(place=)`.
- `catalog/schemas.py`: `AssetPlace`, `PlaceCount`, `PlacesReport`.
- `api/app.py`: `GET /places`, `place` on `/assets` and `/asset-ids`, and `place` in `PATCH /assets`.
- `cli/places.py` (new), `cli/tags.py` (`--place`), `main.py` (`list-assets --place`).
- `mcp_server.py`: `@place` in lines, `list_assets(place=)`, and the place in `get_asset`.
- Tests: `tests/test_places.py` (6 tests). The geocoding test uses the real data, so it needs no model download.
- README, `.env` unchanged, `docs/openapi.json`, `docs/cli-reference.md`.

**video-production-studio**
- `src/lib/place.ts` (new): `placeLabel` and `PLACE_SOURCES`.
- `api/queries.ts`: `usePlaces`, `place` in the filter and in edits.
- `AssetCard.tsx`, `AssetInfo.tsx`, `LibraryFilters.tsx` (`PlaceChoice`), `LibraryPage.tsx` (`?place=`), `BulkBar.tsx` (Set place) and `TagsAndNote.tsx` (the place field).
- Tests: a Library test (place on the card, the filter, setting the place of a selection) and an asset page test. The mock server answers `/places`.
- README.

## Verification

- UVA: `python -m pytest -q`, 560 passed.
- UI: lint, typecheck, 77 tests and the build pass.
- Dev library migrated to 0020 (with a backup). `uva places locate` took 1.6 s: 13 files geocoded, 7 approximate, 4 without a place (their capture time has no file with GPS within two hours, or they have no capture time).
- What the places look like on the dev library, in the order the files were filmed:

  | Place (region, country) | Files | Correct? |
  |---|---|---|
  | Quan Phu Nhuan (Ho Chi Minh City, Vietnam) | 3 | Roughly: the Tan Son Nhat airport lies in the neighbouring district |
  | Kawasaki (Kanagawa, Japan) | 11 (4 GPS, 7 approximate) | Roughly: Haneda airport (Ota, Tokyo) across the river |
  | Tokyo (Tokyo, Japan) | 4 | Yes |
  | Fujikawaguchiko (Yamanashi, Japan) | 1 | Yes |
  | Quan Hai (Ho Chi Minh City, Vietnam) | 1 | Yes |

  The approximate ones are right: the files without GPS between 15:25 and 22:43 UTC were filmed at the airport between two located files.
- MCP against the dev library:
  - `list_assets(place="Vietnam")` listed four files with `@Quan Phu Nhuan, Vietnam`.
  - `get_asset("IMG_8621.MOV")` printed the approximate place with its explanation.
- `uva serve` was restarted, and `GET /places` answers.
- The UI was checked by tests only, not by hand in the browser.

## Known issues and next steps

- The place is the nearest town of 1,000 people or more, not the district or the venue. Airports and city edges get a neighbour's name, and the region may be the neighbour's too (Haneda → Kawasaki, Kanagawa). The user can correct a place on the selection, and the neighbours without GPS follow. A finer data set, such as GeoNames' all-places dump, is a possible later step.
- Ho Chi Minh City's districts appear under their GeoNames names ("Quan Phu Nhuan"). The card shows the place and the country, not the city.
- Photos have no EXIF date or GPS yet (an open item), so they get no place.
- Matching a place in the filter ignores case only for ASCII letters.
- Approximate places use only the capture time. A long gap without GPS (a flight) can attach files to the wrong side if they lie within two hours of it.
- Next: 046, the project's real subfolders and saved filters (the last iteration of phase 9).
