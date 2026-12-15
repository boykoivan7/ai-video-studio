# 005 — Language detection, audio options and word timestamps

- **Date:** 2026-12-13

## Repositories
| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| universal-video-analyzer | `feature/phase-2-audio-language` | `0093e6f` (merge of PR #3 into `main`, the end of iteration 004) → the commit that adds this file. Code changes are in `db3d0ab`, `fd84287` and `7106ace`. | 337 passed (was 296) |

Only UVA existed at this point; file paths below are relative to `universal-video-analyzer/`.

## Summary

Completed Phase 2: language selection and detection, configurable audio preprocessing, and word timestamp quality. Every default was chosen from measurements on audio with known answers:
- **VAD is on** when its model is present;
- **DTW word timestamps** are used for medium and large models;
- **audio filters are off**.

The largest finding is that voice activity detection is essential. Without it, a video with a 25 s intro was detected as Norwegian and transcribed as invented English text.

## Decisions from iteration 004

- No symlink support in `scan`. The symlinks in `data/transcription-test-input/` were only a quick way to reference test files.
- Semantic search stays in Phase 4.

## Measurements

All measurements used whisper.cpp 1.9.6 on Apple Silicon. Word-timing ground truth came from macOS `say`: each word was synthesized separately and joined with known pauses. There is no Ukrainian voice, so English voices (Samantha, Daniel) were used. The script is `benchmarks/word_timestamps.py`.

### Word timestamps (medium, errors of word start and end)

| Method | Median | Max (normal speech) | Max (20 s silent intro) |
|---|---|---|---|
| Token offsets (previous behavior) | 108–220 ms | 3.7–3.9 s | **20.5 s** |
| DTW | 54–80 ms | 0.6 s | **20.5 s** |
| Token offsets + VAD | 156–216 ms | 0.8 s | 5.3 s |
| **DTW + VAD (new default)** | **98–132 ms** | **0.6 s** | **0.6 s** |

- For `small`, DTW was **less** accurate than token offsets (start median 210–245 ms against 161–272 ms, with a systematic early bias). This is why `UVA_WHISPER_DTW=auto` enables DTW only for `medium*` and `large*`. Large models were not measured.
- `t_dtw` marks the **end** of a token, in centiseconds. A word therefore spans from the end of the preceding token to the end of its last token. Using `t_dtw` as the start was 240–540 ms late.
- DTW needs `--no-flash-attn`; with flash attention every `t_dtw` is -1. Cost on a 32 s Ukrainian clip with medium: 8.6–8.8 s became 9.7–12.4 s. With VAD the time on a real 28 s video was unchanged (10.3 s against 10.3 s).
- **With VAD, whisper.cpp remaps segment times to the original timeline but not token times.** Token times stay on the compressed timeline, so word times were about 21 s off. The parser maps them linearly within each segment.
- A VAD speech pad of 30 ms (the whisper.cpp default) cut off "Ми забронювали" after a tone intro; 200 ms kept it and improved the median slightly (98–110 ms against 122–128 ms).

### Language detection (Ukrainian clip, 32 s)

| Audio | Without VAD | With VAD |
|---|---|---|
| Speech from the start | uk, p = 0.96–0.97 | uk, p = 0.98–0.99 |
| 25 s noise and tone intro | **nn (Norwegian), p = 0.44–0.49** | uk, p = 0.96–0.97 |

End-to-end on that video with the previous behavior: language `nn` and invented English text ("I don't think it's the right thing to do…") starting at 0:00. With the new defaults: Ukrainian with correct text and the first word at 30.7 s. Without VAD, even with `-l uk`, Whisper added text that was never spoken: "[Субтитрувальна субтитрувальна експедиція]", "[Слід з керівників]", "Дякуємо!".

### Audio filters (small, word error rate, 48 words)

| Condition | none | highpass | loudnorm | denoise | speech chain* |
|---|---|---|---|---|---|
| clean / quiet / moderate noise / hum | 0–4.2% | 0–4.2% | 0–4.2% | 0–4.2% | 0–4.2% |
| heavy pink noise | 12.5% | 18.8% | 8.3% | **6.2%** | 16.7% |

\* highpass + lowpass + afftdn + loudnorm. With 48 words, one word is about 2 percentage points, so only the heavy-noise row shows a real difference. The default is `none`; `normalize` (loudnorm) and `denoise` (afftdn) are opt-in. The speech chain is not offered because it made results worse.

## Changes by area

### Parser — `transcription/whisper_parser.py`
- `parse_whisper_json(data, *, use_dtw=False, vad=False)`.
- Tokens are grouped into words together with their preceding token (`_group_words`). DTW times are used when available; otherwise token offsets; otherwise segment times (`timestamp_source: segment`).
- `_remap_vad_tokens` maps token offsets and `t_dtw` from `[first token, last token]` (the compressed range) to `[segment start, segment end]`.
- Words are clamped to their segment.
- Schema `1.1`: `"timestamps": {"words": "dtw" | "tokens", "vad": bool}`. The pipeline also adds `"language_detection"`.

### Runner — `transcription/whisper_runner.py`
- `run_whisper(..., dtw_preset, vad_model_path, vad_speech_pad_ms=200, on_language)`. DTW adds `--no-flash-attn --dtw <preset>`; VAD adds `--vad --vad-model --vad-speech-pad-ms`. A missing VAD model raises `FileNotFoundError`.
- `--no-prints` was removed: it also hid `auto-detected language: uk (p = 0.959129)`, which is now parsed (`LANGUAGE_PATTERN`). Stdout is still discarded.
- `detect_language(audio, model_path, cli_path, vad_model_path, vad_speech_pad_ms, timeout)` runs `--detect-language` and returns `(code, probability)`.

### Audio — `transcription/audio.py`
- `AUDIO_PRESETS = {none, normalize: loudnorm=I=-16:TP=-1.5:LRA=11, denoise: afftdn=nf=-25}`.
- `extract_audio(..., preset, audio_track)` maps `0:a:<track>`.

### Languages — `transcription/languages.py` (new)
- `WHISPER_LANGUAGES` (100 codes, including `yue`), `normalize_language()` (lower-case, `auto` becomes None, unknown codes raise `ValueError`) and `parse_language_list()`.

### Configuration — `config.py`
- `whisper_dtw`, `whisper_vad`, `whisper_vad_model_path`, `whisper_vad_speech_pad_ms`, `default_language`, `expected_languages` (exposed as `expected_language_list`), `language_min_probability` and `audio_preset`. Language settings are validated against Whisper's codes.

### Pipeline — `transcription/pipeline.py`
- `TranscriptionOptions` (frozen dataclass) and `resolve_options(transcription)`:
  - the model path comes from the job;
  - the audio preset and track come from the job, or from the settings;
  - `_dtw_preset()` maps a model name to a preset (`large-v3` becomes `large.v3`) and applies the `auto` rule;
  - `_vad_model_path()` returns the configured model path, as the `auto` and `on` rules allow.
- `_run_transcription(video_path, options, on_progress)`. This signature changed, and test fakes take `options`.
- `_choose_language()`:
  - a requested language is used as is;
  - with expected languages, `detect_language` runs first, and a detected language that is outside the list or below the probability threshold falls back to the first expected language (`transcription.language_fallback` warning);
  - otherwise Whisper detects the language during transcription, and the probability comes from `on_language`.
- Parameters now include all options, `language_source` and `language_detection`. `complete_transcription` stores `language_probability`.

### Schema — migration `0004_transcription_options`
- `transcriptions.language_probability` (FLOAT), `audio_preset` (VARCHAR 20), `audio_track` (INTEGER). NULL means the default preset and the first track.

### CLI — `main.py`, `diagnostics.py`
- `create-transcription` and `create-transcriptions` accept `--audio-preset` and `--audio-track`. `--language` is validated against Whisper codes and defaults to `UVA_DEFAULT_LANGUAGE`.
- `show-transcription` shows "Language detected", e.g. `uk (p = 0.96)` or `uk (fallback: detected nn, p = 0.47)`, plus "Audio" and "Word timestamps" (`DTW, VAD`).
- `status` lists the accuracy settings. `doctor` has a "VAD model" check, which reports OK with "VAD disabled" when the model is missing in `auto` mode and fails only in `on` mode.

### Other
- `benchmarks/word_timestamps.py` reproduces the timestamp measurements.
- The VAD model `ggml-silero-v5.1.2.bin` (885 KB, from `huggingface.co/ggml-org/whisper-vad`) was placed in `data/models/` on this machine. `data/` is gitignored, so other installations download it as described in the README.

## Database schema

Migration `0004` is described above.

## CLI and configuration

- New options: `--audio-preset`, `--audio-track`.
- New variables: `UVA_WHISPER_DTW`, `UVA_WHISPER_VAD`, `UVA_WHISPER_VAD_MODEL_PATH`, `UVA_WHISPER_VAD_SPEECH_PAD_MS`, `UVA_DEFAULT_LANGUAGE`, `UVA_EXPECTED_LANGUAGES`, `UVA_LANGUAGE_MIN_PROBABILITY`, `UVA_AUDIO_PRESET`.

## Behavior changes

- New jobs use VAD (if the model is present) and DTW (for medium and large). To get the previous behavior, set `UVA_WHISPER_VAD=off` and `UVA_WHISPER_DTW=off`.
- Unknown language codes such as `xx` are rejected. Previously any 2–3 letter code was accepted.
- New transcript files use schema 1.1.

## Upgrade notes

1. `uva init-db` (creates a backup and applies migration 0004).
2. Download the VAD model on other machines (see README) and check `uva doctor`.
3. Consider setting `UVA_EXPECTED_LANGUAGES=uk,en` for this library.

## Verification

- `pytest`: 337 passed. New tests cover:
  - parser: DTW times, fallback to token times, inverted DTW times, VAD remapping, clamping to the segment, schema 1.1;
  - runner: DTW and VAD flags, missing VAD model, language callback, `detect_language`;
  - audio: presets, track selection, validation;
  - pipeline: DTW preset and VAD selection matrices, `_choose_language` cases, `_run_transcription` with mocked ffmpeg and whisper including VAD remapping, options stored on the job;
  - CLI: audio options, invalid options, default language, language display.
- Migration 0004 was applied to a copy of the real database and to a fresh one, then checked with `alembic check` and a downgrade.
- End-to-end runs on a scratch database: the intro video (results above), the fallback path without VAD (`nn` led to `uk`), and a real 28 s Ukrainian video with the old and new behavior (same text and time, tighter segment bounds).

## Known issues and next steps

- DTW was not measured for large models; `auto` enables it for them by analogy with medium. Re-check with the benchmark if a large model is added.
- The timestamp benchmark uses synthetic, isolated English words. Real connected Ukrainian speech was checked only at segment level and by spot checks.
- VAD remapping is linear within a segment, so pauses that VAD removed inside a segment make word times approximate (max error 0.6 s in the benchmark).
- Language detection still uses only the first 30 s of speech, so a video that changes language later keeps the first language.
- Phase 2 is complete. Phase 3 (frames, thumbnails, scene detection) is next.
