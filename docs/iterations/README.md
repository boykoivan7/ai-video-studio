# Iteration Log

One log for the whole workspace. Each file describes one iteration: what it set out to do, what changed in **each repository it touched**, how it was verified, and what comes next.

## Rules

- Files are numbered across the workspace: `001-…`, `002-…`. One number is one iteration, whichever repositories it touched.
- Each file compares with the previous iteration, not with the original code. Never edit earlier files; record corrections in the next one.
- For every repository touched, give the branch and the commit range (`base` → `head`), so `git diff base..head` in that repository reproduces the change.
- Shared documents (this folder, `vision.md`, `CLAUDE.md`) are committed in the workspace repository.
- Repositories keep their own README and `CLAUDE.md` for technical detail; they have no iteration logs of their own.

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

## Index

A new chat starts from `../status.md`, not from these files; open a log only when the status or the task points to it. Iterations 001–009 changed only UVA, so file paths in them are relative to `universal-video-analyzer/`.

| # | Phase | Repositories | Iteration |
|---|---|---|---|
| 001 | 1 | UVA | [Stabilize core](001-stabilize-core.md) |
| 002 | 1 | UVA | [Finish phase 1](002-finish-phase-1.md) |
| 003 | 1 | UVA | [Complete phase 1: logging, CLI help](003-complete-phase-1.md) |
| 004 | 2 | UVA | [Transcript search and export](004-transcript-search-export.md) |
| 005 | 2 | UVA | [Language, audio, word timestamps](005-language-audio-timestamps.md) |
| 006 | — | UVA | [Vision and roadmap](006-vision-and-roadmap.md) |
| 007 | 3 | UVA | [Assets and unified jobs](007-assets-and-jobs.md) |
| 008 | 3 | UVA | [Worker, cache, inbox](008-worker-cache-inbox.md) |
| 009 | 3 | UVA | [HTTP API and JSON](009-api-and-json.md) |
| 010 | 4.1 | UVA + UI | [UI contract and app shell](010-ui-contract-and-app-shell.md) |
| 011 | — | workspace | [Workspace](011-workspace.md) |
| 012 | 4.2 | UVA + UI | [Sources and Processing pages](012-sources-processing.md) |
| 013 | 4.3 | UVA + UI | [Library and asset pages](013-library.md) |
| 014 | 4.4 | UVA + UI | [Search page](014-search.md) |
| 015 | 4 (fix) | UVA | [Jobs stuck in "running" after the worker stopped](015-job-recovery.md) |
| 016 | 5.1 | workspace | [Timeline format for the free DaVinci Resolve](016-resolve-import.md) |
| 017 | 5.2 | UVA | [MCP server for AI agents](017-uva-mcp.md) |
| 018 | 5.3 | UVA + VPS | [Studio backend: episodes, edit plans, OTIO export](018-studio-server.md) |
| 019 | 5.4 | UVA + VPS | [First episode built by an agent](019-first-episode.md) |
| 020 | 6.1 | UVA + UI | [Shots, keyframes and quality](020-shots.md) |
| 021 | 6.2 | workspace | [Choosing a local vision model](021-vision-models.md) |
| 022 | 6.3 | UVA + VPS | [Technical profile per second; shots split where the view changes](022-profile.md) |
| 023 | 6.4 | UVA + UI | [Shot and photo descriptions by the local vision model](023-describe.md) |
| 024 | 6.5 | UVA + UI | [The user's taste: ratings, comparisons of alternatives, aesthetic models](024-taste.md) |
| 025 | 6.6 | UVA + VPS | [Best take among alternatives; alternatives by place](025-best-take.md) |
| 026 | 6.7 | UVA + UI | [Search by meaning: speech and shots, in any language](026-semantic-search.md) |
| 027 | 6.8 | UVA + UI | [Summaries: what each file shows and what is said](027-summaries.md) |
| 028 | 7.1 | VPS | [Studio series, context packs and HTTP API](028-studio-api.md) |
| 029 | 7.2 | VPS + UI | [Studio series and episode pages](029-studio-pages.md) |
| 030 | 7.3 | VPS + UI | [Studio collections and selects](030-collections.md) |
| 031 | 7.4 | VPS + UI | [Timeline preview and plan refinement](031-timeline-preview.md) |
| 032 | 7.5 | VPS | [Studio API hardening: error codes, repeats, generated types](032-studio-hardening.md) |
| 033 | 7.6 | VPS | [A series built by an agent; smaller studio tools](033-agent-run.md) |
| 034 | 7.7 | UVA | [Compact library search for agents](034-uva-tools.md) |
| 035 | 7.8 | VPS + UI | [Refinement from the UI: notes, plan versions, keyframes](035-refinement.md) |
| 036 | 8.1 | UVA + UI types | [Projects in the library](036-uva-projects.md) |
| 037 | 8.2 | VPS + UVA | [Studio episodes and collections in projects](037-studio-projects.md) |
| 038 | 8.3 | UI + VPS + UVA | [The UI in a project](038-ui-projects.md) |
| 039 | 8.4 | UI + UVA + VPS | [All work in projects](039-project-only.md) |
| 040 | 8.5 | UVA + VPS + UI | [Removing projects and folders](040-removal.md) |
| 041 | 8.6 | VPS + UI | [Earlier episodes' pacing and an agent run](041-agent-run.md) |
| 042 | 9.0 | UVA | [Whisper medium for the dev library](042-whisper-medium.md) |
| 043 | 9.1 | UVA + VPS + UI | [Quick and full analysis](043-analysis-levels.md) |
| 044 | 9.2 | UVA + UI | [Tags, selection and series material](044-tags-selection.md) |
| 045 | 9.3 | UVA + UI | [Places](045-places.md) |
| 046 | 9.4 | UVA + UI | [Folders and saved filters](046-folders-filters.md) |
| 047 | 9.5 | UVA + UI | [Library refinements: frame selection, tag search, notes as a list](047-library-refinements.md) |
| 048 | 9.6 | UI | [Finder-like selection and Quick Look](048-quick-look.md) |
| 049 | 9.7 | UI | [Tagging from Quick Look, tag autocomplete](049-quick-tagging.md) |
| 050 | 10.1 | UI | [Timeline playback](050-timeline-playback.md) |
| 051 | 10.2 | UVA + UI | [The user's edits](051-user-edits.md) |
| 052 | 10.3 | UVA + UI | [Replace with similar](052-replace-similar.md) |
| 053 | 10.4 | UI | [Insert between clips](053-insert-clips.md) |
| 054 | 10 (follow-up) | UI | [Timeline editor](054-timeline-editor.md) |
| 055 | 10 (follow-up) | UI | [Timeline audio and trim transport](055-timeline-audio.md) |
| 056 | 10 (follow-up) | VPS + UI | [Audio tracks](056-audio-tracks.md) |
| 057 | 10 (follow-up) | VPS + UI | [Video tracks](057-video-tracks.md) |
| 058 | 10 (follow-up) | VPS + UI | [Media panel and adding as in editors](058-media-panel.md) |
| 059 | 11.1 | UVA + UI types | [Music analysis](059-music-analysis.md) |
| 060 | 11.2 | VPS + UI | [Beat timeline and cut warnings](060-beat-timeline.md) |
| 061 | 11.3 | VPS + UI | [Series opening project](061-series-opening.md) |
| 062 | 11.4 | VPS + UI | [With opening export](062-with-opening.md) |
| 063 | 12.1 | VPS | [Codex CLI bridge](063-codex-cli.md) |
| 064 | 12.2 | VPS + UI | [Episode chat](064-episode-chat.md) |
| 065 | 12.3 | VPS + UI | [Chat integration verification](065-chat-verification.md) |
| 066 | 12.4 | VPS + workspace | [Chat tool scope and one start command](066-tool-scope.md) |
| 067 | 13.1 | VPS | [Rename and delete episodes in Studio](067-episode-manage.md) |
| 068 | 13.2 | VPS | [Allow empty plans in the backend](068-empty-plans.md) |
| 069 | 13.3 | VPS | [Empty timeline editor in the UI](069-empty-editor.md) |
| 070 | 13.4 | VPS + workspace | [Fixes on empty timelines](070-empty-fixes.md) |
| 071 | 13.5 | workspace | [Handoff between the user and Codex](071-handoff.md) |
| 072 | 14.1 | VPS | [Whole files or any part](072-whole-files.md) |
| 073 | 14.2 | VPS | [Linked sound on V2+ and moving clips between tracks](073-linked-sound.md) |
| 074 | 14.3 | VPS | [Volume in dB per clip and per track](074-volume-db.md) |
| 075 | 14.4 | VPS | [Overlay size and position](075-overlay-frame.md) |
| 076 | 14.5 | UVA + VPS | [Single files and a folder dialog for project sources](076-sources.md) |
| 077 | 14.6 | VPS | [Remove the series opening](077-no-opening.md) |
| 078 | 14.7 | VPS | [Automatic reload instead of "Refresh plan"](078-auto-reload.md) |
| 079 | 15.1 | VPS | [Local Remotion title rendering](079-remotion.md) |
| 080 | 15.2 | VPS | [Editable timeline titles](080-timeline-titles.md) |
| 081 | 15.3 | VPS | [Series ident style and sting](081-series-style.md) |
| 082 | 15.4 | VPS | [Add the series ident](082-series-ident.md) |
| 083 | 15.5 | VPS | [Render and export titles](083-title-export.md) |
| 084 | 15.6 | VPS | [Place and caption titles](084-place-captions.md) |
| 085 | 15.7 | VPS | [Phase 15 review fixes](085-titles-fixes.md) |
| 086 | 16.1 | UVA + VPS | [Photo overlays over lower tracks, smaller Folders fixes](086-picture-folder.md) |
| 087 | 16.2 | VPS | [Simpler tracks](087-simple-tracks.md) |
| 088 | 16.3 | VPS | [Add footage and trim on Save](088-add-trim.md) |
| 089 | 16.4 | VPS | [Text styling: designs and animations](089-text-styling.md) |
| 090 | 16.5 | UVA + VPS | [Asset requests](090-asset-requests.md) |
| 091 | 16.6 | VPS | [Requests in the project UI](091-requests-ui.md) |
| 092 | 16.7 | UVA + VPS | [Inbox fulfilment](092-inbox-fulfilment.md) |
| 093 | 16.8 | UVA + VPS | [Free stock](093-free-stock.md) |
| 094 | 16.9 | UVA + VPS | [Stock offers in a request](094-request-stock.md) |
| 095 | 16.10 | VPS | [More title effects and optional icons](095-title-effects.md) |
| 096 | 17.1 | VPS | [PiP values for Resolve](096-pip-resolve.md) |
| 097 | 17.2 | UVA + VPS | [Read the final edit back](097-final-edit.md) |
| 098 | 17.3 | UVA + VPS | [Cache limits](098-cache-limits.md) |
| 099 | 17.4 | UVA + VPS + workspace | [Releases and recovery documentation](099-releases.md) |
| 100 | 17.5 | VPS + workspace | [Manual Resolve checks and phase close](100-phase-close.md) |
| 101 | 18.1 | VPS + workspace | [shadcn controls](101-shadcn-controls.md) |
| 102 | 18.2 | VPS + workspace | [The episode's frame size](102-episode-format.md) |
| 103 | 18.3 | VPS + workspace | [The frame in the editor](103-frame-in-editor.md) |
| 104 | 18.4 | VPS + workspace | [The frame in the export](104-frame-export.md) |
| 105 | 18.5 | VPS + workspace | [Pictures on the Folders page](105-folder-previews.md) |
| 106 | 18.6 | VPS + workspace | [Manual Resolve checks and phase close](106-resolve-checks.md) |
| 107 | 19.1 | VPS + workspace | [The PiP box takes the picture's shape](107-pip-shape.md) |
| 108 | 19.2 | VPS (server + UI) + workspace | [Overlays in part of the frame come as frame-sized files](108-pip-render.md) |
| 109 | 19.3 | UVA + workspace | [Summaries per occasion: one day in one place](109-occasions.md) |
| 110 | 19.4 | UVA + VPS (UI) + workspace | [Photos keep their date and place, and are found by meaning](110-photo-search.md) |
| 111 | 19.5 | VPS + workspace | [Quieter warnings where the brief allows repeats](111-quieter-warnings.md) |
| 112 | 20.1 | VPS + workspace | [Lock a collection while it is changed](112-collection-lock.md) |
| 113 | 20.2 | UVA + workspace | [Photos in search: picture vector and ranking](113-photo-vector.md) |
| 114 | 20.3 | UVA + workspace | [Translate Ukrainian search queries to English](114-query-translation.md) |
| 115 | 20.4 | UVA + workspace | [Search checks and thresholds](115-search-checks.md) |
| 116 | 20.5 | UVA + workspace | [A file's summary covers every scene](116-file-summary.md) |
