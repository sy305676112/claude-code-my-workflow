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


---
**Context compaction (auto) at 14:32**
Check git log and quality_reports/plans/ for current state.


---
**Context compaction (auto) at 14:32**
Check git log and quality_reports/plans/ for current state.


---
**Context compaction (auto) at 14:35**
Check git log and quality_reports/plans/ for current state.


---
**Context compaction (auto) at 14:35**
Check git log and quality_reports/plans/ for current state.


---
**Context compaction (auto) at 14:35**
Check git log and quality_reports/plans/ for current state.


---
**Context compaction (auto) at 14:35**
Check git log and quality_reports/plans/ for current state.


---
**Context compaction (auto) at 14:35**
Check git log and quality_reports/plans/ for current state.

## Progress (cont.)
- 15 evidence files completed; central item-by-item scoring done with calibration rules logged as decided.
- Spot-checked high-impact calls against report text before finalising.
- Calibration change: bonus uncapped (raw max 62) to break a 9-way tie at the cap; script now supports `cap_raw`.
- Outputs built and validated (all finals within 55–59; no mapping anomalies); committed to the local private repo.

## End of session
- Generic workflow + script + templates committed to this repo (no student data).
- Private repo creation blocked (integration lacks permission); user to create it, then attach and push.

---
**Context compaction (auto) at 14:35–14:36** (hook fired several times)
Check git log and quality_reports/plans/ for current state.


---
**Context compaction (auto) at 14:36**
Check git log and quality_reports/plans/ for current state.


---
**Context compaction (auto) at 14:38**
Check git log and quality_reports/plans/ for current state.


---
**Context compaction (auto) at 14:38**
Check git log and quality_reports/plans/ for current state.


---
**Context compaction (auto) at 14:38**
Check git log and quality_reports/plans/ for current state.


---
**Context compaction (auto) at 14:38**
Check git log and quality_reports/plans/ for current state.

## User correction
- Finals must be whole numbers → mapping changed to [54, 59], step 1 (item scores stay in 0.5 steps internally). Outputs rebuilt; no mapping anomalies.
