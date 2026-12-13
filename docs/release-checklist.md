# Release validation — 2026-12-14

Release candidate 1.0.0, proposed one-time marketplace price USD 19. No submission, publication, payout configuration or main-branch modification is authorized.

- [x] Conservative extraction, whole-group conflict reconciliation, duplicate exclusion and source fingerprints.
- [x] Currency-separated exact decimal totals; monthly summaries and explainable alerts.
- [x] CSV formula protection, literal Excel source text, staged CLI exports and overwrite regression.
- [x] Local dashboard render, result/filter/clear checks through Streamlit AppTest.
- [x] Local Windows Python 3.12.16: 32 tests run, 31 passed, 1 skipped (real OCR: Tesseract unavailable).
- [x] Synthetic six-bill demo: accepted 3, duplicate 1, review 2; USD 90.00 and EUR 40.00 totals.
- [x] Bandit 1.9.4: no findings in professional runtime and packager.
- [x] pip-audit 2.10.1: no known vulnerabilities in installed validation environment; pip check passed.
- [x] Version-pinned validation constraints and CI installation path.
- [x] Skill frontmatter validator passed; deterministic ZIP integrity and file hashes tested.
- [x] Packaging checked against official Agensi packaging and FAQ documentation; four text files only, no dependencies or executables.
- [ ] Linux CI real OCR and dependency audit result (see branch Actions run).
- [ ] Representative authorized real-provider accuracy benchmark; no such dataset was supplied.
- [ ] Full manual browser upload/download acceptance with customer-approved data.
- [ ] Agensi name availability, platform security scan and reviewer acceptance; these require separately authorized submission.
- [ ] Owner approval for any marketplace submission, publication, payouts or main-branch change.

The marketplace deliverable is instruction-based and distinct from the optional local Python app. Synthetic tests establish only the tested cases, not accuracy on arbitrary bills. Arbitrary layouts, authenticated portals and payment automation remain outside the product scope. Legacy portal scripts are not included in the validated runtime or marketplace ZIP. See SECURITY.md and docs/benchmark-protocol.md for limits.

Official references checked 2026-12-14: https://www.agensi.io/docs/packaging and https://www.agensi.io/docs/creator-faq. Marketplace validation was offline: no submit_skill call, even in draft mode.
