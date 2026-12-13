# Final release audit

Audited baseline: cef6011. Candidate: Utility Bill Automation Pro 1.0.1, proposed one-time price USD 19.

## Release decision

Ready for a private demonstration and technical review by Samuel and Joeri. Buyer-side delivery, marketplace acceptance and production accuracy remain open gates. These results support offering a narrowly scoped, agent-guided reconciliation workflow for readable English bill text.

## Evidence

| Area | Result | Scope |
|---|---|---|
| Baseline and candidate archives | Passed | Audited both ZIPs directly, separately from source. One root SKILL.md, three linked Markdown companions, valid UTF-8 and CRC, safe paths, regular non-executable entries, and matching SHA-256 and listing payloads. |
| Marketplace fit | Documented and rehearsed | ZIP layout and size meet published limits. Pasted text has no file-tool dependency. PDF reading, OCR and file creation come from the buyer's host. One connected-agent walkthrough evaluated the text workflow without a live listing. |
| Chrome browser | Passed | Real loopback app, actual browser uploads and XLSX download. Confirmed counts, currency charts, filters, 51-file batch rejection, unsupported extension rejection, clearing uploads, invalidating stale downloads and OCR-unavailable state. |
| Browser workbook | Passed | Thirteen synthetic inputs produced five accepted, seven review and one duplicate. Accepted amounts were CAD 39.95, EUR 54.67 and USD 131.88. Verified source filenames, hashes, all dispositions, literal spreadsheet cells and absence of formulas or external workbook links. |
| Scanned PDF | Partial by environment | A raster-only scan entered review in Chrome on Windows. The Linux CI suite separately runs the real Tesseract OCR integration. Scanned values require independent verification. |
| Security | Scoped | The browser session showed no outbound HTTP(S) requests or browser script errors. Bandit checks the local professional runtime and packager. Dependency auditing applies to the local app. Neither is a substitute for Agensi's review or assurance against all malformed PDFs. |

## Corrections

- Preserved original uploaded filenames in report rows while using generated names for temporary files.
- Cleared both inputs and reports, and discarded old reports when input selection or OCR settings changed.
- Added an OCR availability explanation, review and empty-state messages, and a recoverable temporary-file error.
- Accepted previously advertised CAD, AUD and NZD amount prefixes, and required an explicit ISO calendar date format.
- Kept canonical negative CSV amounts numeric, maintained literal source text in Excel, and made malformed control characters produce review rows without killing export.
- Rewrote the offer around the instruction package. The creator ZIP contains no executable parser, OCR, dashboard, API key, or bundled dependency.

## Open validation

- Live Agensi entitlement and delivery, creator-side platform scanning, listing name availability and reviewer approval remain unverified. Agensi documents that a listing only loads through its service once live.
- Further buyer-host coverage, screen-reader and cross-browser testing, and an OCR-enabled browser session are unverified. Chrome smoke was on Windows, with real OCR tested separately in CI.
- Synthetic utility layouts exercise specific cases. A representative independently labelled corpus of authorized provider bills is still needed for field accuracy, accepted-record precision, review rate and silent financial errors. See benchmark-protocol.md.
- Dashboard data and local reports remain sensitive. The app is configured for loopback. Do not use customer documents in the public demo repository.

Official sources: [Agensi packaging](https://www.agensi.io/docs/packaging), [buyer use](https://www.agensi.io/docs/use-a-skill), [creator FAQ](https://www.agensi.io/docs/creator-faq), [pricing](https://www.agensi.io/docs/pricing-your-skill).
