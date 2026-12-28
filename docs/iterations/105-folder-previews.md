# 105 — Pictures on the Folders page (phase 18, iteration 5)

- **Date:** 2026-12-28
- **Goal:** "Added by hand" rows show a picture or the icon of the file's kind, and the "Browse…" dialog shows icons by kind instead of one file icon.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-105-folder-previews | 2dac6fd → a19f6ef | UI 166 passed |
| workspace | iteration-105-folder-previews | see `git log -1` | — |

UVA and the studio server are unchanged.

## Summary

A file in the project's **Added by hand** list now has a small picture
(its thumbnail) or, when it has none, the icon of its kind: a film strip
for video, a picture for a photo, a waveform for audio. The **Browse…**
dialog on the same page shows those icons for files too, instead of one
generic file icon, so a folder with videos, photos and sound reads at a
glance.

## Changes by repository

### video-production-studio

- UI `src/pages/projects/ProjectFoldersPage.tsx`: new `FilePreview` — a
  48×48 rounded box with the file's thumbnail (`object-cover`,
  `loading="lazy"`, `data-testid="added-preview-<id>"`) or its kind's icon
  (`data-testid="added-icon-<id>"`); the row's link holds the picture and
  the file name.
- UI `src/components/project/PathPicker.tsx`: a file entry uses
  `KIND_ICONS[entry.kind]` (film, photo, waveform; `data-testid="entry-icon-<kind>"`)
  instead of `File`. `BrowseEntry.kind` already carries `video`, `image`
  or `audio` in UVA's answer, so the API did not change.
- Tests: `Projects.test.tsx` — the browse dialog lists a video and an
  audio file and the test finds `entry-icon-video` and `entry-icon-audio`;
  the "Added by hand" test gives one file no thumbnail and checks that the
  other shows `added-preview-asset-9` with its poster URL and this one
  shows `added-icon-asset-8`.

## Contract changes

None: no API, schema or MCP change.

## Behavior changes

- Files without a preview yet (a fresh import, a photo without a poster)
  show their kind, not a blank box.
- The media panel and the episode's media picker are unchanged: they
  already showed pictures.

## Upgrade notes

None.

## Verification

`npm run lint`, `npm run typecheck`, `npm test` (166 passed) and
`npm run build` passed. In the browser (`./dev.sh --scratch --restart`,
the "Test trip" project) the "Added by hand" rows showed 48×48 pictures
from `/files/poster` and `/files/thumbnail`. Every added file in that
project has a picture, so the icon branch was not seen in the browser;
the test covers it. The Browse dialog's icons were not opened in the
browser either — the test covers them.

## Known issues and next steps

- `SourceSwitch` (`components/project/SourceSwitch.tsx`) is still the
  hand-made switch (D27 debt); the last item of the phase is next.
- Next: 106 — manual checks in Resolve of a vertical episode (frame,
  titles, PiP) and the phase close.
