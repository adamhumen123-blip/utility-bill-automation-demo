# Release candidate acceptance

Python 3.11 or 3.12 recommended. From repository root create a virtual environment, activate it, then run `python -m pip install -r requirements-dashboard.txt -r requirements-ocr.txt`. Install Tesseract and English language data separately. Run `python -m unittest discover -s tests -v`. Launch locally with `python -m streamlit run professional/dashboard.py --server.address 127.0.0.1`.

Acceptance requires green CI including real OCR and dependency audit, manual upload/download checks, representative authorized provider bills with field-level ground truth, and verified marketplace requirements. Synthetic tests do not establish real-world accuracy. No live provider credentials or customer documents should be committed. The public branch is a preview, not a proprietary distribution package.
