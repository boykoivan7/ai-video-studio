"""Benchmark small vision-language models on keyframes (iteration 021).

Each model runs in llama-server, the way UVA would use it: loaded once,
then one request per keyframe. Records load time, seconds per frame,
memory and the descriptions, and writes out/report.html to compare them.

Usage: python3 bench.py [model ...]   (frames/ from the dev library)
"""
import base64
import html
import json
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODELS_DIR = HERE.parents[1] / "universal-video-analyzer" / "data" / "models" / "vision"
OUT = HERE / "out"
PORT = 8091

MODELS = {
    "smolvlm2": ("SmolVLM2-2.2B-Instruct-Q4_K_M.gguf", "mmproj-SmolVLM2-2.2B-Instruct-Q8_0.gguf"),
    "qwen25vl3b": ("Qwen2.5-VL-3B-Instruct-Q4_K_M.gguf", "mmproj-Qwen2.5-VL-3B-Instruct-Q8_0.gguf"),
    "gemma3-4b": ("gemma-3-4b-it-Q4_K_M.gguf", "mmproj-model-f16.gguf"),
}
# Moondream2 (ggml-org/moondream2-20250414-GGUF) was dropped: with this
# llama-server, its chat template removes the image marker, and requests
# fail with "number of media markers in text (0) does not match number of
# bitmaps (1)", with --chat-template vicuna and with the marker in the text.

# The first run asked to "mention readable signs or text"; small models
# then invented signs ("Porto Romano", "Hanoi"). Text is now asked for
# only when it is clearly legible.
PROMPT = (
    "This is a frame from a personal travel video, for a searchable footage library. "
    "In one or two sentences, describe what is visible: the kind of place, people and "
    "what they do, notable objects. Only mention text if you can clearly read it; never "
    "guess place names. Then on a new line write 'Tags:' and 5 short comma-separated tags."
)


def request(path: str, body: dict | None = None, timeout: float = 300) -> dict:
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(
        f"http://127.0.0.1:{PORT}{path}", data=data,
        headers={"content-type": "application/json"},
    )
    return json.load(urllib.request.urlopen(req, timeout=timeout))


def rss_mb(pid: int) -> float:
    out = subprocess.run(["ps", "-o", "rss=", "-p", str(pid)], capture_output=True, text=True)
    return int(out.stdout.strip() or 0) / 1024


def run_model(name: str, frames: list[dict]) -> dict:
    model, mmproj = MODELS[name]
    folder = MODELS_DIR / name
    log = open(OUT / f"{name}.server.log", "w")
    started = time.time()
    server = subprocess.Popen(
        ["llama-server", "-m", str(folder / model), "--mmproj", str(folder / mmproj),
         "--port", str(PORT), "-ngl", "99", "-c", "4096", "--no-webui"],
        stdout=log, stderr=subprocess.STDOUT,
    )
    try:
        while True:
            if server.poll() is not None:
                raise RuntimeError(f"{name}: llama-server exited, see {log.name}")
            try:
                if request("/health", timeout=2).get("status") == "ok":
                    break
            except Exception:
                pass
            time.sleep(0.5)
        load = time.time() - started
        peak = rss_mb(server.pid)
        answers = []

        for frame in frames:
            image = base64.b64encode((HERE / frame["file"]).read_bytes()).decode()
            t = time.time()
            reply = request("/v1/chat/completions", {
                "messages": [{"role": "user", "content": [
                    {"type": "text", "text": PROMPT},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image}"}},
                ]}],
                "max_tokens": 150,
                "temperature": 0,
            })
            seconds = time.time() - t
            peak = max(peak, rss_mb(server.pid))
            text = reply["choices"][0]["message"]["content"].strip()
            answers.append({"file": frame["file"], "seconds": round(seconds, 2), "text": text})
            print(f"  {name} {frame['file']}: {seconds:.1f}s", flush=True)

        times = sorted(a["seconds"] for a in answers)
        return {
            "model": name,
            "load_seconds": round(load, 1),
            "peak_rss_mb": round(peak),
            "median_seconds": times[len(times) // 2],
            "max_seconds": times[-1],
            "answers": answers,
        }
    finally:
        server.terminate()
        server.wait(30)
        log.close()


def report(frames: list[dict], results: dict) -> None:
    names = list(results)
    head = "".join(
        f"<th>{n}<br><small>load {r['load_seconds']} s · median {r['median_seconds']} s/frame"
        f" · max {r['max_seconds']} s · RAM {r['peak_rss_mb']} MB</small></th>"
        for n, r in results.items()
    )
    rows = []
    for index, frame in enumerate(frames):
        cells = "".join(
            f"<td>{html.escape(results[n]['answers'][index]['text']).replace(chr(10), '<br>')}"
            f"<br><small>{results[n]['answers'][index]['seconds']} s</small></td>"
            for n in names
        )
        rows.append(
            f"<tr><td><img src='../{frame['file']}'><br><small>{frame['video']} at "
            f"{frame['start']:.0f} s · brightness {frame['brightness']}</small></td>{cells}</tr>"
        )
    (OUT / "report.html").write_text(f"""<!doctype html><meta charset="utf-8">
<title>Vision models on keyframes</title>
<style>body{{font:14px system-ui;margin:16px}} table{{border-collapse:collapse}}
td,th{{border:1px solid #ccc;padding:6px;vertical-align:top;max-width:300px}}
img{{width:280px}} small{{color:#666}} th{{position:sticky;top:0;background:#fff}}</style>
<h1>Vision models on keyframes (iteration 021)</h1>
<p>Prompt: {html.escape(PROMPT)}</p>
<table><tr><th>Keyframe</th>{head}</tr>{''.join(rows)}</table>""", encoding="utf-8")


def main() -> None:
    OUT.mkdir(exist_ok=True)
    frames = json.loads((HERE / "frames" / "frames.json").read_text())
    results_file = OUT / "results.json"
    results = json.loads(results_file.read_text()) if results_file.exists() else {}

    for name in sys.argv[1:] or list(MODELS):
        print(f"== {name}", flush=True)
        results[name] = run_model(name, frames)
        results_file.write_text(json.dumps(results, indent=1, ensure_ascii=False))
        report(frames, results)

    for name, r in results.items():
        print(f"{name}: load {r['load_seconds']} s, median {r['median_seconds']} s, "
              f"max {r['max_seconds']} s, RAM {r['peak_rss_mb']} MB")


if __name__ == "__main__":
    main()
