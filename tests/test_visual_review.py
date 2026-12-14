"""Run with python3 -B -m unittest discover -s tests using an authorised TMPDIR."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class VisualReview(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.plan = json.loads((ROOT / "assets/visual-plan.json").read_text())

    def run_check(self, expected, *flags):
        path = self.folder / "plan.json"
        path.write_text(json.dumps(self.plan))
        result = subprocess.run([sys.executable, "-B", ROOT / "scripts/visual_review.py",
                                 path, *flags], text=True, capture_output=True)
        self.assertEqual(result.returncode, expected, result.stderr + result.stdout)
        return result.stdout + result.stderr

    def test_60_repositories(self):
        example = self.plan["visuals"][0]
        self.plan["visuals"] = [
            dict(example, domain=f"domain-{i // 10}", source=f"repo-{i}.d2",
                 output=f"repo-{i}.svg", purpose=("execution" if i % 2 else "ownership"))
            for i in range(60)]
        self.assertIn("one tool (d2) across all 60", self.run_check(1))
        self.plan["visuals"][-1].update(tool="dot", source="consumers.dot",
                                       form="dependency graph")
        self.assertIn("59/60", self.run_check(1))

    def test_local_repetition(self):
        a,b,c,d,e = self.plan["visuals"]
        self.plan["visuals"] = [a,b,c,d,e,dict(a,purpose="failure"),dict(a,purpose="execution")]
        self.assertIn("platform (3)", self.run_check(1))

    def test_same_form_different_renderers(self):
        for row in self.plan["visuals"]:
            row["form"] = "boxes"
        self.assertIn("one form", self.run_check(1))

    def test_exclusions_and_missing_files(self):
        self.run_check(0)
        self.assertIn("missing", self.run_check(2, "--check-files"))
        for entry in self.plan["visuals"]:
            for key in ("source", "output"):
                (self.folder / entry[key]).write_text("synthetic")
        self.run_check(0, "--check-files")
        extra = self.folder / "untracked.d2"
        extra.write_text("a -> b")
        self.assertIn("unregistered", self.run_check(2, "--check-files"))
        extra.unlink()
        (self.folder / "handoff.md").write_text("~~~Mermaid\ngraph LR\n~~~")
        self.assertIn("excluded", self.run_check(2, "--check-files"))
        self.plan["visuals"][0]["tool"] = "mmdc"
        self.assertIn("excluded", self.run_check(2))

    def test_one_requested_figure(self):
        self.plan["visuals"] = self.plan["visuals"][:1]
        self.run_check(0)


if __name__ == "__main__":
    unittest.main()
