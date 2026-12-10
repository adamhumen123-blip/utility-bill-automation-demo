"""Optional local OCR. Requires a separately installed Tesseract executable."""
import pdfplumber
import pytesseract
from .core import MAX_BYTES
from pathlib import Path

def extract_scanned_pdf(path):
    path=Path(path)
    if path.suffix.lower() != ".pdf" or path.stat().st_size > MAX_BYTES:
        raise ValueError("Unsupported OCR input")
    with pdfplumber.open(path) as pdf:
        if len(pdf.pages)>20:
            raise ValueError("OCR limited to 20 pages")
        texts=[]
        for page in pdf.pages:
            if page.width*page.height>1500000:
                raise ValueError("Page dimensions exceed OCR limit")
            text=page.extract_text() or ""
            if not text.strip():
                text=pytesseract.image_to_string(page.to_image(resolution=200).original,lang="eng",timeout=30)
            texts.append(text)
        return "\n".join(texts)
