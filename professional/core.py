"""Conservative extraction of explicitly labelled English-language bills."""
import re
from decimal import Decimal
from datetime import date
from pathlib import Path
import hashlib
from .analytics import month_key

MAX_BYTES = 20 * 1024 * 1024
CURRENCIES = {"USD", "EUR", "GBP", "PKR", "CAD", "AUD", "NZD"}
INVALID_XML_TEXT = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ufffe\uffff]")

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
        return "\n\f\n".join(page.extract_text() or "" for page in pdf.pages)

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
        if INVALID_XML_TEXT.search(record[key]) or len(record[key]) > 4096:
            issues.append("invalid_" + key + "_text")
            record[key] = INVALID_XML_TEXT.sub("\ufffd", record[key])[:4096]
    amount = record["amount"]
    match = re.fullmatch(r"(?:([A-Za-z]{3})\s*|([$€£])\s*)?(-?(?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)(?:\.[0-9]{1,2})?)", amount)
    record["amount"] = ""
    if match and len(match.group(3)) <= 24:
        code, symbol, number = match.groups()
        inferred = code.upper() if code else {"€":"EUR","£":"GBP"}.get(symbol, "")
        explicit = record["currency"].upper()
        if code and inferred not in CURRENCIES:
            issues.append("unknown_currency")
        if symbol == "$" and explicit not in {"USD", "CAD", "AUD", "NZD"}:
            issues.append("ambiguous_dollar_currency")
        if inferred and explicit and inferred != explicit:
            issues.append("currency_conflict")
        record["currency"] = explicit or inferred
        record["amount"] = str(Decimal(number.replace(",", "")).quantize(Decimal("0.01")))
    else:
        issues.append("invalid_amount")
    if record["currency"] not in CURRENCIES:
        issues.append("unknown_currency")
    for key in ("provider","account","period","due_date"):
        if not record[key]:
            issues.append("missing_" + key)
    if record["due_date"]:
        try:
            if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", record["due_date"]):
                raise ValueError("Expected YYYY-MM-DD")
            record["due_date"] = date.fromisoformat(record["due_date"]).isoformat()
        except ValueError:
            issues.append("invalid_due_date")
    record["issues"] = sorted(set(issues))
    record["status"] = "review" if issues else "accepted"
    return record

def process(paths, *, enable_ocr=False):
    records, hashes, identities = [], set(), {}
    for index, path in enumerate(paths, 1):
        row = {"source_id": index, "source_name": Path(path).name}
        try:
            path = Path(path)
            if path.stat().st_size > MAX_BYTES:
                raise ValueError("oversize")
            if not path.is_file():
                raise ValueError("Not a regular file")
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            row["source_sha256"] = digest
            raw = read_bill(path)
            missing_page_text = path.suffix.lower() == ".pdf" and any(not p.strip() for p in raw.split("\f"))
            used_ocr = enable_ocr and missing_page_text
            if used_ocr:
                from .ocr import extract_scanned_pdf
                raw = extract_scanned_pdf(path)
            row.update(parse(raw))
            if missing_page_text and not used_ocr:
                row["status"] = "review"
                row["issues"].append("page_text_missing")
            if used_ocr:
                row["status"] = "review"
                row["issues"].append("ocr_manual_verification_required")
            if digest in hashes:
                row["status"] = "duplicate"
                row["issues"].append("identical_file")
            if all(row.get(k) for k in ("provider", "account", "period")):
                key = tuple(row[k].casefold() for k in ("provider","account","period"))
                key = key[:2] + (month_key(row["period"]) or key[2],)
                identities.setdefault(key, []).append(row)
            hashes.add(digest)
        except Exception as exc:
            row.update(status="review", issues=["read_error:" + type(exc).__name__])
        records.append(row)
    # Reconcile whole groups, including records that already require review.
    # Otherwise a later conflict could leave an earlier duplicate accepted.
    material = ("amount", "currency", "due_date", "usage")
    for group in identities.values():
        if len(group) < 2:
            continue
        signatures = {tuple(r.get(k, "") for k in material) for r in group}
        if len(signatures) > 1 or any(r["status"] == "review" for r in group):
            for row in group:
                row["status"] = "review"
                row["issues"] = sorted(set(row["issues"] + ["conflicting_bill"]))
        else:
            for row in group[1:]:
                row["status"] = "duplicate"
                row["issues"] = sorted(set(row["issues"] + ["matching_bill"]))
    return records
