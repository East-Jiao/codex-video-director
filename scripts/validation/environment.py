"""Inspect the installed render toolchain without installing or changing it."""
import os
from pathlib import Path
import platform
import re
import shutil
from subprocess import TimeoutExpired

from core.project import ROOT, TEMPLATES, load_json
from media.tools import run
from validation.project import schema_dependencies

BACKENDS = ("ffmpeg", "remotion", "threejs", "blender")
BROWSER_BACKENDS = {"remotion", "threejs"}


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


def python_check():
    try:
        schema_dependencies()
    except (OSError, ValueError) as exc:
        cause = exc.__cause__
        result = {"status": "unusable", "message": str(exc), "requirements": str(ROOT / "requirements.txt")}
        if isinstance(cause, ModuleNotFoundError):
            result.update(status="missing", module=cause.name)
        return result
    return {"status": "available"}


def smoke_tests(requested, checks, browser, directory):
    from tempfile import TemporaryDirectory

    from core.plan import compile_plan, preview_plan
    from rendering.pipeline import RenderFailure, execute
    from validation.project import validate

    results = {}
    for name in BACKENDS:
        required = name in requested
        results[name] = {"status": "not-tested", "required": required}
        if not required or directory is None:
            continue
        prerequisites = {"python", "ffmpeg", name}
        if name in BROWSER_BACKENDS:
            prerequisites.update(BROWSER_BACKENDS)
        missing = sorted(key for key in prerequisites if checks[key]["status"] != "available")
        if missing:
            results[name].update(status="blocked", message="Unavailable dependencies: " + ", ".join(missing))
            continue
        if name in BROWSER_BACKENDS and not browser["path"]:
            results[name].update(status="blocked", message="Set VIDEO_DIRECTOR_BROWSER to an installed Chrome or Chromium executable.")
            continue

        example = "ir-study" if name == "ffmpeg" else "renderer-study"
        path = ROOT / "examples" / example / "project.json"
        try:
            project = load_json(path)
            problems = validate(project, path.parent)
            if problems:
                raise RenderFailure(problems)
            plan = compile_plan(project)
            start = next(clip["startFrame"] for clip in plan["video"] if clip["backend"] == name)
            plan = preview_plan(plan, frames=(start, start + 2))
            directory.mkdir(parents=True, exist_ok=True)
            with TemporaryDirectory(prefix=".video-doctor-", dir=directory) as temporary:
                execute(plan, path, Path(temporary) / "render")
        except RenderFailure as exc:
            results[name].update(status="failed", issues=exc.problems)
        except (OSError, ValueError) as exc:
            results[name].update(status="failed", message=str(exc))
        else:
            results[name]["status"] = "passed"
    return results


def inspect_environment(backends, smoke_directory=None):
    requested = set(backends or BACKENDS) | {"ffmpeg"}
    uses_browser = bool(requested & BROWSER_BACKENDS)
    required = requested | {"python"}
    if uses_browser:
        required |= BROWSER_BACKENDS

    node = command_check("node", "--version")
    packages = load_json(TEMPLATES / "package.json")["dependencies"]
    blender = command_check("blender", "--version", override=os.environ.get("VIDEO_DIRECTOR_BLENDER"))
    if blender["status"] == "available":
        version = re.search(r"\bBlender (\d+)\.(\d+)", blender["version"])
        if version is None or tuple(map(int, version.groups())) < (4, 5):
            blender.update(status="unusable", message="The supplied adapter requires Blender 4.5 or newer.")

    checks = {
        "python": python_check(),
        "ffmpeg": ffmpeg_check(),
        "remotion": package_check({name: version for name, version in packages.items() if name != "three"}, node),
        "threejs": package_check({"three": packages["three"]}, node),
        "blender": blender,
    }
    override = os.environ.get("VIDEO_DIRECTOR_BROWSER") or None
    browser = {"override": override, "path": shutil.which(override) if override else None}
    for name, check in checks.items():
        check["required"] = name in required
    dependencies_ok = all(checks[name]["status"] == "available" for name in required)
    if uses_browser and override and not browser["path"]:
        dependencies_ok = False
        browser["message"] = "VIDEO_DIRECTOR_BROWSER does not identify an installed executable."
    render_tests = smoke_tests(requested, checks, browser, smoke_directory)
    browser["renderTested"] = any(render_tests[name]["status"] in {"passed", "failed"} for name in BROWSER_BACKENDS)
    return {
        "ok": dependencies_ok and (smoke_directory is None or
                                   all(render_tests[name]["status"] == "passed" for name in requested)),
        "dependenciesOk": dependencies_ok,
        "phase": "doctor",
        "host": {"platform": platform.system(), "architecture": platform.machine(),
                 "cwd": str(Path.cwd()), "skillRoot": str(ROOT), "python": platform.python_version()},
        "checks": checks,
        "renderTests": render_tests,
        "node": node,
        "npmPath": shutil.which("npm.cmd" if os.name == "nt" else "npm"),
        "browser": browser,
    }
