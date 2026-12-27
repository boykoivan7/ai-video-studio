# 102 — The episode's frame size (phase 18, iteration 2)

- **Date:** 2026-12-27
- **Goal:** D26: an episode has its own `width` and `height` (default 1920×1080), chosen on its page from six presets; the series and the project have no format.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-102-episode-format | 554b5b1 → ac4723b | Server 162, UI 162 passed |
| workspace | iteration-102-episode-format | this commit | — |

UVA is unchanged.

## Summary

An episode now stores its frame in `episode.json`: `width` and `height`,
1920×1080 by default, and the API sets them with `PATCH /episodes/{id}`.
The episode page has a **Format** control under the title with six
presets (16:9 1920×1080, 9:16 1080×1920, 1:1 1080×1080, 4:5 1080×1350,
16:9 4K 3840×2160, 9:16 4K 2160×3840) and a line that states the size and
that the player, the titles and the Resolve overlay values follow it. The
agent sees the frame in `get_episode` (a `Frame: 1080×1920` line); no
tool parameter was added and the tool definitions stay at 7,982
characters. Old episodes open at 1920×1080.

## Changes by repository

### video-production-studio

- Server `episodes.py`: `Episode.width` and `Episode.height`
  (`Field(1920, ge=16, le=8192)` and `1080`), `DEFAULT_WIDTH`,
  `DEFAULT_HEIGHT`, `MIN_FRAME`, `MAX_FRAME`; `update_episode(width=…,
  height=…)` re-validates the episode so a bad size is refused.
- Server `api.py`: `UpdateEpisode` takes `width` and `height`
  (16–8192); the PATCH passes them on. `server/docs/openapi.json`
  regenerated; `npm run studio:types` in the UI.
- Server `mcp_server.py`: `get_episode` adds `Frame: <width>×<height>`.
- UI `src/lib/frame.ts`: `FRAME_PRESETS` (the six presets, value
  `widthxheight`), `frameValue`, `frameOptions` (adds a plain entry for a
  size that is not a preset) and `frameSize`.
- UI `src/pages/studio/EpisodePage.tsx`: `EpisodeFormat` under the page
  header: `Choice` labelled "Format", the size hint and any save error.
- UI `src/api/queries.ts`: `useUpdateStudioEpisode` accepts `width` and
  `height`; `src/test/server.ts`: `makeStudioEpisode` has the default
  size.
- Tests: server `test_api.py` (`test_the_episode_frame_is_its_own_and_is_checked`:
  default, vertical, 422 for 8 px, the rest of the episode unchanged),
  `test_mcp.py` (the `Frame:` line in two expected outputs and
  `test_get_episode_shows_the_episodes_frame`); UI `EpisodePage.test.tsx`
  (`changes the episode format from the presets`: the trigger shows the
  default and a choice sends `{width: 1080, height: 1920}`).
- The test `test_the_final_edit_from_resolve_replaces_the_plans_used_clips`
  (097) needed a running UVA for the still-file lookup; it now patches
  `uva.get_asset` with the fake library like its neighbour, so the server
  suite runs without UVA.

## Contract changes

`Episode` (in `EpisodeDetail` and episode lists) has `width` and
`height` (required in the schema, default 1920×1080 in old files);
`PATCH /api/v1/episodes/{id}` accepts `width` and `height` (16–8192).
Studio OpenAPI and `src/api/studio-schema.d.ts` regenerated. MCP tool
definitions unchanged; `get_episode` output gains one line.

## Behavior changes

- Changing the format saves at once and leaves the title, brief, plan and
  notes alone.
- `get_episode` always shows `Frame: 1920×1080` (the default is shown
  too, so the agent does not need to guess).

## Upgrade notes

The player, the titles and the export still use 1920×1080 and the fixed
16:9 preview until iterations 103 and 104.

## Verification

Server pytest: 162 passed (without a running UVA). UI: `npm run lint`,
`npm run typecheck`, 162 tests and `npm run build` passed. In the browser
(`./dev.sh --scratch --restart`) the Format control showed
"16:9 · 1920×1080" with the hint; the popup listed the six presets;
choosing 9:16 wrote `width: 1080, height: 1920` to the episode's
`episode.json` and the API returned them. The option was clicked through
the page script, not with the mouse.

## Known issues and next steps

- Presets exist only in the UI; the API accepts any size from 16 to
  8192 px on each side.
- Next: 103 — the frame in the editor (player, dragging, title previews,
  scaling from 1080).
