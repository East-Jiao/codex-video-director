"""Compile validated IR into ordered render work and review locations."""
from collections import defaultdict

from core.project import rate
from validation.project import graph_order


def compile_plan(project):
    scenes = {scene["id"]: scene for scene in project["scenes"]}
    assets = {asset["id"]: asset for asset in project["assets"]}
    tracks = defaultdict(list)
    for track in project["animations"]:
        tracks[track["sceneId"]].append(track)
    shots = defaultdict(list)
    for shot in project["storyboard"]:
        shots[shot["clipId"]].append(shot)
    video = []
    for clip in project["timeline"]["video"]:
        item = {**clip, "storyboard": shots[clip["id"]]}
        if "sceneId" in clip:
            scene = scenes[clip["sceneId"]]
            item.update(backend=scene["backend"], scene=scene, animations=tracks[scene["id"]])
        else:
            item.update(backend="ffmpeg", asset=assets[clip["assetId"]])
        video.append(item)
    passes = {item["id"]: item for item in project["render"]["passes"]}
    order = graph_order(project["render"]["passes"])
    fps = rate(project)
    return {
        "schemaVersion": project["schemaVersion"],
        "projectId": project["id"],
        "canvas": project["canvas"],
        "timebase": {"numerator": fps.numerator, "denominator": fps.denominator},
        "durationFrames": project["durationFrames"],
        "video": video,
        "audio": [{**clip, "asset": assets[clip["assetId"]]} for clip in project["timeline"]["audio"]],
        "passes": [passes[key] for key in order],
        "output": project["render"]["output"],
    }


def preview_plan(plan, *, clip_id=None, frames=None):
    if clip_id is not None:
        clip = next((item for item in plan["video"] if item["id"] == clip_id), None)
        if clip is None:
            raise ValueError(f"Unknown video clip: {clip_id!r}.")
        start = clip["startFrame"]
        end = start + clip["durationFrames"]
    else:
        start, end = frames
    if not 0 <= start < end <= plan["durationFrames"]:
        raise ValueError(f"Use 0 <= START < END <= {plan['durationFrames']}.")

    video = []
    for index, clip in enumerate(plan["video"]):
        clip_start = max(start, clip["startFrame"])
        clip_end = min(end, clip["startFrame"] + clip["durationFrames"])
        if clip_start < clip_end:
            source_in = clip["sourceInFrame"]
            if clip.get("asset", {}).get("kind") != "image":
                source_in += clip_start - clip["startFrame"]
            video.append({**clip, "timelineIndex": index, "startFrame": clip_start - start,
                          "sourceInFrame": source_in,
                          "durationFrames": clip_end - clip_start})
    # Keep the audio clips on the original clock so fades and sample rounding survive the cut.
    audio = [{**clip, "timelineIndex": index} for index, clip in enumerate(plan["audio"])
             if clip["startFrame"] < end and clip["startFrame"] + clip["durationFrames"] > start]
    passes = plan["passes"] if audio else [
        {key: value for key, value in item.items() if key != "audio"}
        for item in plan["passes"] if item["kind"] != "audio"
    ]
    return {**plan, "projectStartFrame": start, "durationFrames": end - start,
            "video": video, "audio": audio, "passes": passes}
