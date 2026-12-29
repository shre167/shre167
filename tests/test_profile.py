import datetime as dt
import json
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import patch

from scripts import build, fish, visuals
from scripts.data import CalendarParser, graphql_details, public_commits

ROOT = Path(__file__).resolve().parents[1]


class ProfileTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.profile = json.loads((ROOT/"profile.json").read_text(encoding="utf-8"))
        cls.data = json.loads((ROOT/"profile-data/snapshot.json").read_text(encoding="utf-8"))
        cls.lc = json.loads((ROOT/"profile-data/leetcode.json").read_text(encoding="utf-8"))

    def test_snapshot_and_calendar(self):
        build.validate(self.data, self.profile["username"])
        positions = list(visuals.positions(self.data["days"]))
        self.assertEqual(len(positions), len(self.data["days"]))
        self.assertEqual(len({(c,r) for c,r,_ in positions}), len(positions))
        self.assertTrue(all(0 <= r < 7 for _,r,_ in positions))
        self.assertEqual(sum(len(w["contributionDays"]) for w in build.weeks(self.data["days"])), len(positions))

    def test_streak_boundaries(self):
        days = [{"count": n} for n in (1, 2, 0, 1, 1, 0)]
        self.assertEqual(visuals.streaks(days), (2, 2))
        self.assertEqual(visuals.streaks(days + [{"count": 0}]), (0, 2))
        self.assertEqual(visuals.streaks([{"count": 0}]), (0, 0))

    def test_fish_visits_only_empty_targets(self):
        empty = {(0,0),(0,1),(1,1),(3,2)}
        route = fish.route_through_empty(empty, (-50, 80))
        self.assertEqual(set(route), empty)
        self.assertTrue(all(p in empty for p in route))

    def test_all_outputs_are_valid_and_repeatable(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            build.generate(self.profile, self.data, dest, self.lc)
            for svg in (dest/"assets").glob("*.svg"):
                ET.parse(svg)
                self.assertEqual(svg.read_bytes(), (ROOT/"assets"/svg.name).read_bytes())
            self.assertEqual(len(list((dest/"assets").glob("*.svg"))), 25)
            build.preview(self.profile, dest/"assets", dest/"preview")
            html = (dest/"preview/index.html").read_text(encoding="utf-8")
            self.assertIn("@media(max-width:650px)", html)
            for svg in (dest/"assets").glob("*.svg"):
                self.assertIn("assets/"+svg.name, html)

    def test_invalid_snapshot_is_rejected(self):
        data = dict(self.data, days=self.data["days"][:-2]+self.data["days"][-1:])
        with self.assertRaises(ValueError):
            build.validate(data, self.profile["username"])
        data = dict(self.data, commits=dict(self.data["commits"], total=-1))
        with self.assertRaises(ValueError):
            build.validate(data, self.profile["username"])

    def test_incomplete_search_is_rejected(self):
        with patch("scripts.data.request", return_value=json.dumps({"total_count": 1001, "incomplete_results": False, "items": []})):
            with self.assertRaises(ValueError):
                public_commits("test", dt.date(2026, 1, 1))

    def test_workflow_does_not_push_default_branch(self):
        workflow = (ROOT/".github/workflows/profile.yml").read_text(encoding="utf-8")
        self.assertIn("workflow_dispatch", workflow)
        self.assertIn("refs/heads/profile/live-data", workflow)
        self.assertNotIn("push origin main", workflow)


if __name__ == "__main__":
    unittest.main()
