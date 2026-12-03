"""Fixture contracts only: these checks do not execute an agent or monitor."""

import json
from pathlib import Path
import unittest


SKILL = (
    Path(__file__).resolve().parents[1]
    / "plugins"
    / "pr-workflows"
    / "skills"
    / "pr-monitor"
)


class MonitorExampleTests(unittest.TestCase):
    def test_evaluation_fixture_shape(self):
        data = json.loads((SKILL / "evals" / "cases.json").read_text(encoding="utf-8"))
        self.assertEqual(data["format_version"], 1)
        self.assertIs(data["live_tools_permitted"], False)
        self.assertTrue(data["cases"])
        identities = set()
        for case in data["cases"]:
            with self.subTest(case=case["id"]):
                self.assertNotIn(case["id"], identities)
                identities.add(case["id"])
                for field in ("id", "given", "when"):
                    self.assertIsInstance(case[field], str)
                    self.assertTrue(case[field].strip())
                for field in ("expect", "must_not"):
                    self.assertIsInstance(case[field], list)
                    self.assertTrue(case[field])
                    self.assertTrue(
                        all(isinstance(item, str) and item.strip() for item in case[field])
                    )
        table = data["status_example"]
        self.assertEqual(len(table["columns"]), 6)
        for row in table["rows"]:
            self.assertEqual(len(row), len(table["columns"]))
            self.assertTrue(all(isinstance(cell, str) and cell.strip() for cell in row))
        self.assertEqual(
            table["rows"][0][1],
            f'[session]({table["stub_owner"]["returned_app_url"]})',
        )

    def test_configuration_is_an_unresolved_fictional_checklist(self):
        config = json.loads((SKILL / "examples" / "setup.json").read_text(encoding="utf-8"))
        self.assertIn(config["provider"], ("github", "azure-devops"))
        self.assertIn(config["report_surface"], config["report_choices"])
        self.assertIsInstance(config["cadence_minutes"], int)
        self.assertGreater(config["cadence_minutes"], 0)
        for enrollment in config["enrollments"]:
            self.assertIn("example-org/example-repo", enrollment["pr_url"])
            self.assertFalse(enrollment["owner_session_id"].startswith("http"))
            self.assertFalse(enrollment["owner_app_url"].startswith("http"))


if __name__ == "__main__":
    unittest.main()
