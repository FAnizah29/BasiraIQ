import csv
from io import StringIO
import unittest

from app import app


class FinderTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def exported(self, query=""):
        response = self.client.get("/finder?export=csv&" + query)
        self.assertEqual(response.status_code, 200)
        return list(csv.DictReader(StringIO(response.data.decode("utf-8-sig"))))

    def test_default_and_stress(self):
        rows = self.exported()
        self.assertEqual(len(rows), 12)
        self.assertEqual(rows[0]["Neighborhood"], "Al-Dar Al-Baida")
        self.assertEqual(len(self.exported("group=lost")), 8)
        kept = self.exported("group=kept")
        self.assertCountEqual([r["Neighborhood"] for r in kept],
                              ["Al-Dar Al-Baida", "Al-Janadriyah", "Al-Qadisiyah", "Al-Aziziyah"])

    def test_sorts(self):
        for mode, column in (("price", "Price SAR"), ("net_income", "Net income SAR"),
                             ("net_yield", "Net yield %")):
            values = [float(r[column]) for r in self.exported("sort=" + mode)]
            self.assertEqual(values, sorted(values, reverse=mode != "price"))

    def test_inclusive_thresholds(self):
        matches = self.exported("area=80&fees=0&expenses=5000&vacancy=0&budget=600000&target=3.14")
        self.assertIn("Al-Munsiyah", [r["Neighborhood"] for r in matches])

    def test_invalid(self):
        for query in ("budget=0","target=-1","area=nan","stress=0","stress=2.5","stress=13",
                      "group=no","sort=xyz"):
            self.assertEqual(self.client.get("/finder?" + query).status_code, 400)

    def test_empty_and_unchanged(self):
        self.assertFalse(self.exported("budget=1"))
        self.assertFalse(self.exported("stress=1&group=lost"))
        self.assertIn("No matching neighborhoods", self.client.get("/finder?budget=1").text)

    def test_arabic(self):
        self.client.set_cookie("language", "ar")
        response = self.client.get("/finder")
        self.assertIn('dir="rtl"', response.text)
        self.assertIn("البحث عن استثمار", response.text)
        self.assertIn("الميزانية بالريال", self.exported()[0])
