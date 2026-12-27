# 101 — shadcn controls (phase 18, iteration 1)

- **Date:** 2026-12-27
- **Goal:** D27: the pages use the shadcn components in `src/components/ui/`; every native `<select>`, hand-made checkbox and hand-made switch becomes Select, Checkbox or ToggleGroup.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-101-shadcn-controls | fa77436 → 554b5b1 | UI 161 passed |
| workspace | iteration-101-shadcn-controls | this commit | — |

UVA and the studio backend are unchanged.

## Summary

`npx shadcn@latest add select checkbox toggle-group` added
`select.tsx`, `checkbox.tsx`, `toggle.tsx` and `toggle-group.tsx` (style
base-nova, on `@base-ui/react`). The 18 native `<select>` elements in ten
files, the three checkboxes and the editor's hand-made "Look in" switch
are now shadcn controls; no native select or checkbox is left in `src/`.
A new `Choice` wrapper keeps a select a one-line change: it takes a
label (the control's accessible name), a value, an `onChange` with a
string, plain options and optional groups (a native `optgroup`, as the
Place filter uses for countries). Tests open the popup and click an
option through a new `chooseOption` helper; assertions read the trigger's
text instead of a native value.

## Changes by repository

### video-production-studio

- `src/components/ui/`: `select.tsx`, `checkbox.tsx`, `toggle.tsx`,
  `toggle-group.tsx` from the shadcn registry.
- `src/components/Choice.tsx`: the wrapper (`label`, `value`, `onChange`,
  `options`, `groups`, `id`, `className`, `disabled`, `size`) and
  `optionsOf(pairs)` for the `[value, label]` lists in `@/titles/styles`.
- Replaced, file by file:
  - `AppLayout.tsx`: the project switcher ("Project");
  - `LibraryFilters.tsx`: Sort and Place (Place keeps its country groups
    and the "All of <country>" entries);
  - `ProjectFoldersPage.tsx`: Series (Independent or a series);
  - `ProjectRequestsPage.tsx`: the stock Type and the "Accepted sources"
    checkboxes;
  - `ProjectsPage.tsx`: Series when creating a project;
  - `AddSelectControl.tsx`: the collection of a select;
  - `EpisodeEditor.tsx`: Template, Design, Icon, Animation and Font of
    the selected title;
  - `EpisodePage.tsx`: Version;
  - `FootageDialog.tsx`: Kind, Tag and Place (its own `Select` wrapper is
    gone);
  - `SeriesPage.tsx`: Design, Icon, Animation in a style form, and Sting.
- `FootagePicker.tsx`: `ScopeSwitch` is a `ToggleGroup` (single choice,
  joined outline items) instead of buttons with `role="radio"`.
- `AssetCard.tsx`, `QuickLook.tsx`: the selection checkboxes.
- `src/test/choice.ts`: `chooseOption(trigger, name)` opens a Choice and
  clicks the option with that name (a string or a regular expression).
- Tests: `Selection.test.tsx` (checkboxes through `toBeChecked`, Place
  through the popup), `LibraryPage.test.tsx` (Sort shows its label),
  `Projects.test.tsx` (project switcher and Series), `ProjectRequests.test.tsx`
  (stock Type), `SeriesPage.test.tsx` and `EpisodePage.test.tsx` (design,
  icon and animation names; Version by its `v1 ·` label).

## Contract changes

None.

## Behavior changes

- Selects show the chosen item's label in the trigger and open a list
  popup; the keyboard works as Base UI's Select does (arrows, type-ahead,
  Enter, Escape).
- The "Look in" switch is a toggle group: pressing the chosen scope again
  keeps it (one scope at a time).
- A hand-made checkbox in a card is a `role="checkbox"` element with
  `aria-checked` instead of a native input.

## Upgrade notes

New UI in this phase uses `Choice`, `Checkbox`, `ToggleGroup` and the
other shadcn components. Add more with `npx shadcn@latest add <name>`.

## Verification

UI: `npm run lint` (Biome), `npm run typecheck`, 161 tests and
`npm run build` passed. In the browser (`./dev.sh --scratch --restart`)
the project switcher, the Series choice on Projects, the Place filter
with its country groups on Library, the "Accepted sources" checkboxes on
Requests and the "Look in" toggle group in the editor rendered and
worked; the options of the project switcher and the Place filter opened.
No manual check of the Font, Sting and version selects in the browser.

## Known issues and next steps

- `SourceSwitch` (`components/project/SourceSwitch.tsx`, "This project /
  Whole library / Series footage") is still a set of buttons with
  `aria-pressed`, not a `ToggleGroup`; it was not in the plan of 101.
- Next: 102 — the episode's frame size (D26).
