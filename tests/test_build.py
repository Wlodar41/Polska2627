"""The parts of the refresh that broke without a sound.  No network.  Run: python -m unittest discover tests"""
import datetime as dt
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "build"))
import check_page  # noqa: E402
import dfo_injuries  # noqa: E402
import live_2627  # noqa: E402


class DailyFaceoff(unittest.TestCase):
    def scrape(self, key):
        asked = []

        def page(slug):
            asked.append(slug)
            return {key: [{"slug": "anaheim-ducks", "name": "Anaheim Ducks"}, {"slug": "boston-bruins", "name": "Boston Bruins"}],
                    "combinations": {"teamAbbreviation": "ANA", "players": [{"name": "Player " + slug[:1], "injuryStatus": "ir"}]}}
        with mock.patch.object(dfo_injuries, "page", page):
            players, pages = dfo_injuries.scrape(pause=0)
        return asked, players, pages

    def test_every_team_is_read_under_the_new_name_and_the_old(self):
        for key in ("nhlTeams", "sortedTeams"):
            asked, players, pages = self.scrape(key)
            self.assertEqual((asked, len(players), pages), (["anaheim-ducks", "boston-bruins"], 2, 2), key)


class LastSeason(unittest.TestCase):
    def fetch(self, get):
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / "last.json"
            with mock.patch.object(live_2627, "LAST_SEASON", f), mock.patch.object(live_2627, "get", get):
                return live_2627.last_season_pool(), f.exists(), live_2627.last_season_pool()

    def test_all_pages_are_read_then_kept(self):
        asked = []

        def get(url):
            asked.append(url)
            start = int(url.split("start=")[1].split("&")[0])
            if "/goalie/" in url:
                return {"total": 1, "data": [{"playerId": 900, "goalieFullName": "G", "teamAbbrevs": "BOS"}]}
            return {"total": 150, "data": [{"playerId": i, "skaterFullName": f"S{i}", "positionCode": "D", "teamAbbrevs": "BOS,ANA"}
                                           for i in range(start, min(start + 100, 150))]}
        first, kept, again = self.fetch(get)
        self.assertEqual((len(first), kept, len(asked)), (151, True, 3))
        self.assertEqual(again, first)
        self.assertEqual((first[0]["t"], first[900]["pos"]), ("ANA", "G"))

    def test_a_list_that_fails_is_not_kept(self):
        def get(url):
            raise OSError("400")
        first, kept, _ = self.fetch(get)
        self.assertEqual((first, kept), ({}, False))


class Page(unittest.TestCase):
    def page(self, **change):
        d = {"live": True, "teams": [{}] * 10, "players": {str(i): {} for i in range(700)}, **change}
        return "<html>/*MOCK-DATA*/" + json.dumps(d) + "/*END-MOCK-DATA*/</html>\n"

    def test_the_page_in_this_repository_passes(self):
        self.assertEqual(check_page.page_faults((ROOT / "index.html").read_text(encoding="utf-8")), [])

    def test_a_broken_page_is_named(self):
        self.assertEqual(check_page.page_faults(self.page()), [])
        for text in ("<html></html>", self.page().replace("}", "", 1), self.page(live=False), self.page(teams=[{}] * 9),
                     self.page(players={}), self.page()[:-9]):
            self.assertTrue(check_page.page_faults(text))

    def test_an_old_source_is_named(self):
        with tempfile.TemporaryDirectory() as t:
            for f, when in (("dfo-injuries.json", "2026-12-16T05:55:43+00:00"), ("injuries.json", "2026-12-29")):
                (Path(t) / f).write_text(json.dumps({"fetched": when}), encoding="utf-8")
            got = check_page.source_faults(t, dt.datetime(2026, 12, 29, 17, tzinfo=dt.timezone.utc))
        self.assertEqual(len(got), 2)                       # the old one, and the one that is not there
        self.assertIn("13 days ago", got[0])


if __name__ == "__main__":
    unittest.main()
