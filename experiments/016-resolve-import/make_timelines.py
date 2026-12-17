"""Build one test timeline and write it as OTIO, FCPXML and FCP7 XML.

Iteration 016 imports these into the free DaVinci Resolve to decide which
format phase 5's export uses. Every format is written from the same OTIO
timeline, so differences after import come from the format or the adapter.

Usage (from this folder): source env.sh && python make_timelines.py
"""
import json
import subprocess
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import url2pathname

import opentimelineio as otio

HERE = Path(__file__).resolve().parent
MEDIA = HERE / "media"
DOWNLOADS = Path.home() / "Downloads" / "Test Videos"
OUT = HERE / "out"

TIMELINE_RATE = 30
STILL_SECONDS = 3


@dataclass
class Source:
    path: Path
    rate: float
    duration: float  # seconds
    has_video: bool


def probe(path: Path) -> Source:
    data = json.loads(subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "stream=codec_type,r_frame_rate:format=duration", "-of", "json", str(path)],
        capture_output=True, text=True, check=True,
    ).stdout)
    video = next((s for s in data["streams"] if s["codec_type"] == "video"), None)
    rate = TIMELINE_RATE
    if video:
        num, den = (int(x) for x in video["r_frame_rate"].split("/"))
        rate = num / den
    duration = float(data["format"].get("duration") or STILL_SECONDS)
    return Source(path, rate, duration, video is not None)


def reference(source: Source) -> otio.schema.ExternalReference:
    return otio.schema.ExternalReference(
        target_url=source.path.as_uri(),
        available_range=otio.opentime.TimeRange(
            otio.opentime.RationalTime(0, source.rate),
            otio.opentime.from_seconds(source.duration, source.rate),
        ),
    )


def clip(name: str, source: Source, start: float, end: float) -> otio.schema.Clip:
    """A clip from `start` to `end` seconds of the source, in its own rate."""
    return otio.schema.Clip(
        name=name,
        media_reference=reference(source),
        source_range=otio.opentime.range_from_start_end_time(
            otio.opentime.from_seconds(start, source.rate),
            otio.opentime.from_seconds(end, source.rate),
        ),
    )


# (label shown in the checklist, file, start s, end s, what it tests)
CASES = [
    ("A", DOWNLOADS / "IMG_0465.MOV", 2.0, 6.0, "iPhone 30 fps, variable frame rate, space in path"),
    ("B", DOWNLOADS / "IMG_8608.MOV", 0.5, 3.0, "29.97 fps, rotated 180°"),
    ("C", DOWNLOADS / "IMG_0462.MOV", 1.0, 4.0, "120 fps slow motion"),
    ("D", MEDIA / "tokyo-walk.mp4", 1.0, 4.0, "25 fps 1280×720; counter shows 1 at the cut"),
    ("E", MEDIA / "вертикальне відео.mp4", 2.0, 5.0, "vertical 1080×1920, Cyrillic name; counter shows 2"),
    ("F", MEDIA / "hotel-view.jpg", 0.0, STILL_SECONDS, "still image"),
]
# Clips every adapter can write. The FCPXML adapter fails on 29.97 and
# 120 fps sources and the FCP7 XML adapter on 120 fps, so the three
# formats are compared on this subset; the full set is written as OTIO only.
COMPAT_LABELS = {"A", "D", "E", "F"}
VOICE = MEDIA / "voice-note.m4a"
VOICE_AT = 2.0  # seconds into the timeline


def build(cases: list, name: str) -> tuple[otio.schema.Timeline, list[dict]]:
    timeline = otio.schema.Timeline(name=name)
    timeline.global_start_time = otio.opentime.RationalTime(0, TIMELINE_RATE)
    video = otio.schema.Track(name="V1", kind=otio.schema.TrackKind.Video)
    audio = otio.schema.Track(name="A1", kind=otio.schema.TrackKind.Audio)
    voice = otio.schema.Track(name="A2 voice", kind=otio.schema.TrackKind.Audio)
    checklist = []
    record = 0.0

    for label, path, start, end, purpose in cases:
        source = probe(path)
        if not source.has_video or path.suffix.lower() == ".jpg":
            source.rate = TIMELINE_RATE
        name = f"{label} {path.name}"
        video.append(clip(name, source, start, end))
        # Camera audio under its picture, except for the still.
        if path.suffix.lower() != ".jpg":
            audio.append(clip(name, source, start, end))
        else:
            audio.append(otio.schema.Gap(
                source_range=otio.opentime.TimeRange(
                    duration=otio.opentime.from_seconds(end - start, TIMELINE_RATE)),
            ))
        checklist.append({
            "clip": label, "file": path.name, "source_in": start, "source_out": end,
            "record_in": round(record, 3), "record_out": round(record + end - start, 3),
            "tests": purpose,
        })
        record += end - start

    # A voice-over on its own track, starting 2 s in.
    voice_source = probe(VOICE)
    voice.append(otio.schema.Gap(
        source_range=otio.opentime.TimeRange(
            duration=otio.opentime.from_seconds(VOICE_AT, TIMELINE_RATE)),
    ))
    voice.append(clip("VO voice-note.m4a", voice_source, 0.0, voice_source.duration))
    checklist.append({
        "clip": "VO", "file": VOICE.name, "source_in": 0.0,
        "source_out": round(voice_source.duration, 3), "record_in": VOICE_AT,
        "record_out": round(VOICE_AT + voice_source.duration, 3),
        "tests": "audio-only file on a second audio track",
    })

    # An edit-plan note as a timeline marker.
    marker = otio.schema.Marker(
        name="Intro: city walk",
        marked_range=otio.opentime.TimeRange(
            otio.opentime.RationalTime(0, TIMELINE_RATE),
            otio.opentime.RationalTime(1, TIMELINE_RATE),
        ),
        color=otio.schema.MarkerColor.GREEN,
    )
    video[0].markers.append(marker)

    timeline.tracks.extend([video, audio, voice])
    return timeline, checklist


def write(timeline: otio.schema.Timeline, stem: str, adapters: list[tuple[str, str]]) -> None:
    for suffix, adapter in adapters:
        target = OUT / f"{stem}{suffix}"
        try:
            otio.adapters.write_to_file(timeline, str(target), adapter_name=adapter)
            print(f"{target.name}: written")
        except Exception as error:  # Adapter limits are findings too.
            print(f"{target.name}: failed: {type(error).__name__}: {error}")


def main() -> None:
    OUT.mkdir(exist_ok=True)
    formats = [(".otio", "otio_json"), (".fcpxml", "fcpx_xml"), (".xml", "fcp_xml")]

    full, checklist = build(CASES, "UVA 016 full")
    write(full, "uva-016-full", formats[:1])
    # The same with plain paths instead of file:// URLs, in case Resolve
    # expects those.
    for item in full.find_clips():
        item.media_reference.target_url = url2pathname(urlparse(item.media_reference.target_url).path)
    full.name = "UVA 016 full plain paths"
    write(full, "uva-016-full-plain-paths", formats[:1])
    compat, _ = build([case for case in CASES if case[0] in COMPAT_LABELS], "UVA 016 compat")
    write(compat, "uva-016-compat", formats)

    (OUT / "checklist.json").write_text(json.dumps(checklist, indent=2, ensure_ascii=False))
    for row in checklist:
        print(f"{row['clip']:>2}  {row['record_in']:>5}–{row['record_out']:<6} "
              f"{row['file']} [{row['source_in']}–{row['source_out']}]  {row['tests']}")


if __name__ == "__main__":
    main()
