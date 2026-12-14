# Plan: TA Grading — FSA Final Report

**Status:** COMPLETED (2026-12-14) — grading done; private data awaiting push to user's private repo
**Date:** 2026-12-14
**Branch:** claude/practical-gates-n43lnr

---

## Goal

Add a TA-grading sub-project. Build a rubric from the instructor's *Final Report
Guidelines*, grade every group's final report with one consistent standard,
keep a detailed per-group grading record, and write a comment message for each
group. Total = 60; final scores must fall in **[55, 59]**.

## Inputs

- Guidelines: 9 pages, 8 required analysis sections + format requirements
  (+ "Bonus" for combined time-series × cross-sectional analysis).
- Submissions: 15 PDFs (34–87 pages each, ~330k words total, all text-extractable).
  Group 9 has no file in the zip.

| Group | Focal firm | Pages |
|---|---|---|
| 1 | Qualcomm | 79 |
| 2 | Kroger | 36 |
| 3 | Waste Management | 69 |
| 4 | Nike | 76 |
| 5 | Delta Air Lines | 81 |
| 6 | Nike | 45 |
| 7 | Verizon | 65 |
| 8 | Coca-Cola | 36 |
| 10 | Abercrombie & Fitch | 87 |
| 11 | Chipotle | 40 |
| 12 | Waste Management | 34 |
| 13 | Eli Lilly | 79 |
| 14 | Mattel | 65 |
| 15 | Lockheed Martin | 43 |
| 16 | BJ's Wholesale | 79 |

Same-firm pairs (Nike: G4/G6; WM: G3/G12) give natural calibration anchors.

## Proposed rubric (raw, 60 points; mirrors guideline sections)

| Sec | Item | Pts |
|---|---|---|
| A. Sources (2) | A1 Sources listed (10-K/10-Q/press releases/calls) | 1 |
| | A2 Compliance: firm-disclosed data only (+ analyst forecasts); no third-party analysis | 1 |
| B. Business environment (6) | B1 Industry + 3 competitors, justified | 1 |
| | B2 Economic conditions (market-wide + industry-specific) | 1 |
| | B3 Porter's Five Forces (all 5, linked to the firm) | 2 |
| | B4 Strategy + competitive advantages vs competitors | 2 |
| C. Accounting info & common-size (11) | C1 FYE, auditor, audit opinion / CAMs / concerns | 2 |
| | C2 Common-size IS, BS, SCF — 4 yrs, focal + 3 peers, aligned FY | 3 |
| | C3 Key B/S & I/S items; guiding questions answered (largest assets, owner vs non-owner financing, revenue trend, major expenses, unusual items) | 2 |
| | C4 Time-series analysis (4 yrs) | 2 |
| | C5 Cross-sectional analysis (vs 3 peers) | 2 |
| D. Revenue (8) | D1 Revenue sources / segments, levels & changes | 3 |
| | D2 Revenue recognition, unearned revenue %, FX effect | 2 |
| | D3 Time-series + cross-sectional on revenue | 3 |
| E. Cash flow (8) | E1 CFO/CFI/CFF relationships, life cycle, CFO vs CFI, CFO vs Capex | 3 |
| | E2 Section-by-section (working capital, **cash collected from customers computed**, growth type, financing type, dividends/buybacks, concerns) | 3 |
| | E3 Time-series + cross-sectional on key CF items | 2 |
| F. Profitability & risk (12) | F1 ROE → ROA × leverage → PM × AT (latest year, adjustments) | 3 |
| | F2 Coverage, liquidity, solvency ratios + Altman Z-score, interpreted | 3 |
| | F3 Debt & lease footnotes: new/repaid debt, covenants/default | 2 |
| | F4 2 profitability + 2 credit ratios selected & justified; 4 yrs × 4 firms; TS + CS | 4 |
| G. Accounting quality (8) | G1 Non-GAAP measures: items, reasonableness | 2 |
| | G2 ≥3 earnings-management warning signs computed & interpreted | 3 |
| | G3 Consensus EPS vs actual (4 yrs); meet/beat; one-time items | 2 |
| | G4 Overall conclusion on earnings management | 1 |
| H. Conclusion (3) | H1 Clear investment recommendation synthesizing all sections + risks | 3 |
| I. Presentation & compliance (2) | I1 Writing, labeled/sourced tables & figures, single PDF, length (≥8–10 pp text) | 1 |
| | I2 Calculation accuracy / internal consistency; industry+strategy ≤ 1/4 of text | 1 |
| **Total** | | **60** |

**Item levels (applied identically to all groups):** Full 100% / Mostly 75% /
Partial 50% / Minimal 25% / Missing 0 — rounded to 0.5.

