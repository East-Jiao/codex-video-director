"""Render structured scenes with the repo's browser and Blender adapters."""
import os

from core.project import ROOT, atomic_json
from media.tools import executable, run
from rendering.ffmpeg import encode_frames

TEMPLATES = ROOT / "templates"


def render_scene(plan, clip, directory):
    frames = directory / "frames"
    frames.mkdir()
    props = directory / "props.json"
    inputs = {key: plan[key] for key in ("canvas", "timebase")}
    inputs.update({key: clip[key] for key in ("scene", "animations", "sourceInFrame", "durationFrames")})
    atomic_json(props, inputs)
    if clip["backend"] == "blender":
        blender = os.environ.get("VIDEO_DIRECTOR_BLENDER") or executable("blender")
        run([blender, "--background", "--factory-startup", "--disable-autoexec",
             "--python-exit-code", "1", "--python", str(TEMPLATES / "blender" / "render.py"),
             "--", str(props), str(directory)])
    else:
        if not (TEMPLATES / "node_modules" / "@remotion" / "renderer").is_dir():
            raise ValueError("Install the browser backend: npm ci --prefix templates")
        run([executable("node"), str(TEMPLATES / "render.mjs"), str(props), str(frames)])
    encode_frames(plan, clip, frames / "frame-%08d.png", directory / "clip.nut")
