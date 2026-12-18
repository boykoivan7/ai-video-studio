# 025 — Best take among alternatives; alternatives by place (phase 6, iteration 6)

- **Date:** 2026-12-18
- **Goal:** For every shot, know whether a better take of the same view exists, and say why. Show it to the agent, in the UI and in plan checks.

## Repositories
| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | iteration-025-best-take (from `iteration-024-taste`) | 4733931 → 952e8ac | 491 passed (was 477) |
| video-production-studio | iteration-025-best-take (from `iteration-024-taste`) | fd61586 → 700111e | UI 45 (was 44); server 30 (was 29) |
| AI Video Studio (workspace) | main | c40fc74 → this commit | — |

## Summary

Each shot without speech is ranked among its alternatives: steadiness first, then sharpness, exposure and CLIP aesthetics. The user's comparisons, where they exist, weigh as much as all signals together. Shots carry "best of N", or "Nth of N" with the better take and the reasons. The agent sees it in `get_asset`, the asset page links to the better take, and the studio warns when a plan uses a worse one.

During the iteration the user pointed out that 15 minutes is too narrow: they may stay an hour or two at one place and film the same view at the start and the end. Alternatives now use the file's GPS location.

## Alternatives (final rule)

Two shots are alternatives when they are alike by CLIP (cosine ≥ 0.75) and come from one occasion:
- the same video; or
- filmed within 15 minutes, whatever the GPS says. Two clips 7 s apart measured 639 m apart by GPS, because a phone's first fix can be far off;
- the same place by GPS (within 200 m) the same day (within 12 h); or
- without a location on either, within two hours.

Speech excluded as before (D13).

## Changes by repository

**universal-video-analyzer**
- `catalog/takes.py`:
  - `score_takes()`: each signal ranks the alternatives 0–1 (best 1), weighted steadiness 0.4, sharpness 0.25, exposure (closeness to luma 118) 0.2, aesthetics 0.15;
  - with comparisons, the user's Bradley–Terry ranking adds as much weight again;
  - reasons are the signals where a shot beats the median ("steadier", "sharper", "better exposed", "prettier", "you preferred it");
  - `takes_for_asset()` looks only at the video and those filmed the same day, so it stays fast (3–12 ms per asset on the dev library).
- `catalog/taste.py`:
  - `Candidate.same_occasion()` (the rule above), `meters()` (great-circle distance);
  - `visual_shots(asset_ids=)` for a local search.
- `metadata/extractor.py`: reads `com.apple.quicktime.location.ISO6709` / `location` into `latitude` and `longitude` (migration `0014_asset_location`); shown in `AssetDetail`.
- API: `Shot.take` (`Take`: rank, of, best `TakeRef` with reasons, own reasons).
- MCP shot lines: `[best of 4]` or `[2nd of 4; better: IMG_0463.MOV 0:00.0–0:09.0, steadier, sharper]`.
- Tests: scoring (steadiness first, the user outweighing signals), takes for an asset, speech without a take, the place-and-time rule (same place two hours apart; another place; the next day; no GPS; GPS off by 600 m), distance, location parsing, MCP text. README: best take and locations.

**video-production-studio**
- `ShotStrip.tsx`: "best of N", or "Nth of N · better take" linking to the better take, with the file, time and reasons in the tooltip.
- `server/`:
  - `uva.get_better_takes()`;
  - `plan.check()` warns, for example "clips[0] is take 2 of 3 for this view; IMG_0463.MOV 0–9 s is better (steadier)."

**Workspace**
- `docs/vision.md`: D13 restated with the new rule; the best-take item ticked.

## Different views (after the user's check)

The user's next pair was the airport seen from outside at night against someone walking with a suitcase in the terminal. These are not alternatives, yet CLIP rated them 0.83, above true alternatives such as two phones filming the same view (0.77) and IMG_8685/8686 (0.82). They are also the same place by GPS.

Colour histograms and frame structure were measured on the known pairs:
- Structure fails with a moving camera.
- Colours would separate this pair (0.30 against 0.38–0.97 for true pairs), but they would also drop the user's own case: the same view hours apart under a different sky.

So the user decides instead. The Taste page has "↑ Different views":
- the result is stored as comparison value 2 (`taste.DIFFERENT`);
- the pair is never offered again and is not linked as alternatives in groups or in the best take;
- it does not count in rankings.

The marks are data to tune thresholds later.

## Contract changes (API, schemas)

- `Shot.take`; `AssetDetail.latitude`, `AssetDetail.longitude`; migration 0014.
- MCP shot lines and studio plan warnings mention takes.

## Verification

- Tests: UVA 489, UI 45, studio 30; UI lint, typecheck and build.
- Dev library:
  - with the user's comparisons from 024: IMG_0463 is best of the night take-off group, because the user preferred it and it is steadier and sharper;
  - IMG_0465's two shots rank last;
  - IMG_8611 is best over IMG_8610;
  - IMG_1516 shot 5 is best over shot 6.
- After migrating to 0014 and re-reading metadata, 13 of 22 videos have GPS. The groups are now:
  - the night take-off with the IMG_0475 parts (no GPS on IMG_0462, so within two hours);
  - IMG_1516;
  - IMG_8610/8611 (minutes apart; lost briefly to the GPS error, then restored by the 15-minute rule);
  - **new:** the evening IMG_8627, 8646, 8663 (21:49–23:27, the same place);
  - IMG_8685/8686.

## Known issues and next steps

- The weights rest on 8 decisions (024); `uva taste` should be re-run as comparisons grow, and the weights adjusted.
- Transitive grouping can join a broad group, for example the night take-off with the arrival at the airport, when the steps between them are each alike enough.
- Photos are not ranked yet (no shots); their EXIF GPS is not read.
- Thresholds for alternatives (CLIP 0.75, the occasion rules) should be re-checked against the user's "different views" marks once there are some.
- Next per the agreed order (026): semantic search over transcripts and shot descriptions, multilingual (Ukrainian queries), and image search with CLIP B/32 and its multilingual text model.
