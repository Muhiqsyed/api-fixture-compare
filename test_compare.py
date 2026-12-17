import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def run(expected, actual):
    return subprocess.run([sys.executable, str(ROOT / "compare.py"), expected, actual],
                          cwd=ROOT, capture_output=True, text=True)


class CompareTests(unittest.TestCase):
    def test_sample(self):
        result = run("expected.json", "actual.json")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout.splitlines(), [
            'UNEXPECTED $["count"]', 'VALUE CHANGED $["items"][0]["available"]',
            'MISSING $["next"]'])

    def test_match(self):
        result = run("expected.json", "expected.json")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.strip(), "Fixtures match.")

    def test_bad_json(self):
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / "bad.json"
            for body in ('{', '{"k":1,"k":2}', '{"k":NaN}'):
                with self.subTest(body=body):
                    file.write_text(body, encoding="utf-8")
                    result = run("expected.json", str(file))
                    self.assertEqual(result.returncode, 2)
                    self.assertIn("Cannot read actual fixture", result.stderr)

    def test_type_and_list_length(self):
        with tempfile.TemporaryDirectory() as folder:
            left, right = [Path(folder) / name for name in ("a.json", "b.json")]
            left.write_text("[1,null]", encoding="utf-8")
            right.write_text("[true]", encoding="utf-8")
            result = run(str(left), str(right))
            self.assertEqual(result.returncode, 1)
            self.assertEqual(result.stdout.splitlines(), ["TYPE CHANGED $[0]", "MISSING $[1]"])

    def test_missing_file(self):
        result = run("expected.json", "does-not-exist.json")
        self.assertEqual(result.returncode, 2)
