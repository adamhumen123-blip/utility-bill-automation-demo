"""Financial correctness, provenance and hostile input regressions."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from professional.core import parse, process
from professional.cli import write_reports, safe_cell
from test_professional import BILL


class RegressionTests(unittest.TestCase):
    def batch(self, texts):
        with tempfile.TemporaryDirectory() as folder:
            paths = []
            for i, text in enumerate(texts):
                path = Path(folder) / f"{i}.txt"
                path.write_text(text, encoding="utf-8")
                paths.append(path)
            return process(paths)

    def test_review_record_blocks_matching_accepted_record(self):
        rows = self.batch([BILL, BILL.replace("2026-02-10", "invalid")])
        self.assertEqual([r["status"] for r in rows], ["review", "review"])

    def test_prior_duplicate_is_also_excluded_on_conflict(self):
        rows = self.batch([BILL, BILL + "\nNote: copy", BILL.replace("143.22", "99.00")])
        self.assertEqual([r["status"] for r in rows], ["review"] * 3)

    def test_order_independent_conflict(self):
        for texts in ([BILL, BILL + "Currency: EUR\n"], [BILL + "Currency: EUR\n", BILL]):
            self.assertTrue(all(r["status"] == "review" for r in self.batch(texts)))

    def test_source_fingerprint(self):
        row = self.batch([BILL])[0]
        self.assertEqual(row["source_name"], "0.txt")
        self.assertEqual(len(row["source_sha256"]), 64)

    def test_ambiguous_dollar_with_non_dollar_currency(self):
        self.assertEqual(parse(BILL.replace("USD ", "$") + "Currency: EUR\n")["status"], "review")

    def test_negative_credit(self):
        self.assertEqual(parse(BILL.replace("143.22", "-12.34"))["amount"], "-12.34")

    def test_explicit_canadian_currency_and_strict_date(self):
        canadian = BILL.replace("USD", "cad")
        self.assertEqual(parse(canadian)["currency"], "CAD")
        self.assertEqual(parse(canadian)["status"], "accepted")
        self.assertEqual(parse(canadian.replace("2026-02-10", "2026-W07-2"))["status"], "review")

    def test_control_character_is_review_and_exportable(self):
        import csv
        from openpyxl import load_workbook
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            malformed, credit = root / "malformed.txt", root / "credit.txt"
            malformed.write_text(BILL.replace("Example Energy", "Example\x00Energy"))
            credit.write_text(BILL.replace("A123", "C123").replace("143.22", "-12.34"))
            out = root / "report"
            self.assertEqual(write_reports([malformed, credit], out), 2)
            workbook = load_workbook(out / "report.xlsx")
            try:
                self.assertIn("invalid_provider_text", workbook["Review"]["J2"].value)
                self.assertEqual(workbook["Bills"]["E3"].value, -12.34)
            finally:
                workbook.close()
            with (out / "bills.csv").open(newline="", encoding="utf-8") as stream:
                self.assertEqual(list(csv.DictReader(stream))[1]["amount"], "-12.34")

    def test_equivalent_months_are_same_identity(self):
        rows = self.batch([BILL, BILL.replace("Jan 2026", "2026-01").replace("143.22", "22.00")])
        self.assertEqual([r["status"] for r in rows], ["review", "review"])

    def test_mixed_pdf_requires_review(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "mixed.pdf"
            path.write_bytes(b"fixture")
            with patch("professional.core.read_bill", return_value=BILL + "\n\f\n"):
                self.assertIn("page_text_missing", process([path])[0]["issues"])

    def test_exact_totals_and_analytics(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            paths = []
            for i, amount in enumerate(("0.10", "0.20")):
                path = root / f"{i}.txt"
                path.write_text(BILL.replace("A123", str(i)).replace("143.22", amount))
                paths.append(path)
            self.assertEqual(write_reports(paths, root / "out"), 0)
            report = json.loads((root / "out/summary.json").read_text())
            self.assertEqual(report["totals"], {"USD": "0.30"})
            self.assertEqual(report["analytics"]["monthly"][0]["amount"], "0.30")

    def test_control_and_formula_cells(self):
        for value in ("=1", " +1", "@SUM(1)", "\t123", "\r123", "\n123"):
            self.assertTrue(safe_cell(value).startswith("'"))

    def test_bad_and_missing_inputs_are_review(self):
        with tempfile.TemporaryDirectory() as folder:
            bad = Path(folder) / "bad.txt"
            bad.write_bytes(b"\xff\xfe")
            rows = process([bad, bad.parent / "missing.txt", bad.parent])
            self.assertTrue(all(r["status"] == "review" for r in rows))
