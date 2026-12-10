"""Conservative extraction of explicitly labelled English-language bills."""
import re
from decimal import Decimal
from datetime import date
from pathlib import Path
import hashlib

MAX_BYTES = 20 * 1024 * 1024

def read_bill(path):
    path = Path(path)
    if path.stat().st_size > MAX_BYTES:
        raise ValueError("File exceeds 20 MiB")
    if path.suffix.lower() == ".txt":
        return path.read_text(encoding="utf-8")
    if path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF and TXT are supported")
    import pdfplumber
    with pdfplumber.open(path) as pdf:
        if len(pdf.pages) > 100:
            raise ValueError("PDF exceeds 100 pages")
        return "\n".join(page.extract_text() or "" for page in pdf.pages)

def parse(text):
    labels = {"provider": "Provider(?: Name)?", "account": "Account(?: Number)?",
              "period": "Billing Period", "amount": "Amount Due",
              "currency": "Currency", "due_date": "Due Date", "usage": "Usage"}
    record, issues = {}, []
    for key, label in labels.items():
        values = set(v.strip() for v in re.findall(r"(?im)^[ \t]*(?:" + label + r"):[ \t]*([^\r\n]+)", text))
        record[key] = next(iter(values)) if len(values) == 1 else ""
        if len(values) > 1:
            issues.append("ambiguous_" + key)
    amount = record["amount"]
    match = re.fullmatch(r"(?:(USD|EUR|GBP|PKR)\s*|([$€£])\s*)?(-?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d{1,2})?)", amount)
    record["amount"] = ""
    if match and len(match.group(3)) <= 24:
        code, symbol, number = match.groups()
        inferred = code or {"€":"EUR","£":"GBP"}.get(symbol, "")
        explicit = record["currency"].upper()
        if inferred and explicit and inferred != explicit:
            issues.append("currency_conflict")
        record["currency"] = explicit or inferred
        record["amount"] = str(Decimal(number.replace(",", "")).quantize(Decimal("0.01")))
    else:
        issues.append("invalid_amount")
    if record["currency"] not in {"USD","EUR","GBP","PKR","CAD","AUD","NZD"}:
        issues.append("unknown_currency")
    for key in ("provider","account","period","due_date"):
        if not record[key]:
            issues.append("missing_" + key)
    if record["due_date"]:
        try:
            record["due_date"] = date.fromisoformat(record["due_date"]).isoformat()
        except ValueError:
            issues.append("invalid_due_date")
    record["issues"] = sorted(set(issues))
    record["status"] = "review" if issues else "accepted"
    return record

def process(paths, *, enable_ocr=False):
    records, hashes, identities = [], set(), {}
    for index, path in enumerate(paths, 1):
        row = {"source_id": index}
        try:
            path = Path(path)
            if path.stat().st_size > MAX_BYTES:
                raise ValueError("oversize")
            if not path.is_file():
                raise ValueError("Not a regular file")
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            raw = read_bill(path)
            used_ocr = enable_ocr and path.suffix.lower() == ".pdf" and not raw.strip()
            if used_ocr:
                from .ocr import extract_scanned_pdf
                raw = extract_scanned_pdf(path)
            row.update(parse(raw))
            if used_ocr:
                row["status"] = "review"
                row["issues"].append("ocr_manual_verification_required")
            if digest in hashes:
                row["status"] = "duplicate"
                row["issues"].append("identical_file")
            elif row["status"] == "accepted":
                key = tuple(row[k].casefold() for k in ("provider","account","period"))
                previous = identities.get(key)
                if previous is not None:
                    if previous["status"] == "accepted" and all(previous[k] == row[k] for k in ("amount","currency","due_date","usage")):
                        row["status"] = "duplicate"
                        row["issues"].append("matching_bill")
                    else:
                        for item in (previous, row):
                            item["status"] = "review"
                            item["issues"].append("conflicting_bill")
                else:
                    identities[key] = row
            hashes.add(digest)
        except Exception as exc:
            row.update(status="review", issues=["read_error:" + type(exc).__name__])
        records.append(row)
    return records
