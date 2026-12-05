"""Inspect the installed render toolchain without installing or changing it."""
import os
from pathlib import Path
import platform
import re
import shutil
from subprocess import TimeoutExpired

from core.project import ROOT, TEMPLATES, load_json
from media.tools import run

BACKENDS = ("ffmpeg", "remotion", "threejs", "blender")


def command_check(name, flag, *, override=None):
    # Resolve exactly what the renderer would run. Honor an explicit path even if it is invalid.
    path = shutil.which(override or name)
    if path is None:
        target = override or name
        return {"status": "missing", "message": f"Executable not found: {target}"}
    try:
        version = run([path, flag], timeout=8).splitlines()
        if not version:
            raise ValueError("Version command returned no output.")
    except (OSError, ValueError, TimeoutExpired) as exc:
        return {"status": "unusable", "path": path, "message": str(exc)}
    return {"status": "available", "path": path, "version": version[0]}


def ffmpeg_check():
    ffmpeg = command_check("ffmpeg", "-version")
    ffprobe = command_check("ffprobe", "-version")
    checks = {"ffmpeg": ffmpeg, "ffprobe": ffprobe}
    if all(tool["status"] == "available" for tool in checks.values()):
        try:
            path = ffmpeg["path"]
            scale = run([path, "-hide_banner", "-h", "filter=scale"], timeout=8)
            encoders = run([path, "-hide_banner", "-encoders"], timeout=8)
            names = set(re.findall(r"^\s+[VAS][A-Z.]{5}\s+(\S+)", encoders, re.MULTILINE))
            missing = {"ffv1", "libx264", "aac", "pcm_f32le"} - names
            if "reset_sar" not in scale:
                missing.add("scale.reset_sar")
            if missing:
                raise ValueError("Missing FFmpeg capabilities: " + ", ".join(sorted(missing)))
        except (OSError, ValueError, TimeoutExpired) as exc:
            ffmpeg.update(status="unusable", message=str(exc))
    statuses = {tool["status"] for tool in checks.values()}
    status = "unusable" if "unusable" in statuses else "missing" if "missing" in statuses else "available"
    return {"status": status, "executables": checks}


def package_check(packages, node):
    versions = {}
    for name, expected in packages.items():
        manifest = TEMPLATES / "node_modules" / name / "package.json"
        try:
            installed = load_json(manifest)["version"]
        except FileNotFoundError:
            versions[name] = {"status": "missing", "expected": expected}
        except (OSError, ValueError, KeyError) as exc:
            versions[name] = {"status": "unusable", "expected": expected, "message": str(exc)}
        else:
            status = "available" if installed == expected else "unusable"
            versions[name] = {"status": status, "expected": expected, "version": installed}

    statuses = {entry["status"] for entry in versions.values()} | {node["status"]}
    status = "unusable" if "unusable" in statuses else "missing" if "missing" in statuses else "available"
    return {"status": status, "packages": versions}


def inspect_environment(backends):
    required = set(backends or BACKENDS)
    required.add("ffmpeg")
    if required.intersection({"remotion", "threejs"}):
        required.update(("remotion", "threejs"))

    node = command_check("node", "--version")
    packages = load_json(TEMPLATES / "package.json")["dependencies"]
    blender = command_check("blender", "--version", override=os.environ.get("VIDEO_DIRECTOR_BLENDER"))
    if blender["status"] == "available":
        version = re.search(r"\bBlender (\d+)\.(\d+)", blender["version"])
        if version is None or tuple(map(int, version.groups())) < (4, 5):
            blender.update(status="unusable", message="The supplied adapter requires Blender 4.5 or newer.")

    checks = {
        "ffmpeg": ffmpeg_check(),
        "remotion": package_check({name: version for name, version in packages.items() if name != "three"}, node),
        "threejs": package_check({"three": packages["three"]}, node),
        "blender": blender,
    }
    browser = os.environ.get("VIDEO_DIRECTOR_BROWSER")
    for name, check in checks.items():
        check["required"] = name in required
    return {
        "ok": all(checks[name]["status"] == "available" for name in required),
        "phase": "doctor",
        "host": {"platform": platform.system(), "architecture": platform.machine(),
                 "cwd": str(Path.cwd()), "skillRoot": str(ROOT), "python": platform.python_version()},
        "checks": checks,
        "node": node,
        "npmPath": shutil.which("npm.cmd" if os.name == "nt" else "npm"),
        "browser": {"override": browser, "path": shutil.which(browser) if browser else None,
                    "renderTested": False},
    }
