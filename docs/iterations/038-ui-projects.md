# 038 — The UI in a project (phase 8, iteration 3)

- **Date:** 2026-12-22
- **Goal:** Open the web UI in a project (vision D14): its pages show only the project's files, its bounds and series are edited there, and a file from the whole library can join a project.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| video-production-studio | iteration-038-ui-projects (from 037) | a543ab9 → 668a519 | UI 68 passed (was 60); server 60 passed |
| universal-video-analyzer | iteration-038-ui-projects (from 037) | 88f15e5 → 35e48ff | 528 passed (was 527) |
| AI Video Studio (workspace) | iteration-038-ui-projects (from 037) | ab20598 → this commit | — |

## Summary

The app opens on **Projects**. A project's pages live under `/p/<first 8 characters of its ID>/…`, so two projects are two tabs and a rename does not break links. Inside a project, Library, Search (both modes), Processing and Studio show only its files; **Folders** edits its bounds and series. The sidebar's switcher opens another project or the **Whole library**, which keeps Sources and Taste (sources are scanned once, ratings are shared). A file's page lists its projects and adds it to another one by hand, the "whole library → add to project" path of D14. Studio's whole-library page now holds series only; episodes are made in projects, and the old endpoints that created episodes without a project are gone.

## Changes by repository

**video-production-studio (UI)**
- `lib/scope.ts`: `useScope()` reads `:project` from the route and gives `path()` to keep links inside it; `projectSlug()`.
- `App.tsx`: `/projects`; the library pages (library, asset, search, processing, collections, episode) mounted both at the root and under `/p/:project`, plus `/p/:project/studio` and `/p/:project/folders`; `/` and unknown paths go to `/projects`.
- `AppLayout`: project switcher ("Whole library" and the projects), "All projects" link; project navigation is Library, Search, Studio, Processing, Folders.
- New pages: `ProjectsPage` (cards with files, episodes and series; create with a folder and a series, then open it), `ProjectFoldersPage` (folders with remove; add a folder, optionally as a new source that is scanned first; the series choice; files added by hand), `ProjectStudioPage` (episodes with create, collections).
- `ProjectMembership` on the asset page: the file's projects linking to it inside each, add to another project, remove one it was added to by hand.
- Scoped: `useAssets`, `useStats`, `useSearch`, `useMoments`, `useJobs`, `useJobSummary`, `useStudioCollections`/`useCreateStudioCollection` take the project; links in cards, results, shots, collections and episodes use `path()`. In a project, Processing hides "retry all failed" (a whole-library action).
- Studio pages: `StudioPage` lists series and points to projects; `SeriesPage` lists the series' projects and its episodes, each opening in its project (`episodePath()`); episode breadcrumbs lead to the project's studio.
- New hooks: `useProjects`, `useProject`, `useCreateProject`, `useSetProjectSeries`, `useAddProjectFolder`, `useRemoveProjectFolder`, `useProjectAsset`, `useProjectEpisodes`, `useCreateProjectEpisode`. Removed `useStudioEpisodes`, `useCreateStudioEpisode`.
- Tests: `pages/projects/Projects.test.tsx` (7: create and open, narrowed library and navigation, switching to the whole library, search, processing, episode creation, folders and series, a file's projects); App, Studio and Series tests follow the new behavior.
- `README.md`: projects in the Pages section.

**video-production-studio (`server/`)**
- Removed `POST /series/{id}/episodes` and `POST /episodes`; `create_episode` needs a project. `ProjectSummary.added` (files added by hand, from UVA).

**universal-video-analyzer**
- `project` on `/stats` and `/jobs/summary`; `AssetDetail.projects` (`id`, `name`, `added`). README.

## Contract changes (API, schemas)

- UVA: `AssetProject`, `AssetDetail.projects` (required); `project` query on `/stats`, `/jobs/summary`.
- Studio: `ProjectSummary.added`; two creation endpoints removed (see above).

## Verification

- UI: `npm run lint`, `typecheck`, `test` (68), `build` pass. Server 60, UVA 528 passed.
- Smoke test on copies of the dev library and studio data (UVA on 8775, Studio on 8776): `/projects` lists the six projects with series and counts, `PATCH` joins "Test trip" to the series "Японія", an asset's detail lists its three projects (one by folder, two added by the 037 migration), `/stats?project=` gives the project's 20 files, and `POST /projects/056bb8d6/episodes` creates an episode there.
- Not looked at in a browser: the layout of the new pages and the switcher was checked only through the tests.

## Known issues and next steps

- A file can be added to a project only from its page; Search in the whole library has no "add to project" button per result.
- Processing in a project cannot retry all of its failed jobs at once (UVA's retry-failed has no project filter); single jobs can be retried.
- Collections made before projects that the migration could not place stay visible only in the whole library's collections page.
- The real `server/data/episodes` is still not migrated (see 037).
- Next: 039, a project made of the footage used in a series (the intro case), and an agent run through a project.
