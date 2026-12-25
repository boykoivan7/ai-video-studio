# 088 — Adding and trimming footage (phase 16, iteration 3)

- **Date:** 2026-12-25
- **Goal:** Items 7, 8 and 9 of the editor feedback in `bugs-ideas.txt`, as agreed in D24: no Length switch (a new clip takes the shot at the monitor's playhead, and "Add whole file" takes the whole file); audio files in the media panel; the trim dialog applies only on Save.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-088-add-trim | 727967e → e431223 | UI 152 passed (server unchanged) |
| workspace | iteration-088-add-trim | e44256f → this commit | — |

UVA and the studio backend are unchanged.

## Summary

The Length switch (Typical / Shot / Whole file) is gone from the media
panel and the footage dialogs; the plan's usual length is still the
starting point for a photo or a spoken line without marks, and for
"Typical" there is no longer a choice to make. Without in and out marks a
new clip (Insert, Overwrite, Place as overlay, Append) now takes the shot
at the monitor's playhead: a shot, take or line chosen from the list stays
whole (a line with its air), a file with a shot paused in the monitor takes
that shot, and a file from the grid or paused where it has no shot (or a
photo or a short file) is taken whole. In and out marks still win, and
Replace still keeps the clip's length around the new shot. A new command
**Add whole file** appends the file end to end to V1, whatever its shots
and marks. Sound files now appear in the media panel (Browse lists audio,
the monitor plays them and takes marks) with only the sound action, "Add
audio", which puts the whole file on the first free audio track; dropping
an audio file on any track does the same. The trim dialog no longer edits
the plan while it is open: its changes stay in the dialog and apply as one
undo step on **Save**; Cancel and Esc discard them.

## Changes by repository

### video-production-studio

- `timeline.ts`: removed `Span` and `sized`; new `taken(found)` (marks,
  shot/take whole, line → null, paused file → its shot, else the whole
  file, photo → null) and `wholeFile({ duration })`.
- `FootagePicker.tsx`: `Footage.media` (from `fromAsset`); `FootageAction`
  has `audio` and `audioLabel`; new `actionsFor(actions, media)` keeps the
  sound actions for an audio file (with `audioLabel` as the button text)
  and the others for a picture; `SpanSwitch` removed; the card label for
  an audio file reads `Audio · m:ss`.
- `FootageDialog.tsx`: the dialog's `span`/`typical`/`onSpan` props and
  `SpanSwitch` removed; `BrowsePane` takes `audio` (the media panel passes
  it): the Kind filter gains "Audio" and the default label reads "Videos,
  photos and audio"; a sound file plays in an `<audio>` monitor
  (`data-testid="source-monitor"`) and takes marks like a video; a photo or
  an audio file gives the whole file from the monitor; the status line no
  longer mentions Length ("the shot at the playhead is used (a photo or a
  short file whole)", for sound "the whole file is added").
- `MediaPanel.tsx`: props `span`/`typical`/`onSpan` removed; passes `audio`
  to `BrowsePane`; help text describes the new rule, "Add whole file" and
  audio files.
- `EpisodeEditor.tsx`:
  - `replaceWith` uses `replacement` (or `exactly` for marks) directly;
    `clipOf` uses `insertion` and `taken`;
  - every command (`insert`, `overwrite`, `append`, `whole`, `place`) sends
    an audio file to `audioOnly(footage, 2, t)`; a drop on a lane does the
    same with the dropped lane for a sound file;
  - new `whole` command (`wholeFile` through `exactly`), panel actions
    "Add whole file" and "Audio only" (`audioLabel: 'Add audio'`, audio
    only);
  - dialog descriptions updated (Replace: keeps the clip's length unless
    marks; overlay, Insert clip and Insert at: the shot at the monitor's
    playhead);
  - the trim dialog's `onSave` applies the range only when it changed (one
    undo group `trim-dialog-<id>`) and closes; `onClose` discards.
- `TrimDialog.tsx`: the wrapper keeps `{start, end}` in local state for
  `TrimPanel`; the header says "Changes apply when you press Save; Cancel
  or Esc discards them."; the footer has **Cancel** and **Save** (Esc closes
  through the dialog's `onOpenChange` and discards).
- Tests:
  - `timeline.test.ts`: `sized` tests replaced with `taken` and
    `wholeFile` tests;
  - `EpisodePage.test.tsx`: "Done" clicks in the trim dialog changed to
    "Save"; the Length test rewritten ("takes the shot at the monitor’s
    playhead, and the whole file on request": append gives 0:06.0–0:14.0,
    "Add whole file" gives 0:00.0–0:20.0, no Length radiogroup); a new
    test lists an audio file in the media panel (audio monitor, only the
    sound action, "Add audio" puts `music.m4a` on A2 at 0:00.0); a new
    test keeps trim edits until Save (Cancel and Esc discard, Save applies
    3.96 s, one undo restores the clip).

## Contract changes

None. The plan stores the same clips, audio, overlays and titles; OTIO
export is unchanged.

## Verification

UI: `npm run lint`, `npm run typecheck`, 152 tests and `npm run build`
passed. No browser check: look at the audio monitor and the new trim
buttons with `./dev.sh --restart`.

## Known issues and next steps

- A sound file in the panel uses the sound-only actions even in a dialog
  (dialogs do not list audio, so this can only happen from the media panel).
- Next: 089 — text styling (D25; designs for the accent were agreed with
  the user before the code).
