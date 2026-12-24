# 048 — Finder-like selection and Quick Look (phase 9, follow-up)

- **Date:** 2026-12-23
- **Goal:** The user found three problems in Library after 047:
  - a frame should select cards (and take them out again) without first choosing a card by hand;
  - while selecting, a click must not open the video;
  - culling needs a quick look as in Finder: hold Space, move through the videos with the arrows, and see each video with its main facts.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-048-quick-look (from `iteration-047-library-refinements`) | 7a88563 → 47325fb | UI 83 (was 80), server 64 (unchanged) |
| AI Video Studio (workspace) | iteration-048-quick-look (from `iteration-047-library-refinements`) | a69d79f → this commit | — |

UVA is unchanged: it stays on `iteration-047-library-refinements`.

## Summary

**Selection as in Finder.**
- Cmd/Ctrl+click on a card toggles it, even when nothing is selected yet. Shift+click selects a range.
- While files are selected, a plain click on a card toggles it instead of opening the file. A double click opens it. While files are selected, every card shows its checkbox.
- A frame can start anywhere over the grid, on a card or in the empty space below the cards: the grid area is at least 60% of the window high. It works in one of three modes:
  - a plain frame replaces the selection;
  - with Shift it adds to the selection;
  - with Cmd/Ctrl it inverts the cards it touches, which is how cards are taken out.
- A click on empty space clears the selection.
- The grid does not select text.

**Quick Look.**
- Space opens the card under the pointer, or the card last clicked or moved to, which has a faint ring.
- The dialog shows:
  - the proxy, playing with its controls (an image for photos);
  - the duration, size, frame rate, capture time, place (with "approximate"), file size, tags, notes, the description and the speech summary;
  - "n of m", a "Selected" checkbox, Open and close.
- Keys:
  - ← and → move to the neighbouring file; ↑ and ↓ move by a row and do nothing at the first or last row, as in Finder;
  - the grid scrolls to keep the file in view;
  - X selects the file, Enter opens its page, and Space, Escape or a click beside the preview closes it.
- The arrow keys move the cursor without the dialog too, once a card was pointed at.
- Keys typed in fields and Space on a focused button keep their usual meaning.

**Fix.** Shift+click ranges computed their start inside React's state update, which may run after the anchor moved. With the new hover state queued in the same batch, the range was lost; a test caught it. The anchor is now read before the update.

## Changes by repository

**video-production-studio**
- `pages/library/AssetCard.tsx`:
  - the click rules and the double click;
  - `data-card`, and `onPoint` on hover and click;
  - the cursor ring.
- `pages/library/AssetGrid.tsx`:
  - the frame starts anywhere over the grid and has three modes (`BandMode`);
  - an empty click clears;
  - `current`, scrolling to the cursor's row, and `onColumns`.
- `pages/library/selection.ts`: frame modes (replace, add, toggle), and the range anchor fix.
- `pages/library/QuickLook.tsx` (new).
- `pages/library/LibraryPage.tsx`: the cursor, the keys and Quick Look.
- Tests in `pages/library/Selection.test.tsx`:
  - Cmd+click, clicks while selecting, and the double click;
  - a frame from empty space, a Cmd frame that inverts, and an empty click that clears;
  - Quick Look: Space, the arrows (also at the first row), X, Escape and Enter.
- README.

## Verification

- UI: lint, typecheck, 83 tests and the build pass.
- **Not checked in a real browser.** The machine has Chrome, but no automation tool such as Playwright, and nothing was downloaded. The frame, the click guard, autoplay and keyboard focus behave in jsdom only, so the user should try them by hand.

## Fix after the user's check

- **What the user saw:** after selecting a file from Quick Look, a white line appeared across the bottom of the window. Selecting brings up the selection bar under the preview, and the line came with it.
- **Likely cause:** the page became wider than the window, and Chrome showed a horizontal scrollbar. Scrollbars lie outside a `fixed` overlay, so the scrollbar stayed white. What exactly overflowed could not be confirmed without a browser.
- **Fix (47325fb):**
  - Quick Look renders into `<body>` through a portal;
  - it hides the page's scrollbars while open (`overflow: hidden` on `<html>`, restored on close);
  - the main area clips horizontal overflow (`overflow-x: clip`, which keeps the selection bar's `position: sticky` working).
- The Quick Look test checks that the page's overflow is hidden while open and restored after closing.
- **Waiting for the user to confirm in Chrome.**

## Known issues and next steps

- Autoplay with sound relies on the Space key press counting as a user gesture. Otherwise the browser starts the video muted or not at all, and the controls are there.
- There is no Shift+arrow to extend the selection, nor Cmd+A or Escape to clear it (not chosen).
- Quick Look covers the Library grid only. The series footage list and Search have none.
- Next: phase 10, the series opening, now numbered 049–052.
