# 085 — Phase 15 review fixes (phase 15, iteration 7)

- **Date:** 2026-12-25
- **Goal:** Fix the defects a review of phase 15 found before phase 16 starts.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-085-titles-fixes | 08d1dc9 → 7cdc12f | Server 132, UI 148 passed |
| workspace | iteration-085-titles-fixes | 75e1c70 → this commit | — |

## Summary

A code review of 079–084 found that an agent save reset every title's
style, animated titles were rendered at 30 fps whatever the timeline rate,
and the editor let titles overlap and could not play past V1. These and
smaller issues are fixed.

## Changes by repository

### video-production-studio

- MCP `save_edit_plan` keeps each resent title's style (matched by template
  and text, else template, track and time). A new series title takes the
  series ident style. `describe_changes` reports titles added, removed,
  retyped, moved, lengthened or restyled.
- Titles render at the timeline frame rate, so OTIO title clips are whole
  timeline frames (D11). Export renders all missing titles in one Remotion
  run (`render.mjs --jobs`, one bundle) with a timeout. Missing renderer
  files and missing renders are `StudioError`s. The cache key includes the
  frame rate and `package-lock.json`. Title length is 0.1–60 s.
- Font uploads are written atomically. `get_episode(place_at=)` answers when
  there is no plan.
- Editor: a title cannot be moved, trimmed or retimed onto another title or
  an overlay on its track; its edges trim it. A template change keeps font,
  colours and animation and resets only size and position. An empty text or
  number field leaves the plan unchanged. Text edits end their undo step on
  blur. Place titles are placed after the suggestion arrives. Place and
  caption buttons have their own icons.
- Player: audio, overlays and titles after V1's end play on over black
  (the "V2 stops at the end of V1" bug). Title previews keep their player
  while dragged. Fonts load once per file and fall back to Helvetica/Arial.
  Fades last 0.4 s (at most a quarter of the title) at any frame rate.
- Found by the user after the first commit (82bfb02): Delete with only a title
  selected removed the clip under the playhead (the selection left titles
  out), and Space after clicking Add title added another title (the button
  kept the focus). Toolbar buttons and title blocks no longer take focus from
  a click.
- Titles vanished after a reload for the user: the running `studio serve`
  predated 080 and silently dropped the unknown `titles` field. `UserPlan`
  now refuses unknown fields (422) instead (3c70f36).
- Photos showed "Media Offline" after their first frame in Resolve. Tests
  with synthetic stills (`server/data/still-check/`, ignored) showed the
  cause: clips on V1 whose source range ended 1–4 frames past their file
  (an end rounded up against a rounded-down duration). With any such clip in
  the timeline, Resolve showed the stills offline. The export now keeps every
  source range inside its file: it starts the clip earlier to keep its length
  and sync, and shortens it only when the file is shorter (acc13b1). That was
  not enough: a synthetic copy of the user's export still showed its photos
  offline, while one differing only in clip positions did not, and video
  clips always played. The export now renders each photo into
  `_still_cache/` under the episodes directory (`stills.py`): H.264 tuned for
  stills (about 2 MB for 10.7 s), or ProRes 4444 for PNG to keep
  transparency, once per file, length and frame rate. The OTIO references
  the clip; originals are untouched (7cdc12f).
- Series page: the font field is cleared after an upload; the sting search
  waits 300 ms after typing.

## Contract changes

`TitleClip.length` is limited to 0.1–60 s (OpenAPI regenerated; the UI types
are unchanged). MCP tool definitions are unchanged at 5,443 characters.

## Verification

Server pytest: 132 passed. UI lint, typecheck, 148 tests and build passed.
A real batch render of a PNG and an animated place title at 25 fps took
18.6 s in one run (about 806 MB peak); the MOV is ProRes 4444 at 25 fps with
50 frames for 2 s, and a second call came from the cache in 0.01 s. No
headless Chrome was left running.

## Known issues and next steps

- Resolve import of the 079 samples is still unchecked by the user.
- The review's note that the series form sends invalid numbers was wrong:
  the browser validates the submit. Colour values are not validated on the
  server (the form uses colour pickers).
- The title and photo caches are never pruned.
- The user confirmed in Resolve that the photo clips play for their whole length (2026-12-25).
- Next: phase 16 from 086.
