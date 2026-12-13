# User guide

Install Python 3.12 and create a virtual environment. Install `requirements-dashboard.txt` using pip. For scanned PDFs also install Tesseract and `requirements-ocr.txt`.

Windows PowerShell quickstart (from the repository root):

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dashboard.txt -r requirements-ocr.txt
.\.venv\Scripts\python.exe -m professional.cli examples/synthetic-bill.txt --output reports/first-run
.\.venv\Scripts\python.exe -m streamlit run professional/dashboard.py --server.address 127.0.0.1
```

Use a new output directory for every CLI run. Exit 0 means no review records, 2 means records require review (or invalid CLI arguments), and other nonzero codes indicate a processing/export failure. Read stderr to distinguish argument errors. `bills.csv` includes source filename, SHA-256 fingerprint, status and issues; `summary.json` preserves exact decimal totals and analytics. Excel contains Summary, Bills, Review, Monthly and Alerts sheets. Numeric Excel cells use finite spreadsheet precision; CSV/JSON retain exact decimal amounts. Corrected files should be rerun as a complete batch; there is no persistent approval database.

Install the version-pinned `requirements-release.txt` for the tested complete local app environment. Tesseract is a separate system prerequisite and its version must be recorded independently. Local Streamlit settings disable usage telemetry and bind to loopback. Do not override the bind address for shared/public use.

Launch `python -m streamlit run professional/dashboard.py --server.address 127.0.0.1` from the repository root. Upload authorized PDF or TXT bills, optionally enable OCR, then select Process bills. Inspect accepted, review and duplicate records. Review records are excluded from totals; OCR records always require independent verification. Download the Excel report and select Clear uploads and results. Changing uploads or OCR settings clears the previous report. If Tesseract is missing, OCR is disabled and unreadable pages enter review. Correct source records outside the application and rerun when necessary. The application does not currently offer in-app approval or editing.

Keep reports private. Do not expose the local dashboard publicly. Only explicitly labelled English bills are supported reliably by the current parser. Monthly charts require YYYY-MM or abbreviated English month and year. Anomaly flags are descriptive, not proof of billing errors.
