"""Extra BasiraIQ checks. Keep this file beside project.py and run py phase1_checks.py."""
import json
import subprocess
import sys
import unittest
from decimal import Decimal
from pathlib import Path

import project as p


ROOT = Path(__file__).resolve().parent
source = ROOT / "reference" / "BasiraIQ_Riyadh_20.json"
records = json.loads(source.read_text(encoding="utf-8"))["neighborhoods"]


class Core(unittest.TestCase):
    def test_all_fields(self):
        names = {item["name_en"] for item in records}
        self.assertEqual(len(records), 20)
        self.assertEqual(len(names), 20)
        self.assertEqual(set(p.NEIGHBORHOODS), names)
        for item in records:
            apt = item["apartment"]
            actual = p.NEIGHBORHOODS[item["name_en"]]
            self.assertEqual(actual, {
                "ar": item["name_ar"],
                "price_m2": apt["zoad_sale_sar_m2"],
                "rent_m2": apt["zoad_derived_rent_sar_m2_year"],
                "sales": apt["zoad_sales"],
                "leases": apt["zoad_leases"],
            })
            for key in ("price_m2", "rent_m2", "sales", "leases"):
                self.assertIs(type(actual[key]), int)
                self.assertGreater(actual[key], 0)

    def test_520_scenarios(self):
        # Work from the JSON and occupied months, independently of the app.
        for item in records:
            name = item["name_en"]
            apt = item["apartment"]
            for size in (Decimal("120"), Decimal("72.5")):
                price = size * apt["zoad_sale_sar_m2"]
                rent = size * apt["zoad_derived_rent_sar_m2_year"]
                cost = price + 10000
                last_pass = None
                for vacant in range(13):
                    income = rent * (12 - vacant) / 12 - 4000
                    rate = 100 * income / cost
                    if rate >= 3:
                        last_pass = vacant
                    row = p.assess_area(name, float(size), 10000, 4000, vacant)
                    expected = dict(price=price, total_cost=cost, annual_rent=rent,
                                    net_income=income, gross_yield=100 * rent / price,
                                    net_yield=rate)
                    self.assertEqual(row["name"], name)
                    for key, value in expected.items():
                        self.assertAlmostEqual(row[key], float(value), places=8,
                                               msg=f"{name}, {size}, {vacant}, {key}")
                    net, yield_pct = p.stress_test(float(rent), vacant, 4000, 1250, float(cost))
                    self.assertAlmostEqual(net, float(income - 1250), places=8)
                    self.assertAlmostEqual(yield_pct, float(100 * (income - 1250) / cost), places=8)
                    qualifies = cost <= 700000 and rate >= 3
                    self.assertEqual(bool(p.find_matches([row], 700000, 3)), qualifies)
                self.assertEqual(p.vacancy_limit(float(rent), 4000, float(cost), 3), last_pass)

    def test_input_types_and_limits(self):
        for text in ("", " ", "?", "-1", "13", "3.5", "NaN", "+inf", "-inf", "1e309"):
            self.assertIsNone(p.validate_input(text, 0, 12, True))
        for text in ("0", " 4.0 ", "12"):
            result = p.validate_input(text, 0, 12, True)
            self.assertIs(type(result), int)
            self.assertEqual(result, int(float(text)))
        self.assertEqual(p.validate_input("72.5", 0.01), 72.5)
        self.assertIsNone(p.validate_input("0", 0.01))

    def test_no_rounding_before_filter(self):
        rows = [p.assess_area(name, 120, 10000, 4000, 3)
                for name in ("Dhahrat Laban", "Al-Aziziyah")]
        self.assertEqual([round(row["net_yield"], 2) for row in rows], [3, 3])
        self.assertEqual(p.find_matches(rows, 700000, 3), [rows[1]])

    def test_sort_ties_and_preserve_input(self):
        rows = [dict(name="A", price=2, net_yield=4), dict(name="B", price=1, net_yield=4)]
        self.assertEqual(p.rank_matches(rows, "net_yield"), rows)
        self.assertEqual(p.rank_matches(rows, "price"), list(reversed(rows)))
        self.assertEqual(rows[0]["name"], "A")
        self.assertEqual(p.compare_results(["A", "B"], []), ["A", "B"])


class Terminal(unittest.TestCase):
    def session(self, *answers):
        # Send answers to the standalone program. Every normal session ends with 7.
        data = "\n".join([*answers, "7"]) + "\n"
        run = subprocess.run([sys.executable, "-I", "-X", "utf8", str(ROOT / "project.py")],
                             input=data, capture_output=True, encoding="utf-8", timeout=8)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertNotIn("Session ended.", run.stdout)
        self.assertTrue(run.stdout.endswith("Choose 1-7: "))
        return run.stdout


