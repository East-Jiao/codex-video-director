"""Render to a staged directory and publish it after media QA succeeds."""
from pathlib import Path
from tempfile import TemporaryDirectory

from analysis.quality import quality_report
from core.project import atomic_json, issue, report
from media.tools import executable
from rendering import ffmpeg


class RenderFailure(ValueError):
    def __init__(self, problems):
        super().__init__(problems[0]["message"])
        self.problems = problems


def render_video(plan, project_path, stage):
    for index, clip in enumerate(plan["video"]):
        directory = stage / "shots" / clip["id"]
        directory.mkdir(parents=True)
        try:
            if clip["backend"] == "ffmpeg":
                ffmpeg.video_clip(plan, clip, project_path.parent, directory)
            else:
                from rendering.backends import render_scene
                render_scene(plan, clip, directory)
        except (OSError, ValueError) as exc:
            location = {key: clip[key] for key in ("sceneId", "assetId") if key in clip}
            raise RenderFailure([issue("render-clip", f"/timeline/video/{index}", str(exc),
                                       clipId=clip["id"], frame=clip["startFrame"], **location)]) from exc


def render_audio(plan, project_path, stage, output):
    audio = stage / "audio"
    audio.mkdir()
    cuts = []
    fps = ffmpeg.rate(plan)
    for index, clip in enumerate(plan["audio"]):
        cut = audio / f"{clip['id']}.wav"
        try:
            ffmpeg.cut_audio(clip, fps, project_path.parent, cut)
        except (OSError, ValueError) as exc:
            raise RenderFailure([issue("render-audio-clip", f"/timeline/audio/{index}", str(exc),
                                       clipId=clip["id"], assetId=clip["assetId"], frame=clip["startFrame"])]) from exc
        cuts.append(cut)
    ffmpeg.mix_audio(plan, cuts, output)


def execute(plan, project_path, output):
    for tool in ("ffmpeg", "ffprobe"):
        executable(tool)
    output = output.resolve()
    if output.exists():
        raise ValueError("Choose a new render directory.")
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".video-render-", dir=output.parent) as temp:
        stage = Path(temp) / "result"
        stage.mkdir()
        atomic_json(stage / "plan.json", plan)
        results = {}
        for item in plan["passes"]:
            name, kind = item["id"], item["kind"]
            try:
                if kind == "video":
                    render_video(plan, project_path, stage)
                    path = stage / f"{name}.nut"
                    ffmpeg.picture(plan, stage, path)
                elif kind == "audio":
                    path = stage / "mix.wav"
                    render_audio(plan, project_path, stage, path)
                elif kind == "grade":
                    path = stage / f"{name}.nut"
                    ffmpeg.grade(plan, item, results[item["input"]], path)
                else:
                    path = stage / "final.mp4"
                    ffmpeg.encode(plan, results[item["video"]], results.get(item.get("audio")), path)
            except RenderFailure:
                raise
            except (OSError, ValueError) as exc:
                raise RenderFailure([issue("render-pass", "/render/passes", str(exc), passId=name)]) from exc
            results[name] = path
        qa = quality_report(plan, results[plan["output"]])
        if not qa["ok"]:
            raise RenderFailure(qa["issues"])
        atomic_json(stage / "qa.json", qa)
        if output.exists():
            raise ValueError("The render directory was created by another process.")
        stage.rename(output)
    return report([], phase="render", video=str(output / "final.mp4"), qa=str(output / "qa.json"))
