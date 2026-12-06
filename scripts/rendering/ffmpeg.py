"""Frame-exact picture assembly and sample-addressed audio mixing."""
from analysis.quality import SAMPLE_RATE
from core.project import asset_path, rate
from media.tools import audio_streams, ffmpeg, fraction, probe, stream_duration, video_streams


def set_frame_clock(fps):
    return f"settb=1/{fps.numerator},setpts=N*{fps.denominator}"


def intermediate(filters, fps, output):
    return ["-vf", filters, "-an", "-r", str(fps), "-c:v", "ffv1", "-pix_fmt", "yuv444p", output]


def video_clip(plan, clip, root, directory):
    fps = rate(plan)
    width, height = plan["canvas"]["width"], plan["canvas"]["height"]
    length, offset = clip["durationFrames"], clip["sourceInFrame"]
    output = directory / "clip.nut"
    if "scene" in clip:
        color = clip["scene"]["background"][1:]
        ffmpeg("-f", "lavfi", "-i", f"color=c=0x{color}:s={width}x{height}:r={fps}",
               "-frames:v", length, *intermediate(set_frame_clock(fps), fps, output))
    else:
        source = asset_path(root, clip["asset"]["path"])
        streams = video_streams(probe(source))
        if not streams:
            raise ValueError("The source contains no picture stream.")
        args = ["-protocol_whitelist", "file", "-i", source, "-map", f"0:{streams[0]['index']}"]
        fit = (f"scale={width}:{height}:force_original_aspect_ratio=decrease:"
               f"force_divisible_by=2:reset_sar=1,pad={width}:{height}:(ow-iw)/2:(oh-ih)/2,setsar=1")
        filters = f"setpts=PTS-STARTPTS,fps={fps}:start_time=0,{fit}"
        if clip["asset"]["kind"] == "image":
            # Decode one still, then hold it for the exact cut length.
            filters = f"{fit},trim=end_frame=1,loop=loop={length - 1}:size=1:start=0"
        else:
            filters += f",trim=start_frame={offset}:end_frame={offset + length}"
        ffmpeg(*args, "-frames:v", length, *intermediate(f"{filters},{set_frame_clock(fps)}", fps, output))
    verify_clip(output, length)


def encode_frames(plan, clip, pattern, output):
    fps = rate(plan)
    ffmpeg("-framerate", fps, "-start_number", 0, "-i", pattern, "-frames:v", clip["durationFrames"],
           *intermediate(set_frame_clock(fps), fps, output))
    verify_clip(output, clip["durationFrames"])


def verify_clip(path, expected_frames):
    streams = video_streams(probe(path, count_frames=True))
    actual = fraction(streams[0].get("nb_read_frames")) if streams else None
    if actual != expected_frames:
        raise ValueError(f"Requested {expected_frames} frames; decoded {actual or 0}. Check the source trim or render range.")


def picture(plan, stage, output):
    fps = rate(plan)
    playlist = stage / "picture.ffconcat"
    entries = [f"file shots/{clip['id']}/clip.nut" for clip in plan["video"]]
    playlist.write_text("ffconcat version 1.0\n" + "\n".join(entries) + "\n", encoding="ascii")
    ffmpeg("-f", "concat", "-safe", "1", "-i", playlist.name,
           *intermediate(set_frame_clock(fps), fps, output), cwd=stage)


def samples(frame, fps):
    return round(frame * SAMPLE_RATE / fps)


def cut_audio(clip, fps, root, output, *, window=None):
    source = asset_path(root, clip["asset"]["path"])
    streams = audio_streams(probe(source))
    if not streams:
        raise ValueError("The source contains no audio stream.")
    start, offset, frames = clip["startFrame"], clip["sourceInFrame"], clip["durationFrames"]
    start_sample = samples(start, fps)
    length = samples(start + frames, fps) - start_sample
    trim_start, trim_end = 0, length
    if window is not None:
        trim_start = max(0, samples(window[0], fps) - start_sample)
        trim_end = min(length, samples(window[1], fps) - start_sample)
    offset_samples = samples(offset, fps)
    fade_in = samples(start + clip.get("fadeInFrames", 0), fps) - samples(start, fps)
    fade_out = samples(start + frames, fps) - samples(start + frames - clip.get("fadeOutFrames", 0), fps)
    filters = [
        f"aresample={SAMPLE_RATE}",
        "aformat=sample_fmts=flt:channel_layouts=stereo",
        f"atrim=start_sample={offset_samples}:end_sample={offset_samples + trim_end}",
        "asetpts=N/SR/TB",
        f"volume={clip.get('gainDb', 0)}dB",
    ]
    if fade_in:
        filters.append(f"afade=t=in:ss=0:ns={fade_in}")
    if fade_out:
        filters.append(f"afade=t=out:ss={length - fade_out}:ns={fade_out}")
    if trim_start:
        filters.extend((f"atrim=start_sample={trim_start}", "asetpts=N/SR/TB"))
    ffmpeg("-protocol_whitelist", "file", "-i", source, "-map", f"0:{streams[0]['index']}",
           "-af", ",".join(filters), "-c:a", "pcm_f32le", output)
    requested = trim_end - trim_start
    streams = audio_streams(probe(output))
    if not streams or stream_duration(streams[0]) != fraction(requested) / SAMPLE_RATE:
        raise ValueError(f"Source is shorter than the requested {requested}-sample audio range.")


def mix_audio(plan, cuts, output):
    fps = rate(plan)
    start = plan.get("projectStartFrame", 0)
    start_sample = samples(start, fps)
    duration = samples(start + plan["durationFrames"], fps) - start_sample
    inputs, filters, ports = [], [], []
    for index, (clip, path) in enumerate(zip(plan["audio"], cuts, strict=True)):
        inputs.extend(("-i", path))
        port = f"[a{index}]"
        delay = max(0, samples(clip["startFrame"], fps) - start_sample)
        filters.append(f"[{index}:a]adelay={delay}S:all=1{port}")
        ports.append(port)
    filters.append(f"{''.join(ports)}amix=inputs={len(ports)}:normalize=0:duration=longest,"
                   f"apad=whole_len={duration},atrim=end_sample={duration}[mix]")
    ffmpeg(*inputs, "-filter_complex", ";".join(filters), "-map", "[mix]", "-c:a", "pcm_f32le", output)


def grade(plan, render_pass, source, output):
    settings = ":".join(f"{key}={render_pass.get(key, default)}" for key, default in
                        (("saturation", 1), ("contrast", 1), ("brightness", 0)))
    ffmpeg("-i", source, *intermediate(f"eq={settings}", rate(plan), output))


def encode(plan, video, audio, output):
    sound = ["-i", audio, "-map", "1:a:0", "-c:a", "aac", "-b:a", "192k"] if audio else ["-an"]
    fps = rate(plan)
    ffmpeg("-i", video, *sound, "-map", "0:v:0", "-vf", set_frame_clock(fps), "-r", fps,
           "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
           "-video_track_timescale", fps.numerator, "-movflags", "+faststart", output)
