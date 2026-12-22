# 035 — Refinement from the UI (phase 7, iteration 8)

- **Date:** 2026-12-22
- **Goal:** Close the refinement loop from the user's side: notes the agent reads, plan versions, a stale-summary mark, and frames on the timeline preview.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-035-refinement (from `iteration-033-agent-run`) | 877b21e → 4073067 | server 50 (was 46); UI 60 (was 59), lint, typecheck, build |
| AI Video Studio (workspace) | iteration-035-refinement (from workspace 034) | 89e8600 → this commit | — |

## Summary

Until now the user could only refresh and export what the agent saved; feedback went through the agent's chat. The episode page now takes notes on a clip or the whole plan. The agent reads open notes in `get_episode`, and its next saved plan marks them as addressed in that version. Every saved plan is kept as a version: the page can show an earlier one read-only and restore it. The summary remembers the plan version it describes, so the 033 problem (a summary of the first plan after a revision) is visible in the page and in `get_episode`. Clips show the keyframe of their middle shot and link to the asset at their start time. No MCP tools were added; the definitions stay at 4,956 characters.

## Changes by repository

**video-production-studio**
- `server/src/studio/episodes.py`:
  - `plans/<n>.json` per saved plan; `plan.json` stays the current one. A plan saved before versions is moved to `plans/1.json` on the next save and reads as version 1 until then. `plan_version`, `list_versions`, `get_version`, `restore_version` (a restore leaves notes open).
  - `Note` in `notes.json`: text, optional 1-based clip with a label of the clip when written ("IMG_0475.MOV 0–5.5 s"), the plan version, `addressed_in`. `add_note`, `list_notes`, `delete_note`; `save_plan(address_notes=True)` marks open notes.
  - `Episode.summary_plan_version`, set when the summary is saved. Summaries saved before this iteration have none and count as not stale.
- `api.py`: `EpisodeDetail` gains `version` and `notes`; endpoints for versions (list, read, restore) and notes (add, delete).
- `mcp_server.py`: `get_episode` shows `Plan v<n>`, the user's open notes and a stale-summary line; `save_edit_plan` answers `Saved v<n>: …` and how many notes it marked as addressed.
- UI (`EpisodePage`, new `PlanNotes.tsx`, `SummaryForm`): a version selector with a read-only view, restore and back; "Note on clip N" per clip and a card for notes on the whole plan (open and addressed, deletable); keyframes on the timeline and in the clip list (UVA asset detail: the shot covering the clip's middle, else the thumbnail), linked to `/library/<asset>?t=<start>`; the stale-summary mark. Export is hidden while an earlier version is shown.
- Regenerated `server/docs/openapi.json` and UI Studio types; README: storage, endpoints, the refinement loop.

## Contract changes (API, schemas)

- `GET /api/v1/episodes/{id}`: new fields `version`, `notes`; `Episode.summary_plan_version`.
- New: `GET /episodes/{id}/versions`, `GET /episodes/{id}/versions/{n}`, `POST /episodes/{id}/versions/{n}/restore`, `POST /episodes/{id}/notes`, `DELETE /episodes/{id}/notes/{note_id}`.
- MCP: same tools; `get_episode` and `save_edit_plan` output extended.

## Verification

- Server: 50 passed (versions and restore, a pre-version plan becoming v1, note validation and deletion, notes through MCP marked by the next plan, the stale summary).
- UI: 60 passed (a clip note sent with its clip number, an addressed note, the keyframe shown, viewing and restoring a version, the stale mark), lint, typecheck, build.
- Live, read only, on Codex's 033 episodes with `studio serve` restarted: episode 1 reads as version 1 with one version listed; `get_episode` shows `Plan v1`. Tool definitions: 4,956 characters.

## Known issues and next steps

- Not yet tried by the user and an agent together: write notes in the page, then ask Codex to "address the notes on the episode".
- Notes are marked addressed by any next plan from the agent, whether or not it followed them; the user can see and re-add them.
- Phase 7 is complete: merge its branches into `main`, then phase 8.
