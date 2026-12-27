# 099 — Releases and recovery documentation (phase 17, iteration 4)

- **Date:** 2026-12-27
- **Goal:** Mark the first release, write down what it contains, and document how to back up, restore and recover. No deployment: this is a local project (vision D5).

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | iteration-099-releases | 634edb4 → 52bbfdc, tag `v1.0.0` | 615 passed |
| video-production-studio | iteration-099-releases | 4d2c521 → 5cc60de, tag `v1.0.0` | Server 159, UI 161 passed; lint, typecheck, build |
| workspace | iteration-099-releases | (see `git log -1`) | — |

## Summary

**Version 1.0.0 in both projects.** UVA (`pyproject.toml`, `__version__`), the studio backend (`server/pyproject.toml`) and the UI (`package.json`, `package-lock.json`) are `1.0.0`. The UVA API schema and `uva version` report `1.0.0`; the studio backend already reported `1.0.0`. An annotated tag `v1.0.0` is created in both repositories on the iteration 099 commit.

**Changelogs.** New `CHANGELOG.md` in both repositories (Keep a Changelog style): the 1.0.0 entry lists the features by area, the cache limit change and the version change, and points to the iteration log for history.

**Recovery documentation.** New `docs/recovery.md` in the workspace:
- what lives where and what can be rebuilt;
- library database backup (`uva backup`, `--with-transcripts`) and restore (`uva restore`, automatic safety backup, `uva init-db` after older schemas);
- Studio data as JSON files, copying the episodes folder, `_trash/` for removed projects;
- scratch mode: scratch `UVA_DATABASE_URL` with verification, the dev library, `./dev.sh --scratch`, scratch cache;
- caches: safe to delete, UVA cache limit and `uva cache show|prune|rebuild`, Studio render caches;
- stuck jobs, restarts, `./dev.sh --restart`, offline drives, a leftover `llama-server`;
- steps after an upgrade.

**README updates.** The workspace README now describes the current workspace (UVA and Studio, `dev.sh`, docs table with status, vision, recovery, iterations, release tags). The VPS README no longer says it is the phase 4 library UI: it describes the whole app (pages including Studio, Requests and Taste, `./dev.sh` and manual start, scripts with `studio:types`, recovery link, version). The UVA README has its status line updated, stale limitations removed (cache limit, shot detection, episode UI), the roadmap section replaced by the current status, and links to the changelog and recovery guide. The studio server README gains a short version, backups and recovery section.

## Changes by repository

### universal-video-analyzer

- `pyproject.toml`, `src/universal_video_analyzer/__init__.py`: version `1.0.0`.
- `docs/openapi.json` regenerated (`"version": "1.0.0"`); no contract change. The editable install was refreshed so metadata and `uva version` report `1.0.0`.
- `tests/test_cli.py`: expects `Version: 1.0.0`.
- `CHANGELOG.md`: new.
- `README.md`: status, limitations, roadmap, links.
- Tag `v1.0.0`.

### video-production-studio

- `package.json`, `package-lock.json` (root entries), `server/pyproject.toml`: version `1.0.0`.
- `src/test/server.ts` and `src/App.test.tsx`: the mocked UVA reports `1.0.0`.
- `CHANGELOG.md`: new.
- `README.md`: rewritten; `server/README.md`: version, backups and recovery section (Biome-formatted).
- `src/api/schema.d.ts` regenerated from UVA's schema: no change.
- Tag `v1.0.0`.

### workspace

- `README.md`: current workspace description, `./dev.sh`, docs table, release tags.
- `docs/recovery.md`: new guide.
- `docs/status.md`, `docs/vision.md`, `docs/iterations/README.md`, this log.

## Contract changes

The UVA OpenAPI document's `info.version` is now `1.0.0`; paths and schemas are unchanged, and the UI types regenerate without a diff.

## Upgrade notes

- Reinstall the Python packages after the version bump (`pip install -e . --no-deps` in `universal-video-analyzer` and `video-production-studio/server`) so `uva version` and `/health` report `1.0.0`.
- No database migrations.

## Verification

- UVA `python -m pytest -q`: 615 passed.
- Server `python -m pytest -q`: 159 passed.
- UI `npm run lint`, `npm run typecheck`, `npm test` 161 passed, `npm run build`.
- Tags `v1.0.0` created in both repositories (local, like the other work; nothing pushed).

## Known issues and next steps

- The tags point at the `iteration-099-releases` commits. The branches are stacked (VPS `067`–`099` on `iteration-078-auto-reload`, UVA `076`–`099` on `iteration-076-sources`); `main` is behind. Merging to `main` and pushing are the user's decision.
- Next: **100** — manual checks in Resolve (the 079 samples, PiP markers, one real final OTIO export) and phase close.
