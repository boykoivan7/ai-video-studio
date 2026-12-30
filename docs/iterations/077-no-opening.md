# 077 — Remove the series opening (phase 14, iteration 6)

- **Date:** 2026-12-25
- **Goal:** Carry out the user's decision from 072: drop the series opening (D17), which the user found complicated (`bugs-ideas.txt`, question 4, ideas 4 and 5), and record what replaces it (D23).

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-077-no-opening | bd87185 → ae245ea | UI 139 passed (was 141: two opening tests removed), server 99 passed (was 103: five opening tests removed, one added) |
| AI Video Studio (workspace) | iteration-077-no-opening | 05567f8 → (see `git log -1`) | — |

UVA is unchanged. The opening project's full analysis in UVA was ordinary project data; nothing in UVA knew about openings.

## Summary

**Decision D23** (in `vision.md`, replacing D17 and changing D21). Recorded with the user in 072:
- There is no series opening.
- The series has a **title template** in its style and a **sting**, an audio file with the series' music accent.
- **"Add series ident"** puts both at the playhead as ordinary clips: the title on V2 over the episode's own footage, with the episode's title as its text, and the sting on a free A track.
- A cold open is just the clips before them, never marked.
- Built in phase 15, which `vision.md` now describes accordingly (titles as V2+ clips rendered where they sit).

**Removed (backend):**
- endpoints: `POST /series/{id}/opening-project`, `PUT /series/{id}/opening-file`, `PATCH /episodes/{id}/with-opening`;
- models: `Project.kind` and `ProjectSummary.kind`, `Series.opening_project_id` and `Series.opening_file_id`, `Episode.with_opening`;
- `projects.is_opening`, `create_opening`, `set_opening_file`, `episodes.set_opening`, `set_with_opening`;
- the opening's exclusion from series history, repeats and pacing;
- export's `opening` (the opening clip, offsets and "Opening sound" track);
- removal's keeping of the opening file;
- the agent's "(series opening)" and `get_beats` hint.
- The music analysis (059–060) stays: beats help any cut to music.

**Removed (UI):** the series page's opening section (create the project, find and save the opening file), the episode page's "With opening", the "· opening" mark and the "Series opening" line on projects, the opening filter in series material, and the hooks.

**Old data:**
- A project saved with `kind: "series opening"` loads as an independent project (its series is dropped) and keeps its files and episodes. The user's real data has one: "Японія: opening" (`_projects/f5a89035…`) becomes independent the next time the studio reads it; the user can delete it or keep its episodes.
- Episodes with `with_opening` and series with opening fields load as before; the fields are ignored and dropped on the next save.

## Changes by repository

### video-production-studio
- `server/src/studio/projects.py`, `episodes.py`, `export.py`, `api.py`, `mcp_server.py`: as above; `Project._no_opening` converts old records.
- `server/docs/openapi.json` and `src/api/studio-schema.d.ts` regenerated.
- `src/api/queries.ts`: `useCreateOpeningProject`, `useSetOpeningFile` and `useSetWithOpening` removed.
- `src/pages/studio/SeriesPage.tsx`, `EpisodePage.tsx`, `FootagePicker.tsx`, `src/components/project/SourceSwitch.tsx`, `src/pages/projects/ProjectFoldersPage.tsx`, `ProjectsPage.tsx`: opening UI and filters removed.
- Tests: opening tests removed (server 5, UI 2); new `test_data_saved_with_a_series_opening_still_opens` (an opening project loses its series; a series and an episode with old fields still open; `with_opening` is gone from the episode).

## Contract changes (API, schemas)

- Removed: the three opening endpoints; `kind` on Studio projects; opening fields on series; `with_opening` on episodes.
- Agent-visible: no "(series opening)" in project lines and no opening hint in `get_episode`.

## Verification

- Server `pytest` 99 passed. UI `npm run lint`, `npm run typecheck`, `npm test` 139 passed, `npm run build`.
- `grep -i opening` finds no opening code left in `server/src/studio/` or `src/` (only the old-data converter, the regenerated schema and unrelated words).

## Known issues and next steps

- Older iteration logs (061, 062) and phase 11 describe the opening; they stay as history, and `vision.md` marks them as removed.
- Next: **078 (14.7)** — automatic reload when the agent saves (instead of "Refresh plan"; with unsaved edits, offer to load the agent's version or keep the user's), then close phase 14.
