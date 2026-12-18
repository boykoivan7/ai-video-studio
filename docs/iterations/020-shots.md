# 020 — Shots, keyframes and quality (phase 6, iteration 1)

- **Date:** 2026-12-18
- **Goal:** Split every video into shots with a keyframe each, as the unit that phase 6's visual descriptions and search will work on. No new dependencies.

## Repositories
| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | iteration-020-shots (from `main`, 5c05c36) | 5c05c36 → 4eaa54a | 437 passed (was 426) |
| video-production-studio | iteration-020-shots (from `main`, 7d308cc) | 7d308cc → b2a504e | UI 37 passed (was 36) |
| AI Video Studio (workspace) | main | 07596f0 → this commit | — |

## Summary

UVA has a new pipeline stage, `shots`, after the proxy. FFmpeg scene detection on the cached proxy finds cuts; shots longer than 8 s are split into equal parts. Each shot gets a keyframe from its middle and blur and brightness measures of it. Existing videos are processed with the new `uva jobs queue shots`. The UI's asset page shows the shots instead of the filmstrip, and `get_asset` tells the agent how many there are.

The machine is an Apple M1 with 8 GB of memory, which shapes the model choices from 021 on.

## Measurements behind the design

- Scene scores on the user's footage: every phone clip is one take. The highest score in each was 0.02–0.08, so no cuts were found and detection took under 1 s for 44 s of proxy.
- A test clip of three different pieces joined: cuts at 3.0 s (score 0.65) and 6.0 s (0.52), exactly where expected. A threshold of 0.3 separates them clearly.

  So "shot = between cuts" would give a 44 s walk a single keyframe. Long takes are split into equal parts of at most 8 s, each marked `cut=false`.

- Quality on a keyframe (FFmpeg filters):

  | Keyframe | blurdetect (higher is blurrier) | YAVG (brightness, 0–255) |
  |---|---|---|
  | sharp | 4.2 | 107 |
  | after a Gaussian blur | 13.1 | 107 |
  | darkened | 3.9 | 29 |

## Changes by repository

**universal-video-analyzer**
- `models/shot.py`, migration `0008_shots`: table `shots` with asset, number, start/end ms, `cut`, keyframe path (relative to the cache), blur, brightness and source checksum.
- `media/shots.py`:
  - `detect_cuts()` runs FFmpeg `select='gt(scene,T)',showinfo` on the proxy, with progress and stop;
  - `plan_shots()` is a pure function: it ignores cuts that would leave a shot shorter than the minimum and splits long shots;
  - `make_keyframe()` writes a 480 px JPEG;
  - `frame_quality()` uses `blurdetect` and `signalstats`.
- `jobs/types.py`, `jobs/handlers.py`, `jobs/pipeline.py`: stage `shots` (video only, after the proxy). It reads only the cache, so it is not limited per drive. A new detection replaces the asset's old shots and keyframes.
- `jobs/pipeline.py`: `queue_stage()` queues metadata, proxy, audio or shots:
  - for assets that never had the stage;
  - or again for one asset.

  It skips assets where the stage is queued or running, and waits for an unfinished prerequisite.

  CLI: `uva jobs queue <stage> [--asset ID] [--dry-run]`.
- `config.py`: `UVA_SHOT_THRESHOLD` (0.3), `UVA_SHOT_MAX_SECONDS` (8), `UVA_SHOT_MIN_SECONDS` (0.5).
- `catalog/`, `api/app.py`:
  - `AssetDetail.shots` lists the current shots only; shots found before the file changed are left out;
  - `GET /assets/{id}/shots/{number}/keyframe` serves the keyframes.
- `mcp_server.py`: `get_asset` adds "Shots: N, M starting at a cut."
- Tests:
  - shot planning;
  - a real-FFmpeg test with two cuts;
  - API shots and keyframes, including an outdated shot;
  - `queue_stage` and the CLI command, and the MCP line;
  - updated pipeline, scanner and worker tests.

  `docs/openapi.json` and `docs/cli-reference.md` regenerated; README (shots, settings, `jobs queue`, roadmap item ticked).

**video-production-studio**
- `src/pages/asset/ShotStrip.tsx`: one keyframe per shot with its time range.
  - Clicking one seeks; the shot being played is marked and kept in view (the strip scrolls, not the page).
  - Rough hints: "dark" below brightness 40, "blurry" above blur 8.
  - A dot marks a part of the same take.

  It replaces the filmstrip when shots exist.
- `src/api/schema.d.ts` regenerated; the fixture and a test cover shots, seeking and the current shot. README updated.

**Workspace**
- `docs/vision.md`: shot detection ticked; FFmpeg recorded as the chosen detector.

## Contract changes (API, schemas)

- `AssetDetail.shots: Shot[]` (number, start_ms, end_ms, cut, keyframe_url, blur, brightness) and `GET /assets/{id}/shots/{number}/keyframe`.
- New job type `shots`. Database migration 0008 (`uva init-db`).

## Behavior changes

- New videos get a `shots` job after their proxy.

## Verification

- UVA 437 tests, UI 37, UI lint, typecheck and build.
- Dev library:
  - migrated to 0008 (backup made);
  - `uva jobs queue shots` queued 22 videos;
  - the worker finished all of them in **7 s**.

  Results:
  - Long takes were split: IMG_3957 (44 s) into 6, IMG_1516 (32 s) into 5, IMG_9565 (28 s) into 4.
  - No real cuts, as expected.
  - Brightness singled out the night clips: IMG_0462 and IMG_0463 measure 8–11, IMG_0465 17–34. The other clips measure 95–130.
  - Blur ranged 3.8–8.6.

## Known issues and next steps

- Long takes are split at equal times, not where the camera turns to something new; descriptions in 022 will show whether that matters.
- Hint thresholds (dark < 40, blurry > 8) are rough; there is no shake measure yet.
- Keyframes and shots are deleted only when the stage runs again; removing an asset leaves them (as with other cache files).
- Next: 021 — benchmark small vision-language models on this M1 with 8 GB, on keyframes from the user's footage.
