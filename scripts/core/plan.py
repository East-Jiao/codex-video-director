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
