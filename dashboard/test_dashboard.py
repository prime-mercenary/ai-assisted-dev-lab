from io import BytesIO, StringIO
import unittest

import pandas as pd

from app import app, overview
from survey import HEADERS, LABELS, categories, load_survey, number


class CleaningTests(unittest.TestCase):
    def test_aliases_and_repeated_choices(self):
        self.assertEqual(categories("language", "py, Python and C; C++/cpp"),
                         ("Python", "C", "C++"))
        self.assertEqual(categories("music", "Spotify; spotify, YT Music"),
                         ("Spotify", "YouTube Music"))
        self.assertEqual(categories("team", "chennai super kings"), ("CSK",))
        self.assertEqual(categories("singer", "Anirudh, anirudh ravichandran"),
                         ("Anirudh Ravichandran",))
        self.assertNotEqual(categories("movie", "Dhurandhar"),
                            categories("movie", "Dhurandhar 2"))

    def test_numbers_and_units(self):
        self.assertEqual(number("sleep", "around 7 hrs"), 7)
        self.assertEqual(number("screen", "90 minutes"), 1.5)
        self.assertEqual(number("commute", "1.5 hours"), 90)
        self.assertEqual(number("sleep", "0"), 0)
        self.assertEqual(number("screen", "24"), 24)
        for key, value in [("sleep", "25"), ("commute", "-1"), ("git", "3.5"),
                           ("python", "0"), ("wrapped", "6000+ mins")]:
            self.assertIsNone(number(key, value))

    def test_same_time_or_same_answers_do_not_imply_duplicates(self):
        base = dict.fromkeys(HEADERS, "")
        base.update(time="2026/12/18 9:28:58 AM GMT+5:30", section="7",
                    language="Py;Python", git="6", sleep="7")
        rows = [base, dict(base, sleep=" 7 "), dict(base, language="C++"),
                dict(base, time="2026/12/18 9:29:00 AM GMT+5:30")]
        source = pd.DataFrame(rows).rename(columns=HEADERS)
        result = load_survey(StringIO(source.to_csv(index=False)))
        self.assertEqual(len(result.frame), 3)
        self.assertEqual(result.duplicates["7"], 1)
        self.assertEqual(result.counts("language")[0].to_dict(), {"Python": 2, "C++": 1})
        self.assertEqual(result.counts("git")[1], 0)
        self.assertIsNone(overview(result)["ring"])


class DashboardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = app.test_client()
        cls.survey = load_survey()

    def test_class_export_totals(self):
        self.assertEqual(len(self.survey.frame), 103)
        self.assertFalse(self.survey.duplicates)
        self.assertEqual(self.survey.counts("section")[0].to_dict(),
                         {"7": 29, "8": 35, "9": 39})
        self.assertEqual(self.survey.counts("ai")[0].to_dict(),
                         {"Yes": 80, "Sometimes": 21, "No": 2})
        self.assertEqual(self.survey.counts("language")[1], 99)
        self.assertEqual(self.survey.counts("language")[0]["C"], 37)
        self.assertEqual(self.survey.counts("music")[0]["Spotify"], 75)
        self.assertEqual(self.survey.counts("singer")[0]["Arijit Singh"], 23)
        self.assertEqual(self.survey.counts("movie")[0]["Avengers: Doomsday"], 9)
        self.assertEqual(self.survey.frame.commute.median(), 15)
        report = overview(self.survey)
        self.assertEqual([sum(s) for s in zip(*report["hourly"]["points"])], [102, 99])

    def test_views(self):
        for section in ("", "7", "8", "9"):
            for url in ("/", "/cleaning"):
                page = self.client.get(url, query_string={"section": section})
                self.assertEqual(page.status_code, 200)
                if url == "/":
                    self.assertIn(b"data:image/svg+xml;base64,", page.data)
        for field in LABELS:
            with self.subTest(field=field):
                page = self.client.get("/explore", query_string={"field": field})
                self.assertEqual(page.status_code, 200)
                self.assertIn(HEADERS[field], page.get_data(as_text=True))
        self.assertEqual(self.client.get("/?section=0").status_code, 400)
        self.assertEqual(self.client.get("/explore?field=invalid").status_code, 400)

    def test_filtered_csv(self):
        response = self.client.get("/export.csv?section=8")
        self.assertIn("attachment", response.headers["Content-Disposition"])
        df = pd.read_csv(BytesIO(response.data))
        self.assertEqual(df.shape, (35, 15))
        self.assertTrue(df["Class section"].eq(8).all())
        self.assertNotIn("Timestamp", df)
        self.assertAlmostEqual(df[LABELS["sleep"]].mean(), 6.485714, places=5)
