import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from repohealth import evaluate


class HealthTests(unittest.TestCase):
    def test_full_repo_scores_max(self):
        data = {
            "repo": {
                "description": "A useful tool",
                "homepage": "https://example.com",
                "has_discussions": True,
                "has_issues": True,
            },
            "topic_count": 10,
            "root_files": {"README.md", "LICENSE", "CHANGELOG.md", "CITATION.cff"},
            "dotgithub_files": {"CONTRIBUTING.md", "CODE_OF_CONDUCT.md", "ISSUE_TEMPLATE", "workflows"},
            "release_count": 1,
            "pages": False,
        }
        report = evaluate(data)
        self.assertEqual(report["score"], report["max_score"])
        self.assertEqual(report["verdict"], "HEALTHY")

    def test_empty_repo_has_missing_items(self):
        report = evaluate({"repo": {}, "topic_count": 0})
        self.assertEqual(report["score"], 0)
        self.assertEqual(len(report["missing"]), 14)

    def test_too_many_topics_fails_topic_check(self):
        data = {"repo": {"description": "x"}, "topic_count": 21}
        report = evaluate(data)
        names = [item["check"] for item in report["missing"]]
        self.assertIn("Topics", names)


if __name__ == "__main__":
    unittest.main()
