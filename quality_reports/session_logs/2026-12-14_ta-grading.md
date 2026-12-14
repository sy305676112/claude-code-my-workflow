# Session Log: TA Grading Sub-project

**Date:** 2026-12-14
**Plan:** `quality_reports/plans/2026-12-14_ta-grading-fsa-final-report.md`

## Goal
Add a TA-grading sub-project; grade one assignment's group reports (total 60, final range 55–59)
with a consistent rubric, detailed per-group records and student-facing comments.

## Decisions
- User asked to discuss the plan before grading; plan approved with all recommendations.
- Repo is a public fork → student data, grades and comments never committed here.
  Generic workflow/templates/script committed under `grading/`; course data in git-ignored
  `grading/private/` (to be pushed to a separate private repo once the user creates it —
  the integration could not create repos: HTTP 403).
- Consistency design: subagents extract evidence only (no scores); one grader scores item-by-item
  across all submissions; linear min–max mapping raw → [55, 59] in 0.5 steps; calibration matrix.

## Progress
- Rubric (27 items, 60 pts + 2 bonus) and evidence checklist written.
- Page-marked text extracted for all submissions; 15 evidence agents launched in parallel.
- `grading/scripts/build_grades.py` written and tested on dummy + example data.

## Open
- Private repo creation by user, then attach and push.

## Progress (cont.)
- 15 evidence files completed; central item-by-item scoring done with calibration rules logged as decided.
- Spot-checked high-impact calls against report text before finalising.
- Calibration change: bonus uncapped (raw max 62) to break a 9-way tie at the cap; script now supports `cap_raw`.
- Outputs built and validated (all finals within 55–59; no mapping anomalies); committed to the local private repo.

## End of session
- Generic workflow + script + templates committed to this repo (no student data).
- Private repo creation blocked (integration lacks permission); user to create it, then attach and push.

## User correction
- Finals must be whole numbers → mapping changed to [54, 59], step 1 (item scores stay in 0.5 steps internally). Outputs rebuilt; no mapping anomalies.

---
**Context compaction (auto)** fired repeatedly 14:35–14:38 (pre-compact hook); state is in git log and the plan.

## Round 2 — defensibility (user request)
- Goal: every deduction must be backed by verbatim report evidence (PDF + printed page) so a challenge can be answered; finals 55–59, whole numbers.
- Approach: adversarial verification agents per deduction (try to refute; restore points if refuted); cross-group consistency audits (Porter depth, Z-model fit, price sources, debt/lease footnotes, interest coverage); explicit calibration rules (R-*) added to the rubric.
- Mapping switched to deduction-based: Final = 59 − ⌊points short of 62⌋, min 55 (absolute, explainable per point).
- build_grades.py: `mapping` option (linear | deduction), per-item `rule` and `evidence`, `bonus_missed`, shareable `deduction_sheets/`, rule-application table in calibration.


---
**Context compaction (auto) at 14:48**
Check git log and quality_reports/plans/ for current state.


---
**Context compaction (auto) at 14:48**
Check git log and quality_reports/plans/ for current state.


---
**Context compaction (auto) at 14:48**
Check git log and quality_reports/plans/ for current state.


---
**Context compaction (auto) at 14:49**
Check git log and quality_reports/plans/ for current state.


---
**Context compaction (auto) at 14:49**
Check git log and quality_reports/plans/ for current state.


---
**Context compaction (auto) at 14:49**
Check git log and quality_reports/plans/ for current state.


---
**Context compaction (auto) at 14:49**
Check git log and quality_reports/plans/ for current state.


---
**Context compaction (auto) at 14:50**
Check git log and quality_reports/plans/ for current state.


---
**Context compaction (auto) at 14:50**
Check git log and quality_reports/plans/ for current state.


---
**Context compaction (auto) at 14:50**
Check git log and quality_reports/plans/ for current state.


---
**Context compaction (auto) at 14:50**
Check git log and quality_reports/plans/ for current state.


---
**Context compaction (auto) at 14:50**
Check git log and quality_reports/plans/ for current state.


---
**Context compaction (auto) at 14:51**
Check git log and quality_reports/plans/ for current state.


---
**Context compaction (auto) at 14:51**
Check git log and quality_reports/plans/ for current state.


---
**Context compaction (auto) at 14:51**
Check git log and quality_reports/plans/ for current state.


---
**Context compaction (auto) at 14:51**
Check git log and quality_reports/plans/ for current state.


---
**Context compaction (auto) at 14:52**
Check git log and quality_reports/plans/ for current state.


---
**Context compaction (auto) at 14:52**
Check git log and quality_reports/plans/ for current state.

## Round 2 progress
- All 8 verification agents returned: most deductions CONFIRMED with verbatim quotes; REFUTED/withdrawn: G08 B4, G12 B3, G15 B3, G10 I2 (points restored). Several sub-points dropped from justifications (only evidence-backed sub-points kept).
- C2 rule made per-statement (IS/BS/SCF: 1 / 0.5 / 0) for cross-group consistency.
- Open question for user: G13 year-end market caps are unsourced (not firm-disclosed form) — apply R-A2a or not.
- Waiting on two cross-group consistency audits (Porter depth & Z-model fit; price sources, debt/lease footnotes, EBIT coverage).


---
**Context compaction (auto) at 14:53**
Check git log and quality_reports/plans/ for current state.


---
**Context compaction (auto) at 14:54**
Check git log and quality_reports/plans/ for current state.


---
**Context compaction (auto) at 14:54**
Check git log and quality_reports/plans/ for current state.


---
**Context compaction (auto) at 14:54**
Check git log and quality_reports/plans/ for current state.


---
**Context compaction (auto) at 14:54**
Check git log and quality_reports/plans/ for current state.


---
**Context compaction (auto) at 14:54**
Check git log and quality_reports/plans/ for current state.
- Consistency audit (prices/debt/coverage) returned: existing deductions consistent; no new deductions. R-F3 and R-F2b wording tightened (lease liabilities or any maturity info; EBIT coverage only where interest expense exists).
