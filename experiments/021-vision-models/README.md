# 021 — Which small vision model describes keyframes on this Mac?

`bench.py` runs each model in `llama-server` (as UVA would: loaded once, one request per keyframe) on 20 keyframes from the dev library, the middle shot of each of the user's videos. It records load time, seconds per frame and memory, and writes `out/report.html` with every description next to its keyframe. The keyframes (`frames/`) and results (`out/`) are personal footage and stay out of git.

```bash
cd experiments/021-vision-models
python3.12 bench.py [model ...]   # models in ../../universal-video-analyzer/data/models/vision
```

Machine: Apple M1, 8 GB, with heavy swap during the runs (Avast used about 1.5 GB).

## Results (second run, prompt without "mention signs")

| Model (GGUF) | Load | Per keyframe, median / max | Memory | Format (Tags line) | Notes |
|---|---|---|---|---|---|
| SmolVLM2 2.2B Q4_K_M | 2.5 s | 5.2 / 8.9 s | 2.5 GB | 0 of 20 | correct but thin, sometimes only a list of words |
| **Qwen2.5-VL 3B Q4_K_M** | 4.0 s | 13.4 / 23.9 s | 2.8 GB | 20 of 20 | most detailed and accurate; mixes up airline names |
| Gemma 3 4B Q4_K_M | 22.4 s | 91.8 / 214 s | 1.4 GB* | 20 of 20 | as good as Qwen, far too slow here |
| Moondream2 (f16) | — | — | — | — | does not run: its chat template drops the image marker in this llama-server |

\* Resident memory only; most of it was swapped out.

The first run's prompt asked to "mention readable signs or text". Qwen then labelled a night view from a plane "Cape Town, South Africa" and a Japanese garden "Hanoi", and Gemma invented "Porto Romano" and "Japanese Garden" signs. The second prompt says to mention text only when clearly readable and never to guess place names; those inventions disappeared, but brand names (airlines) are still unreliable.

**Decision (D12):** Qwen2.5-VL 3B. The other models were deleted.
