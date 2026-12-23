# 054 — Timeline editor (phase 10, follow-up)

- **Date:** 2026-12-23
- **Goal:** The user's remarks after 053. The main way to edit is now a timeline, as in a video editor, and the clip list stays as a second view. The player and the timeline take the full width. Trim, replace and insert open in dialogs. Replace and insert can also browse the whole library. Every edit can be undone and redone.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-054-timeline-editor (from `iteration-053-insert-clips`) | 5f7e534 → 72b3a4b | UI 100 (was 97), server 68 (unchanged) |
| AI Video Studio (workspace) | iteration-054-timeline-editor (from `iteration-053-insert-clips`) | 5e7853f → this commit | — |

UVA is unchanged: it stays on `iteration-052-replace-similar`. The backends did not change.

## Summary

**Layout.** The episode page uses the full width:
- the plan's header (version menu, Refresh, Export, Restore);
- the player, as wide as the page but at most 40% of the window high, so the timeline stays in view;
- the save bar, the toolbar and the timeline;
- tabs below: **Clips** (the list from 051–053), **Notes for the agent** (with a dot while notes are open), **Context**, **Summary**.

An earlier version shows its player and the same tabs, read-only.

**Timeline** (`TimelineTracks.tsx`):
- a ruler (press or drag to seek; tick spacing follows the zoom);
- V1: clips sized by their length, with their keyframe, number and name, a muted mark, and a warning mark (amber, or red for problems) whose tooltip lists the checks' messages;
- A2: the voice-over;
- a red playhead across them.

Zoom with ⌘+ / ⌘− or the buttons, and ⌘0 fits the whole plan. While zoomed in, the view follows the playhead. Mouse and keyboard:

| Action | Effect |
|---|---|
| Click a clip | Selects it and seeks there |
| Shift- or ⌘-click | Adds or removes it from the selection |
| Drag a clip | Moves it; a line shows where it goes |
| Drag a clip's edge | Trims it on frames, inside the file; the clips after it follow; the player shows the frame at the edge |
| Double-click | The trim dialog |
| Right-click | A menu: Trim…, Replace…, Insert before/after…, Split at playhead, Mute or unmute, Delete |
| Drag a voice-over | Moves it in time (0.1 s steps) |

**Toolbar and keys.** Undo, Redo, Split at playhead (S), Trim… (T), Replace… (R), Insert at playhead… (I, at the nearer cut), Mute or unmute (M), Delete (⌫). Esc clears the selection. The player's keys stay: Space, ↑↓ cuts, ←→ frames.
- Actions apply to the selected clips, or to the clip under the playhead.
- Split cuts the clip under the playhead on a frame. The first part keeps the clip's identity, so a voice-over on it stays put.
- The last clip cannot be deleted.

**Undo and redo** (`draft.ts`).
- ⌘Z / ⇧⌘Z (or ⌘Y) and the buttons cover every edit: delete, move, mute, split, insert, replace, trims, voice-over moves and shifts, and Discard.
- One edge drag, one voice-over drag or one trim dialog is one step.
- The history (200 steps) survives the user's own save: the saved draft becomes the new baseline. Undoing past it makes the plan dirty again, so it can be saved as the next version.
- A newer version from the agent replaces an untouched draft and starts the history again.

**Dialogs.**
- **Trim** (`TrimDialog.tsx`): the 051 panel in a dialog, with a monitor that shows the frame at the moved edge and "Play the clip" from in to out.
- **Replace and insert** (`FootageDialog.tsx`): tabs "Similar" (replace) or "Like the clip before/after" (insert), "Search" and **"Browse"**, with the Project / Series / Library scope:
  - Browse lists every video and photo in scope, filtered by name/tag/note text, kind, tag and place (up to 120 shown);
  - a chosen file opens in a **source monitor** (the proxy with controls);
  - I and O, or the buttons, mark in and out, and "Use this" (or Enter) takes exactly that range;
  - without both marks, the clip is taken around the paused frame (replace keeps the clip's length; insert uses the plan's mean);
  - a double click on a file takes it at once.

After replace or insert, the trim dialog opens for the new clip.

## Changes by repository

### video-production-studio
- New:
  - `src/pages/studio/EpisodeEditor.tsx`: the editor (toolbar, keys, dialogs, tabs);
  - `TimelineTracks.tsx`;
  - `draft.ts`: `usePlanDraft` with history, `isDirty`;
  - `TrimDialog.tsx`;
  - `FootageDialog.tsx` (Similar, Search, Browse, `SourceMonitor`);
  - `ClipList.tsx`: the list view and `voiceIssues`;
  - `parts.tsx`.
- Removed: `PlanEditor.tsx`, `ReplacePanel.tsx`, `InsertPanel.tsx`; their parts moved into the files above.
- `TimelinePlayer.tsx`:
  - a `timeline` render prop in place of the read-only strip;
  - `now()` and `pause()` in its controls;
  - the viewer at most 40vh;
  - dialogs keep their own keys.
- `timeline.ts`: `splitAt`, `cutIndexAt`, `exactly`.
- `FootagePicker.tsx`: `Footage.kind` `'range'`.
- `EpisodePage.tsx`: full width, tabs.
- `src/components/ui`: `dialog`, `tabs`, `context-menu` (shadcn, Base UI).
- Tests:
  - `timeline.test.ts`: split and cut index;
  - `EpisodePage.test.tsx`: updated for tabs and dialogs, plus two new tests: (1) select on the timeline, Delete, ⌘Z, ⇧⌘Z, the Undo button, a split at 1 s with S; (2) Browse → source monitor → mark in 2 s and out 5.5 s → inserted exactly.

## Contract changes (API, schemas)

None.

## Behavior changes

- The clip list, notes, context and summary moved into tabs under the timeline.
- Trim, replace and insert are dialogs, also from the list.
- "Like the clip before/after" are tabs, no longer radio buttons.

## Verification

- UI: lint, typecheck, 100 tests and the build pass.
- Headless Chrome on "Resolve check 018" (nothing saved):
  - six blocks drawn to scale;
  - dragging clip 2's right edge 40 px trimmed it 0.5–3.0 → 0.5–2.3 s, and the save bar appeared;
  - dragging clip 1 past clip 3 moved it to third place;
  - two ⌘Z brought both back, and the save bar disappeared;
  - right-click on clip 3 opened the menu with its seven items;
  - a double click opened the trim dialog with its monitor and waveform.

## Known issues and next steps

- Dragging needs a mouse or trackpad. On the keyboard, use the list's move buttons and the trim dialog.
- There is no ripple-free (overwrite) trim, and there are no gaps: clips always play back to back, as plans require.
- Voice-over drags snap to 0.1 s, not to frames.
- Phase 11 (series opening) starts at iteration 055.
