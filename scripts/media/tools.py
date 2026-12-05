"""Run local media processes and select their actual picture and audio streams."""
from fractions import Fraction
import json
import shutil
import subprocess


class ProcessError(ValueError):
    pass


def executable(name):
    path = shutil.which(name)
    if not path:
        raise ProcessError(f"Install {name} and put it on PATH.")
    return path


def run(command, *, cwd=None, timeout=None):
    process = subprocess.run(command, cwd=cwd, capture_output=True, text=True,
                             encoding="utf-8", errors="replace", timeout=timeout)
    if process.returncode:
        detail = "\n".join((process.stderr.strip() or process.stdout.strip()).splitlines()[-18:])
        raise ProcessError(f"{command[0]} exited with {process.returncode}: {detail}")
    return process.stdout


def ffmpeg(*args, cwd=None):
    run([executable("ffmpeg"), "-hide_banner", "-nostdin", "-v", "error", "-xerror", "-n",
         *map(str, args)], cwd=cwd)


def probe(path, *, count_frames=False):
    command = [executable("ffprobe"), "-v", "error", "-protocol_whitelist", "file"]
    if count_frames:
        command.append("-count_frames")
    return json.loads(run([*command, "-show_format", "-show_streams", "-of", "json", str(path)]))


def picture_timestamps(path, index):
    command = [executable("ffprobe"), "-v", "error", "-protocol_whitelist", "file",
               "-select_streams", str(index), "-show_frames", "-show_entries",
               "frame=best_effort_timestamp", "-of", "json", str(path)]
    return [fraction(frame.get("best_effort_timestamp"))
            for frame in json.loads(run(command)).get("frames", [])]


def video_streams(info):
    return [stream for stream in info.get("streams", []) if stream["codec_type"] == "video"
            and not stream.get("disposition", {}).get("attached_pic")]


def audio_streams(info):
    return [stream for stream in info.get("streams", []) if stream["codec_type"] == "audio"]


def fraction(value):
    try:
        return Fraction(str(value))
    except (ValueError, ZeroDivisionError):
        return None


def stream_duration(stream):
    timebase = fraction(stream.get("time_base"))
    ticks = fraction(stream.get("duration_ts"))
    if timebase is not None and ticks is not None:
        return ticks * timebase
    return fraction(stream.get("duration"))
