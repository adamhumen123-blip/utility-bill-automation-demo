"""Descriptive analytics; never mix currencies or include unreviewed bills."""
from collections import defaultdict
from decimal import Decimal
from statistics import median
from datetime import datetime
import re

MONTHS = {name: i for i,name in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(),1)}

def month_key(value):
    match = re.fullmatch(r"(\d{4})-(0[1-9]|1[0-2])",value)
    if match:
        return value
    match = re.fullmatch(r"([A-Za-z]{3}) (\d{4})",value)
    if match and match[1].title() in MONTHS:
        return f"{match[2]}-{MONTHS[match[1].title()]:02d}"
    return None

def analyze(rows):
    monthly = defaultdict(Decimal)
    history = defaultdict(list)
    for row in rows:
        if row.get("status") != "accepted":
            continue
        month = month_key(row["period"])
        if not month:
            continue
        amount = Decimal(row["amount"])
        currency = row["currency"]
        monthly[(month,currency)] += amount
        history[(row["provider"].casefold(),row["account"].casefold(),currency)].append((month,amount,row["source_id"]))
    alerts = []
    for group, items in history.items():
        items.sort()
        for i,(month,amount,source) in enumerate(items):
            prior = [v for m,v,_ in items[:i] if m < month][-6:]
            if len(prior) >= 3:
                baseline = median(prior)
                if baseline > 0 and amount > baseline * Decimal("1.5"):
                    alerts.append({"source_id":source,"month":month,"currency":group[2],"amount":str(amount),"baseline":str(baseline),"reason":"Above 150% of prior median; investigate"})
    return {"monthly":[{"month":m,"currency":c,"amount":str(v)} for (m,c),v in sorted(monthly.items())],"alerts":alerts}
