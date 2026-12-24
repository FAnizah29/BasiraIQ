"""Run py -m unittest test_overview alongside the terminal tests."""
import csv
from io import StringIO
import unittest

from app import app
import project


class OverviewTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_overview(self):
        page = self.client.get("/")
        self.assertEqual(page.status_code, 200)
        for name in project.NEIGHBORHOODS:
            self.assertIn(name, page.text)
        self.assertIn("43,410", page.text)

    def test_export_matches_python(self):
        for vacancy in (0, 1, 12):
            response = self.client.get(f"/overview.csv?area=80.4&vacancy={vacancy}&fees=0")
            rows = list(csv.DictReader(StringIO(response.data.decode("utf-8-sig"))))
            self.assertEqual(len(rows), 20)
            for row in rows:
                data = project.assess_area(row["Neighborhood"], 80.4, 0, 4000, vacancy)
                self.assertEqual(float(row["Net yield %"]), data["net_yield"])
                self.assertEqual(float(row["Net income SAR"]), data["net_income"])

    def test_invalid_input(self):
        for query in ("area=0", "area=1e308", "fees=nan", "expenses=-1",
                      "vacancy=13", "vacancy=1.5"):
            for route in ("/", "/overview.csv"):
                self.assertEqual(self.client.get(route + "?" + query).status_code, 400)
