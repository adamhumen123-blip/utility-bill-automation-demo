import tempfile
import unittest
from pathlib import Path
from openpyxl import load_workbook
from professional.excel import export_workbook

class ExcelTests(unittest.TestCase):
    def test_report(self):
        rows = [{"source_id":1,"provider":"=1+1","account":"A1","period":"Jan 2026","amount":"10.25","currency":"USD","due_date":"2026-02-10","status":"accepted","issues":[]},
                {"source_id":2,"status":"review","issues":["invalid_amount"]}]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"report.xlsx"
            export_workbook(rows,path)
            wb = load_workbook(path)
            self.assertEqual(wb["Bills"]["B2"].data_type,"s")
            self.assertEqual(wb["Summary"]["B6"].value,10.25)
            self.assertEqual(wb["Review"].max_row,2)
            wb.close()
            with self.assertRaises(FileExistsError):
                export_workbook(rows,path)
