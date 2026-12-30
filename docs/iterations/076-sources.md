# 076 — Single files and a folder dialog for project sources (phase 14, iteration 5)

- **Date:** 2026-12-25
- **Goal:** The user's bug 4 (`bugs-ideas.txt`), also phase 11's deferred item: add a single file to a project, not only a folder, and choose files or folders in a dialog instead of typing the whole path.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | iteration-076-sources | 6711e1e → e0d5797 | 577 passed (was 574) |
| video-production-studio | iteration-076-sources | e004a52 → bd87185 | UI 141 passed (was 140) |
| AI Video Studio (workspace) | iteration-076-sources | baf4a66 → (see `git log -1`) | — |

UVA's branch starts from `main` (last code change 059); VPS and the workspace continue the stacked branches.

## Summary

**Single files (UVA).** `POST /projects/{p}/files {path}`:
- A file the library already has joins the project at once, like adding it from the Library.
- A new file is imported **alone, not its folder**. A scan job with `file` and `project_id` runs `scan_directory(…, only=file)`, which registers only that file and marks nothing missing. The handler then adds the file to the project, and analyzes it fully when the project is in full mode.
- Refused: a missing file, a file that is not video, photo or audio, and a symbolic link (D9).
- **Its source.** The file needs a source (scan root):
  - It uses the closest existing source.
  - When there is none, it uses a new source for its folder, labelled "Files added by hand", so siblings are not imported.
  - When a folder under such a source later joins a project, that folder becomes a source of its own and is scanned, and a label on that same folder is cleared.
  - A folder inside an ordinary source is still not scanned again (036's rule kept).

**Browsing (UVA).** `GET /browse?path=` lists the folders and media files of a folder, folders first, by name:
- each file has its kind and whether the library has it;
- at most 2,000 entries, with `truncated`;
- hidden names and symbolic links are left out;
- `parent` is the folder above.
- Without a path it gives the places: Home and every drive in `/Volumes` (the startup disk's link there is skipped).
- The API listens on localhost only, as before.

**UI:**
- `PathPicker` is a dialog with the places on the left and the folder on the right: Up, the path, folders to open, media files with Add (marked "in the library" when known), and "Choose this folder".
- **Folders page:** the card "Add a folder or a file" has the path field (typed or pasted), Browse…, **Add file** and **Add folder**. Choosing in the dialog adds at once.
  - A status line says what was added; a new file joins once it is scanned (Processing).
  - The project's count of files added by hand includes such files.
- **New project:** Browse… beside the folder field picks the folder.

## Changes by repository

### universal-video-analyzer
- `ingestion/scanner.py`: `scan_directory(…, only=)`.
- `ingestion/sources.py`: `queue_scan(…, file=, project_id=)`; waiting jobs are matched on the same file and project too.
- `jobs/handlers.py`: `handle_scan` passes `only` and links the imported file (`projects.link_imported_file`).
- `catalog/projects.py`: `FILES_ONLY`, `_link`, `add_file`, `link_imported_file`; `_add_folder` scans a folder under a files-only source as its own source.
- `catalog/browse.py` (new): `places()`, `browse()`.
- `catalog/schemas.py`: `FileRequest`, `BrowseEntry`, `BrowsePlace`, `FolderListing`.
- `api/app.py`: `POST /projects/{project}/files`, `GET /browse`.
- `docs/openapi.json` regenerated.
- Tests: a one-file scan leaves the other files and marks nothing missing (and refuses a file outside the folder); adding by path (known file at once; a new one queued alone with its labelled source, then imported and linked without its sibling; adding the folder later scans it and clears the label; a missing file and a text file refused); browsing (places, folders first, media only, parent, a missing folder refused).

### video-production-studio
- `src/api/schema.d.ts` regenerated; `src/api/client.ts`: `FolderListing`, `BrowseEntry`; `src/api/queries.ts`: `useAddProjectFile`, `useBrowse`.
- `src/components/project/PathPicker.tsx` (new).
- `src/pages/projects/ProjectFoldersPage.tsx`: the folder-or-file card with Browse…, Add file and Add folder.
- `src/pages/projects/ProjectsPage.tsx`: Browse… for the new project's folder.
- Tests: the Folders page adds a file chosen in the dialog (Media → "in the library" → Add) and a folder (Media → Georgia → Choose this folder), with the requests checked; the existing test uses the new label.

## Contract changes (API, schemas)

- New: `POST /api/v1/projects/{project}/files` (`{path}` → `Project`), `GET /api/v1/browse?path=` (→ `FolderListing`).
- Scan jobs may carry `file` and `project_id`.

## Verification

- UVA `pytest` 577 passed. UI `npm run lint`, `npm run typecheck`, `npm test` 141 passed, `npm run build`.
- On the dev library, `GET /browse` listed `experiments/016-resolve-import/media` with its four files known to the library. Headless Chrome showed the dialog on the Folders page with Home → Documents and its folders. Nothing was added there, so the dev library was not changed. A single new file was not imported by hand: the scan job is covered by the tests.

## Known issues and next steps

- A file new to the library shows in the project only after its scan job ran; the page says so, but there is no list of pending files.
- The places are Home and the drives; the startup disk outside Home is reached with Up.
- Files added by hand are counted but not listed on the Folders page (they show in the Library).
- Next: **077 (14.6)** — remove the series opening (the user's decision in 072) and record the decision replacing D17.
