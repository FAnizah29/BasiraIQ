"""Run py -m unittest test_explore to verify the Explore page."""
import json
from pathlib import Path
import unittest

from app import app
import project


class ExploreTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_districts(self):
        source = Path(app.static_folder) / "geography" / "riyadh.json"
        shapes = json.loads(source.read_text(encoding="utf-8"))
        selected = [shape for shape in shapes if shape["name"]]
        self.assertCountEqual([shape["name"] for shape in selected], project.NEIGHBORHOODS)
        for shape in selected:
            self.assertTrue(shape["path"].startswith("M"))
            self.assertEqual(shape["ar"].removeprefix("حي "), project.NEIGHBORHOODS[shape["name"]]["ar"])

    def test_all_scenarios(self):
        for months in (0, 1, 3, 12):
            response = self.client.get(f"/explore?area=120&vacancy={months}")
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.text.count('class="area"'), 20)
            payload = response.text.split('id="records">')[1].split('</script>')[0]
            rows = json.loads(payload)
            self.assertCountEqual([r["name"] for r in rows], project.NEIGHBORHOODS)
            for row in rows:
                expected = project.assess_area(row["name"], 120, 10000, 4000, months)
                for key, value in expected.items():
                    self.assertEqual(row[key], value)

    def test_bad_inputs(self):
        for invalid in ("area=nan", "fees=-500", "vacancy=1.5", "vacancy=13"):
            self.assertEqual(self.client.get("/explore?" + invalid).status_code, 400)
