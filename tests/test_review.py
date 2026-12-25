"""Exercise the reviewer adapters offline. No installed CLI or credentials needed."""
import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(os.environ.get("MODEL_SKILL_DIR", Path(__file__).resolve().parents[1]))
spec = importlib.util.spec_from_file_location("review", ROOT / "scripts" / "review.py")
review = importlib.util.module_from_spec(spec)
spec.loader.exec_module(review)


class ReviewTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        brief = self.folder / "private project.txt"
        brief.write_text("Revision 2. Check fit.", encoding="utf-8")
        metrics = self.folder / "results.json"
        metrics.write_text('{"width": 42}', encoding="utf-8")
        self.argv = ["review.py", "--role", "delivery", "--brief", str(brief),
                     "--metrics", str(metrics)]

    def invoke(self, *args):
        output = io.StringIO()
        with patch.object(sys, "argv", self.argv + list(args)), contextlib.redirect_stdout(output):
            review.main()
        return json.loads(output.getvalue())

    def test_preview_is_offline(self):
        with patch.object(subprocess, "run") as run:
            result = self.invoke("--provider", "agy")
        run.assert_not_called()
        self.assertEqual(result["mode"], "preview")
        self.assertNotIn(str(self.folder), result["prompt"])

    def test_visual_review_without_images(self):
        self.argv[2] = "form"
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            self.invoke()

    def test_missing_cli(self):
        with patch.object(review.shutil, "which", return_value=None), self.assertRaises(ValueError):
            self.invoke("--provider", "claude", "--send")

    def test_cli_contracts(self):
        for provider in ("claude", "agy"):
            def fake_run(command, **kwargs):
                cwd = Path(kwargs["cwd"])
                self.assertNotEqual(cwd, self.folder)
                self.assertEqual({p.name for p in cwd.iterdir()}, {"brief-1.txt", "metrics-1.txt"})
                self.assertEqual((cwd / "metrics-1.txt").read_text(), '{"width": 42}')
                self.assertEqual(kwargs["timeout"], 10)
                self.assertNotIn(str(self.folder), str(command))
                self.assertIn("example-model", command)
                self.assertFalse(kwargs.get("shell", False))
                if provider == "agy":
                    rules = json.loads(command[command.index("--settings") + 1])
                    self.assertIn("write_file(*)", rules["permissions"]["deny"])
                    self.assertIn("command(*)", rules["permissions"]["deny"])
                    envelope = {"status": "SUCCESS", "response": "width 42"}
                else:
                    self.assertEqual(command[command.index("--tools") + 1], "Read")
                    self.assertIn("--restricted", command)
                    envelope = {"subtype": "success", "is_error": False, "result": "width 42"}
                return subprocess.CompletedProcess(command, 0, json.dumps(envelope), "")
            with self.subTest(provider=provider), patch.object(review.shutil, "which",
                    return_value=provider), patch.object(subprocess, "run", side_effect=fake_run):
                output = self.invoke("--provider", provider, "--model", "example-model",
                                     "--send", "--timeout", "10")
                self.assertEqual(output["critique"], "width 42")

    def test_refuse_false_success(self):
        for provider, rc, response, err in [
                ("agy", 0, '{"status":"SUCCESS","response":"ok"}', "Tool denied"),
                ("agy", 0, '{"status":"ERROR","response":"ok"}', ""),
                ("claude", 0, '{"subtype":"success","is_error":true,"result":"ok"}', ""),
                ("claude", 1, "{}", ""), ("agy", 0, "invalid JSON", "")]:
            with self.subTest(response=response), self.assertRaises(ValueError):
                review.parse(provider, subprocess.CompletedProcess([], rc, response, err))

    def test_timeout(self):
        with patch.object(review.shutil, "which", return_value="agy"), patch.object(
                subprocess, "run", side_effect=subprocess.TimeoutExpired(["agy"], 1)):
            with self.assertRaises(subprocess.TimeoutExpired):
                self.invoke("--provider", "agy", "--send", "--timeout", "1")


if __name__ == "__main__":
    unittest.main()
