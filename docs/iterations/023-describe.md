# 023 — Shot and photo descriptions by the local vision model (phase 6, iteration 4)

- **Date:** 2026-12-18
- **Goal:** Every shot and photo gets a short description and tags from Qwen2.5-VL 3B (D12), as part of processing, without overloading the 8 GB machine.

## Repositories
| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | iteration-023-describe (from `iteration-022-profile`) | 19b74cd → ff338a5 | 462 passed (was 449) |
| video-production-studio | iteration-023-describe (from `iteration-022-profile`) | d52e96f → aae7cee | UI 39 passed (was 38) |
| AI Video Studio (workspace) | main | ab54896 → this commit | — |

## Summary

A new `describe` stage runs after shots (video) or thumbnails (photo). It sends each keyframe or photo to Qwen2.5-VL in llama.cpp's `llama-server` and stores a description and tags. One server serves consecutive jobs and stops when idle; heavy jobs (transcription, describe) now never run at the same time. The asset page shows descriptions under the shots. The agent reads them in `get_asset` and is told, once per session, that they are machine-made.

On the dev library, 34 shots and one photo were described in 4.5 minutes, about 7.7 s per keyframe (13 s in the 021 benchmark under swap). They were accurate and had no invented places or brands.

## Changes by repository

**universal-video-analyzer**
- `vision/server.py`: `VisionServer` manages a `llama-server` process.
  - Startup: it checks the model files, picks a free port and waits for `/health`.
  - It sends chat requests with the image as base64.
  - `release()` stops it after `UVA_VISION_IDLE_SECONDS` (15) unless another job asks; `stop()` stops it at once.
  - Missing files, a missing `llama-server` or a crash raise `VisionUnavailable` with a message.
  - One `vision_server` per process.
- `vision/describe.py`:
  - the prompt from 021, also forbidding company and brand names;
  - `parse()` splits the description from the tags, which come on their own line or at the end of the last sentence, deduplicated, lower case, at most 8.
- `jobs/types.py`, `jobs/handlers.py`, `jobs/pipeline.py`:
  - stage `describe` (video: every current shot's keyframe; photo: the thumbnail), with progress and stop;
  - added to new assets when `UVA_VISION_ENABLED` and the model files exist;
  - queueable with `uva jobs queue describe`, which waits for shots or thumbnails by kind;
  - transcription stops the vision server first.
- `EXCLUSIVE_TYPES` = {transcription, describe}: the worker runs at most one of them at a time (previously one transcription, regardless of other heavy work).
- `models/shot.py`, `models/asset.py`, migration `0010_descriptions`: `description` and `tags` (JSON) on shots and on assets (photos).
- Settings:
  - `UVA_VISION_ENABLED`;
  - `UVA_VISION_MODEL_PATH`, `UVA_VISION_MMPROJ_PATH`;
  - `UVA_LLAMA_SERVER_PATH`;
  - `UVA_VISION_MAX_TOKENS`, `UVA_VISION_TIMEOUT`, `UVA_VISION_IDLE_SECONDS`.
- API: `Shot.description`, `Shot.tags`, `AssetDetail.description`, `AssetDetail.tags`.
- MCP:
  - shot lines end with "— description";
  - photos get "Looks like: …";
  - the server instructions say descriptions are machine-made and names in them unreliable.
- Tests:
  - answer parsing (including tags on the same line);
  - the server with a fake `llama-server` (start, answer, idle stop, reuse, missing model, missing binary);
  - the stage for shots and photos with a fake model, a video without shots;
  - the pipeline adding describe only with the model installed;
  - heavy jobs never overlapping;
  - MCP lines.

  `tests/conftest.py` points the model paths at missing files so tests do not depend on installed models. README, CLAUDE.md, `docs/openapi.json`, `docs/cli-reference.md`.

**video-production-studio**
- `ShotStrip.tsx`: each keyframe shows its description (three lines); the tooltip has the full text and the tags.
- `AssetInfo.tsx`: "Looks like" and "Tags" for photos. Types regenerated, test for shot descriptions.

**Workspace**
- `docs/vision.md`: the descriptions item ticked.

## Contract changes (API, schemas)

- New fields above; new job type `describe`; migration 0010.
- MCP `get_asset` output is longer: one description per shot.

## Behavior changes

- Transcription and describe jobs wait for each other instead of running in parallel.

## Verification

- Tests: UVA 462, UI 39; UI lint, typecheck and build.
- Dev library migrated to 0010; `uva jobs queue describe` queued 23 jobs.
  - The run took 269 s for 34 keyframes and one image, about 7.7 s each.
  - Afterwards no `llama-server` was left running (idle stop).
- Samples:
  - IMG_9565: "a woman standing on a train platform … holding a suitcase … yellow safety line … escalators";
  - IMG_1516: wooden staircase, notice board with heart-shaped notes, tatami room, sliding doors;
  - IMG_0462: night aerial view of a coastal city;
  - the generated test "photo": "a colorful test pattern".
- One answer had "Tags:" at the end of a sentence, so the tags stayed in the text. The parser was fixed and the video re-described with `uva jobs queue describe --asset`; all shots then had tags.

## Known issues and next steps

- Descriptions are often 3–4 sentences despite asking for 1–2, so `get_asset` grows by about 60–90 tokens per shot. Shorter shot lines for the agent (the first sentence, with tags) would save tokens.
- Descriptions are English; Ukrainian search will come with multilingual embeddings.
- There are no per-asset summaries yet; the shot descriptions and the transcript serve for now.
- Next per the agreed order (024): aesthetic score on CLIP and the user's 👍/👎 ratings of keyframes, to learn which signals match the user's taste. Then best take (025) and semantic search (026).
