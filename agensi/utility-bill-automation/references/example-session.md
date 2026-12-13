# Synthetic example

Request: Reconcile these bills and show accepted totals by currency. Do not contact providers.

| Source | Provider | Account | Period | Amount | Currency | Due date |
|---|---|---|---|---|---|---|
| A | Example Energy | E1 | 2026-01 | 100.00 | USD | 2026-02-10 |
| B (copy of A) | Example Energy | E1 | 2026-01 | 100.00 | USD | 2026-02-10 |
| C | Example Water | W1 | 2026-01 | 40.00 | EUR | 2026-02-12 |
| D | Example Gas | G1 | 2026-01 | 50.00 | USD | 2026-02-15 |
| E | Example Gas | G1 | 2026-01 | 55.00 | USD | 2026-02-15 |
| F | Example Credit | C1 | 2026-01 | -10.00 | USD | 2026-02-15 |

Expected result: A, C and F accepted; B duplicate; D and E review due to conflicting amounts. Accepted totals USD 90.00 and EUR 40.00. Counts: 3 accepted, 1 duplicate, 2 review. Usage is missing in all six examples and must not be invented. No anomaly claim is justified by this one-month history. Bills and review queue retain source references; no payment is initiated.
