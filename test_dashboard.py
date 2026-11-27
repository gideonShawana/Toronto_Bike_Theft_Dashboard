import csv
import io
import tempfile
import unittest
from pathlib import Path

from app import DEMO, create_app
from check_data import SAMPLE, analyze, valid_date

class DashboardTests(unittest.TestCase):
    def test_sample_and_demo(self):
        r = analyze(SAMPLE)
        self.assertEqual((r.checked, r.flagged, r.counts["missing_id"]), (2, 1, 1))
        r = analyze(DEMO)
        self.assertEqual((r.checked, r.flagged), (6, 4))
        self.assertEqual(dict(r.counts), dict(missing_id=2, missing_date=1, invalid_date=1, duplicate=1))
        self.assertEqual([f.record for f in r.findings if f.rule == "duplicate"], [6])

    def test_dates(self):
        self.assertTrue(valid_date("2014-01-01"))
        self.assertTrue(valid_date("2024-02-29T03:30:00Z"))
        self.assertFalse(valid_date("2023-02-29"))

    def test_headers_and_row_integrity(self):
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory) / "input.csv"
            p.write_text("EVENT_UNIQUE_ID\nDEMO\n")
            with self.assertRaisesRegex(ValueError, "REPORT_DATE"):
                analyze(p)
            p.write_text("EVENT_UNIQUE_ID,REPORT_DATE\nA\n")
            with self.assertRaisesRegex(ValueError, "wrong number of fields"):
                analyze(p)

    def test_dashboard_filters_and_export(self):
        client = create_app().test_client()
        self.assertIn(b"5 matching findings", client.get("/").data)
        self.assertIn(b"2 matching findings", client.get("/?rule=missing_id").data)
        self.assertIn(b"0 matching findings", client.get("/?q=not-found").data)
        response = client.get("/export.csv?rule=duplicate&q=DEMO-001")
        self.assertEqual(response.status_code, 200)
        self.assertIn("attachment", response.headers["Content-Disposition"])
        rows = list(csv.DictReader(io.StringIO(response.get_data(as_text=True))))
        self.assertEqual([(r["record_number"], r["source_row_id"], r["rule"]) for r in rows],
                         [("6", "5", "duplicate")])

    def test_formula_safe_export_and_escaped_html(self):
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory) / "test.csv"
            p.write_text("EVENT_UNIQUE_ID,REPORT_DATE\n=1+1,<script>alert(1)</script>\n")
            client = create_app(p).test_client()
            self.assertNotIn(b"<script>alert", client.get("/").data)
            rows = list(csv.DictReader(io.StringIO(client.get("/export.csv").get_data(as_text=True))))
            self.assertEqual(rows[0]["event_unique_id"], "'=1+1")

if __name__ == "__main__":
    unittest.main()