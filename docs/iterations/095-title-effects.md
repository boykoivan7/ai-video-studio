# 095 — More title effects and optional icons (phase 16, iteration 10)

- **Date:** 2026-12-26
- **Goal:** The user reported that fade still moved up from below and asked for more text animations, more designs and things like location points. With the user: location pin becomes its own optional **icon** group (none by default) so more icons can be added later.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-095-title-effects | 5de7bf2 → d317e2d | Server 147, UI 159 passed |
| workspace | iteration-095-title-effects | 89b99bd → this commit | — |

UVA is unchanged.

## Summary

**Fade fixed:** fade now changes only opacity; it no longer shares the 24 px upward offset with slide. Slide up still rises 60 px from below.

**Four new designs** (accent colour), beside the six existing ones (line, underline, side bar, box, badge, none):
- **Quotes**: large quotation marks around the text, for captions.
- **Outline**: transparent text with an accent outline.
- **Glow**: soft accent glow around the letters.
- **Corner brackets**: thin accent corners around the text.

**Five new animations**, beside fade, none, slide, scale and typewriter:
- **Drop in**: falls 70 px from above with a small settle.
- **Pop**: springs from scale 0.6 to 1 and shrinks slightly on exit.
- **Wipe**: reveals left to right with a clip and closes to the right.
- **Blur**: goes from blurred to sharp and out to blurred again.
- **Letters**: letters rise and fade in one after another (word wrapping is kept).

**Optional icons:** an `icon` field on a title style, none by default, drawn before the text in the accent colour (the text colour inside a badge). Choices: none, location pin, dot, clock, calendar, camera, music, heart, star, flag. It is its own group, so more icons do not add design values.

All effects are drawn by the shared `SeriesTitle.tsx`, so the series page preview, the editor preview and the Remotion export use the same code. Text fit is measured against the frame (`data-title-frame`) through the extra design layers. Saved titles keep their old style (an old style without `icon` gets `none`); the render cache key already includes the whole style.

## Changes by repository

### video-production-studio

- Server `plan.py`: `TitleDesign` gains `quotes`, `outline`, `glow`, `corners`; `TitleAnimation` gains `drop`, `pop`, `wipe`, `blur`, `letters`; new `TitleIcon` (`none`, `pin`, `dot`, `clock`, `calendar`, `camera`, `music`, `heart`, `star`, `flag`); `TitleStyle.icon = "none"`.
- `server/docs/openapi.json` regenerated; UI `src/api/studio-schema.d.ts` regenerated with `npm run studio:types`.
- Server tests: `test_series_ident.py` checks the optional icon default, new design/animation/icon values through `PATCH /series/{id}`, unknown icon refused and `"none"` accepted; `test_title_render.py` checks the cache key changes with the icon.
- UI `src/api/studio.ts`: wider animation and design types, new `StudioTitleIcon`, `StudioTitleStyle.icon`.
- UI `src/titles/styles.ts`: lists `TITLE_DESIGNS` (quotes, outline, glow, corners added), `TITLE_ANIMATIONS` (drop, pop, wipe, blur, letters added), new `TITLE_ICONS`; `titleStyle` has `icon: 'none'`.
- UI `src/titles/SeriesTitle.tsx`: pure-opacity fade; drop, pop, wipe, blur and `<Letters>`; designs quotes, outline, glow and corner brackets; `TitleIconGraphic` with inline SVG icons; `icon` prop.
- UI `SeriesPage.tsx`: `DEFAULT_IDENT.icon`; Icon select beside Design and Animation in the shared style fields (ident, place, caption).
- UI `EpisodeEditor.tsx`: Icon select in the title panel (per-title override, reset with Reset to series style).
- UI tests: `SeriesPage.test.tsx` checks Icon default and saving corners/pop/pin for place and quotes/letters for caption; `EpisodePage.test.tsx` checks the series caption icon, override to star and saved style.

## Contract changes

`TitleStyle` (and `IdentStyle`) in the Studio API gain `icon`; `design` and `animation` allow the new values. The plan's title style stays hidden from the agent; MCP tool definitions are unchanged.

## Verification

Server pytest: 147 passed. UI `npm run lint`, `npm run typecheck`, 159 tests and `npm run build` passed. No browser or Remotion render check: the new designs, icons and animations were not looked at in the app. Check them with `./dev.sh --restart` on the series page preview and in the editor.

## Known issues and next steps

- Fade's old 24 px rise is gone; old titles that used fade will show a pure fade on the next preview/export.
- The icon is before the text only (no position or size choice); icons use the accent colour (text colour inside a badge).
- Next: no iteration agreed yet (phase 17, or the later local generation item).
