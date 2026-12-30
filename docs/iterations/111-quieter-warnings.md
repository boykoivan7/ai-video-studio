# 111 — Quieter warnings where the brief allows repeats (phase 19, iteration 5)

- **Date:** 2026-12-30
- **Goal:** Stop the repeat and better-take warnings from being noise when the episode's brief asks for repeated footage (an intro, a recap).

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-111-quieter-warnings | 7dd48f2 → fd3dc69 | 178 passed (was 166) |
| universal-video-analyzer | — (unchanged) | b75eb34 | — |
| workspace | iteration-111-quieter-warnings | see `git log -1` | — |

The UI is unchanged: it shows the warnings the server sends.

## Why

The repeat warning ("clips[0] repeats … from 'Tokyo'") and the better-take
warning are useful for a normal episode, but for an intro built from footage
the series already used they are noise (logs 041 and 044). The user's intro
brief says it outright: "Повтори кадрів доречні й свідомі." The agent still
spent attention on the warnings and ignored one once.

## Rule

The brief is the user's own words in Ukrainian or English, so the check reads
the brief's words, not a model:

- A sentence that mentions repeats (`повтор…`, `repeat…`, `reuse`/`re-use`,
  `recycl…`, `duplicat…`) **allows** repeats when no sentence of the brief
  refuses them.
- A refusal keeps the warnings: `без повтору`, `не повтор…`, `не можна/не
  варто/не треба … повтор`, `повтор… заборонені/недоречні/не потрібні`,
  `уникай … повтор`, `no repeats`, `avoid/without/never repeat`, `do not
  repeat`, `not allowed … repeat`, `repeats are not allowed/needed/wanted`.
- A brief that says nothing about repeats keeps the warnings, as before.

When the brief allows repeats, both the repeat warnings (`_repeats`) and the
better-take warnings (`check(..., allow_repeats=True)`) are left out in saving,
checking the draft (`/plan/check`) and export.

Checked on the user's real briefs: the intro brief ("Повтори кадрів доречні й
свідомі.") allows repeats; the Tokyo teaser brief ("без повтору кадрів")
does not.

## Changes by repository

### video-production-studio (`server/`)

- `src/studio/episodes.py`: `repeats_allowed(brief)` with `_REPEAT_WORD` and
  `_REFUSAL`; `_repeats()` returns no warnings when the brief allows repeats;
  `check_plan`, `save_plan` and `export_timeline` pass
  `allow_repeats=repeats_allowed(episode.brief)` to `check`.
- `src/studio/plan.py`: `check(plan, *, allow_repeats=False)` skips
  `_better_takes` when `allow_repeats` is true.
- `server/README.md`: the warning note names the brief rule.
- Tests in `tests/test_api.py`: 11 brief phrases (4 allowing, 7 refusing or
  silent), and one end-to-end case: the intro brief gives no repeat or
  better-take warnings on save and on export, the teaser brief still gives
  both.

## Contract changes

None. The warning strings and the API are unchanged; only their presence
depends on the brief.

## Behavior changes

- An episode whose brief allows repeats no longer gets repeat or better-take
  warnings in `save_edit_plan`, `check_plan` and `export_timeline` (MCP, API,
  UI).
- The "Already used in the series (avoid repeats)" list in `get_episode` is
  unchanged.

## Verification

- `python -m pytest -q`: 178 passed (was 166).
- `repeats_allowed` on the real briefs of the user's episodes: intro `True`,
  Tokyo teaser `False`. Extra phrases: "повтори вітаються" `True`, "Повтори
  заборонені" `False`, "Repeats are not allowed" `False`, "повтори не
  потрібні" `False`, "No reuse of old shots" `False`.
- UI not changed and not run.

## Known issues and next steps

- The rule reads words, not meaning: a sentence about repeats with an unusual
  wording can misread. The user can reword the brief (for example "Повтори
  доречні") to make it clear.
- Phase 19 is complete (107–111). Next: the user chooses from "Open items" and
  vision section 10.