class Menu(Terminal):
    def test_1_explore_and_retry(self):
        out = self.session("1", "x", "21", "10")
        self.assertEqual(out.count("Choose a valid number"), 2)
        for value in ("Al-Rimal | Oct", "5,535 SAR/m²", "256 SAR/m²", "897", "21,489", "4.63%"):
            self.assertIn(value, out)

    def test_2_defaults(self):
        out = self.session("2", "10", "", "", "", "", "", "")
        self.assertIn("Price 664,200.00 | Total cost 674,200.00", out)
        self.assertIn("Net income 24,160.00", out)
        self.assertIn("Net yield 3.5835%", out)

    def test_2_custom_and_invalid(self):
        out = self.session("2", "10", "0", "abc", "72.5", "-1", "10000", "inf", "2000",
                           "3.5", "13", "12", "0", "490000", "nan", "24000")
        self.assertEqual(out.count("Invalid number"), 8)
        self.assertIn("Price 490,000.00 | Total cost 500,000.00", out)
        self.assertIn("Net income -2,000.00", out)
        self.assertIn("Net yield -0.4000%", out)

    def test_3_shortlist_and_recheck(self):
        out = self.session("3", "", "", "", "", "0", "", "-1", "", "x", "1", "Y", "0", "")
        self.assertIn("Choose 1, 2 or 3", out)
        self.assertEqual(out.count("Invalid number"), 3)
        self.assertIn("12 of 20 neighborhoods qualify.\nAl-Dar Al-Baida", out)
        self.assertIn("4 of 20 still qualify.", out)
        self.assertIn("No longer qualify: Al-Khaleej, Al-Rimal", out)

    def test_3_other_sorts(self):
        for mode, first in (("2", "Al-Qadisiyah"), ("3", "Al-Dar Al-Baida")):
            out = self.session("3", "", "", "", "", "", "", mode, "n")
            self.assertIn("12 of 20 neighborhoods qualify.\n" + first, out)
            self.assertNotIn("still qualify", out)

    def test_3_no_matches(self):
        out = self.session("3", "", "", "", "", "1", "", "")
        self.assertIn("0 of 20 neighborhoods qualify.\nTry a different", out)
        self.assertNotIn("Test more", out)

    def test_4_duplicate_then_compare(self):
        out = self.session("4", "10", "10", "20", "", "", "", "")
        self.assertEqual(out.count("Choose a valid number"), 1)
        self.assertIn("Al-Rimal | SAR\nPrice 664,200.00", out)
        self.assertIn("Al-Dar Al-Baida | SAR\nPrice 376,920.00", out)

    def test_5_repairs_below_target(self):
        out = self.session("5", "10", "", "", "", "", "", "0", "3", "-1", "1000")
        self.assertEqual(out.count("Invalid number"), 2)
        self.assertIn("Stressed net income 18,040.00 SAR", out)
        self.assertIn("Below target", out)

    def test_5_meets_target(self):
        out = self.session("5", "10", "", "", "", "", "", "2", "")
        self.assertIn("Meets target", out)

    def test_6_limits(self):
        out = self.session("6", "10", "", "", "", "", "6", "10", "", "", "", "10",
                           "6", "10", "", "", "0", "0")
        self.assertIn("Maximum vacancy: 2 months. Minimum occupancy: 10 months.", out)
        self.assertIn("Target unreachable", out)
        self.assertIn("Maximum vacancy: 12 months. Minimum occupancy: 0 months.", out)

    def test_7_invalid_menu_back_and_exit(self):
        out = self.session("", "0", "8", "x", "1", "0", "4", "10", "0", "2", "0")
        self.assertEqual(out.count("Please enter one number"), 4)
        self.assertNotIn("Area in", out)
        self.assertEqual(out.count("Choose 1-7:"), 8)


class Boundaries(Terminal):
    """These tests expose outstanding issues. They should pass after corrections."""
    def test_exact_budget_in_finder(self):
        row = p.assess_area("Al-Malqa", 80.4, 10000, 4000, 1)
        self.assertEqual(len(p.find_matches([row], 783367.60, 3)), 1)

    def test_exact_target_in_finder(self):
        row = p.assess_area("Al-Munsiyah", 80, 0, 5000, 0)
        self.assertEqual(len(p.find_matches([row], 600000, 3.14)), 1)

    def test_exact_target_in_stress(self):
        out = self.session("5", "6", "80", "0", "5000", "0", "3.14", "0", "0")
        self.assertIn("Meets target", out.split("Stressed net income")[-1].splitlines()[:2])

    def test_exact_target_in_limit(self):
        self.assertEqual(p.vacancy_limit(23840, 5000, 600000, 3.14), 0)

    def test_zero_income_after_full_vacancy(self):
        row = p.assess_area("Al-Khaleej", 100.1, 0, 0, 12)
        self.assertEqual(row["net_income"], 0)

    def test_huge_area(self):
        out = self.session("2", "10", "1e308", "", "", "", "", "", "")
        self.assertFalse("Price inf" in out or "nan%" in out, "Non-finite output for area 1e308")


if __name__ == "__main__":
    unittest.main(verbosity=2)
