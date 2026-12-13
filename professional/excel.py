"""Create a local workbook with review and currency summary sheets."""
from decimal import Decimal
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter
from .core import INVALID_XML_TEXT

def export_workbook(rows, path):
    wb = Workbook()
    summary = wb.active
    summary.title = "Summary"
    bills = wb.create_sheet("Bills")
    review = wb.create_sheet("Review")
    fields = ["source_id","provider","account","period","amount","currency","due_date","usage","status","issues","source_name","source_sha256"]
    totals = {}
    for sheet in (bills, review):
        sheet.append(fields)
    for row in rows:
        values = []
        for key in fields:
            value = row.get(key, "")
            if key == "issues":
                value = "; ".join(value)
            if key == "amount" and value:
                value = Decimal(value)
            if isinstance(value, str):
                value = INVALID_XML_TEXT.sub("\ufffd", value)
            values.append(value)
        for sheet in ([bills, review] if row["status"] == "review" else [bills]):
            sheet.append(values)
            for cell in sheet[sheet.max_row]:
                if isinstance(cell.value, str):
                    cell.data_type = "s"
            sheet.cell(sheet.max_row, 5).number_format = '#,##0.00;[Red](#,##0.00)'
        if row["status"] == "accepted":
            code = row["currency"]
            totals[code] = totals.get(code, Decimal(0)) + Decimal(row["amount"])
    summary.append(["Metric", "Value"])
    for status in ("accepted", "review", "duplicate"):
        summary.append([status.title(), sum(r["status"] == status for r in rows)])
    summary.append(["Currency", "Accepted total"])
    for code, amount in sorted(totals.items()):
        summary.append([code, amount])
        summary.cell(summary.max_row, 2).number_format = '#,##0.00'
    from .analytics import analyze
    insights = analyze(rows)
    monthly = wb.create_sheet("Monthly")
    monthly.append(["Month", "Currency", "Accepted amount (exact decimal)"])
    for item in insights["monthly"]:
        monthly.append([item["month"], item["currency"], item["amount"]])
    alerts = wb.create_sheet("Alerts")
    alerts.append(["Source ID", "Month", "Currency", "Amount", "Prior median", "Reason"])
    for item in insights["alerts"]:
        alerts.append([item[k] for k in ("source_id", "month", "currency", "amount", "baseline", "reason")])
    for sheet in wb:
        sheet.freeze_panes = "A2"
        sheet.sheet_view.showGridLines = False
        for cell in sheet[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", fgColor="173B50")
        for column in sheet.columns:
            width = max(len(str(cell.value or "")) for cell in column)
            sheet.column_dimensions[get_column_letter(column[0].column)].width = min(60, max(14, width + 3))
        if sheet != summary:
            sheet.auto_filter.ref = sheet.dimensions
    with open(path, "xb") as stream:
        wb.save(stream)
