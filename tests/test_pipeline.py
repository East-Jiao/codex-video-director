"""Render a small mixed-media edit and compare its decoded output to the IR."""
from array import array
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from analysis.quality import quality_report
from analysis.review import build_review
from core.plan import compile_plan, preview_plan
from core.project import atomic_json, load_json
from media.tools import ffmpeg, probe, video_streams
from rendering.pipeline import RenderFailure, execute
from validation.project import validate

EXAMPLE = ROOT / "examples" / "ir-study" / "project.json"


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "Requires FFmpeg and ffprobe")
class PipelineTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.project = load_json(EXAMPLE)
        self.path = self.root / "project.json"

    def render(self):
        atomic_json(self.path, self.project)
        self.assertEqual(validate(self.project, self.root), [])
        return execute(compile_plan(self.project), self.path, self.root / "render")

    def test_fractional_rate_and_cut_boundary(self):
        self.assertTrue(self.render()["ok"])
        video = self.root / "render" / "final.mp4"
        plan = compile_plan(self.project)
        index = build_review(plan, video, self.root / "review")
        self.assertTrue(index.is_file())
        samples = load_json(index.parent / "samples.json")["samples"]
        self.assertEqual([item["frame"] for item in samples], [0, 11, 23, 24, 35, 47])
        pixels = []
        for item in samples[2:4]:
            pixels.append(subprocess.check_output([
                "ffmpeg", "-v", "error", "-i", str(index.parent / item["image"]),
                "-vf", "scale=1:1", "-vframes", "1", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"
            ]))
        blue, orange = pixels
        self.assertGreater(blue[2], blue[0])
        self.assertGreater(orange[0], orange[2])
        self.project["canvas"]["width"] = 640
        self.assertEqual(quality_report(compile_plan(self.project), video)["issues"][0]["code"], "canvas")
        with self.assertRaisesRegex(ValueError, "new render directory"):
            self.render()

    def test_asset_picture_and_sample_aligned_audio_mix(self):
        ffmpeg("-f", "lavfi", "-i", "testsrc2=s=160x90:r=25:d=2", "-c:v", "libx264", self.root / "source.mp4")
        ffmpeg("-f", "lavfi", "-i", "color=c=green:s=120x100", "-frames:v", 1, self.root / "still.png")
        ffmpeg("-f", "lavfi", "-i", "sine=f=440:r=48000:d=2", self.root / "cue.wav")
        self.project["assets"] = [
            {"id": "picture", "kind": "video", "path": "source.mp4"},
            {"id": "still", "kind": "image", "path": "still.png"},
            {"id": "tone", "kind": "audio", "path": "cue.wav"},
        ]
        for clip, asset, offset in zip(self.project["timeline"]["video"], ("picture", "still"), (7, 0)):
            del clip["sceneId"]
            clip.update(assetId=asset, sourceInFrame=offset)
        self.project["timeline"]["audio"] = [
            {"id": "cue", "assetId": "tone", "role": "effect", "startFrame": 12,
             "sourceInFrame": 4, "durationFrames": 24, "fadeInFrames": 4, "fadeOutFrames": 4}
        ]
        self.project["render"]["passes"][0]["audio"] = "sound"
        self.project["render"]["passes"].append({"id": "sound", "kind": "audio"})
        self.assertTrue(self.render()["ok"])
        mix = self.root / "render" / "mix.wav"
        data = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(mix), "-f", "f32le", "-"])
        values = array("f", data)
        self.assertEqual(len(values) // 2, 96096)
        self.assertEqual(max(map(abs, values[:24024 * 2])), 0)
        self.assertGreater(max(map(abs, values[33000 * 2:48000 * 2])), 0.04)
        self.assertEqual(max(map(abs, values[72072 * 2:])), 0)
        stream = video_streams(probe(self.root / "render" / "final.mp4", count_frames=True))[0]
        self.assertEqual(stream["nb_read_frames"], "48")

        preview = preview_plan(compile_plan(self.project), frames=(14, 34))
        execute(preview, self.path, self.root / "preview")
        local_data = subprocess.check_output([
            "ffmpeg", "-v", "error", "-i", str(self.root / "preview/mix.wav"), "-f", "f32le", "-"
        ])
        self.assertEqual(local_data, data[28028 * 8:68068 * 8])

    def test_preview_cli_renders_cross_cut_and_reports_original_frames(self):
        atomic_json(self.path, self.project)
        preview_dir = self.root / "preview"
        subprocess.run([sys.executable, str(ROOT / "scripts/video_director.py"), "preview", str(self.path),
                        str(preview_dir), "--frames", "23", "25"], capture_output=True, check=True)
        qa = load_json(preview_dir / "qa.json")
        self.assertEqual(qa["video"]["nb_read_frames"], "2")
        locations = qa["visualReview"]["samples"]
        self.assertEqual([(item["frame"], item["projectFrame"], item["clipId"]) for item in locations],
                         [(0, 23, "blue-cut"), (1, 24, "orange-cut")])
        plan = load_json(preview_dir / "plan.json")
        self.assertEqual([item["sourceInFrame"] for item in plan["video"]], [23, 0])
        self.assertTrue((preview_dir / "preview.mp4").is_file())

    def test_preview_by_clip_skips_unstaged_assets_outside_selection(self):
        self.project["assets"] = [{"id": "unstaged", "kind": "video", "path": "unstaged.mp4"}]
        clip = self.project["timeline"]["video"][0]
        del clip["sceneId"]
        clip["assetId"] = "unstaged"
        atomic_json(self.path, self.project)
        preview_dir = self.root / "preview"
        subprocess.run([sys.executable, str(ROOT / "scripts/video_director.py"), "preview", str(self.path),
                        str(preview_dir), "--clip", "orange-cut"], capture_output=True, check=True)
        plan = load_json(preview_dir / "plan.json")
        self.assertEqual([clip["id"] for clip in plan["video"]], ["orange-cut"])

    def test_failed_trim_publishes_no_partial_directory(self):
        ffmpeg("-f", "lavfi", "-i", "testsrc2=s=160x90:r=24:d=0.2", "-c:v", "libx264", self.root / "short.mp4")
        self.project["assets"] = [{"id": "short", "kind": "video", "path": "short.mp4"}]
        clip = self.project["timeline"]["video"][0]
        del clip["sceneId"]
        clip["assetId"] = "short"
        with self.assertRaises(RenderFailure) as raised:
            self.render()
        self.assertEqual(raised.exception.problems[0]["clipId"], "blue-cut")
        self.assertFalse((self.root / "render").exists())

    def test_qa_catches_variable_timestamps_at_the_expected_average_rate(self):
        self.assertTrue(self.render()["ok"])
        video = self.root / "render" / "final.mp4"
        variable = self.root / "variable.mp4"
        ffmpeg("-i", video, "-vf", "setpts='if(eq(N,15),PTS+240,PTS)'", "-fps_mode", "passthrough",
               "-enc_time_base", "1:24000", "-video_track_timescale", 24000, "-c:v", "libx264", variable)
        result = quality_report(compile_plan(self.project), variable)
        self.assertEqual(result["video"]["avg_frame_rate"], "24000/1001")
        self.assertEqual([(item["code"], item["frame"]) for item in result["issues"]], [("video-clock", 15)])
