"""Draft 2020-12 validation followed by references and executable constraints."""
from graphlib import CycleError, TopologicalSorter

from core.project import ROOT, asset_path, issue, load_json, rate


def schema_dependencies():
    try:
        from jsonschema import Draft202012Validator
        from referencing import Registry, Resource
    except ImportError as exc:
        raise ValueError("Install the validation dependencies with: python -m pip install -r requirements.txt") from exc
    return Draft202012Validator, Registry, Resource


def schema_issues(project):
    Draft202012Validator, Registry, Resource = schema_dependencies()
    schemas = [load_json(path) for path in sorted((ROOT / "schemas").glob("*.schema.json"))]
    registry = Registry().with_resources((schema["$id"], Resource.from_contents(schema))
                                         for schema in schemas)
    schema = next(schema for schema in schemas if schema["$id"].endswith("/project.schema.json"))
    validator = Draft202012Validator(schema, registry=registry)
    errors = sorted(validator.iter_errors(project), key=lambda error: pointer(error.absolute_path))
    return [issue("schema", pointer(error.absolute_path), error.message) for error in errors]


def pointer(parts):
    return "/" + "/".join(str(part).replace("~", "~0").replace("/", "~1") for part in parts) if parts else ""


def index(items, path, problems):
    result = {}
    for i, item in enumerate(items):
        key = item["id"]
        if key in result:
            problems.append(issue("duplicate-id", f"{path}/{i}/id", f"Duplicate ID {key!r}."))
        result[key] = item
    return result


def validate_assets(project, root, check_files, problems):
    for i, asset in enumerate(project["assets"]):
        location = f"/assets/{i}/path"
        try:
            path = asset_path(root, asset["path"])
        except (OSError, RuntimeError, ValueError) as exc:
            problems.append(issue("asset-path", location, str(exc), assetId=asset["id"]))
            continue
        if check_files and not path.is_file():
            problems.append(issue("asset-missing", location, f"File not found: {asset['path']}", assetId=asset["id"]))


def validate_timeline(project, scenes, assets, problems):
    duration = project["durationFrames"]
    expected = 0
    for i, clip in enumerate(project["timeline"]["video"]):
        path = f"/timeline/video/{i}"
        start, length, offset = clip["startFrame"], clip["durationFrames"], clip["sourceInFrame"]
        if start != expected:
            problems.append(issue("video-continuity", path, f"Expected next cut at frame {expected}.",
                                  clipId=clip["id"], frame=start))
        expected = start + length
        if "sceneId" in clip:
            scene = scenes.get(clip["sceneId"])
            if scene is None or offset + length > scene["durationFrames"]:
                problems.append(issue("scene-range", path, "Scene is missing or the cut exceeds its frame range.",
                                      clipId=clip["id"], sceneId=clip["sceneId"]))
        else:
            asset = assets.get(clip["assetId"])
            if not asset or asset["kind"] not in {"video", "image"} or (asset["kind"] == "image" and offset):
                problems.append(issue("video-source", path, "Use a video asset or an image with sourceInFrame 0.",
                                      clipId=clip["id"], assetId=clip["assetId"]))
    if expected != duration:
        problems.append(issue("video-duration", "/timeline/video", f"Video must end at frame {duration}."))

    for i, clip in enumerate(project["timeline"]["audio"]):
        path = f"/timeline/audio/{i}"
        asset = assets.get(clip["assetId"])
        if not asset or asset["kind"] not in {"audio", "video"}:
            problems.append(issue("audio-source", path, "Use an audio or video asset with an audio stream.",
                                  clipId=clip["id"], assetId=clip["assetId"]))
        if clip["startFrame"] + clip["durationFrames"] > duration:
            problems.append(issue("audio-range", path, "Audio extends beyond the project.", clipId=clip["id"]))
        if clip.get("fadeInFrames", 0) + clip.get("fadeOutFrames", 0) > clip["durationFrames"]:
            problems.append(issue("audio-fade", path, "Combined fades exceed clip duration.", clipId=clip["id"]))


