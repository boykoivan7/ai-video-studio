# Iteration Log

One log for the whole workspace. Each file describes one iteration: what it set out to do, what changed in **each repository it touched**, how it was verified, and what comes next.

## Rules

- Files are numbered across the workspace: `011-…`, `012-…`. Numbering continues from the last log written inside a repository (UVA's `010`).
- Each file compares with the previous iteration, not with the original code. Never edit earlier files; record corrections in the next one.
- For every repository touched, give the branch and the commit range (`base` → `head`), so `git diff base..head` in that repository reproduces the change.
- Shared documents (this folder, `vision.md`, `CLAUDE.md`) are committed in the workspace repository.
- Repositories keep their own README and `CLAUDE.md` for technical detail; they no longer get their own iteration logs.

## Template

```markdown
# NNN — Title (phase X, iteration Y)

- **Date:** YYYY-MM-DD
- **Goal:** one sentence

## Repositories
| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | iteration-NNN-slug | abc1234 → def5678 | 401 passed |
| video-production-studio | iteration-NNN-slug | … | … |

## Summary
## Changes by repository
## Contract changes (API, schemas)
## Behavior changes
## Upgrade notes
## Verification
## Known issues and next steps
```

## Earlier iterations

Written inside the repositories before the workspace existed:

| # | Repository | Iteration |
|---|---|---|
| 001 | UVA | [Stabilize core](../../universal-video-analyzer/docs/iterations/001-stabilize-core.md) |
| 002 | UVA | [Finish phase 1](../../universal-video-analyzer/docs/iterations/002-finish-phase-1.md) |
| 003 | UVA | [Complete phase 1: logging, CLI help](../../universal-video-analyzer/docs/iterations/003-complete-phase-1.md) |
| 004 | UVA | [Transcript search and export](../../universal-video-analyzer/docs/iterations/004-transcript-search-export.md) |
| 005 | UVA | [Language, audio, word timestamps](../../universal-video-analyzer/docs/iterations/005-language-audio-timestamps.md) |
| 006 | UVA | [Vision and roadmap](../../universal-video-analyzer/docs/iterations/006-vision-and-roadmap.md) |
| 007 | UVA | [Assets and unified jobs](../../universal-video-analyzer/docs/iterations/007-assets-and-jobs.md) |
| 008 | UVA | [Worker, cache, inbox](../../universal-video-analyzer/docs/iterations/008-worker-cache-inbox.md) |
| 009 | UVA | [HTTP API and JSON](../../universal-video-analyzer/docs/iterations/009-api-and-json.md) |
| 010 | UVA + UI | [UI contract](../../universal-video-analyzer/docs/iterations/010-ui-contract.md) (UVA) and [app shell](../../video-production-studio/docs/iterations/001-app-shell.md) (UI, its iteration 001) — phase 4, iteration 1 |

## Workspace iterations

| # | Iteration |
|---|---|
| 011 | [Workspace](011-workspace.md) |
