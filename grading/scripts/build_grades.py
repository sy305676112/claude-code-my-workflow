#!/usr/bin/env python3
"""Build grading outputs from a rubric spec and per-submission item scores.

Usage:
    python3 build_grades.py --rubric rubric_items.json --grades grades.json --out OUTDIR

Inputs
------
rubric_items.json
    {"raw_total": 60, "step": 0.5, "bonus_max": 2,
     "cap_raw": true,              # false: rank on items + bonus (raw may exceed raw_total)
     "mapping": "linear",          # "linear" (cohort min-max) or "deduction" (see below)
     "final_range": [55, 59], "final_step": 0.5,
     "sections": [{"id": "A", "name": "...", "items": [{"id": "A1", "name": "...", "max": 1}, ...]}, ...]}

grades.json
    {"<key>": {"label": "Group 1", "title": "Qualcomm",
               "items": {"A1": {"score": 1, "note": "why",
                                "rule": "R-A1",                                   # optional
                                "evidence": [{"pdf_page": 21, "printed_page": "18",
                                              "quote": "verbatim"}]}, ...},       # optional
               "bonus": [{"points": 0.5, "note": "why"}],                         # optional
               "bonus_missed": [{"section": "C", "note": "why", "rule": "R-BON",
                                 "evidence": [...]}],                               # optional
               "strengths": ["..."], "weaknesses": ["..."],                         # optional, internal
               "comment": "student-facing message",
               "override": {"final": 58, "reason": "..."}},                        # optional
     ...}

Mapping
-------
linear:    Final = lo + (hi - lo) * (raw - raw_min) / (raw_max - raw_min), rounded to final_step.
           Relative to the cohort.
deduction: Final = hi - floor(points short of the maximum), clamped to [lo, hi].
           Maximum = raw_total (+ bonus_max if cap_raw is false). Absolute: each full point
           lost costs one grade point; fractions are rounded in the student's favour.

Outputs (in OUTDIR)
-------------------
records/<key>.md            detailed per-submission grading record (internal)
deduction_sheets/<key>.md   every point lost with rule and evidence; shareable with that group
grades_summary.csv          key, label, title, section subtotals, bonus, raw, final
comments.md                 all student-facing comments, ready to paste
calibration.md              ranking, item x submission matrix, rule application, mapping checks
"""
import argparse
import csv
import json
import math
import os
import sys


def round_step(x, step):
    return math.floor(x / step + 0.5 + 1e-9) * step


def fmt(x):
    return f"{x:g}"


def max_possible(rubric):
    return rubric["raw_total"] + (0 if rubric.get("cap_raw", True) else rubric.get("bonus_max", 0))


def validate(rubric, grades):
    errors = []
    step = rubric.get("step", 0.5)
    ids = [it["id"] for s in rubric["sections"] for it in s["items"]]
    maxes = {it["id"]: it["max"] for s in rubric["sections"] for it in s["items"]}
    if abs(sum(maxes.values()) - rubric["raw_total"]) > 1e-9:
        errors.append(f"rubric items sum to {sum(maxes.values())}, not raw_total {rubric['raw_total']}")
    if rubric.get("mapping", "linear") not in ("linear", "deduction"):
        errors.append(f"unknown mapping {rubric.get('mapping')}")
    for key, g in grades.items():
        items = g.get("items", {})
        for i in ids:
            if i not in items:
                errors.append(f"{key}: missing item {i}")
                continue
            sc = items[i]["score"]
            if not (0 <= sc <= maxes[i]):
                errors.append(f"{key}: {i} score {sc} outside [0, {maxes[i]}]")
            if abs(sc / step - round(sc / step)) > 1e-9:
                errors.append(f"{key}: {i} score {sc} not a multiple of {step}")
            if not items[i].get("note"):
                errors.append(f"{key}: {i} has no note")
        extra = set(items) - set(ids)
        if extra:
            errors.append(f"{key}: unknown items {sorted(extra)}")
        b = sum(x["points"] for x in g.get("bonus", []))
        if b > rubric.get("bonus_max", 0) + 1e-9:
            errors.append(f"{key}: bonus {b} exceeds bonus_max")
        if not g.get("comment"):
            errors.append(f"{key}: missing comment")
    return errors


