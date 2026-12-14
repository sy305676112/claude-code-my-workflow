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
