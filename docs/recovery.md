# Backup, restore and recovery

Where the data lives, what to back up, and how to get back to a working
state. Everything is local; nothing here needs a server or a network
account. See also `status.md` ("Running it") for starting the apps.

## What lives where

| What | Where | Can it be rebuilt? |
|---|---|---|
| Library catalog (assets, jobs, transcripts, shots, tags, projects) | UVA database: `UVA_DATABASE_URL`, default `universal-video-analyzer/data/analyzer.db` | Only by rescanning and re-analyzing the originals (slow: about a minute per file) |
| Transcriptions | `UVA_TRANSCRIPTION_OUTPUT_DIR`, default `universal-video-analyzer/data/transcriptions/` | By transcribing again |
| Studio data (series, projects, episodes, plans, versions, collections, final edits) | JSON files under `STUDIO_EPISODES_DIR`, default `video-production-studio/server/data/episodes/` | Not from the database; back up the folder |
| SSD cache (proxies, previews, keyframes, extracted audio) | `UVA_CACHE_DIR`, default `universal-video-analyzer/data/cache/` | Yes, from the originals (needs their drives online) |
| Studio render caches | `_title_cache/`, `_still_cache/`, `_pip_cache/` under the episodes folder | Yes, at the next export |
| Models (Whisper, vision, embeddings, aesthetic) | `universal-video-analyzer/data/models/` | Download again; not in git |
| Original media | External drives | Never touched by the tools; back them up separately |
| Logs | UVA log directory; `STUDIO_LOG_FILE`; `.dev-logs/` from `dev.sh` | No need |

Original media files are never modified. Backups cover the database and
transcripts, not the originals.

## Library database: backup

Run while anything is running; the SQLite backup API takes a consistent
copy and checks its integrity:

```bash
uva backup                  # database only
uva backup --with-transcripts   # also archive the transcription files
uva list-backups            # prints the backup folders, newest last
```

Each backup goes into its own timestamped folder under `UVA_BACKUP_DIR`
(default `data/backups/`). Old backups are never deleted: remove them by
hand when they are no longer needed. `uva init-db` makes a backup by itself
before upgrading an existing database (`--no-backup` skips it).

## Library database: restore

```bash
uva restore data/backups/20261227-143000          # asks for confirmation
uva restore data/backups/20261227-143000 --yes    # no question
```

`restore` first backs up the current database, so the restore itself can
be undone. If the backup contains transcripts, they are extracted into the
transcription folder and overwrite files with the same name. Run
`uva init-db` afterwards if the backup uses an older schema.

If there is no usable backup: scan the folders again (`uva scan` or add the
source in the UI). Originals are untouched, so analysis repeats and
recreates the library; user tags, ratings, places set by hand and analysis
results of the lost database are made again. Studio data lives in its own
files and is not lost with the database.

## Studio data

Series, projects, episodes, plan versions, collections and final edits are
plain JSON files under `STUDIO_EPISODES_DIR`. To back them up, copy that
folder (for example with Time Machine or `cp -R`). Removing a project or a
folder moves its episodes and collections to
`data/episodes/_trash/<time>-<project>/` instead of deleting them; a file
removed by mistake can be copied back from there.

## Scratch mode and the dev library

Try writes, migrations and saving tests without touching real data.

- **Scratch database:** export the variables on their own line and confirm
  the database path before any other command:

  ```bash
  export UVA_DATABASE_URL="sqlite:////tmp/uva-test.db" UVA_TRANSCRIPTION_OUTPUT_DIR=/tmp/uva-out
  uva status | grep -q /tmp/uva-test.db || exit 1
  ```

- **Dev library:** `source universal-video-analyzer/data/dev/env.sh` selects
  `data/dev/library.db`; `dev.sh` refuses to start unless `uva status`
  shows that database.
- **Scratch episodes:** `./dev.sh --scratch` puts Studio data in
  `video-production-studio/server/data/episodes-scratch/`; real episodes
  stay untouched.
- **Scratch cache:** set `UVA_CACHE_DIR` to a temporary folder for the test.

## Caches

Deleting cache folders is always safe: the library catalog keeps the
original paths, and the tools rebuild what they need from the originals.

- **UVA cache:** limited by `UVA_CACHE_MAX_BYTES` (20 GB by default). The
  worker removes least recently used proxies and extracted audio when over
  the limit; previews, waveforms and shot keyframes stay, so browsing still
  works while a drive is offline. Files used within
  `UVA_CACHE_MIN_AGE_HOURS` (24) and files of assets with queued or running
  jobs stay.

  ```bash
  uva cache show                  # size, limit, bytes by role
  uva cache prune                 # prune to UVA_CACHE_MAX_BYTES now
  uva cache prune --dry-run       # only show what would go
  uva cache rebuild               # queue proxies and audio again after files were evicted
  ```

  `uva cache rebuild` needs the original drives online. Until then, an
  asset whose proxy was removed has no player.
- **Studio render caches:** `_title_cache/`, `_still_cache/` and `_pip_cache/` are pruned
  after export to `STUDIO_TITLE_CACHE_MAX_BYTES` (2 GB) and
  `STUDIO_STILL_CACHE_MAX_BYTES` (512 MB), keeping the current export's
  files. They can be deleted at any time; the next export renders again.

## Stuck jobs and restarts

- Jobs left running by a crashed or killed worker return to the queue by
  themselves after `UVA_JOB_STALE_MINUTES` (5) without a heartbeat; running
  workers check every minute. By hand: `uva jobs recover` and
  `uva jobs retry --failed`.
- After changing UVA code, restart `uva serve`: an old worker fails jobs of
  job types it does not know. `./dev.sh --restart` stops the servers on the
  ports first; `dev.sh` warns when a running `uva` or `studio` is older than
  its code. Logs of `dev.sh` servers: `.dev-logs/{uva,studio,ui}.log`.
- Jobs whose original drive is unplugged wait instead of failing; they
  run when the drive is back.
- A leftover `llama-server` (the vision model) holds about 2.8 GB on the
  8 GB machine; check with `ps aux | grep llama-server` and stop it if it
  stays after the jobs ended.

## After an upgrade

1. Update the code in `universal-video-analyzer/` and `video-production-studio/`
   (the current code is on the iteration branches; see `status.md`).
2. UVA: `source activate.sh`, `python -m pip install -e ".[dev]"` if
   dependencies changed, then `uva init-db` (it backs up first and applies
   migrations).
3. Restart `uva serve` and `studio serve` (`./dev.sh --restart`).
4. UI: `nvm use`, `npm install` if dependencies changed, `npm run build`
   for a production build; `npm run api:types` and `npm run studio:types`
   only after contract changes (already committed).
5. If the database reports an outdated schema in the UI: run `uva init-db`.
