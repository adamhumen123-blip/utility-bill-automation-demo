"""Batch processing with review queue and currency-separated totals."""
import argparse
import csv
import json
from decimal import Decimal
from pathlib import Path
from .core import process
from .excel import export_workbook

def safe_cell(value):
    value = str(value)
    return "'" + value if value.lstrip().startswith(("=", "+", "-", "@")) else value

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument('--ocr', action='store_true', help='Enable optional OCR for image-only PDFs')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    rows = process(args.files, enable_ocr=args.ocr)
    totals = {}
    for row in rows:
        if row["status"] == "accepted":
            code = row["currency"]
            totals[code] = totals.get(code, Decimal(0)) + Decimal(row["amount"])
    fields = ["source_id","provider","account","period","amount","currency","due_date","usage","status","issues"]
    with (args.output / "bills.csv").open("x", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: safe_cell("; ".join(row[k]) if k == "issues" else row.get(k,"")) for k in fields})
    with (args.output / "summary.json").open("x", encoding="utf-8") as stream:
        json.dump({"counts": {s: sum(r["status"] == s for r in rows) for s in ("accepted","review","duplicate")},
                   "totals": {k: str(v) for k,v in totals.items()}}, stream, indent=2)
    export_workbook(rows, args.output / "report.xlsx")
    return 2 if any(r["status"] == "review" for r in rows) else 0

if __name__ == "__main__":
    raise SystemExit(main())
