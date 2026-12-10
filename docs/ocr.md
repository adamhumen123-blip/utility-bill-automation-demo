# Optional OCR

Install Tesseract with English language data, then install requirements-ocr.txt. For CLI use add --ocr; for dashboard use install requirements-dashboard.txt as well and enable the OCR checkbox. OCR runs only for PDFs with no extracted text. OCR records always require manual verification and are excluded from accepted totals. Mixed text/image PDFs are not fully supported. Limits: 20 pages, 20 MiB, 30 seconds per OCR page. Use isolated execution for untrusted PDFs. Actual Tesseract recognition has not yet been validated.
