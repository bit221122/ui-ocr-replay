import json
from pathlib import Path
import subprocess
import sys
import unittest

from ui_ocr_replay.replay import Decision, match_option, replay


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "samples" / "cases.json"


class TestMatching(unittest.TestCase):
    def test_order_changes_the_index(self):
        self.assertEqual(match_option("Ready", ["Ready", "Pending"]), Decision("matched", 0))
        self.assertEqual(match_option("Ready", ["Pending", "Ready"]), Decision("matched", 1))

    def test_normalization_does_not_erase_meaning(self):
        self.assertEqual(match_option("Batch 10", ["  Ｂａｔｃｈ　１０ ", "Batch 01"]), Decision("matched", 0))
        self.assertEqual(match_option("Ready", ["Not Ready", "Pending"]), Decision("no_match"))

    def test_matching_options_must_be_distinguishable(self):
        self.assertEqual(match_option("Ready", ["Ready", "READY"]), Decision("ambiguous"))
        self.assertEqual(match_option("Ready", ["", "Ready"]), Decision("unreadable"))

    def test_empty_target_is_invalid(self):
        with self.assertRaisesRegex(ValueError, "target"):
            match_option(" ", ["Ready", "Pending"])


class TestReplay(unittest.TestCase):
    def test_repeat_does_not_read_or_select_again(self):
        cases = json.loads(MANIFEST.read_text(encoding="utf-8"))["cases"]
        calls = []

        def read(case):
            calls.append(case["case_id"])
            return case["transcript"]

        report = replay(cases, read)
        self.assertEqual(report["cases"], 12)
        self.assertEqual(report["passed"], 12)
        self.assertEqual(len(calls), 11)
        repeated = report["results"][-1]
        self.assertEqual(repeated["status"], "duplicate_frame")
        self.assertIsNone(repeated["recognized_options"])
        self.assertIsNone(repeated["suggested_option_index"])

    def test_cli_prints_a_parseable_report(self):
        result = subprocess.run([sys.executable, "-m", "ui_ocr_replay", str(MANIFEST)],
                                cwd=ROOT, check=True, capture_output=True, text=True,
                                encoding="utf-8")
        report = json.loads(result.stdout)
        self.assertEqual(report["mode"], "transcript")
        self.assertEqual(report["passed"], report["cases"])
        self.assertEqual(len(report["manifest_sha256"]), 64)


if __name__ == "__main__":
    unittest.main()
