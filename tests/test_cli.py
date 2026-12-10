import tempfile
import unittest
import subprocess
import sys
import json
from pathlib import Path

class CLITests(unittest.TestCase):
    def test_end_to_end(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            bill=root/"bill.txt"
            bill.write_text("Provider Name: Example\nAccount Number: A1\nBilling Period: Jan 2026\nAmount Due: USD 12.34\nDue Date: 2026-02-01")
            out=root/"output"
            result=subprocess.run([sys.executable,"-m","professional.cli",str(bill),"--output",str(out)],capture_output=True,timeout=30)
            self.assertEqual(result.returncode,0,result.stderr.decode())
            self.assertEqual(json.loads((out/"summary.json").read_text())["totals"],{"USD":"12.34"})
            self.assertTrue((out/"report.xlsx").is_file())
            self.assertTrue((out/"bills.csv").is_file())
