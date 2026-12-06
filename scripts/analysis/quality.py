"""Verify the export and locate visual review points in the source timeline."""
from core.project import issue, rate, report
from media.tools import audio_streams, ffmpeg, fraction, picture_timestamps, probe, stream_duration, video_streams

SAMPLE_RATE = 48000


def sample_locations(plan):
    location = {}
    for clip in plan["video"]:
        start = clip["startFrame"]
        end = start + clip["durationFrames"] - 1
        for frame in sorted({start, (start + end) // 2, end}):
            location[frame] = {
                "frame": frame,
                "clipId": clip["id"],
                "shotIds": [shot["id"] for shot in clip["storyboard"]],
                **({"sceneId": clip["sceneId"]} if "sceneId" in clip else {"assetId": clip["assetId"]}),
            }
            if "projectStartFrame" in plan:
                location[frame]["projectFrame"] = plan["projectStartFrame"] + frame
    return list(location.values())


def quality_report(plan, path, *, decode=True):
    info = probe(path, count_frames=True)
    videos, sounds = video_streams(info), audio_streams(info)
    fps = rate(plan)
    duration = plan["durationFrames"] / fps
    problems = []

    if len(videos) != 1:
        problems.append(issue("video-streams", "/timeline/video", "Expected exactly one picture stream."))
    else:
        video = videos[0]
        for key, value in plan["canvas"].items():
            if video.get(key) != value:
                problems.append(issue("canvas", f"/canvas/{key}", f"Expected {value}; got {video.get(key)}."))
        if video.get("codec_name") != "h264" or video.get("pix_fmt") != "yuv420p":
            problems.append(issue("video-format", "/render", "Expected H.264 with yuv420p."))
        if fraction(video.get("avg_frame_rate")) != fps:
            problems.append(issue("actual-rate", "/timebase", f"Expected CFR {fps}."))
        if fraction(video.get("nb_read_frames")) != plan["durationFrames"]:
            problems.append(issue("frame-count", "/durationFrames", f"Expected {plan['durationFrames']} decoded frames."))
        if stream_duration(video) != duration:
            problems.append(issue("video-length", "/durationFrames", f"Expected {duration} seconds of picture."))
        clock = fraction(video.get("time_base"))
        timestamps = picture_timestamps(path, video["index"])
        if clock is None or len(timestamps) != plan["durationFrames"]:
            problems.append(issue("video-clock", "/timebase", "The required frame timestamps are missing."))
        else:
            for frame, tick in enumerate(timestamps):
                if tick is None or abs(tick * clock - frame / fps) > clock / 2:
                    problems.append(issue("video-clock", "/timebase", "Unexpected presentation timestamp.", frame=frame))
                    break

    if len(sounds) != int(bool(plan["audio"])):
        problems.append(issue("audio-streams", "/timeline/audio", "Audio stream count differs from the timeline."))
    elif sounds:
        audio = sounds[0]
        if (audio.get("codec_name") != "aac" or audio.get("channels") != 2
                or fraction(audio.get("sample_rate")) != SAMPLE_RATE):
            problems.append(issue("audio-format", "/render", "Expected AAC stereo at 48 kHz."))
        length = stream_duration(audio)
        if length is None or abs(length - duration) > fraction(1024) / SAMPLE_RATE:
            problems.append(issue("audio-length", "/timeline/audio", "Audio length differs from the picture."))
        if fraction(audio.get("start_time")) != 0:
            problems.append(issue("audio-clock", "/timeline/audio", "Audio must start at project time zero."))

    if decode and (videos or sounds):
        try:
            selection = [arg for stream in [*videos, *sounds] for arg in ("-map", f"0:{stream['index']}")]
            ffmpeg("-protocol_whitelist", "file", "-i", path, *selection, "-f", "null", "-")
        except ValueError as exc:
            problems.append(issue("decode", "/render", str(exc)))

    video_summary = {key: videos[0].get(key) for key in
                     ("codec_name", "pix_fmt", "width", "height", "avg_frame_rate", "nb_read_frames", "duration")} if videos else None
    audio_summary = {key: sounds[0].get(key) for key in
                     ("codec_name", "channels", "sample_rate", "duration")} if sounds else None
    return report(problems, phase="qa", projectId=plan["projectId"], media=path.name,
                  fullDecode=decode and bool(videos or sounds) and not any(p["code"] == "decode" for p in problems),
                  video=video_summary, audio=audio_summary,
                  visualReview={"status": "pending", "samples": sample_locations(plan)})