def compute(rubric, grades):
    lo, hi = rubric["final_range"]
    fstep = rubric.get("final_step", 0.5)
    mode = rubric.get("mapping", "linear")
    top = max_possible(rubric)
    res = {}
    for key, g in grades.items():
        sec = {}
        for s in rubric["sections"]:
            sec[s["id"]] = sum(g["items"][it["id"]]["score"] for it in s["items"])
        base = sum(sec.values())
        bonus = sum(x["points"] for x in g.get("bonus", []))
        raw = base + bonus
        if rubric.get("cap_raw", True):
            raw = min(raw, rubric["raw_total"])
        res[key] = {"sections": sec, "base": base, "bonus": bonus, "raw": raw, "shortfall": top - raw}
    raws = [r["raw"] for r in res.values()]
    rmin, rmax = min(raws), max(raws)
    for key, r in res.items():
        if mode == "deduction":
            mapped = hi - r["shortfall"]
            final = hi - math.floor(r["shortfall"] + 1e-9)
        else:
            mapped = hi if rmax - rmin < 1e-9 else lo + (hi - lo) * (r["raw"] - rmin) / (rmax - rmin)
            final = round_step(mapped, fstep)
        r["mapped_exact"] = mapped
        r["final"] = min(max(final, lo), hi)
        ov = grades[key].get("override")
        if ov:
            r["final_formula"] = r["final"]
            r["final"] = ov["final"]
            r["override_reason"] = ov["reason"]
    return res, rmin, rmax


def mapping_text(rubric, r, rmin, rmax):
    lo, hi = rubric["final_range"]
    if rubric.get("mapping", "linear") == "deduction":
        return (f"{fmt(hi)} − ⌊{fmt(r['shortfall'])} points short of {fmt(max_possible(rubric))}⌋, "
                f"min {fmt(lo)}")
    return f"mapped {r['mapped_exact']:.2f} from raw range [{fmt(rmin)}, {fmt(rmax)}] → [{lo}, {hi}]"


def evidence_lines(ev):
    out = []
    for e in ev or []:
        pg = f"p.{e.get('pdf_page')}"
        if e.get("printed_page") not in (None, "", str(e.get("pdf_page"))):
            pg += f" (printed p.{e['printed_page']})"
        q = str(e.get("quote", "")).replace("\n", " ").strip()
        out.append(f"  - {pg}: “{q}”" if q else f"  - {pg}")
    return out


def lost_items(rubric, g):
    """(item id, criterion, max, score, entry) for every item below max."""
    rows = []
    for s in rubric["sections"]:
        for it in s["items"]:
            e = g["items"][it["id"]]
            if e["score"] < it["max"] - 1e-9:
                rows.append((it["id"], it["name"], it["max"], e["score"], e))
    return rows


def deduction_block(rubric, g):
    L = []
    rows = lost_items(rubric, g)
    if not rows:
        L.append("No points were deducted on any rubric item.")
    for iid, name, mx, sc, e in rows:
        rule = f" — rule {e['rule']}" if e.get("rule") else ""
        L += [f"### {iid} {name}: −{fmt(mx - sc)} ({fmt(sc)} of {fmt(mx)}){rule}", "", e["note"], ""]
        if e.get("evidence"):
            L += ["Evidence from the report:", ""] + evidence_lines(e["evidence"]) + [""]
    missed = g.get("bonus_missed", [])
    if missed:
        L += ["### Bonus sections not earned", ""]
        for m in missed:
            rule = f" (rule {m['rule']})" if m.get("rule") else ""
            L += [f"- **{m['section']}**{rule}: {m['note']}"] + evidence_lines(m.get("evidence"))
        L.append("")
    return L


