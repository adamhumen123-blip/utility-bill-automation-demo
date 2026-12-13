"""Batch processing with review queue and currency-separated totals."""
import argparse
import csv
import json
import tempfile
import os
from decimal import Decimal
from pathlib import Path
from .core import process
from .excel import export_workbook
from .analytics import analyze

def safe_cell(value):
    value = str(value)
    return "'" + value if value.lstrip().startswith(("=", "+", "-", "@")) or value.startswith(("\t", "\r", "\n")) else value

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument('--ocr', action='store_true', help='Enable optional OCR for image-only PDFs')
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Output directory already exists; choose a new directory")
    if args.output.resolve() in [p.resolve() for p in args.files]:
        parser.error("Output cannot be an input file")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    # Build a complete report privately before making it visible. The final
    # rename exposes the complete directory only after every export succeeds.
    with tempfile.TemporaryDirectory(prefix=".bill-report-", dir=args.output.parent) as staging:
        result = write_reports(args.files, Path(staging) / "report", enable_ocr=args.ocr)
        os.rename(Path(staging) / "report", args.output)
    return result


def write_reports(files, output, *, enable_ocr=False):
    output.mkdir(mode=0o700)
    rows = process(files, enable_ocr=enable_ocr)
    totals = {}
    for row in rows:
        if row["status"] == "accepted":
            code = row["currency"]
            totals[code] = totals.get(code, Decimal(0)) + Decimal(row["amount"])
    fields = ["source_id","source_name","source_sha256","provider","account","period","amount","currency","due_date","usage","status","issues"]
    with (output / "bills.csv").open("x", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            # The parser produces a canonical decimal, so a negative credit stays numeric.
            writer.writerow({
                k: row.get(k, "") if k == "amount" else safe_cell(
                    "; ".join(row[k]) if k == "issues" else row.get(k, "")
                )
                for k in fields
            })
    with (output / "summary.json").open("x", encoding="utf-8") as stream:
        json.dump({"counts": {s: sum(r["status"] == s for r in rows) for s in ("accepted","review","duplicate")},
                   "totals": {k: str(v) for k,v in totals.items()}, "analytics": analyze(rows)}, stream, indent=2)
    export_workbook(rows, output / "report.xlsx")
    return 2 if any(r["status"] == "review" for r in rows) else 0

if __name__ == "__main__":
    raise SystemExit(main())
