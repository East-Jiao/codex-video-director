"""Ensure tool checks distinguish optional dependencies and broken installs."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from core.project import atomic_json
from validation.environment import ffmpeg_check, inspect_environment


class EnvironmentTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.templates = Path(temp.name)
        atomic_json(self.templates / "package.json", {
            "dependencies": {"remotion": "4.0.548", "three": "0.180.0"},
        })
        node_and_blender = {
            "node": {"status": "available", "version": "v24.0.0"},
            "blender": {"status": "missing"},
        }
        for mock in (
            patch("validation.environment.TEMPLATES", self.templates),
            patch("validation.environment.ffmpeg_check", return_value={"status": "available"}),
            patch("validation.environment.schema_dependencies"),
            patch.dict("validation.environment.os.environ", {"VIDEO_DIRECTOR_BROWSER": ""}),
            patch("validation.environment.command_check", side_effect=lambda name, *args, **kwargs:
                  node_and_blender[name].copy()),
        ):
            mock.start()
            self.addCleanup(mock.stop)

    def test_ffmpeg_only_reports_missing_optional_tools(self):
        report = inspect_environment(["ffmpeg"])
        self.assertTrue(report["ok"])
        self.assertEqual(report["checks"]["remotion"]["status"], "missing")
        self.assertFalse(report["checks"]["threejs"]["required"])
        self.assertFalse(report["checks"]["blender"]["required"])
        self.assertTrue(report["dependenciesOk"])
        self.assertEqual(report["renderTests"]["ffmpeg"]["status"], "not-tested")

    def test_missing_validation_blocks_ffmpeg_project_and_smoke_test(self):
        directory = self.templates / "output"
        with patch("validation.environment.schema_dependencies", side_effect=ValueError("Install jsonschema")):
            report = inspect_environment(["ffmpeg"], directory)
        self.assertFalse(report["dependenciesOk"])
        self.assertFalse(report["ok"])
        self.assertEqual(report["checks"]["python"]["status"], "unusable")
        self.assertEqual(report["renderTests"]["ffmpeg"]["status"], "blocked")
        self.assertFalse(directory.exists())

    def test_browser_backend_needs_shared_template_dependencies(self):
        atomic_json(self.templates / "node_modules/remotion/package.json", {"version": "4.0.548"})
        atomic_json(self.templates / "node_modules/three/package.json", {"version": "0.160.0"})
        report = inspect_environment(["remotion"])
        self.assertFalse(report["ok"])
        self.assertEqual(report["checks"]["remotion"]["status"], "available")
        self.assertEqual(report["checks"]["threejs"]["status"], "unusable")
        self.assertTrue(report["checks"]["threejs"]["required"])

    def test_unscoped_doctor_requires_blender(self):
        report = inspect_environment(None)
        self.assertFalse(report["ok"])
        self.assertTrue(report["checks"]["blender"]["required"])

    def test_smoke_checks_only_the_requested_browser_renderer_and_never_downloads(self):
        for name, version in (("remotion", "4.0.548"), ("three", "0.180.0")):
            atomic_json(self.templates / f"node_modules/{name}/package.json", {"version": version})
        directory = self.templates / "output"
        with patch("validation.project.validate", return_value=[]), patch("rendering.pipeline.execute") as execute:
            report = inspect_environment(["threejs"], directory)
        self.assertTrue(report["dependenciesOk"])
        self.assertFalse(report["ok"])
        self.assertEqual(report["renderTests"]["ffmpeg"]["status"], "passed")
        self.assertEqual(report["renderTests"]["threejs"]["status"], "blocked")
        self.assertEqual(report["renderTests"]["remotion"]["status"], "not-tested")
        execute.assert_called_once()
        self.assertEqual(list(directory.iterdir()), [])


class FFmpegCheckTests(unittest.TestCase):
    def test_missing_encoder_is_reported_even_if_version_commands_succeed(self):
        with patch("validation.environment.command_check", side_effect=lambda name, flag: {
            "status": "available", "path": name, "version": f"{name} version 8.0",
        }), patch("validation.environment.run", side_effect=[
            "reset_sar", " V..... ffv1\n A..... aac\n A..... pcm_f32le\n",
        ]):
            report = ffmpeg_check()
        self.assertEqual(report["status"], "unusable")
        self.assertIn("libx264", report["executables"]["ffmpeg"]["message"])
