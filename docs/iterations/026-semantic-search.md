# 026 — Search by meaning: speech and shots, in any language (phase 6, iteration 7)

- **Date:** 2026-12-18
- **Goal:** Find moments by what they mean, not only by exact words: spoken lines by meaning, shots by what is seen. Ukrainian queries must find English descriptions and the other way round.

## Repositories
| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | iteration-026-semantic-search (from `iteration-025-best-take`) | 952e8ac → 244ae98 | 499 passed (was 491) |
| video-production-studio | iteration-026-semantic-search (from `iteration-025-best-take`) | 700111e → fce0f13 | UI 48 (was 45) |
| AI Video Studio (workspace) | main | a52e160 → this commit | — |

## Summary

Four signals rank the moments and are combined by reciprocal rank fusion:

| Signal | Searches | Model |
|---|---|---|
| meaning | Transcript lines | multilingual-e5-small |
| words | Transcript lines, word for word | SQLite FTS5 (as before) |
| picture | Shots' frames | multilingual CLIP text → CLIP B/32 image vectors |
| description | Shots' Qwen descriptions | multilingual-e5-small |

The signals have different scales (CLIP text–image cosines around 0.2–0.35, E5 around 0.8), so only their ranks are combined: score = Σ 1 / (10 + rank), with up to 50 candidates per signal. Each moment carries its reasons: the signals that rank it in their top 10, strongest first.

## Models

Both are int8 ONNX run with onnxruntime and Hugging Face `tokenizers`; no PyTorch. About 300 MB together (`data/models/text/download.sh`).
- **multilingual-e5-small** (Xenova ONNX): "query: " and "passage: " prefixes, mean pooling.
- **clip-ViT-B-32-multilingual-v1** (sentence-transformers): the `qint8_arm64` ONNX text model, plus its 768→512 Dense layer read from safetensors by a small reader. It maps text in 50+ languages into CLIP B/32's image space, so the shots' B/32 vectors (`search_embedding`) are compared directly.

`tokenizers` 1.0 changed its API; the dependency is pinned below 1.

## Thresholds

Without them every query returned something. From nine queries on the user's footage:

| Signal | Relevant | Unrelated | Minimum |
|---|---|---|---|
| E5, speech | 0.84–0.87 | up to 0.83 | 0.835 |
| E5, descriptions (English text, Ukrainian queries) | 0.81–0.84 | up to 0.78 | 0.80 |
| CLIP text–image | 0.26–0.33 | up to 0.25 | 0.255 |

Exact words always count. These are rough; they are constants in `catalog/semantic.py`.

## Changes by repository

**universal-video-analyzer**
- `vision/text.py`: `TextEncoder` (tokenize, ONNX, mean pooling, optional projection, normalize), cached per model; `passage_vectors()` for storing.
- `catalog/semantic.py`: `speech()`, `visuals()`, `search_moments()`, and `index()` to fill missing vectors.
- Migration `0015_search_vectors`:
  - `transcript_segments.vector`;
  - `shots.search_embedding` (CLIP B/32) and `shots.description_vector`.

  The segments column uses a plain `add_column`: batch mode would rebuild the table and drop the FTS triggers. A test checks that the triggers survive.
- Vectors are written when they are made: transcripts when saved, descriptions by the describe stage, picture vectors by the shots stage. The shots stage keeps description vectors for shots whose span did not change.
- API `GET /moments?q=&limit=` (`MomentResults`: speech and visual `Moment`s with reasons and keyframe URL).
- MCP tool `find_moments(query, limit=8)`; the agent's instructions say to prefer it for questions about content, and `search_clips` for exact words.
- `uva index`: fills missing vectors for an existing library.
- Tests with fake encoders (fusion, reasons, thresholds, words always counting, missing models), the trigger test, MCP text. README: search by meaning, models, thresholds, settings.

**video-production-studio**
- Search page: by meaning by default (`useMoments`). Shots as a grid with keyframe, file, time, description and "found by …"; spoken lines below, each linking to its time. "Exact words" switches to the old search, with "As a phrase" under it. The mode is in the URL (`mode=words`).

**Workspace**
- `docs/vision.md`: the embedding models and the vector index as chosen; the roadmap item ticked.

## Contract changes (API, schemas)

- `GET /moments`, `Moment`, `MomentResults`; migration 0015.
- MCP: `find_moments`.

## Verification

- Tests: UVA 499, UI 48; UI lint, typecheck and build.
- Dev library migrated to 0015; `uva index` and the shots stage filled the vectors (34 descriptions). On it:
  - "червоний міст" → IMG_3957 (the red bridge), by picture and description;
  - "вокзал з людьми" → IMG_9565; "нічне місто з літака" → IMG_0462/0463; "традиційна японська кімната" → IMG_1516; "аеропорт" → IMG_0472;
  - speech by meaning: "чистота" → "streets are very clean"; "скільки людей" → the line about 36 platforms;
  - "рецепт борщу" and "собака на пляжі" → nothing;
  - 10–20 ms per query once the models are loaded.

## Known issues and next steps

- The thresholds rest on nine queries; a small benchmark with known answers should replace them as the library grows.
- Every query compares all vectors with numpy. Fine for thousands of moments; a vector index (sqlite-vec) when it gets slow.
- Photos have no shots, so search by meaning does not find them yet (neither by picture nor by their description).
- **Found by the user after the iteration:** "міст" finds nothing while "червоний міст" finds the bridge. One Ukrainian word is ambiguous for the models: "міст" is also the genitive plural of "місто", so both CLIP and E5 rank the night city first ("багато міст" gives the same shots). Short Ukrainian queries against English descriptions score 0.77–0.80 for nearly every shot. Planned fix, deferred by the user: translate queries locally to English (Opus-MT uk→en) and search with both (`docs/vision.md`, phase 6).
- Next per the agreed order: locally generated summaries per asset and shot group.