def write_outputs(rubric, grades, res, rmin, rmax, out):
    for d in ("records", "deduction_sheets"):
        os.makedirs(os.path.join(out, d), exist_ok=True)
    order = sorted(grades, key=lambda k: (-res[k]["raw"], k))
    bmax = rubric.get("bonus_max", 0)

    for key in grades:
        g, r = grades[key], res[key]
        head = [f"- **Rubric total:** {fmt(r['raw'])} "
                f"(items {fmt(r['base'])} / {rubric['raw_total']} + bonus {fmt(r['bonus'])} / {fmt(bmax)})",
                f"- **Final grade:** **{fmt(r['final'])} / {rubric['raw_total']}** ({mapping_text(rubric, r, rmin, rmax)})"]
        if "override_reason" in r:
            head.append(f"- **Override:** formula gave {fmt(r['final_formula'])}; set to {fmt(r['final'])} — {r['override_reason']}")

        # Internal record
        L = [f"# Grading Record — {g.get('label', key)}: {g.get('title', '')}", ""] + head
        L.append(f"- **Rank (by rubric total):** {order.index(key) + 1} of {len(order)}")
        L += ["", "## Item scores", "", "| Item | Criterion | Max | Score | Rule | Rationale |", "|---|---|---|---|---|---|"]
        for s in rubric["sections"]:
            for it in s["items"]:
                e = g["items"][it["id"]]
                note = e["note"].replace("|", "/").replace("\n", " ")
                L.append(f"| {it['id']} | {it['name']} | {fmt(it['max'])} | {fmt(e['score'])} | {e.get('rule', '')} | {note} |")
            smax = sum(it["max"] for it in s["items"])
            L.append(f"| **{s['id']}** | **{s['name']} subtotal** | **{fmt(smax)}** | **{fmt(r['sections'][s['id']])}** | | |")
        L += ["", "## Bonus earned (combined time-series × cross-sectional)", ""]
        L += [f"- +{fmt(b['points'])}: {b['note']}" for b in g.get("bonus", [])] or ["- None."]
        L += ["", "## Deductions with evidence", ""] + deduction_block(rubric, g)
        if g.get("strengths") or g.get("weaknesses"):
            L += ["## TA notes (internal)", ""]
            if g.get("strengths"):
                L += ["**Strengths**", ""] + [f"- {x}" for x in g["strengths"]] + [""]
            if g.get("weaknesses"):
                L += ["**Areas for improvement**", ""] + [f"- {x}" for x in g["weaknesses"]] + [""]
        L += ["## Comment to students", "", g["comment"], ""]
        with open(os.path.join(out, "records", f"{key}.md"), "w") as f:
            f.write("\n".join(L))

        # Shareable deduction sheet (no information about other submissions)
        D = [f"# Grade Explanation — {g.get('label', key)}: {g.get('title', '')}", "",
             f"Assignment: {rubric.get('assignment', '')}", ""] + head + [""]
        if rubric.get("mapping", "linear") == "deduction":
            D += [f"How the grade is computed: the rubric has {rubric['raw_total']} points for required items plus up to "
                  f"{fmt(bmax)} bonus points. Every full point short of {fmt(max_possible(rubric))} lowers the grade by one "
                  f"from {fmt(rubric['final_range'][1])}; fractions are rounded in your favour; the minimum grade is "
                  f"{fmt(rubric['final_range'][0])}.", ""]
        D += ["Page numbers refer to the submitted PDF (printed page numbers in brackets where they differ).", "",
              "## Points lost", ""] + deduction_block(rubric, g)
        D += ["## Bonus earned", ""] + ([f"- +{fmt(b['points'])}: {b['note']}" for b in g.get("bonus", [])] or ["- None."])
        D += ["", "## Section subtotals", "", "| Section | Max | Score |", "|---|---|---|"]
        for s in rubric["sections"]:
            D.append(f"| {s['id']} {s['name']} | {fmt(sum(it['max'] for it in s['items']))} | {fmt(r['sections'][s['id']])} |")
        D += [f"| Bonus | {fmt(bmax)} | {fmt(r['bonus'])} |", ""]
        with open(os.path.join(out, "deduction_sheets", f"{key}.md"), "w") as f:
            f.write("\n".join(D))

    # Summary CSV
    sec_ids = [s["id"] for s in rubric["sections"]]
    with open(os.path.join(out, "grades_summary.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["key", "label", "title"] + sec_ids + ["bonus", "raw", "final", "comment"])
        for key in sorted(grades):
            g, r = grades[key], res[key]
            w.writerow([key, g.get("label", ""), g.get("title", "")]
                       + [fmt(r["sections"][s]) for s in sec_ids]
                       + [fmt(r["bonus"]), fmt(r["raw"]), fmt(r["final"]), g["comment"]])

    # Comments
    L = [f"# Comments — {rubric.get('assignment', '')}", ""]
    for key in sorted(grades):
        g, r = grades[key], res[key]
        L += [f"## {g.get('label', key)} — {g.get('title', '')}", "",
              f"**Score: {fmt(r['final'])} / {rubric['raw_total']}**", "", g["comment"], ""]
    with open(os.path.join(out, "comments.md"), "w") as f:
        f.write("\n".join(L))

    # Calibration
    keys = sorted(grades)
    L = [f"# Calibration — {rubric.get('assignment', '')}", "",
         f"Mapping: **{rubric.get('mapping', 'linear')}**", "",
         "## Ranking", "", "| Rank | Key | Title | Rubric total | Short of max | Final |", "|---|---|---|---|---|---|"]
    for i, k in enumerate(order, 1):
        L.append(f"| {i} | {k} | {grades[k].get('title', '')} | {fmt(res[k]['raw'])} | "
                 f"{fmt(res[k]['shortfall'])} | {fmt(res[k]['final'])} |")
    L += ["", "## Item × submission matrix", "",
          "| Item | Max | " + " | ".join(keys) + " | Mean |",
          "|---|---|" + "---|" * (len(keys) + 1)]
    for s in rubric["sections"]:
        for it in s["items"]:
            vals = [grades[k]["items"][it["id"]]["score"] for k in keys]
            L.append(f"| {it['id']} | {fmt(it['max'])} | " + " | ".join(fmt(v) for v in vals)
                     + f" | {sum(vals) / len(vals):.2f} |")
        vals = [res[k]["sections"][s["id"]] for k in keys]
        smax = sum(it["max"] for it in s["items"])
        L.append(f"| **{s['id']}** | **{fmt(smax)}** | " + " | ".join(f"**{fmt(v)}**" for v in vals)
                 + f" | **{sum(vals) / len(vals):.2f}** |")
    vals = [res[k]["bonus"] for k in keys]
    L.append(f"| Bonus | {fmt(bmax)} | " + " | ".join(fmt(v) for v in vals) + f" | {sum(vals) / len(vals):.2f} |")
    vals = [res[k]["raw"] for k in keys]
    L.append(f"| **Total** | **{fmt(max_possible(rubric))}** | " + " | ".join(f"**{fmt(v)}**" for v in vals)
             + f" | **{sum(vals) / len(vals):.2f}** |")

    # Rule application: which submissions each rule was applied to (consistency evidence)
    applied = {}
    for k in keys:
        for iid, name, mx, sc, e in lost_items(rubric, grades[k]):
            for rule in str(e.get("rule", "(no rule)")).split("+"):
                applied.setdefault(rule.strip(), []).append(f"{k} ({iid} −{fmt(mx - sc)})")
        for m in grades[k].get("bonus_missed", []):
            applied.setdefault(m.get("rule", "(no rule)"), []).append(f"{k} (bonus {m['section']})")
    L += ["", "## Rule application (every deduction, by rule)", "", "| Rule | Applied to |", "|---|---|"]
    for rule in sorted(applied):
        L.append(f"| {rule} | {'; '.join(applied[rule])} |")

    L += ["", "## Mapping checks", ""]
    flags = []
    for i, a in enumerate(keys):
        for b in keys[i + 1:]:
            dr = abs(res[a]["raw"] - res[b]["raw"])
            df = abs(res[a]["final"] - res[b]["final"])
            if dr < 0.5 and df >= 1:
                flags.append(f"- {a} vs {b}: Δraw {dr:g}, Δfinal {df:g} — review")
            if (res[a]["raw"] - res[b]["raw"]) * (res[a]["final"] - res[b]["final"]) < 0:
                flags.append(f"- {a} vs {b}: final order contradicts raw order — review")
    L += flags if flags else ["- No mapping anomalies."]
    with open(os.path.join(out, "calibration.md"), "w") as f:
        f.write("\n".join(L) + "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rubric", required=True)
    ap.add_argument("--grades", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    rubric = json.load(open(a.rubric))
    grades = json.load(open(a.grades))
    errors = validate(rubric, grades)
    if errors:
        print("VALIDATION FAILED:", *errors, sep="\n  ")
        sys.exit(1)
    res, rmin, rmax = compute(rubric, grades)
    write_outputs(rubric, grades, res, rmin, rmax, a.out)
    lo, hi = rubric["final_range"]
    finals = [r["final"] for r in res.values()]
    assert all(lo <= f <= hi for f in finals), "final outside range"
    for k in sorted(res, key=lambda k: -res[k]["raw"]):
        print(f"{k:28s} total {res[k]['raw']:5.1f}  short {res[k]['shortfall']:4.1f}  final {res[k]['final']:4.1f}")
    print(f"OK: {len(res)} submissions; total range [{rmin:g}, {rmax:g}] -> final [{min(finals):g}, {max(finals):g}]")


if __name__ == "__main__":
    main()