def validate_animation(project, scenes, problems):
    node_maps = {}
    for i, scene in enumerate(project["scenes"]):
        node_maps[scene["id"]] = index(scene.get("nodes", []), f"/scenes/{i}/nodes", problems)
        if "camera" in scene:
            camera = scene["camera"]
            if all(camera["position"][axis] == camera["target"][axis] for axis in (0, 2)):
                problems.append(issue("camera-up", f"/scenes/{i}/camera",
                                      "Camera direction must have a horizontal component for the fixed Y-up basis.",
                                      sceneId=scene["id"]))

    seen = set()
    for i, track in enumerate(project["animations"]):
        path = f"/animations/{i}"
        scene_id, node_id, prop = track["sceneId"], track["nodeId"], track["property"]
        target = (scene_id, node_id, prop)
        node = node_maps.get(scene_id, {}).get(node_id)
        supported = {"x", "y", "opacity"} if node and node["kind"] in {"rect", "text"} else {"x", "y", "z", "rotationY"}
        if node is None or prop not in supported or target in seen:
            problems.append(issue("animation-target", path, "Use one supported property track per existing node.",
                                  sceneId=scene_id, nodeId=node_id, animationId=track["id"]))
        seen.add(target)
        scene = scenes.get(scene_id)
        last = -1
        for j, key in enumerate(track["keys"]):
            frame = key["frame"]
            if frame <= last or (scene and frame >= scene["durationFrames"]):
                problems.append(issue("keyframe-time", f"{path}/keys/{j}/frame",
                                      "Frames must increase strictly within the scene.", sceneId=scene_id, frame=frame))
            if prop == "opacity" and not 0 <= key["value"] <= 1:
                problems.append(issue("keyframe-value", f"{path}/keys/{j}/value",
                                      "Opacity must be between 0 and 1.", sceneId=scene_id, frame=frame))
            last = frame


def dependencies(render_pass):
    kind = render_pass["kind"]
    if kind == "grade":
        return [(render_pass["input"], {"video", "grade"})]
    if kind == "encode":
        result = [(render_pass["video"], {"video", "grade"})]
        if "audio" in render_pass:
            result.append((render_pass["audio"], {"audio"}))
        return result
    return []


def graph_order(passes):
    graph = {item["id"]: [source for source, _ in dependencies(item)] for item in passes}
    return list(TopologicalSorter(graph).static_order())


def validate_graph(project, problems):
    render = project["render"]
    passes = index(render["passes"], "/render/passes", problems)
    output_id = render["output"]
    output = passes.get(output_id, {})
    if output.get("kind") != "encode":
        problems.append(issue("render-output", "/render/output", "Select an encode pass.", passId=output_id))
    elif bool(project["timeline"]["audio"]) != ("audio" in output):
        problems.append(issue("render-audio", "/render/output", "Connect audio exactly when audio clips exist.",
                              passId=output_id))
    for i, item in enumerate(render["passes"]):
        for source, kinds in dependencies(item):
            if passes.get(source, {}).get("kind") not in kinds:
                problems.append(issue("render-input", f"/render/passes/{i}",
                                      f"Input {source!r} must reference a {' or '.join(sorted(kinds))} pass.",
                                      passId=item["id"]))
    try:
        graph_order(render["passes"])
    except CycleError:
        problems.append(issue("render-cycle", "/render/passes", "Render graph must be acyclic."))
    pending = [output_id]
    used = set()
    while pending:
        key = pending.pop()
        if key in used or key not in passes:
            continue
        used.add(key)
        pending.extend(source for source, _ in dependencies(passes[key]))
    for key in sorted(passes.keys() - used):
        problems.append(issue("render-unused", "/render/passes", f"Pass {key!r} does not feed the export.", passId=key))


def validate(project, root, check_files=True):
    problems = schema_issues(project)
    if problems:
        return problems
    if any(project["canvas"][axis] % 2 for axis in ("width", "height")):
        problems.append(issue("canvas-even", "/canvas", "Use even dimensions for the yuv420p export."))
    if not 1 <= rate(project) <= 120:
        problems.append(issue("frame-rate", "/timebase", "Project frame rate must be between 1 and 120 fps."))

    scenes = index(project["scenes"], "/scenes", problems)
    assets = index(project["assets"], "/assets", problems)
    video = index(project["timeline"]["video"], "/timeline/video", problems)
    index(project["timeline"]["audio"], "/timeline/audio", problems)
    index(project["storyboard"], "/storyboard", problems)
    index(project["animations"], "/animations", problems)
    for i, shot in enumerate(project["storyboard"]):
        if shot["clipId"] not in video:
            problems.append(issue("storyboard-clip", f"/storyboard/{i}/clipId",
                                  "Link the shot to a video clip.", shotId=shot["id"], clipId=shot["clipId"]))
    validate_assets(project, root, check_files, problems)
    validate_timeline(project, scenes, assets, problems)
    validate_animation(project, scenes, problems)
    validate_graph(project, problems)
    return problems
