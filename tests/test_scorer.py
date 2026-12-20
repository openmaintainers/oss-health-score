import json
from pathlib import Path
import unittest

from oss_health_score.scorer import compute_grade, score_metrics


class TestScorer(unittest.TestCase):
    def test_grade_boundaries(self):
        self.assertEqual(compute_grade(95), "A")
        self.assertEqual(compute_grade(80), "B")
        self.assertEqual(compute_grade(70), "C")
        self.assertEqual(compute_grade(60), "D")
        self.assertEqual(compute_grade(42), "F")

    def test_sample_metrics(self):
        sample = Path(__file__).resolve().parent.parent / "examples" / "sample-metrics.json"
        data = json.loads(sample.read_text(encoding="utf-8"))
        report = score_metrics(data)
        self.assertEqual(report.repository, "openmaintainers/example-repo")
        self.assertGreaterEqual(report.total_score, 90.0)
        self.assertEqual(report.grade, "A")
        self.assertTrue(len(report.recommendations) >= 1)

    def test_empty_metrics_does_not_crash(self):
        report = score_metrics({"repository": "empty/repo"})
        self.assertEqual(report.grade, "F")
        self.assertLess(report.total_score, 10.0)


if __name__ == "__main__":
    unittest.main()
