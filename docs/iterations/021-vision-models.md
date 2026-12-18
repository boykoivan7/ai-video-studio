# 021 — Choosing a local vision model (phase 6, iteration 2)

- **Date:** 2026-12-18
- **Goal:** Find a free vision-language model that describes keyframes well enough for search and runs on this Apple M1 with 8 GB.

## Repositories
| Repository | Branch | Base → Head | Tests |
|---|---|---|---|
| AI Video Studio (workspace) | main | 4b5ae59 → this commit | — (experiment) |

No product code changed. Models live in `universal-video-analyzer/data/models/vision/` (not in git).

## Summary

Four models suggested in the vision were downloaded as GGUF files for the already installed llama.cpp and run on 20 keyframes from the user's footage (`experiments/021-vision-models/`). Each ran in `llama-server`, as UVA will use it: loaded once, then one request per keyframe. The user compared the descriptions in a local HTML report and chose **Qwen2.5-VL 3B** (decision D12). The other models were deleted, as the user asked.

## Results

Second run, after fixing the prompt (see below):

| Model | Per keyframe, median / max | Memory | Format | Verdict |
|---|---|---|---|---|
| SmolVLM2 2.2B | 5.2 / 8.9 s | 2.5 GB | ignored the Tags line in 20 of 20 | correct but thin |
| **Qwen2.5-VL 3B** | 13.4 / 23.9 s | 2.8 GB | 20 of 20 | most detail; mixes up airline names (user's review) — **chosen** |
| Gemma 3 4B | 91.8 / 214 s | 1.4 GB resident, rest swapped | 20 of 20 | as good as Qwen, too slow here |
| Moondream2 | — | — | — | does not run in this llama-server |

- **Prompts make small models invent text.**
  - The first prompt asked to "mention readable signs or text". Qwen called a night view from a plane "Cape Town, South Africa" and a Japanese garden "Hanoi", and Gemma invented "Porto Romano" and "Japanese Garden" signs.
  - The second prompt asks for text only when clearly readable and never to guess place names. The invented places disappeared, but airline names are still unreliable: one airliner came out as "JetBlue" while another description read "VietJet Air".
- **Moondream2:** `llama-server` rejected every request: "number of media markers in text (0) does not match number of bitmaps (1)". Neither `--chat-template vicuna` nor putting the marker in the prompt helped, so it was dropped and deleted (3.5 GB).
- **Memory decides speed on this machine.** Swap was 10–11.7 GB of 12 GB during the runs, and Avast used about 1.5 GB. In the first run, Qwen took a median of 25 s per keyframe while the downloads were still running; the second run, with the UVA and Vite servers stopped, took 13 s.
- **Scale:** about 3,000 keyframes (1,000 files × 3 shots) at 13 s each is about 11 hours, one overnight run, done once per file.

## Changes by repository

**Workspace**
- `experiments/021-vision-models/`: `bench.py`, `README.md` with results. `frames/` and `out/` are git-ignored because they hold personal footage.
- `docs/vision.md`:
  - D12 recorded;
  - the visual descriptions candidate line now names the choice;
  - the benchmark item ticked for the vision model.
- `universal-video-analyzer/data/models/vision/download.sh` (local) now fetches only the chosen model.

## Verification

- Every model was run on the same 20 keyframes. Results are in `out/results.json` (second run) and `out/results-prompt1.json` (first run). The descriptions were reviewed by the user in `out/report.html`.

## Known issues and next steps

- Timings were taken under heavy memory pressure; the real speed is likely better. The worker should stop the vision server between batches, so its 2.8 GB is not held while idle.
- Descriptions can contain wrong names of brands and companies. In 022 the prompt avoids brand names unless clearly legible, and the agent's tools should present descriptions as machine-generated.
- Next: 022 — run Qwen2.5-VL as a pipeline stage that describes and tags each shot; per-asset summaries.
