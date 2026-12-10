import shutil
import tempfile
import unittest
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from professional.core import process

@unittest.skipUnless(shutil.which("tesseract"), "Tesseract not installed")
class RealOCRTests(unittest.TestCase):
    def test_image_pdf(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/"scan.pdf"
            img=Image.new("RGB",(1600,1000),"white")
            draw=ImageDraw.Draw(img)
            font=ImageFont.truetype("DejaVuSans.ttf",40)
            draw.multiline_text((70,70),"Provider Name: Example Energy\nAccount Number: A123\nBilling Period: Jan 2026\nAmount Due: USD 143.22\nDue Date: 2026-02-10",font=font,fill="black",spacing=20)
            img.save(path,"PDF",resolution=150)
            row=process([path],enable_ocr=True)[0]
            self.assertEqual(row.get("amount"),"143.22")
            self.assertIn("ocr_manual_verification_required",row["issues"])
