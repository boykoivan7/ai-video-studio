# 112 — Lock a collection while it is changed (phase 20, iteration 1)

- **Date:** 2026-12-30
- **Goal:** Two Studio processes (`studio serve` and `studio mcp`) must not lose one of two simultaneous edits to one collection (open item from 032).

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-112-collection-lock | fd3dc69 → see `git log -1` | 180 passed (was 178) |
| universal-video-analyzer | — (unchanged) | b75eb34 | — |
| workspace | iteration-112-collection-lock | see `git log -1` | — |

The UI is unchanged.

## Why

Writes were atomic (a whole file replaced), but reading, changing and writing
back was not locked. Two processes could both read the same `selects.json`,
each add one select, and the second write dropped the first select. The
episode chat already had such a lock (`chat.lock`); collections had none.

## Changes by repository

### video-production-studio (`server/`)

- `src/studio/selects.py`: `_locked(folder)` takes a non-blocking exclusive
  `flock` on `<collection>/collection.lock` and raises `ConflictError`
  ("Another Studio process is changing this collection; try again.") when
  another process holds it. `add_select`, `remove_select`, `set_project` and
  `delete_collection` now read, change and write inside the lock. Reads
  (`list_collections`, `get_collection`) take no lock. Creating a collection
  makes a new folder, so it needs no lock.
- `api.py` already maps `ConflictError` to HTTP 409; no change there.
- Tests: `tests/test_selects.py` holds the lock and checks that adding,
  removing and deleting raise `ConflictError`, and that adding works again
  after release. `tests/test_api.py` checks the 409 through the HTTP API.

## Contract changes

None. A locked collection now answers 409 where it used to save.

## Behavior changes

- A collection that another Studio process is changing answers 409 with a
  short reason, both in the API/UI and in `studio mcp` (a tool error).
- `list_collections` and `get_collection` stay readable while a write runs.
- Collection folders gain a `collection.lock` file (like an episode's
  `chat.lock`); it is removed with the collection.

## Verification

- `python -m pytest -q`: 180 passed (was 178). The run took 249 s because the
  machine was busy with other processes (usually about 43 s).
- The tests hold a real `flock` from the same process on a second file
  descriptor, which blocks the locked path as another process would. I did not
  run two live Studio processes against one collection.

## Known issues and next steps

- Phase 20 continues with 113 (photo picture vector and ranking in search).
