import csv
from io import StringIO
import unittest

from analyzer import analyze
from app import app, defaults
import project


class AnalyzerTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_all_districts(self):
        for name in project.NEIGHBORHOODS:
            data = analyze(name, defaults)
            for month, rate in enumerate(data["curve"]):
                row = project.assess_area(name, 120, 10000, 4000, month)
                self.assertEqual(rate, row["net_yield"])
            self.assertEqual(data["rate"], data["curve"][1])

    def test_override(self):
        data = analyze("Al-Rimal", dict(defaults, vacancy=3), 500000, 36000)
        self.assertEqual(data["income"], 23000)
        self.assertEqual(data["cost"], 510000)
        self.assertEqual(data["loss"], 9000)
        self.assertAlmostEqual(data["gross"], 7.2)

    def test_exact_target(self):
        data = analyze("Al-Munsiyah", dict(area=80, fees=0, expenses=5000, vacancy=0), target=3.14)
        self.assertTrue(data["passed"])
        self.assertEqual(data["limit"], 0)

    def test_zero_and_negative(self):
        for params in ("rent=0&expenses=0&target=0", "vacancy=12", "rent=0&expenses=100"):
            self.assertEqual(self.client.get("/analyzer?" + params).status_code, 200)
        self.assertEqual(analyze("Al-Rimal", defaults, rent=0)["income"], -4000)

    def test_bad_inputs(self):
        for params in ("district=unknown", "price=0", "area=1e308", "rent=-1",
                       "target=nan", "target=", "vacancy=13", "vacancy=1.5"):
            self.assertEqual(self.client.get("/analyzer?" + params).status_code, 400)

    def test_export(self):
        path = "/analyzer?export=csv&vacancy=3"
        response = self.client.get(path)
        records = list(csv.reader(StringIO(response.data.decode("utf-8-sig"))))
        self.assertIn(["Annual net income", "19040.0"], records)
        self.client.set_cookie("language", "ar")
        self.assertIn("صافي الدخل السنوي", self.client.get(path).text)
        self.assertIn("العائد الإجمالي", self.client.get("/overview.csv").text)

    def test_arabic(self):
        self.client.set_cookie("language", "ar")
        for path in ("/", "/explore", "/analyzer"):
            text = self.client.get(path).text
            self.assertIn('dir="rtl"', text)
            self.assertIn("تحليل العقار", text)

    def test_update(self):
        response = self.client.get("/analyzer?vacancy=3", headers={"X-Results":"1"})
        self.assertIn("19,040", response.text)
        self.assertIn("Below target", response.text)
        self.assertNotIn("<html", response.text)
