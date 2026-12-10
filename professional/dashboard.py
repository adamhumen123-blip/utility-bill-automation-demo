"""Local-only dashboard. Do not deploy publicly without authentication."""
import tempfile
from pathlib import Path
import streamlit as st
from professional.core import process, MAX_BYTES
from professional.excel import export_workbook
from professional.analytics import analyze

st.set_page_config(page_title="Utility Bill Automation", layout="wide")
st.title("Utility Bill Automation")
st.caption("Local processing preview • Review extracted records before financial use")
uploads = st.file_uploader("Upload bills", type=["pdf","txt"], accept_multiple_files=True)
enable_ocr = st.checkbox("Enable optional OCR (requires Tesseract)")
if uploads and st.button("Process bills"):
    st.session_state.pop("result", None)
    if len(uploads)>50 or sum(u.size for u in uploads)>100*1024*1024 or any(u.size>MAX_BYTES for u in uploads):
        st.error("Limit: 50 files, 100 MiB total, 20 MiB per file.")
    else:
        with tempfile.TemporaryDirectory() as folder:
            paths=[]
            for i,u in enumerate(uploads):
                p=Path(folder)/f"{i}{Path(u.name).suffix.lower()}"
                p.write_bytes(u.getvalue())
                paths.append(p)
            rows=process(paths, enable_ocr=enable_ocr)
            report=Path(folder)/"report.xlsx"
            export_workbook(rows,report)
            st.session_state["result"]=(rows,report.read_bytes())
if "result" in st.session_state:
    rows, data=st.session_state["result"]
    cols=st.columns(3)
    for col,status in zip(cols,("accepted","review","duplicate")):
        col.metric(status.title(),sum(r["status"]==status for r in rows))
    status_filter = st.selectbox("Filter records", ["All", "accepted", "review", "duplicate"])
    st.dataframe([r for r in rows if status_filter == "All" or r["status"] == status_filter],use_container_width=True)
    insights = analyze(rows)
    st.subheader("Monthly accepted expenditure")
    for currency in sorted({r["currency"] for r in insights["monthly"]}):
        points = {r["month"]: float(r["amount"]) for r in insights["monthly"] if r["currency"] == currency}
        st.caption(currency)
        st.bar_chart({"month": list(points), "amount": list(points.values())}, x="month", y="amount")
    st.subheader("Potential billing anomalies")
    st.dataframe(insights["alerts"], use_container_width=True)
    st.download_button("Download Excel report",data,"report.xlsx",mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    if st.button("Clear results"):
        del st.session_state["result"]
        st.rerun()
