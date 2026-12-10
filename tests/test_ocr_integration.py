import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock
from professional.core import process
import sys

class OCRIntegrationTests(unittest.TestCase):
    def test_ocr_review(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/"scan.pdf"
            path.write_bytes(b"synthetic")
            module=MagicMock()
            module.extract_scanned_pdf.return_value="Provider Name: Example\nAccount Number: A1\nBilling Period: Jan 2026\nAmount Due: USD 10.00\nDue Date: 2026-02-01"
            with patch("professional.core.read_bill",return_value=""), patch.dict(sys.modules,{"professional.ocr":module}):
                row=process([path],enable_ocr=True)[0]
                self.assertEqual(row["status"],"review")
                self.assertIn("ocr_manual_verification_required",row["issues"])
                self.assertEqual(row["amount"],"10.00")
