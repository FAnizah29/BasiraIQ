import csv
from io import StringIO
from itertools import combinations
import unittest

from app import app
import project


class CompareTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_all_pairs(self):
        for a, b in combinations(project.NEIGHBORHOODS, 2):
            with self.subTest(first=a, second=b):
                response = self.client.get("/compare", query_string={"first": a, "second": b})
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.text.count("data-month="), 13)
                self.assertEqual(response.text.count('class="outline"'), 2)
                self.assertIn(f'value="{a}" selected', response.text)
                self.assertIn(f'value="{b}" selected', response.text)

    def test_export_matches_terminal(self):
        for vacancy in (0, 1, 3, 12):
            names = ["Al-Qadisiyah", "Al-Rimal"]
            response = self.client.get("/compare", query_string=dict(
                export="csv", first=names[0], second=names[1], area=80.4,
                fees=3400, expenses=2600, vacancy=vacancy))
            rows = list(csv.DictReader(StringIO(response.data.decode("utf-8-sig"))))
            self.assertEqual([row["Neighborhood"] for row in rows], names)
            for row in rows:
                expected = project.assess_area(row["Neighborhood"], 80.4, 3400, 2600, vacancy)
                self.assertEqual(float(row["Net yield %"]), expected["net_yield"])
                self.assertEqual(float(row["Net income SAR"]), expected["net_income"])
                self.assertEqual(float(row["Total cost SAR"]), expected["total_cost"])

    def test_invalid_pairs_and_inputs(self):
        for query in ("first=Badr&second=Badr", "first=missing", "second=unknown",
                      "vacancy=2.5", "expenses=nan", "area=0", "fees=-1"):
            self.assertEqual(self.client.get("/compare?" + query).status_code, 400)

    def test_full_vacancy_tie(self):
        page = self.client.get("/compare?vacancy=12&expenses=0")
        self.assertIn("same net yield", page.text)

    def test_arabic(self):
        self.client.set_cookie("language", "ar")
        page = self.client.get("/compare")
        self.assertIn('dir="rtl"', page.text)
        self.assertIn("مقارنة الأحياء", page.text)
        self.assertIn("القادسية", page.text)
        self.assertIn("الحي", self.client.get("/compare?export=csv").text)
