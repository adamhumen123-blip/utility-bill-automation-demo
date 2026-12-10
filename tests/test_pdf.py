import tempfile
import unittest
from pathlib import Path
from professional.core import process

def make_pdf(path, lines):
    stream = ("BT /F1 12 Tf 50 750 Td " + " ".join(("0 -20 Td " if i else "") + "(" + line + ") Tj" for i,line in enumerate(lines)) + " ET").encode("ascii")
    objects = [b"<< /Type /Catalog /Pages 2 0 R >>",b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",b"<< /Length "+str(len(stream)).encode()+b" >>\nstream\n"+stream+b"\nendstream"]
    data=bytearray(b"%PDF-1.4\n")
    offsets=[0]
    for i,obj in enumerate(objects,1):
        offsets.append(len(data))
        data.extend(f"{i} 0 obj\n".encode()+obj+b"\nendobj\n")
    xref=len(data)
    data.extend(b"xref\n0 6\n0000000000 65535 f \n")
    for offset in offsets[1:]:
        data.extend(f"{offset:010d} 00000 n \n".encode())
    data.extend(f"trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode())
    path.write_bytes(data)

class PDFTests(unittest.TestCase):
    def test_text_pdf(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/"bill.pdf"
            make_pdf(path,["Provider Name: Example Water","Account Number: W123","Billing Period: Jan 2026","Amount Due: USD 54.67","Due Date: 2026-02-15"])
            row=process([path])[0]
            self.assertEqual(row["status"],"accepted")
            self.assertEqual(row["amount"],"54.67")
    def test_corrupt_pdf(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/"bad.pdf"
            path.write_bytes(b"not a pdf")
            self.assertEqual(process([path])[0]["status"],"review")
