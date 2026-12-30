# 114 — Translate Ukrainian search queries to English (phase 20, iteration 3)

- **Date:** 2026-12-30
- **Goal:** Search by meaning with a Ukrainian query and its English translation,
  which fixes cases like "міст" (bridge) reading as "міста" (cities)
  (open item from 026).

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | iteration-114-query-translation | 185b3e3 → b4d7742 | 637 passed (was 631) |
| video-production-studio | — (unchanged) | iteration-112-collection-lock | — |
| workspace | iteration-114-query-translation | see `git log -1` | — |

## Model choice (agreed with the user on 2026-12-30)

- **Opus-MT `opus-mt-uk-en`, int8 ONNX** (Xenova): encoder 51 MB, decoder
  58 MB, tokenizer and configs ~7 MB — about 117 MB in
  `data/models/translate/opus-mt-uk-en/`. Needs no PyTorch, as with CLIP and
  E5. The user approved the download.
- **bge-m3** (~2.3 GB) is not a translator and is too heavy for the 8 GB
  machine; not used.

## Changes by repository

### universal-video-analyzer

- `config.py`: `translate_models_dir` (`UVA_TRANSLATE_MODELS_DIR`, default
  `data/models/translate/`).
- `vision/translate.py`: `available()`, `translate(text)` and `Translator` —
  Opus-MT encoder and decoder (not merged) with greedy decoding up to 48
  tokens. The Xenova tokenizer has a `Precompiled` normalizer with a null
  char map; this `tokenizers` version panics on it, so the null normalizer is
  dropped on load. `translate()` answers from memory for repeated queries
  (`lru_cache`) and returns `None` when the model is not installed.
- `catalog/semantic.py`:
  - `queries_for(query)` returns `[query]` plus its English translation when
    the query has Cyrillic and the translation model is installed (English
    queries are never translated);
  - `speech()` and `visuals()` take the query list; the meaning, picture and
    description signals rank by the best similarity across the queries
    (`_ranked` takes a matrix of query vectors); the words signal (full-text)
    still searches the original query.
- `README.md`: search section explains the translation and the model size;
  settings table lists `UVA_TRANSLATE_MODELS_DIR`.
- Tests: `test_translate.py` (greedy decoding over fake ONNX sessions, empty
  text, no model), `test_semantic.py` (a Ukrainian query found through its
  translation, an English query is never translated, a query without the
  model stays alone). `tests/conftest.py` points the translate models folder
  at a missing folder so tests do not depend on the installed model.

The download script is `data/models/translate/download.sh` (not in git, like
the other model folders; README names it).

## Contract changes

None. The API, the MCP tools and `docs/openapi.json` are unchanged.

## Behavior changes

- A query with Cyrillic is translated to English before search; the meaning,
  picture and description signals use the best match of both. Results list
  the same reasons as before.
- Without the translation model, search works as before.
- The first query loads the translation model; a translation takes about a
  second on a busy machine (cached for repeated queries).

## Upgrade notes

Download the model with `data/models/translate/download.sh` (about 117 MB).
No database migration.

## Verification

- `python -m pytest -q`: 637 passed (was 631).
- Real model checks: "червоний міст" → "red bridge", "вулиці Токіо вночі" →
  "Tokyo streets at night", "кольорова таблиця" → "color table", "де
  говорять про чистоту" → "Cleanness"; "міст" alone → "cities" (ambiguous
  word; shorter phrases translate better).
- Dev library, search by meaning: "вулиці Токіо вночі" returns the Tokyo
  shots (`description`/`picture`) and the line "Welcome to Tokyo."
  (`meaning`); "червоний міст" returns bridge shots (`description`/`picture`);
  "міст" returns bridge shots (`description`/`picture`) and a spoken line
  with the word (`words`).
- Speed on the dev library: a translation takes ~0.97 s, a search ~1.9 s
  (machine load ~38).

## Known issues and next steps

- The decoder has no past cache: every token runs the whole decoder, so a
  translation takes about a second on a busy machine.
- A single ambiguous word can translate the wrong sense ("міст" alone →
  "cities"); phrases translate better. The original query is still searched,
  so exact words still match.
- Phase 20 continues with 115 (search checks and thresholds; needs the
  user's queries and expected files), then 116.