**Bonus:** combined TS × CS analysis (trend of focal vs trends of peers) in C, D,
E, F — +0.5 each, max +2; raw capped at 60.

## Mapping raw → final [55, 59]

- **Recommended (A): linear min–max**
  `Final = 55 + 4 × (Raw − Raw_min) / (Raw_max − Raw_min)`, rounded to 0.5.
  Preserves rank order and relative gaps; best = 59, weakest = 55.
- Alternative (B): fixed absolute bands set before grading (criterion-referenced;
  may cluster).
- Alternative (C): bands cut at natural gaps in the raw distribution.

Post-mapping check: groups whose raw scores differ by < 0.5 but whose finals
differ by ≥ 1 get re-reviewed.

## Comment message (student-facing)

English, ~120–200 words: one-line overall assessment → 2–3 specific strengths
→ 2–3 concrete improvements tied to rubric items (with page refs where useful).
No raw sub-scores shown (avoids confusion with the 55–59 mapping).

## Workflow

1. **Extract** — pdftotext per report (done in scratchpad).
2. **Evidence extraction** — 15 parallel subagents, one per report, identical
   checklist: present/absent, page refs, quality notes, errors spotted.
   **They do not score.**
3. **Central scoring** — score *criterion by criterion across all 15 reports*
   (horizontal grading) against the level descriptors; same-firm pairs as anchors.
4. **Spot-check** — re-read original pages for borderline items and for the
   top/bottom reports.
5. **Map & calibrate** — apply mapping, sanity-check rank order.
6. **Write comments** and per-group records.

## Deliverables

- `rubric.md` — rubric with level descriptors
- `records/GroupNN_<Firm>.md` — evidence + item scores + raw + final + comment
- `grades_summary.csv` (and/or .xlsx) — group, firm, raw, final, comment
- `comments.md` — all comments, ready to paste into the LMS
- `calibration.md` — criterion × group matrix

## Privacy / storage (repo is a PUBLIC fork)

Reports contain student names and student IDs. **Do not push student PDFs,
extracted text, grades or comments to this repo.**

- Commit (generic): `grading/README.md` workflow + rubric *template*.
- Keep private: course-specific data in a git-ignored folder, delivered to the
  user as files (container is ephemeral — download them), or in a separate
  private repo if the user wants persistence.

## Decisions (user, 2026-12-14)

- Storage: separate **private** repo `ta-grading` (user to create; integration lacked create permission). Until then, run locally in git-ignored `grading/private/`.
- Rubric weights, mapping A (linear min–max, 0.5 steps), English comments without sub-scores: accepted.
- Group 9: no submission; not graded. No extra penalties beyond the rubric.

## Open questions (resolved)

1. Storage: gitignored + file delivery, or a new private repo?
2. Rubric weights OK? Any item the instructor emphasizes more/less?
3. Mapping A / B / C? Granularity 0.5 or integer?
4. Comment language (English?), length, show section breakdown to students?
5. Group 9 — no submission expected?
6. Penalty policy for third-party analysis or very short reports beyond rubric?

## Verification

- Every group has all 27 items scored with an evidence note + page ref.
- Raw totals recomputed by script; finals all within [55, 59].
- Same-firm pairs scored consistently on shared items.

## Outcome (2026-12-14)

- 15 reports graded; finals span 54–59 in whole points (linear min–max from raw).
- User change: finals must be integers → range widened from [55, 59] (0.5 steps) to [54, 59] (whole points).
- Calibration change: bonus not capped (raw max 62) — with a 60 cap, 9 of 15 tied at the top.
- Calibration rules recorded during scoring (Z-model fit, third-party prices, consistency errors, etc.)
  are kept with the private grading data.
- All grades, records, comments and evidence are in git-ignored `grading/private/ta-grading/` (local git repo),
  to be pushed once the user creates the private GitHub repo.

## Round 2 — defensibility (2026-12-14, user request)

- Every deduction re-verified adversarially against the original report; verbatim evidence (PDF + printed page)
  stored per item. 4 deductions withdrawn as refuted; several justifications narrowed to evidence-backed sub-points.
- Calibration decisions written as explicit rules (R-xx) in the rubric; cross-group audits for price sources,
  Porter depth, Z-model fit, debt/lease footnotes and interest coverage. C2 made per-statement.
- Final mapping: deduction-based, Final = 59 − ⌊points short of 62⌋, min 55 (whole numbers).
- Shareable per-group deduction sheets generated; challenge-handling guide kept with the private data.
- Open: one data-source question for the user (unsourced year-end market caps in one report).
