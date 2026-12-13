# Utility Bill Automation Pro — draft listing

Convert supported English-language utility bills into structured CSV, JSON and Excel reports. Detect duplicates, flag conflicting records, and analyze accepted expenditure separately by currency. Local dashboard included.

Supported today: explicitly labelled text PDFs and TXT files. Experimental OCR API requires separate Tesseract installation. Arbitrary layouts, live provider portals and marketplace execution are not validated. Review outputs before financial use.

Proposed one-time price: USD 19. Offline draft only; not submitted.

The marketplace package is the instruction-based skill in agensi/utility-bill-automation. It contains extraction and reconciliation guidance, review rules, a worked synthetic example and a report template. It does not contain the optional Python dashboard. PDF reading, OCR and file exports depend on the buyer's host; text-only use requires no separate app, API key or service. No portal login, currency conversion or bill payment is included.

Features: source-traceable extraction; duplicate and conflict detection; exact currency-separated totals; review queues and monthly analysis; host-dependent spreadsheet-safe exports. Intended users: small business administrators, property managers and households processing authorized bills.

Example: six synthetic bills produce three accepted, one duplicate and two review records, with USD 90.00 and EUR 40.00 accepted totals. See the bundled example for all inputs.

Documents stay under the buyer's agent and host data policy; the skill requests no external transmission. Report issues privately through the creator's marketplace contact with synthetic examples. No accuracy guarantee or service-level agreement is implied.

Packaging checked against https://www.agensi.io/docs/packaging and https://www.agensi.io/docs/creator-faq on 2026-12-14. Name availability, marketplace scan and review remain unverified until separately authorized submission. No payout setup was inspected or changed.
