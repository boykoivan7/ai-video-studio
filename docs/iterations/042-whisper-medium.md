# 042 — Whisper medium for the dev library (phase 9, iteration 0)

- **Date:** 2026-12-22
- **Goal:** The user wants Whisper medium, not small. Switch the dev library to medium, transcribe its files again, and keep search from showing every line twice.

## Repositories

| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | iteration-042-whisper-medium (from `iteration-040-removal`) | b504e0e → 788b035 | 537 passed (was 536) |
| AI Video Studio (workspace) | iteration-042-whisper-medium (from `iteration-041-references`) | 9f8fe41 → this commit | — |

## Summary

UVA's default model was already medium (chosen in phase 1 because it recognizes Ukrainian better; README). Only the dev library's `data/dev/env.sh` (not in git) set `UVA_WHISPER_MODEL_PATH` to small, so all 23 dev transcripts were small. It now points to medium.

Transcriptions are kept per model, and the search index held every completed one. A medium transcription next to a small one would have shown each line twice in transcript search and in `find_moments`. `replace_transcript_segments` now removes the asset's other transcriptions' segments, so only the newest completed transcript is indexed (as `get_transcript` already used the newest); `reindex_transcripts` goes oldest first and ends the same way. Older transcript files stay on disk.

## Changes by repository

**universal-video-analyzer**
- `transcription/search.py`: `replace_transcript_segments` deletes the asset's segments before indexing the new transcription.
- Test: a newer transcript replaces the older one in search, also after `reindex_transcripts`.
- README: search indexes the newest transcript of each file.

**Local (not in git)**
- `universal-video-analyzer/data/dev/env.sh`: `UVA_WHISPER_MODEL_PATH` → `ggml-medium.bin`.
- Dev library: `uva create-transcriptions --model medium` (23 jobs, all completed, 3.6 s average against 1.5 s for small on these ~10 s clips); `uva jobs queue summary --again` (23) so the speech summaries come from the medium transcripts.

## Verification

- `python -m pytest -q`: 537 passed.
- Dev library afterwards: 24 indexed segments, all from medium transcriptions; no small segments left.
- Small against medium on the four files with Ukrainian or Russian speech: medium is clearly better ("вулиці чистіші, ніж у більшості місць світу" for "вулиці частіше, ніж більше сім'ї світу"; "повечеряти", "вузесеньких, тіснесеньких", "3,5 мільйони людей користуються нею щодня"). Still wrong: "Ласкаво просимо Україну" (the speaker likely says "в Японію") and "кист-хаус" for "гестхаус"; English clips were already right.

## Known issues and next steps

- Context words (country, places, "гестхаус") would need a prompt or glossary for Whisper; not done.
- Medium takes about 2.4 times as long as small here; it counts toward full analysis in D18 (043).
- Next: 043, analysis levels.
