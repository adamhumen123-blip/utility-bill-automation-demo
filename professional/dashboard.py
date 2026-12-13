"""Dashboard for local review of authorized bill files."""
from pathlib import Path
import shutil
import tempfile

import streamlit as st
from professional.analytics import analyze
from professional.core import MAX_BYTES, process
from professional.excel import export_workbook


def discard_result():
    st.session_state.pop("result", None)


def clear_batch():
    discard_result()
    st.session_state["upload_generation"] += 1


def process_uploads(uploads, enable_ocr):
    with tempfile.TemporaryDirectory() as folder:
        paths = []
        for index, uploaded in enumerate(uploads):
            staged = Path(folder) / f"{index}{Path(uploaded.name).suffix.lower()}"
            staged.write_bytes(uploaded.getbuffer())
            paths.append(staged)
        rows = process(paths, enable_ocr=enable_ocr)
        for row, uploaded in zip(rows, uploads):
            row["source_name"] = Path(uploaded.name.replace("\\", "/")).name
        report = Path(folder) / "report.xlsx"
        export_workbook(rows, report)
        return rows, report.read_bytes()


st.set_page_config(page_title="Utility Bill Automation", layout="wide")
st.title("Utility Bill Automation")
st.caption("Upload English-language TXT or PDF bills. Verify review records against the original documents.")
if "upload_generation" not in st.session_state:
    st.session_state["upload_generation"] = 0
uploads = st.file_uploader(
    "Upload bills", type=["pdf", "txt"], accept_multiple_files=True,
    key=f"bill_uploads_{st.session_state['upload_generation']}", on_change=discard_result,
    help="Up to 50 files, 100 MiB total and 20 MiB per file.",
)
ocr_available = shutil.which("tesseract") is not None
enable_ocr = st.checkbox("Enable optional OCR", disabled=not ocr_available, on_change=discard_result)
if not ocr_available:
    st.caption("OCR requires local Tesseract. Image-only pages will be flagged for review.")

if uploads and st.button("Process bills"):
    discard_result()
    if len(uploads) > 50 or sum(u.size for u in uploads) > 100 * 1024 * 1024 or any(u.size > MAX_BYTES for u in uploads):
        st.error("Limit: 50 files, 100 MiB total, 20 MiB per file.")
    else:
        try:
            st.session_state["result"] = process_uploads(uploads, enable_ocr)
        except OSError:
            st.error("Unable to write temporary files or the report. Check available disk space and try again.")

if "result" in st.session_state:
    rows, data = st.session_state["result"]
    for column, status in zip(st.columns(3), ("accepted", "review", "duplicate")):
        column.metric(status.title(), sum(row["status"] == status for row in rows))
    if any(row["status"] == "review" for row in rows):
        st.warning("Review required. These records are excluded from accepted totals.")
    status_filter = st.selectbox("Filter records", ["All", "accepted", "review", "duplicate"])
    visible = [row for row in rows if status_filter == "All" or row["status"] == status_filter]
    if visible:
        st.dataframe(visible, width="stretch")
    else:
        st.info("No records match this filter.")
    insights = analyze(rows)
    st.subheader("Monthly accepted expenditure")
    for currency in sorted({row["currency"] for row in insights["monthly"]}):
        points = [row for row in insights["monthly"] if row["currency"] == currency]
        st.caption(currency)
        st.bar_chart({"month": [row["month"] for row in points],
                      "amount": [float(row["amount"]) for row in points]}, x="month", y="amount")
    if not insights["monthly"]:
        st.info("No accepted records have a supported monthly billing period.")
    st.subheader("Potential billing anomalies")
    if insights["alerts"]:
        st.dataframe(insights["alerts"], width="stretch")
    else:
        st.info("No anomaly flags in the available history.")
    st.download_button(
        "Download Excel report", data, "report.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )

if uploads or "result" in st.session_state:
    st.button("Clear uploads and results", on_click=clear_batch)
