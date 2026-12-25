# 078 — Automatic reload instead of "Refresh plan" (phase 14, iteration 7)

- **Date:** 2026-12-25
- **Goal:** The user's question 3 (`bugs-ideas.txt`): it was unclear what "Refresh plan" did and when to press it. A version the agent saves now appears on its own; with unsaved edits the user chooses. This closes phase 14.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-078-auto-reload | ae245ea → 6a4fd71 | UI 141 passed (was 139), server 99 passed |
| AI Video Studio (workspace) | iteration-078-auto-reload | c5888de → (see `git log -1`) | — (`dev.sh` fix) |

UVA is unchanged.

## Summary

**What "Refresh plan" did.** It read the episode again. That was needed only when the agent had saved from its own app (Codex, Antigravity): the Chat tab already reloads after a turn, and the user's own saves update the page.

**Polling.**
- The episode query refetches every 5 s while the page is shown. TanStack Query skips hidden tabs, and the UI's `CLAUDE.md` allows polling where data changes on its own.
- The version list refetches when the current version changes.
- The button is gone.

**Without edits** a newer version replaces the timeline quietly, as `usePlanDraft` already did (its history starts again).

**With unsaved edits** the edits stay and a banner says "The agent saved version N while you were editing" ("Version N was saved elsewhere" when the saver was a user, e.g. another tab):
- **Load version N:** the new version replaces the draft as one step, so Undo brings the edits back, now on top of version N.
- **Keep mine:** the edits stay and are compared with version N, so the next save becomes N+1 on top of it instead of being refused as a conflict.
- The conflict message after a refused save points to these buttons.

## Changes by repository

### video-production-studio
- `src/api/queries.ts`: `useStudioEpisode` polls (`EPISODE_POLL_MS = 5000`).
- `src/pages/studio/draft.ts`: `incoming`, `takeIncoming`, `keepMine`.
- `src/pages/studio/EpisodeEditor.tsx`: the banner, an `author` prop, and the conflict text.
- `src/pages/studio/EpisodePage.tsx`: "Refresh plan" removed; the version list follows the current version; `author` passed to the editor.
- Tests:
  - `draft.test.ts`: incoming → load → undo brings the edits back on base 2 → incoming 3 → keep mine (base 3, still dirty);
  - the page test waits for a version saved meanwhile (no button);
  - a new page test deletes a clip, the agent saves version 2, the banner shows, and Keep mine leads to "Save as version 3".
  - The two page tests wait for a poll, so they run about 5 s each (timeout 15 s).

## Contract changes (API, schemas)

None.

## Verification

- `npm run lint`, `npm run typecheck`, `npm test` 141 passed, `npm run build`; server `pytest` 99 passed.
- Headless Chrome (scratch studio on :8767): with no edits, a version saved through the API turned "Version 8" into "Version 9" on its own within 7 s, with no banner. After deleting a clip, the next saved version (10) showed "Version 10 was saved elsewhere while you were editing. Load version 10 · Keep mine".

## Follow-up: `dev.sh` exited silently

After 078 the user reported that `./dev.sh --restart` did nothing. With `set -eo pipefail`, `listener` (`lsof … | head -1`) failed when nothing listened on a port, and the assignment ended the script without a message. 070 had only tried it with every port busy. `listener` now ends with `|| true`. Checked: `./dev.sh --restart` stopped the old studio (PID 55479, from 2026-12-24) and started uva, studio and the UI (all three answer 200).

## Known issues and next steps

- The poll reads the whole episode with its plan every 5 s while the page is open, which is cheap on localhost. A version number endpoint could replace it if plans grow large.
- Phase 14 is complete (072–078). Next: **phase 15**, titles and the series ident with Remotion (D21, D23). Its first iteration installs Remotion (ask the user first) and measures rendering on this machine.
