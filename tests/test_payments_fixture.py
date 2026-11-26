import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
QUESTION = "Where do I change the retry limit, and which test covers it?"


def git(repo, *args):
    return subprocess.check_output(
        ["git", "-C", str(repo), *args], encoding="utf-8"
    ).strip()


class PaymentsFixtureTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        workspace = tempfile.TemporaryDirectory()
        cls.addClassCleanup(workspace.cleanup)
        cls.repo = Path(workspace.name) / "payments"
        cls.commits = cls.build(cls.repo)
        cls.labels = json.loads((ROOT / "eval" / "questions.json").read_text("utf-8"))

    @staticmethod
    def build(repo):
        result = subprocess.run(
            [sys.executable, str(ROOT / "fixtures" / "build_payments.py"), str(repo)],
            capture_output=True,
            text=True,
        )
        if result.returncode:
            raise AssertionError(result.stderr)
        return json.loads(result.stdout)

    def test_build_is_reproducible(self):
        self.assertEqual(self.commits, self.build(self.repo.with_name("repeat")))
        a, b = self.commits["A"], self.commits["B"]
        for commit in (a, b):
            self.assertRegex(commit, r"^[0-9a-f]{40}$")
        self.assertEqual(git(self.repo, "rev-parse", f"{b}^"), a)
        self.assertEqual(git(self.repo, "rev-parse", "main"), b)

    def test_fixture_suite_passes_at_both_commits(self):
        for version, commit in self.commits.items():
            with self.subTest(version=version):
                git(self.repo, "checkout", "--detach", commit)
                result = subprocess.run(
                    [sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests", "-v"],
                    cwd=self.repo,
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("test_stops_at_retry_limit", result.stderr)

    def test_all_labels_reference_existing_evidence(self):
        self.assertEqual(len(self.labels), 20)
        self.assertEqual(len({label["id"] for label in self.labels}), 20)
        self.assertEqual({label["split"] for label in self.labels}, {"development", "held-out"})
        self.assertEqual({label["commit"] for label in self.labels}, {"A", "B"})
        for label in self.labels:
            with self.subTest(question=label["id"]):
                self.assertTrue(label["question"].strip())
                status = label["evidence_status"]
                self.assertIn(status, {"supported", "partial", "insufficient"})
                self.assertEqual(bool(label["expected_spans"]), status != "insufficient")
                self.assertEqual(bool(label.get("missing_evidence")), status != "supported")
                commit = self.commits[label["commit"]]
                for span in label["expected_spans"]:
                    self.assertTrue(self.source_span(commit, span).strip())

    def source_span(self, commit, span):
        # Preserve the leading blank lines in the Git blob.
        lines = subprocess.check_output(
            ["git", "-C", str(self.repo), "show", f"{commit}:{span['path']}"],
            encoding="utf-8",
        ).splitlines()
        start, end = span["start_line"], span["end_line"]
        self.assertTrue(1 <= start <= end <= len(lines), span)
        return "\n".join(lines[start - 1:end])

    def test_centerpiece_cites_the_setting_and_its_test_at_each_commit(self):
        examples = {label["commit"]: label for label in self.labels if label["question"] == QUESTION}
        self.assertEqual(set(examples), {"A", "B"})
        for version, setting_path in (("A", "payments/settings.py"), ("B", "payments/retry.py")):
            with self.subTest(version=version):
                label = examples[version]
                self.assertEqual(label["evidence_status"], "supported")
                spans = {span["path"]: span for span in label["expected_spans"]}
                self.assertEqual(set(spans), {setting_path, "tests/test_worker.py"})
                commit = self.commits[version]
                self.assertIn("RETRY_LIMIT = 2", self.source_span(commit, spans[setting_path]))
                self.assertIn(
                    "def test_stops_at_retry_limit",
                    self.source_span(commit, spans["tests/test_worker.py"]),
                )
                module = Path(setting_path).stem
                self.assertIn(f"from payments.{module} import RETRY_LIMIT", git(
                    self.repo, "show", f"{commit}:payments/worker.py"
                ))
