# 024 — The user's taste: ratings, comparisons of alternatives, aesthetic models (phase 6, iteration 5)

- **Date:** 2026-12-18
- **Goal:** Learn which quality signals match what the user would choose, as the basis for the best take (025).

## Repositories
| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | iteration-024-taste (from `iteration-023-describe`) | ff338a5 → 4733931 | 477 passed (was 462) |
| video-production-studio | iteration-024-taste (from `iteration-023-describe`) | aae7cee → fd61586 | UI 44 passed (was 39) |
| AI Video Studio (workspace) | main | 074d559 → this commit | — |

## How the design changed with the user

1. **👍/👎 on keyframes.** The user pointed out that almost none of their takes are bad, so absolute ratings cannot tell shots apart. The buttons stayed, for clear favourites and rejects.
2. **Pairwise comparison** ("which would you use?") ranks good shots too (Bradley–Terry).
3. **Only alternatives, not any two shots.** Comparing a night aerial with a garden bridge says nothing about which take is better. Pairs are now shots that show the same thing:
   - from the same video, or filmed within 15 minutes (two phones were used, interleaved in time);
   - alike by CLIP L/14 embeddings, cosine ≥ 0.75. On the user's footage the same view measured 0.76–0.94 and different places 0.5–0.65.

   Rankings are per group of alternatives.
4. **No comparing conversations by looks.** In a conversation what is said decides, so shots with more than 30 % speech are not compared. Recorded as vision decision **D13**.
5. **Shots in motion, not stills.** A still can be blurred by movement while the shot looks fine. The user now compares the two shots playing in a loop. The keyframe is the sharpest second in the middle half of the shot. CLIP's aesthetic score is the median over up to four frames spread over the shot, and its embedding is their mean.

## Changes by repository

**universal-video-analyzer**
- `models/rating.py`, migrations `0011_ratings`, `0012_comparisons`:
  - `ratings` (asset, ms, ±1) and `comparisons` (two moments, result);
  - both kept by time, so they survive when shots are detected again;
  - 0011 was already applied to the dev library when comparisons were added, so they got their own migration instead of an edit.
- `catalog/queries.py`: shot `rating`; `list_shots` (library-wide, unrated in a fixed random order); `set_rating`.
- `catalog/taste.py`:
  - `visual_shots` (≤30 % speech, from transcript segments);
  - alternatives and `groups` (union–find);
  - `bradley_terry` (MM algorithm with a weak prior);
  - `next_pair` (an untried pair of alternatives, least compared first, then closest in strength);
  - `ranking` per group;
  - `record`;
  - `report`: how often each signal scores the chosen shot higher.
- API:
  - `PUT /assets/{id}/ratings`, `GET /shots`;
  - `GET /comparisons/next` (null when no alternatives are left), `POST /comparisons`, `GET /comparisons/ranking`;
  - compared shots carry `video_url` (the proxy).
- `vision/clip.py`:
  - CLIP image encoders as ONNX (`onnxruntime`, no PyTorch), images prepared with FFmpeg;
  - LAION's linear aesthetic heads read straight from their PyTorch `.pth` zip;
  - embeddings stored as float16 bytes.
- The shots stage:
  - keyframe from the sharpest second;
  - per shot, when the model is installed: `embedding` and `aesthetic` (migration `0013_shot_embeddings`, `UVA_AESTHETIC_MODEL`, default `l14`);
  - shots whose time span is unchanged keep their description when shots are detected again (that had wiped Qwen's descriptions).
- `uva taste`: the agreement table. `pyproject.toml`: `onnxruntime`. Tests for all of it; the test configuration points the model folders at missing paths.

**video-production-studio**
- `RateButtons` (👍/👎) under each shot on the asset page.
- **Taste** page (`/rate`):
  - two alternatives playing in a loop, with their group label;
  - "left / the same / right" buttons and ← ↓ → keys;
  - rankings per group.
- 👍/👎 grid at `/rate/shots`. Tests; types regenerated.

**Workspace**
- `docs/vision.md`: D13; phase 6 items for taste and best take (022).

## Model check (no user input)

Copies of the 20 keyframes from 021 were blurred, darkened, brightened and noised. The table counts how often the copy scored lower than the original:

| | CLIP B/32 + LAION | CLIP L/14 + LAION |
|---|---|---|
| Size (int8 ONNX) | 96 MB | 307 MB |
| Per frame | 0.09 s | 0.26 s |
| Blurred | 20/20 | 20/20 |
| Darkened | 13/20 | 16/20 |
| Brightened | 17/20 | 16/20 |
| Noised | 17/20 | 18/20 |

Agreement between the two on the originals: r = 0.66.

## The user's comparisons

On the dev library there were 5 groups of alternatives:
- the night take-off: IMG_0462, 0463, 0465, 0472;
- two parts of the IMG_0475 pan;
- two parts of an IMG_1516 room;
- IMG_8610/8611 and IMG_8685/8686, each the same minute on two phones.

The user compared 10 pairs, 8 of them with a winner. `uva taste`:

| Signal | Agrees |
|---|---|
| Steadiness (less shake) | 6 of 8 (75 %) |
| Aesthetic B/32 | 5 of 8 (62 %) |
| Sharpness | 4 of 8 (50 %) |
| Exposure | 4 of 8 (50 %) |
| Aesthetic L/14 | 3 of 8 (38 %) |

With 8 decisions none of this is statistically meaningful: 6 of 8 happens by chance about 14 % of the time. It is a direction, not a result. Steadiness looks most like the user's choices; L/14's aesthetic score does not, even though it caught slightly more damaged copies.

## Verification

- Tests: UVA 477, UI 44; UI lint, typecheck and build.
- Dev library migrated to 0013; shots and descriptions re-run. Shots took 7–9 s for the library, descriptions about 5 minutes. The five groups above were found.

## Known issues and next steps

- Too few alternatives in the dev library to learn taste. More comparisons will come from larger footage. Later, clips kept in exported episodes are an implicit choice.
- L/14 groups alternatives well (the similarity threshold is calibrated on it). Its aesthetic score did not match the user so far; B/32's did slightly better.
- Next (025): best take, combining steadiness first, sharpness, exposure and an aesthetic score with low weight, only between alternatives and not for speech (D13).
