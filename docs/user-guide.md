# User guide

Install Python 3.11 or 3.12 and create a virtual environment. Install `requirements-dashboard.txt` using pip. For scanned PDFs also install Tesseract and `requirements-ocr.txt`.

Launch `python -m streamlit run professional/dashboard.py --server.address 127.0.0.1` from the repository root. Upload authorized PDF or TXT bills, optionally enable OCR, then select Process bills. Inspect accepted, review and duplicate records. Review records are excluded from totals; OCR records always require independent verification. Download the Excel report and clear the session. Correct source records outside the application and rerun when necessary. The application does not currently offer in-app approval or editing.

Keep reports private. Do not expose the local dashboard publicly. Only explicitly labelled English bills are supported reliably by the current parser. Monthly charts require YYYY-MM or abbreviated English month and year. Anomaly flags are descriptive, not proof of billing errors.
