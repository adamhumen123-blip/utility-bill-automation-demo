# Professional processing preview

This independent local pipeline avoids the incomplete legacy portal runner. It supports explicitly labelled English TXT and text-based PDF bills, plus optional local OCR with mandatory manual review. Arbitrary layouts and authenticated portals are unsupported. Agensi uses the separate instruction-only package, not this Python app.

Install pdfplumber for PDF support. Run from the repository root:

    python -m professional.cli sample_bill.txt --output new-report
    python -m unittest discover -s tests -v

The output directory must not exist. Reports are staged before the final directory appears. Exit code 2 indicates review is required. Only accepted records contribute to totals, separated by currency. Dollar signs alone are ambiguous. Review all extracted records before financial use. Reports contain account identifiers: store them securely and never commit customer bills or reports.

This is a development preview, not a validated commercial release. The existing demo and legacy entry point remain unchanged.

## Local dashboard

    python -m pip install -r requirements-dashboard.txt
    python -m streamlit run professional/dashboard.py --server.address 127.0.0.1

The dashboard accepts up to 50 files and exports an Excel workbook. It is not authenticated and must remain local. Clear results after use. The CLI also generates report.xlsx. Use a fresh output directory for each run.
