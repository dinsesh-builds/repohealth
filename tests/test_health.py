import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from repohealth import evaluate
from repohealth.health import fetch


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

    def test_repo_name_cannot_contain_path_traversal(self):
        # Assert rejection happens locally: a 404 from GitHub would also raise
        # ValueError, which would make a weaker test pass on the old code.
        for value in ("owner/../../users/someone", "../users/someone", "owner/repo?x=1", "owner"):
            with patch("repohealth.health._get") as request:
                with self.assertRaises(ValueError):
                    fetch(value)
                self.assertFalse(request.called, value)

    def test_too_many_topics_fails_topic_check(self):
        data = {"repo": {"description": "x"}, "topic_count": 21}
        report = evaluate(data)
        names = [item["check"] for item in report["missing"]]
        self.assertIn("Topics", names)


if __name__ == "__main__":
    unittest.main()
