# Grading — TA Workflow for Consistent, Documented Grading

A reusable workflow for grading a batch of student submissions (reports, essays,
problem sets, lab write-ups) against assignment guidelines with **one consistent
standard**, a **detailed record per submission**, and a **ready-to-paste comment**.

Examples of where it fits:
- Finance/accounting: group financial-statement-analysis reports
- Biology: lab-report grading against a protocol checklist
- CS: design documents graded against a specification

---

## Privacy first

Student submissions, grades and comments are personal data (FERPA / GDPR).
**Never commit them to a public repository.**

- This folder (`grading/`) holds only the generic workflow, templates and scripts.
- Course data lives in `grading/private/` (git-ignored), ideally a clone of a
  **separate private repository**, e.g. `grading/private/ta-grading/<COURSE_ASSIGNMENT>/`.

---

## Workflow

```
guidelines ──► rubric (items, max points, level descriptors)
                 │
submissions ──► text extraction (page-marked) ──► evidence extraction (1 agent / submission, NO scoring)
                                                      │
                                   central scoring, criterion-by-criterion across all submissions
                                                      │
                                      raw → final mapping ──► calibration checks ──► comments
                                                      │
                     records/<key>.md · grades_summary.csv · comments.md · calibration.md
```

1. **Rubric.** Turn the guidelines into items with max points and level descriptors
   (Full / Mostly / Partial / Minimal / Missing). Save as `rubric.md` (human) and
   `rubric_items.json` (machine; see `templates/rubric_items.example.json`).
2. **Extract text** with page markers so every piece of evidence has a page reference:
   `pdftotext -layout file.pdf -` then split on form feeds (`\f`) into `===== PAGE n =====` blocks.
   Flag pages with little text — tables/figures may be images and need visual review.
3. **Evidence extraction.** One subagent per submission fills the *same* checklist
   (`templates/evidence-checklist-template.md`): what is present, where, how complete,
   verified errors. **Agents do not score** — this separates reading from judging.
4. **Central scoring.** One grader scores *item by item across all submissions*
   (horizontal grading), not submission by submission. Use submissions on the same
   topic as calibration anchors. Re-read original pages for borderline calls.
5. **Verify every deduction** (recommended when grades may be challenged): one agent per submission
   tries to *refute* each deduction against the original report and returns verbatim quotes with PDF and
   printed page numbers; refuted deductions are withdrawn. Write each calibration decision as an explicit
   rule (`R-xx`) in the rubric and run cross-group audits for rules that depend on measurement
   (e.g., length of an analysis, data sources) so every rule is applied identically.
6. **Map to the final grade** (`mapping` in `rubric_items.json`):
   - `deduction` (most defensible): `Final = hi − ⌊points short of the maximum⌋`, clamped to `[lo, hi]`;
     each full point lost costs one grade point and the grade does not depend on other submissions.
   - `linear`: `Final = lo + (hi − lo) × (Raw − Raw_min) / (Raw_max − Raw_min)`, rounded to the step (cohort-relative).
7. **Build outputs and check calibration:**

```bash
python3 grading/scripts/build_grades.py \
  --rubric grading/private/ta-grading/<ASSIGNMENT>/rubric_items.json \
  --grades grading/private/ta-grading/<ASSIGNMENT>/grades.json \
  --out    grading/private/ta-grading/<ASSIGNMENT>/output
```

The script validates every item (present, within max, on the step, has a rationale),
computes subtotals/raw/final, and writes:

| File | Content |
|---|---|
| `records/<key>.md` | Item scores with rule, rationale, evidence; bonus; internal notes; comment |
| `deduction_sheets/<key>.md` | Every point lost with rule and verbatim evidence — shareable with that submission only |
| `grades_summary.csv` | One row per submission: section subtotals, raw, final, comment |
| `comments.md` | All student-facing comments, ready to paste into the LMS |
| `calibration.md` | Ranking, item × submission matrix, rule-application table (which rule hit whom), mapping checks |

---

## Comment style (default)

~120–200 words, in the course language: one-line overall assessment → 2–3 specific
strengths → 2–3 concrete, actionable improvements tied to rubric items. Do not show
raw sub-scores when a raw → final mapping is used (avoids confusion).

---

## Files

| Path | Purpose |
|---|---|
| `scripts/build_grades.py` | Validate scores, map to final range, build all outputs |
| `templates/rubric-template.md` | Rubric skeleton with level descriptors |
| `templates/rubric_items.example.json` | Machine-readable rubric example |
| `templates/evidence-checklist-template.md` | Instructions + output template for evidence agents |
| `templates/grades.example.json` | Input format for `build_grades.py` |
| `private/` | **Git-ignored.** Course data (submissions, evidence, grades) |
