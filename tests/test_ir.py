"""Regression coverage for cross-document IR invariants."""
from copy import deepcopy
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from core.plan import compile_plan
from core.project import load_json
from validation.project import validate

EXAMPLE = ROOT / "examples" / "ir-study" / "project.json"


class ProjectTests(unittest.TestCase):
    def setUp(self):
        self.project = load_json(EXAMPLE)

    def codes(self):
        return {problem["code"] for problem in validate(self.project, EXAMPLE.parent, check_files=False)}

    def test_valid_example_and_topological_order(self):
        self.assertEqual(self.codes(), set())
        plan = compile_plan(self.project)
        expected = {item["id"]: item for item in self.project["render"]["passes"]}
        self.assertEqual(expected.pop(plan["passes"][-1]["id"])["kind"], "encode")
        self.assertEqual(plan["video"][0]["storyboard"][0]["clipId"], plan["video"][0]["id"])

    def test_invalid_version_and_unknown_field(self):
        self.project["schemaVersion"] = "2.0"
        self.project["undocumented"] = True
        self.assertEqual(self.codes(), {"schema"})

    def test_broken_references_duplicate_id_and_gap(self):
        self.project["timeline"]["video"][0].update(sceneId="missing", startFrame=4)
        self.project["scenes"].append(deepcopy(self.project["scenes"][0]))
        self.project["storyboard"][0]["clipId"] = "missing"
        self.assertTrue({"duplicate-id", "video-continuity", "scene-range", "storyboard-clip"} <= self.codes())

    def test_invalid_audio_source_fade_and_path(self):
        self.project["assets"] = [{"id": "bad", "kind": "image", "path": "../image.png"}]
        self.project["timeline"]["audio"] = [{"id": "cue", "assetId": "bad", "role": "effect",
                                              "startFrame": 8, "sourceInFrame": 0,
                                              "durationFrames": 2, "fadeOutFrames": 3}]
        self.assertTrue({"asset-path", "audio-source", "audio-fade", "render-audio"} <= self.codes())

    def test_cycle_and_wrong_port(self):
        self.project["render"]["passes"] = [
            {"id": "first", "kind": "grade", "input": "second"},
            {"id": "second", "kind": "grade", "input": "first"},
            {"id": "export", "kind": "encode", "video": "first", "audio": "second"},
        ]
        self.assertTrue({"render-cycle", "render-input"} <= self.codes())

    def test_animation_target_and_time(self):
        self.project["animations"] = [
            {"id": "track", "sceneId": self.project["scenes"][0]["id"], "nodeId": "missing",
             "property": "opacity", "keys": [{"frame": 4, "value": 0}, {"frame": 4, "value": 2}]}
        ]
        self.assertTrue({"animation-target", "keyframe-time", "keyframe-value"} <= self.codes())

    def test_duplicate_json_key(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "duplicate.json"
            path.write_text('{"x": 1, "x": 2}', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Duplicate JSON field"):
                load_json(path)
