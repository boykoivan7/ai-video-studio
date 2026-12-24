# 047 — Library refinements (phase 9, follow-up)

- **Date:** 2026-12-23
- **Goal:** Three problems the user found after phase 9:
  - selecting many files is slow;
  - a new note overwrites the file's earlier one;
  - the tag filter shows only the 20 most used tags.

  The user chose a frame drawn with the mouse, a list of notes per file, and a search over every existing tag.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | iteration-047-library-refinements (from `iteration-046-folders-filters`) | 02a6d7f → f2beebb | 564 passed (one test reworked, one asserting more) |
| video-production-studio | iteration-047-library-refinements (from `iteration-046-folders-filters`) | 39084ab → 7a88563 | UI 80 (was 79), server 64 (unchanged) |
| AI Video Studio (workspace) | iteration-047-library-refinements (from `iteration-046-folders-filters`) | 9b124da → this commit | — |

## Summary

**Notes as a list (UVA).**
- Migration 0022 adds `asset_notes (id, asset_id, text, created_at)`. It moves each file's old `assets.note` into the new table and drops the column. Downgrading keeps each file's newest note.
- `PATCH /assets` takes `add_note` in place of `note`. It adds the note to every selected file:
  - the file's other notes stay;
  - a file that already has the same text gets no copy;
  - an empty note is an error.
- `DELETE /assets/{asset_id}/notes/{note_id}` deletes one note.
- Assets carry `notes: [{id, text, created_at}]`, oldest first, and `q` matches any note.
- A file's notes are deleted with the file.
- Agent:
  - a `list_assets` line shows the newest note and how many more there are (`note: Best take. (+1)`);
  - `get_asset` lists every note under "User's notes:".
- CLI: `uva tags edit --add-note`.

**Search over every tag (UI).**
- "Find a tag" replaces the 20 chips. Typing narrows the list of every existing tag, with how many files have it (up to 50 shown). The tags come from `/tags` for the current source.
- Arrow keys and Enter choose a tag, Escape closes the list, and Backspace in the empty field drops the last tag. The field is an ARIA combobox.
- Chosen tags show as chips with ×, and a file needs every one.

**Frame selection (UI).**
- Dragging over the grid (on a card or between cards) draws a frame. Once the pointer moves 6 px, the cards the frame touches are selected live. With Shift or Cmd/Ctrl the frame adds to the selection that existed when it started.
- The cards are found from the grid's geometry (columns, card width, row height), not from the DOM. Rows the virtual list has removed while the page scrolls still count.
- Near the window's top or bottom edge (48 px) the page scrolls while the frame is drawn.
- Checkboxes and buttons keep their own clicks.
- Links and previews are not draggable, so the browser does not start dragging an image.
- The click that follows a frame released on a card does not open the card. The guard lasts only until the next task, so a frame released elsewhere cannot swallow a later click. Review caught this before commit.

## Changes by repository

**universal-video-analyzer**
- `models/asset.py`: `AssetNote`, and `Asset.note` removed. Migration `0022_asset_notes`.
- `catalog/tags.py`: `noted`, `notes_of`, `delete_note`, `edit_assets(add_note=)`.
- `catalog/queries.py`: notes in lists and the detail, and notes in `q`.
- `catalog/removal.py`: deletes the notes of forgotten files.
- `catalog/schemas.py`: `AssetNote`, `notes`, `add_note`.
- `api/app.py`: `DELETE /assets/{asset_id}/notes/{note_id}`.
- `mcp_server.py`: notes in lines and in `get_asset`.
- `cli/tags.py`: `--add-note`.
- Tests: `tests/test_user_tags.py` (notes are added, not copied twice, and deleted; the agent's lines).
- README, `docs/openapi.json`, `docs/cli-reference.md`.

**video-production-studio**
- `pages/library/TagPicker.tsx` (new), used by `LibraryFilters.tsx`, which drops its chips.
- `pages/library/AssetGrid.tsx`: the frame, edge scrolling and the click guard.
- `pages/library/selection.ts`: `band` and `endBand`. `LibraryPage.tsx` wires them.
- `AssetCard.tsx`: links and images are not draggable.
- `pages/library/BulkBar.tsx`: "Add note".
- `pages/asset/TagsAndNote.tsx`: a list of notes with ×, and "Add note". `api/queries.ts` gains `useDeleteNote` and `add_note`.
- Tests:
  - frame selection: two frames, the second with Shift; the grid in tests has 4 columns 244 px wide and rows 209 px apart;
  - the tag search (typing, Enter, a click, ×);
  - notes on the asset page.
- README.

## Verification

- UVA: 564 passed.
- UI: lint, typecheck, 80 tests and the build pass.
- Migration 0022, tested on a copy of the dev library with a note set: the note moved to `asset_notes`, and the column is gone.
- Dev library migrated (with a backup), and `uva serve` restarted.
- Live: two notes added one after another to IMG_0475.MOV both stayed, and deleting one returned 204.
- **A mistake while cleaning up, put right.** The dev library held the user's own note "приліт" on IMG_0475.MOV, written in the UI after 044 and moved by the migration. My cleanup script deleted it together with the two test notes. The pre-migration backup `data/backups/20261223-193949` showed that it was the only note. It was restored with its id 1 and the time of the migration, and the test notes were deleted.
- The frame was checked by tests only, not by hand in the browser.

## Known issues and next steps

- There is no keyboard way to select many files besides checkboxes and Shift+click. The user did not choose shortcuts (Cmd+A, Esc) this time.
- A frame touches only loaded rows. The grid loads more pages as the frame scrolls down, so long frames should reach them, but this was not checked by hand.
- In `q`, SQLite matches non-ASCII letters in notes only in the same case.
- Next: phase 10, the series opening. Its iterations are renumbered 048–051.
