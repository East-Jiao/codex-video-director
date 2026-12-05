"""Build a local, time-labeled frame index with FFmpeg and Python 3.10+."""

import argparse
import html
import json
import math
import shutil
import subprocess
import tempfile
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("output", type=Path, help="New directory for this review")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--frames", type=int, default=8, help="Number of evenly spaced samples")
    mode.add_argument("--at", type=float, nargs="+", help="Requested times in seconds")
    args = parser.parse_args()
    video = args.video.resolve()
    output = args.output.resolve()
    if not video.is_file() or output.exists():
        parser.error("Supply an existing video and a new output directory.")
    if not shutil.which("ffprobe") or not shutil.which("ffmpeg"):
        parser.error("Add ffmpeg and ffprobe to PATH.")
    fields = "format=duration:stream=index,codec_type,codec_name,width,height,avg_frame_rate,duration,channels:stream_disposition=attached_pic"
    result = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", fields,
                                      "-of", "json", str(video)])
    media = json.loads(result)
    stream = next((s for s in media["streams"] if s["codec_type"] == "video"
                   and not s.get("disposition", {}).get("attached_pic")), None)
    if stream is None:
        parser.error("The file has no moving-picture video stream.")
    duration = 0.0
    for field in (stream.get("duration"), media["format"].get("duration")):
        try:
            duration = float(field)
        except (ValueError, TypeError):
            continue
        if math.isfinite(duration) and duration > 0:
            break
    else:
        parser.error("A finite positive duration is needed to choose samples.")
    if args.frames < 1:
        parser.error("--frames must be positive.")
    times = args.at or [duration * (i + 0.5) / args.frames for i in range(args.frames)]
    if any(not math.isfinite(t) or t < 0 or t >= duration for t in times):
        parser.error(f"Choose times from 0 up to (but excluding) {duration:g} seconds.")

    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        stage = Path(temp) / "review"
        stage.mkdir()
        figures = []
        for index, seconds in enumerate(times):
            filename = f"frame-{index + 1:03d}.jpg"
            image = stage / filename
            # Pad the final frame so a request between the last frame and EOF still has a picture.
            # Output-side seek also works with sparse or variable-frame-rate inputs.
            subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(video),
                            "-map", f"0:{stream['index']}", "-an", "-vf",
                            "scale=640:-2,tpad=stop_mode=clone:stop_duration=1",
                            "-ss", f"{seconds:.9f}", "-frames:v", "1", "-q:v", "3",
                            str(image)], check=True)
            if not image.is_file() or not image.stat().st_size:
                raise SystemExit(f"No frame decoded for {seconds:g} s.")
            figures.append(f'<figure><a href="{filename}"><img src="{filename}" alt="Frame {index + 1}"></a>'
                           f'<figcaption>{seconds:.3f} s</figcaption></figure>')
        media["requested_seconds"] = times
        (stage / "probe.json").write_text(json.dumps(media, indent=2), encoding="utf-8")
        header = ('<!doctype html><html lang="en"><meta charset="utf-8">'
                  '<meta name="viewport" content="width=device-width, initial-scale=1">'
                  '<title>Frame index</title><style>body{font:16px system-ui;margin:2rem}'
                  'main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,260px),1fr));gap:1rem}'
                  'figure{margin:0}img{width:100%;display:block}figcaption{margin-top:.3rem}</style>')
        (stage / "index.html").write_text(header + "<h1>" + html.escape(video.name) +
                                          "</h1><main>" + "".join(figures) + "</main></html>", encoding="utf-8")
        stage.rename(output)
    print(output / "index.html")


if __name__ == "__main__":
    main()
