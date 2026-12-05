"""Extract exact decoded frames at planned cut boundaries and midpoints."""
import html
from pathlib import Path
from tempfile import TemporaryDirectory

from analysis.quality import sample_locations
from core.project import atomic_json, rate
from media.tools import ffmpeg


def build_review(plan, media, output):
    if output.exists():
        raise ValueError("Choose a new review directory.")
    output.parent.mkdir(parents=True, exist_ok=True)
    fps = rate(plan)
    locations = sample_locations(plan)
    with TemporaryDirectory(prefix=".video-review-", dir=output.parent) as temp:
        stage = Path(temp) / "review"
        stage.mkdir()
        selection = "+".join(f"eq(n,{item['frame']})" for item in locations)
        (stage / "select-filter.txt").write_text(
            f"select='{selection}',scale='min(iw,960)':-2", encoding="ascii"
        )
        ffmpeg("-protocol_whitelist", "file", "-i", media, "-map", "0:V:0", "-an",
               "-/filter:v", stage / "select-filter.txt", "-fps_mode", "passthrough",
               "-q:v", 3, "-start_number", 0, stage / "sample-%05d.jpg")
        (stage / "select-filter.txt").unlink()
        cards = []
        for index, item in enumerate(locations):
            name = f"sample-{index:05d}.jpg"
            if not (stage / name).is_file():
                raise ValueError(f"Could not extract planned frame {item['frame']}.")
            item.update(image=name, seconds=round(float(item["frame"] / fps), 6))
            caption = html.escape(f"{item['clipId']} · frame {item['frame']} · {item['seconds']:.3f} s")
            cards.append(f'<figure><a href="{name}"><img src="{name}" alt="{caption}"></a>'
                         f"<figcaption>{caption}</figcaption></figure>")
        atomic_json(stage / "samples.json", {"projectId": plan["projectId"], "samples": locations})
        title = html.escape(media.name)
        (stage / "index.html").write_text(
            f'<!doctype html><html lang="en"><meta charset="utf-8"><title>{title} frame review</title>'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            '<style>body{font:16px system-ui;margin:24px}main{display:grid;gap:20px;'
            'grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr))}'
            'figure{margin:0}img{display:block;width:100%}figcaption{margin-top:8px}</style>'
            f"<h1>{title}</h1><main>{''.join(cards)}</main></html>", encoding="utf-8")
        if output.exists():
            raise ValueError("The review directory was created by another process.")
        stage.rename(output)
    return output / "index.html"
