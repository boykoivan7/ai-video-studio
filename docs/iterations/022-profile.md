# 022 — Technical profile per second; shots split where the view changes (phase 6, iteration 3)

- **Date:** 2026-12-18
- **Goal:** Know, second by second, where the camera is steady, moving or shaking, how sharp, bright and loud each moment is, and split long takes where the camera turns to something new. This is the base for choosing the best take.

## Repositories
| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | iteration-022-profile (from `iteration-020-shots`) | 4eaa54a → 19b74cd | 449 passed (was 437) |
| video-production-studio | iteration-022-profile (from `iteration-020-shots`) | b2a504e → d52e96f | UI 38 passed (was 37); server 29 (was 27) |
| AI Video Studio (workspace) | main | 50024c7 → this commit | — |

## Summary

The `shots` stage now also decodes the proxy once at 10 frames per second, 320×180 grey, and measures a profile per second:
- camera movement and direction;
- shake;
- sharpness and brightness;
- loudness from the proxy's sound.

A take is split where the camera has moved a frame's width or the picture clearly changed, instead of every 8 s. Each shot gets its motion, shake, sharpness and loudness.

The profile is served by the API, shown as a bar under the player and listed per shot for the agent. The studio warns when a clip in a plan includes shaky seconds.

The new dependency is `numpy`.

## How movement and shake are measured

Phase correlation between consecutive frames, halved to 160×90 and refined to sub-pixel, gives the shift of the picture. The shift smoothed over 0.5 s is camera movement; the jitter around it is shake. Both are in % of the frame width, so they do not depend on the proxy size.

Checked before building, on clips with known motion:

| Clip | Movement | Shake |
|---|---|---|
| Smooth pan left→right | 1.6 | 0.3 |
| Smooth tilt top→bottom | 0.9 | 0.1 |
| The same pan with random shake | 1.8 | 2.2–2.7 |
| Steady shot shaken at 4–7 s | 0.4 | 2.1, only at 4–7 s |

These figures are in pixels per 0.1 s at 160 px, from the prototype; the product uses %.

So a steady pan is not shake: shake starts at 0.6 % of the frame width.

FFmpeg's `deshake` motion log was tried first and returned only zeros on the user's footage. `vidstab` is not in this FFmpeg build.

## Changes by repository

**universal-video-analyzer**
- `media/profile.py`:
  - `analyze(proxy, cuts)` returns a `Profile` with per-second movement, direction, shake, sharpness (variance of the Laplacian), brightness, loudness (dBFS, from the proxy's audio decoded at 16 kHz), clipped samples, and view changes;
  - `label()` gives static, shaky, pan-left/right or tilt-up/down.
- View changes:
  - a new view is where the camera moved a frame's width or the picture differs by 22 % from the start of the current shot;
  - restart at every cut, at most once per 3 s, never within 3 s of the end;
  - thresholds chosen on the user's footage, comparing four settings.
- `media/shots.py`: `plan_shots(..., view_changes=)`:
  - view changes split a take without counting as cuts;
  - a real cut wins over a nearby view change;
  - `UVA_SHOT_MAX_SECONDS` default 8 → 15.
- `jobs/handlers.py`: the shots stage runs the profile, splits with it, writes `profile.json` (derivative role `profile`) and fills the per-shot summary. When at least one second shakes, "shaky" wins over the most common motion.
- `models/shot.py`, migration `0009_shot_profile`: shots get `motion`, `shake`, `sharpness` and `loudness`.
- API: these fields on `AssetDetail.shots`; `GET /assets/{id}/profile` (one value per second).
- MCP `get_asset`: one line per shot, for example `0:33.7–1:07.4 cut shaky 1.2 dark silent`.
- `uva jobs queue <stage> --again`: run a stage again for every asset, after an upgrade.
- `pyproject.toml`: `numpy>=2`.
- Tests:
  - generated clips for each pan direction, shake at a known time, a steady pan not being shake, loudness and silence;
  - view changes for a long pan and a steady take, none near the end;
  - plan splitting with view changes and cut precedence;
  - the profile endpoint, MCP shot lines and `--again`.

**video-production-studio**
- `src/pages/asset/ProfileBar.tsx`: under the player, one cell per second:
  - grey steady, blue moving, red shaky;
  - dark seconds faded;
  - a tooltip with direction and "silent";
  - click to seek, the current second outlined.
- `ShotStrip.tsx`: "shaky" hint and a direction arrow on shots.
- `src/api/queries.ts`: `useProfile`, which treats a 404 as "no profile yet".
- `server/`:
  - `studio/uva.py` `get_shaky_seconds()` reads the profile;
  - `plan.check()` warns, for example "clips[0] shakes at 1–2 s of IMG_8608.MOV; trim it or choose a steadier part."
- Tests for the bar, the shot arrows and the plan warning; API types regenerated.

**Workspace**
- `docs/vision.md`: the quality candidates line, the phase 6 items agreed with the user (aesthetic score with the user's ratings; best take), and the shot detection line.

## Contract changes (API, schemas)

- `Shot.motion`, `shake`, `sharpness`, `loudness` (new); `GET /assets/{id}/profile` (new). Migration 0009.
- MCP `get_asset` lists shots instead of counting them.
- Studio plan warnings: shaky parts.

## Behavior changes

- Shots of existing videos change after `uva jobs queue shots --again`: long takes are split at view changes instead of every 8 s.

## Verification

- Tests: UVA 449, UI 38, studio 29; UI lint, typecheck and build.
- Dev library migrated to 0009; `uva jobs queue shots --again` re-ran 22 videos in about 9 s. Examples:
  - IMG_1516: 0–8 static | 8–16 static | 16–19 pan right | then pan left in 3 s parts to 32 s.
  - IMG_0475: pan right | pan right | pan left.
  - IMG_3957 and IMG_9565: steady, split only by the 15 s limit.
  - IMG_8608 and IMG_8610: shaky.

  The first run left 1 s shots at the end of two videos; fixed (no view change within 3 s of the end) and re-run, with no short shots left.
- Live studio check: a plan with IMG_8608 0–3.9 s warned "shakes at 1–2 s". Its profile shows shake 1.82 there, against a threshold of 0.6.

## Known issues and next steps

- Zoom is not measured (only shifts); a whip pan faster than half a frame per 0.1 s cannot be measured and shows as erratic.
- When the camera moves with the subject (gimbal or stabilised phone following a person), the background barely shifts and the shot reads as steady. That is often right for editing, but it is not "the camera stands".
- Wind noise is not detected; loudness and clipping only.
- Sharpness is relative (compare within a video), and thresholds for "dark" (40) and "blurry" (8) are still rough.
- Next (023): shot descriptions and tags from Qwen2.5-VL (D12), on the new shots.
