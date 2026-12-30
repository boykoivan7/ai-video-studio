# 115 — Search checks and thresholds (phase 20, iteration 4)

- **Date:** 2026-12-30
- **Goal:** A fixed list of queries with expected files, to re-check search and
  the similarity thresholds after model, threshold or ranking changes.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | iteration-115-search-checks | b4d7742 → 3a6327d | 640 passed (was 637) |
| video-production-studio | — (unchanged) | iteration-112-collection-lock | — |
| workspace | iteration-115-search-checks | see `git log -1` | — |

## The list (from the user, 2026-12-30)

The user marked five queries and the files that may answer them (variants
present in the dev library then). A check passes when at least one expected
file is in the top 10 visual results.

| Query | Expected files (any of) |
|---|---|
| аеропорт або термінал | IMG_0475.MOV, IMG_8627.MOV |
| літак | IMG_0465.MOV, IMG_8610.MOV, IMG_8611.MOV, IMG_0463.MOV, IMG_0462.MOV |
| вигляд з літака | IMG_0465.MOV, IMG_0463.MOV, IMG_0462.MOV |
| вулиця | IMG_0506.MOV, IMG_8685.MOV, IMG_8663.MOV |
| туалет | IMG_8622.MOV |

## Changes by repository

### universal-video-analyzer

- `benchmarks/search_checks.py` (new): `CHECKS` holds the list; `check()`
  runs `semantic.search_moments()` for each query and reports the rank and
  reasons of the first expected file; `margins()` prints, per signal
  (`picture`, `description`, `meaning`), the best similarity of the expected
  files and of the other files next to the threshold from
  `catalog/semantic.py`. Options `--limit` (default 10), `--margins`,
  `--json`; exit code 1 when a check fails, 2 when the text models are not
  installed.
- `README.md`: search section names the script and how to run it on the dev
  library.
- `CLAUDE.md`: re-check the search thresholds with
  `python benchmarks/search_checks.py --margins` after changing models,
  thresholds or ranking.
- Tests: `tests/test_search_checks.py` (first expected file's rank, lookup
  case-insensitive, files below the limit ignored, list has unique queries
  and files). No models or database needed.

### video-production-studio

No change.

## Contract changes

None. No API, MCP or CLI change.

## Thresholds (measured with `--margins` on the dev library)

All 5 checks passed; every expected file was at rank 1. Margins (best
similarity of expected files vs best of the other files):

| Signal | Expected | Other | Threshold | Verdict |
|---|---|---|---|---|
| picture (CLIP) | 0.284–0.314 | 0.258–0.317 | 0.255 | Keep: the floor cuts unrelated photos and shots; the best unrelated can still pass for one query ("аеропорт або термінал" 0.317), there it ranks lower after fusion |
| description (E5) | 0.846–0.882 | 0.826–0.874 | 0.80 | Keep: ranges overlap, so no clean cut; 0.80 is a floor and unrelated descriptions rank lower |
| meaning (E5 speech) | — | up to 0.865 | 0.835 | Keep: "вигляд з літака" gives a spurious line at 0.865; raising to 0.88 would lose relevant lines measured at 0.84–0.87 in 026 |

The thresholds stay as they are. The list is small (5 queries, all visual),
so it shows the rough levels, not a precise cut.

## Behavior changes

None in search itself. The thresholds and ranking are unchanged.

## Verification

- `python -m pytest -q`: 640 passed (was 637).
- Dev library, `python benchmarks/search_checks.py --margins`: 5/5 passed
  (top 10), all at rank 1 with `description` and `picture` reasons.
- `--json` prints the same findings with the top list and margins.

## Known issues and next steps

- The list covers visual search only (no spoken lines) and five queries; add
  the user's next marks to `CHECKS` to grow it.
- "Alternative takes" thresholds (`catalog/similar.py`, `taste.py`,
  `MEANING_MIN` 0.88) were not measured: the user gave search queries only.
- Phase 20 continues with 116 (a file's summary covers every scene).
