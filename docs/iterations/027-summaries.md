# 027 — Summaries: what each file shows and what is said (phase 6, iteration 8)

- **Date:** 2026-12-18
- **Goal:** A short, locally made summary per file, so the agent reads summaries before transcripts and frames (vision D3).

## Repositories
| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | iteration-027-summaries (from `iteration-026-semantic-search`) | 244ae98 → 06ab627 | 513 passed (was 499) |
| video-production-studio | iteration-027-summaries (from `iteration-026-semantic-search`) | fce0f13 → 5538489 | UI 49 (was 48) |
| AI Video Studio (workspace) | main | d7af863 → this commit | — |

Before the iteration, the user's finding from 026 ("міст" finds nothing, "червоний міст" does) was recorded as a plan: query translation (vision, phase 6).

## Summary

A new `summary` stage for videos and audio uses the Qwen2.5-VL 3B already installed, text only, so nothing new is downloaded. It writes:
- **what a video shows:** one sentence from its shots' descriptions, stored in `Asset.description` (the same field photos use);
- **topics:** the tags most shots share, in `Asset.tags`, with no model call;
- **what is said:** one or two English sentences from the transcript, in `Asset.speech_summary` (migration `0016`).

## Choosing the prompt

Tried on the dev library's files with speech or several shots (IMG_3957, 1516, 9565, 0475, 0465):

| Approach | Result |
|---|---|
| One prompt, free text, 2–3 sentences and topics | Ignored the length, wrote "The video is in Japanese" for Ukrainian speech, dropped the speech of IMG_9565 |
| "Seen / Said / Topics" lines | Content mostly right; format slipped (the instruction repeated, descriptions copied) |
| JSON schema (llama-server grammar) | Worse: copied the source text and the untranslated transcript instead of summarizing |
| Lines with one example answer | Format held, but the speech went wrong: "Nothing" for 40 words of speech, the picture as speech, topics running on |
| **Two narrow requests: speech from the transcript only, picture from the descriptions only** | Speech accurate and short (1–2 s); picture acceptable (2–3 s) |
| Picture prompt asking to cover every place | Ran on and copied the descriptions |

So each summary is its own request. "Welcome to Ukraine" in the summary of IMG_3957 looked invented but is in the transcript: Whisper misheard «Японію» as «Україну». A summary is only as good as its inputs.

## Changes by repository

**universal-video-analyzer**
- `vision/summary.py`:
  - `seen()`: a single shot's description is used as it is;
  - `said()`: fewer than 3 words is not speech;
  - `topics()`;
  - inputs longer than 700 words are summarized in parts, then together (Ukrainian takes about 2.5 tokens a word; the context is 4096).
- `vision/server.py`:
  - `chat()` and `ask_text()` for text requests;
  - the server stops when the process exits (`atexit`). A test script that died on an HTTP 500 had left three llama-servers holding the memory.
- Job `summary`:
  - in `EXCLUSIVE_TYPES`;
  - the pipeline queues it after the transcription, or after describe without transcription;
  - if shots, descriptions or a transcript for the file are still pending or running when it starts, it waits behind them (`after_job_id`) and returns to the queue without counting an attempt;
  - `uva jobs queue summary`.
- API: `AssetSummary.description` and `speech_summary`; `AssetDetail.speech_summary`.
- MCP:
  - `list_assets` lines end with the first sentence of what the file shows, without filler such as "The frame shows", or for audio what is said;
  - `get_asset` adds "Topics:" and "Says:";
  - the instructions tell the agent to read summaries before transcripts.
- Tests: parts and combining, single shot, few words, topics, the stage end to end, waiting for descriptions, pipeline order, text requests to the fake server, MCP lines. README: summaries.

**video-production-studio**
- Asset page: a "Summary" section first (what it shows, "Says:", topics, a note that a local model made it). The processing page now lists the shots, descriptions and summaries stages.

**Workspace**
- `docs/vision.md`: summaries per asset ticked; query translation planned (from 026).

## Contract changes (API, schemas)

- `AssetSummary.description`, `AssetSummary.speech_summary`, `AssetDetail.speech_summary`; migration 0016; job type `summary`.

## Verification

- Tests: UVA 513, UI 49; UI lint, typecheck and build.
- Dev library migrated to 0016; `uva jobs queue summary` and `uva worker --once --type summary`: 23 files in 47 s, including loading the model.
- `list_assets` for 24 files: about 850 tokens, about 35 a file, with a sentence on each.
- Examples:
  - IMG_9565: "A woman standing on a train platform, holding a suitcase and talking to the camera…" / says: "the largest train station in the world, which has 36 platforms, 200 exits, and over 3.5 million people use it daily";
  - voice-note: "The speaker remembers to film the sunrise from the hotel roof."

## Known issues and next steps

- With many shots the sentence often covers only the first scene (IMG_1516: the room, not the tatami room or the living room). A larger model would summarize better but does not fit next to everything else in 8 GB.
- Short Russian speech was mistranslated: "И нас никто не встречал" became "no one has seen them".
- One-shot videos keep the shot's full description (3–4 sentences) as their summary; the agent's list shows only its first sentence.
- Summaries do not update themselves when a transcript or descriptions are redone; queue the stage again.
- Summaries per shot group or occasion (a day, a place) are not done yet. They would let the agent read a few lines per trip instead of one per file.
- Next per the agreed order: phase 6 is done apart from occasion summaries and query translation. Phase 7 (studio v1: series, episodes, context packs) can follow.
