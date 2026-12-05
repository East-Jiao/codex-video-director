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
