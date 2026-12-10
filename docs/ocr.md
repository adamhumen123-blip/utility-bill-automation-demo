# Optional OCR

Install Tesseract with English language data using your operating system package manager, then install requirements-ocr.txt. Use professional.ocr.extract_scanned_pdf(path) to obtain text locally. OCR is an experimental API, not yet wired into the dashboard or CLI. All OCR results must be manually reviewed; do not treat recognized amounts as verified. Limits: 20 pages, 20 MiB, 30 seconds per OCR page. Use isolated execution for untrusted PDFs.
