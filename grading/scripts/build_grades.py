#!/usr/bin/env python3
"""Build grading outputs from a rubric spec and per-submission item scores.

Usage:
    python3 build_grades.py --rubric rubric_items.json --grades grades.json --out OUTDIR

Inputs
------
rubric_items.json
    {"raw_total": 60, "step": 0.5, "bonus_max": 2, "cap_raw": true,   # cap_raw=false: rank on items+bonus
     "final_range": [55, 59], "final_step": 0.5,
     "sections": [{"id": "A", "name": "...", "items": [{"id": "A1", "name": "...", "max": 1}, ...]}, ...]}

grades.json
    {"<key>": {"label": "Group 1", "title": "Qualcomm",
               "items": {"A1": {"score": 1, "note": "why"}, ...},
               "bonus": [{"points": 0.5, "note": "why"}],          # optional
               "strengths": ["..."], "weaknesses": ["..."],          # optional, internal
               "comment": "student-facing message",
               "override": {"final": 58, "reason": "..."}},         # optional
     ...}

Outputs (in OUTDIR)
-------------------
records/<key>.md     detailed per-submission grading record
grades_summary.csv   key, label, title, section subtotals, bonus, raw, final
comments.md          all student-facing comments, ready to paste
calibration.md       item x submission matrix, ranking, mapping checks

Final grade = lo + (hi - lo) * (raw - raw_min) / (raw_max - raw_min), rounded to final_step.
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


def validate(rubric, grades):
    errors = []
    step = rubric.get("step", 0.5)
    ids = [it["id"] for s in rubric["sections"] for it in s["items"]]
    maxes = {it["id"]: it["max"] for s in rubric["sections"] for it in s["items"]}
    if abs(sum(maxes.values()) - rubric["raw_total"]) > 1e-9:
        errors.append(f"rubric items sum to {sum(maxes.values())}, not raw_total {rubric['raw_total']}")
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
        res[key] = {"sections": sec, "base": base, "bonus": bonus, "raw": raw}
    raws = [r["raw"] for r in res.values()]
    rmin, rmax = min(raws), max(raws)
    for key, r in res.items():
        if rmax - rmin < 1e-9:
            mapped = hi
        else:
            mapped = lo + (hi - lo) * (r["raw"] - rmin) / (rmax - rmin)
        r["mapped_exact"] = mapped
        r["final"] = min(max(round_step(mapped, fstep), lo), hi)
        ov = grades[key].get("override")
        if ov:
            r["final_formula"] = r["final"]
            r["final"] = ov["final"]
            r["override_reason"] = ov["reason"]
    return res, rmin, rmax


def write_outputs(rubric, grades, res, rmin, rmax, out):
    os.makedirs(os.path.join(out, "records"), exist_ok=True)
    lo, hi = rubric["final_range"]
    order = sorted(grades, key=lambda k: (-res[k]["raw"], k))

    # Per-submission records
    for key in grades:
        g, r = grades[key], res[key]
        L = [f"# Grading Record — {g.get('label', key)}: {g.get('title', '')}", ""]
        L += [f"- **Raw score:** {fmt(r['raw'])} "
              f"(items {fmt(r['base'])} / {rubric['raw_total']} + bonus {fmt(r['bonus'])} / {fmt(rubric.get('bonus_max', 0))})",
              f"- **Final grade:** **{fmt(r['final'])} / {rubric['raw_total']}** "
              f"(mapped {r['mapped_exact']:.2f} from raw range [{fmt(rmin)}, {fmt(rmax)}] → [{lo}, {hi}])"]
        if "override_reason" in r:
            L.append(f"- **Override:** formula gave {fmt(r['final_formula'])}; set to {fmt(r['final'])} — {r['override_reason']}")
        L.append(f"- **Rank (by raw):** {order.index(key) + 1} of {len(order)}")
        L += ["", "## Item scores", "", "| Item | Criterion | Max | Score | Rationale / evidence |",
              "|---|---|---|---|---|"]
        for s in rubric["sections"]:
            for it in s["items"]:
                e = g["items"][it["id"]]
                note = e["note"].replace("|", "/").replace("\n", " ")
                L.append(f"| {it['id']} | {it['name']} | {fmt(it['max'])} | {fmt(e['score'])} | {note} |")
            smax = sum(it["max"] for it in s["items"])
            L.append(f"| **{s['id']}** | **{s['name']} subtotal** | **{fmt(smax)}** | **{fmt(r['sections'][s['id']])}** | |")
        L += ["", "## Bonus (combined time-series × cross-sectional)", ""]
        if g.get("bonus"):
            L += [f"- +{fmt(b['points'])}: {b['note']}" for b in g["bonus"]]
        else:
            L.append("- None awarded.")
        if g.get("strengths") or g.get("weaknesses"):
            L += ["", "## TA notes (internal)", ""]
            if g.get("strengths"):
                L += ["**Strengths**", ""] + [f"- {x}" for x in g["strengths"]] + [""]
            if g.get("weaknesses"):
                L += ["**Areas for improvement**", ""] + [f"- {x}" for x in g["weaknesses"]]
        L += ["", "## Comment to students", "", g["comment"], ""]
        with open(os.path.join(out, "records", f"{key}.md"), "w") as f:
            f.write("\n".join(L))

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
         "## Ranking", "", "| Rank | Key | Title | Raw | Mapped | Final |", "|---|---|---|---|---|---|"]
    for i, k in enumerate(order, 1):
        L.append(f"| {i} | {k} | {grades[k].get('title', '')} | {fmt(res[k]['raw'])} | "
                 f"{res[k]['mapped_exact']:.2f} | {fmt(res[k]['final'])} |")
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
    L.append(f"| Bonus | {fmt(rubric.get('bonus_max', 0))} | " + " | ".join(fmt(v) for v in vals) + f" | {sum(vals) / len(vals):.2f} |")
    vals = [res[k]["raw"] for k in keys]
    raw_max = rubric["raw_total"] + (0 if rubric.get("cap_raw", True) else rubric.get("bonus_max", 0))
    L.append(f"| **Raw** | **{fmt(raw_max)}** | " + " | ".join(f"**{fmt(v)}**" for v in vals)
             + f" | **{sum(vals) / len(vals):.2f}** |")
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
        print(f"{k:28s} raw {res[k]['raw']:5.1f}  mapped {res[k]['mapped_exact']:5.2f}  final {res[k]['final']:4.1f}")
    print(f"OK: {len(res)} submissions; raw range [{rmin:g}, {rmax:g}] -> final [{min(finals):g}, {max(finals):g}]")


if __name__ == "__main__":
    main()
