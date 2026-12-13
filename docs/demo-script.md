# Utility Bill Automation Pro | Review demonstration

For Samuel and Joeri at Agensi. Suggested delivery time: five minutes. Price proposal: USD 19, one-time.

## 1. Show the marketplace workflow

Open the synthetic case packet and paste `paste-into-agent.txt` into a plain chat together with the skill instructions from the creator ZIP. The attachment-free path demonstrates the minimum buyer capability. Ask for source references, counts, accepted totals per currency, and a short review queue. In a connected Agensi agent, a live purchased listing would supply the instructions automatically.

The case represents a small property portfolio with electricity, water, gas and district heating. It includes a prior balance on every readable statement. The amount due is the relevant field. All accounts and bills are fictional.

| Input | Expected result | What to show |
|---|---|---|
| 01 Electricity | Accepted, USD 143.22 | The prior balance is ignored. |
| 02 Electricity copy | Duplicate | The prompt confirms it is an exact copy of 01. |
| 03 Water | Accepted, EUR 54.67 | The currency stays separate. |
| 04 and 05 Gas | Both review | January labels refer to the same period, with conflicting amounts of USD 88.12 and USD 98.12. |
| 06 Electricity credit | Accepted, USD −12.34 | The credit reduces the USD total. |
| 07 Water | Review | The statement has no due date. |
| 08 District heat scan | Review | The image-only page goes to review without OCR. With OCR, any extracted amount still needs checking against the scan. |
| 09 Water, Canada | Accepted, CAD 39.95 | The explicit CAD code controls. |
| 10 Unspecified dollar | Review | The dollar symbol alone provides insufficient evidence. |

Expected in-chat result: four accepted, five review, one duplicate. USD 130.88, EUR 54.67 and CAD 39.95. There is only one month of history, so no anomaly flag appears.

## 2. Show the separate local dashboard

If useful for technical review, open the optional local Python dashboard and upload the ten numbered files from the demo ZIP. Keep OCR off for the same review counts. Filter to Review, point to the gas conflict and scan, then download and open the workbook. Switch back to All records and show the original filenames. The dashboard and its OCR implementation belong to the repository and are outside the paid Agensi package.

## 3. Close with the validation boundary

The offline package and synthetic reconciliation are ready for review. The proposed offer covers agent-guided reconciliation of readable bill text. Agensi delivery, cross-agent repeatability and accuracy across authorized provider layouts remain separate release checks.
