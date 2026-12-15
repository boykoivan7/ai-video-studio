# 006 — Product vision and new roadmap

- **Date:** 2026-12-13

## Repositories
| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | `docs/vision-roadmap` | `c50f34b` (merge of PR #4 into `main`, the end of iteration 005) → the commit that adds this file | unchanged (no code changes) |

Only UVA existed at this point; file paths below are relative to `universal-video-analyzer/`.

## Summary

A planning iteration with no code changes. The user described the intended product: a UI to import and explore media, and Video Production Studio, where an AI assistant builds DaVinci Resolve timelines from the analyzed library, including requesting missing material. We agreed on the decisions and the roadmap, recorded in the new `docs/vision.md`. The README roadmap and vision sections now follow it.

## Decisions (details in `docs/vision.md`, section 2)

- **D1 Free first:** local free tools and models for all analysis.
- **D2** The AI assistant is the user's **existing subscription** (Claude Code, Cursor, Antigravity or another), **not an API**. The app exposes MCP tools and `--json` CLI output instead of embedding a chat.
- **D3 Minimal tokens:** compact tool results, locally precomputed summaries, deterministic work in code.
- **D4 Free DaVinci Resolve** first; integration through an imported timeline file.
- **D5 Localhost web app.**
- **D6 External HDDs,** typically up to about 1,000 source files per episode. Processing must be disk-aware, with an SSD cache so assets stay browsable when a drive is offline.
- **D7 Two repositories, one UI.** UVA is the headless library engine; VPS is the production app and hosts the UI, including the Library screens.
- **D8** No face recognition for now; later only with free local models.
- **D9** No symlink following; semantic search comes with visual analysis (from iteration 004).

## Changes

- New `docs/vision.md`: goals, decisions, system overview, workflows (explore, produce, fill gaps), the agent and token-economy model, storage on HDDs, versioned contracts, local model candidates, roadmap phases 3–9, future ideas and open questions.
- `README.md`:
  - section 12 (Roadmap) now summarizes completed phases 1–2 and lists the new phases 3–9;
  - section 13 adds the principles "Free first" and "Token economy";
  - section 14 (Project Vision) is rewritten.
- `CLAUDE.md`: a "Product direction" section pointing to `docs/vision.md`.

## Roadmap changes compared with the old README

| Old | New |
|---|---|
| Phase 3 Video content analysis | Phase 6 Understanding video, after a working thin slice |
| Phase 4 Search and indexing | Split: semantic search moves into phase 6; filters into the Library UI (phase 4) |
| Phase 5 API and external integrations | Phase 3 (HTTP API, jobs, assets) and phase 5 (MCP tools, DaVinci thin slice); moved earlier, because the UI and the agent both need them |
| Phase 6 Production readiness | Phase 9, plus ongoing work in every phase |
| — | New: Library UI (4), Studio (7), filling gaps with stock and recordings (8) |

## Next steps

- Phase 3 (service foundation) in UVA. The first design question is the unified job model and asset generalization, which changes the schema (migration 0005).
- Create the Video Production Studio repository when phase 4 starts.
