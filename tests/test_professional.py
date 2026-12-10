import tempfile
import unittest
from pathlib import Path
from professional.core import parse, process
from professional.cli import safe_cell

BILL = """Provider Name: Example Energy
Account Number: A123
Billing Period: Jan 2026
Amount Due: USD 143.22
Due Date: 2026-02-10
Usage: 845 kWh
"""

class BillTests(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(parse(BILL)["status"], "accepted")
        self.assertEqual(parse(BILL)["amount"], "143.22")
    def test_unknown_currency(self):
        self.assertEqual(parse(BILL.replace("USD ", "$"))["status"], "review")
    def test_empty(self):
        self.assertEqual(parse("")["status"], "review")
    def test_conflict(self):
        with tempfile.TemporaryDirectory() as folder:
            a,b = Path(folder)/"a.txt", Path(folder)/"b.txt"
            a.write_text(BILL)
            b.write_text(BILL.replace("143.22","144.22"))
            self.assertEqual([r["status"] for r in process([a,b])], ["review","review"])
    def test_duplicate(self):
        with tempfile.TemporaryDirectory() as folder:
            a = Path(folder)/"a.txt"
            a.write_text(BILL)
            self.assertEqual([r["status"] for r in process([a,a])], ["accepted","duplicate"])
    def test_three_conflicting_bills(self):
        with tempfile.TemporaryDirectory() as folder:
            paths = [Path(folder)/f"{i}.txt" for i in range(3)]
            for path, amount in zip(paths, ["143.22","144.22","143.22"]):
                path.write_text(BILL.replace("143.22", amount) + "\n" + path.name)
            self.assertEqual([r["status"] for r in process(paths)], ["review"]*3)
    def test_currency_conflict(self):
        self.assertEqual(parse(BILL + "Currency: EUR\n")["status"], "review")
    def test_invalid_date(self):
        self.assertEqual(parse(BILL.replace("2026-02-10","2026-02-30"))["status"], "review")
    def test_formula(self):
        self.assertEqual(safe_cell("=1+1"), "'=1+1")

if __name__ == "__main__":
    unittest.main()
