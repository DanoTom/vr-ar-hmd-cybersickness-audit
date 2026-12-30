#!/usr/bin/env python3
"""Aplica audit/v1_1_corrections.csv a los datos de la versión 1.0. Sin LLM ni red.

Cada fila dice qué celda cambia, el valor de la 1.0, el de la 1.1, la frase del artículo y en qué
se apoya: `author_review` (respuesta de IA revisada por el autor) o `ai_rereading` (segunda lectura
de IA, sin revisión de una persona). `doubtful = 1` marca los casos dudosos, que el script 05
vuelve a contar al revés en el análisis de sensibilidad.

Se puede correr más de una vez: si la celda ya tiene el valor nuevo, no hace nada. Si tiene un
tercer valor, se detiene sin escribir. Las extracciones originales (data/extracted/) no se tocan.
Después recalcula rci_pct y marca human_audit_status en los 53 estudios de la muestra.
"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDIES = ROOT / "data/studies_audit.csv"
ARMS = ROOT / "data/study_arms_outcomes.csv"
REP = ["rep_execution_mode", "rep_display_mode_vr_mr", "rep_refresh_configured", "rep_render_fps_or_reprojection",
       "rep_ipd_handling", "rep_optics_eye_relief_fov", "rep_ergonomics_accessories_weight"]


def read(path):
    with open(path, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def write(path, rows):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def rci(study):
    values = [study[c] for c in REP if study[c] != "NA"]
    return str(round(100 * values.count("1") / len(values), 2))


def apply(studies, arms, corrections):
    by_id = {s["study_id"]: s for s in studies}
    removed = {c["study_id"] for c in corrections if c["field"] == "included"}
    changed = 0
    for c in corrections:
        sid, field = c["study_id"], c["field"]
        if sid in removed:
            continue
        if c["table"] == "studies":
            targets = [by_id[sid]]
        else:
            keys = [k for k in ("arm_id", "instrument", "score_timing") if c[k] != "*"]
            targets = [a for a in arms if a["study_id"] == sid and all(a[k] == c[k] for k in keys)]
            if field == "scale_formula_enum":  # solo las filas que seguían ambiguas
                targets = [a for a in targets if a[field] in (c["old_value"], c["new_value"])]
        if not targets:
            sys.exit(f"Sin filas para {sid}.{field}")
        for row in targets:
            if row[field] == c["new_value"]:
                continue
            if row[field] != c["old_value"]:
                sys.exit(f"{sid}.{field}: se esperaba {c['old_value']!r} y hay {row[field]!r}")
            row[field] = c["new_value"]
            changed += 1
        if field.startswith("rep_"):
            quotes = json.loads(by_id[sid]["quote_reporting_evidence"])
            quotes.pop(field, None)
            if c["new_value"] == "1":
                quotes[field] = c["evidence_quote"]
            by_id[sid]["quote_reporting_evidence"] = json.dumps(quotes, ensure_ascii=False, sort_keys=True)
    studies = [s for s in studies if s["study_id"] not in removed]
    arms = [a for a in arms if a["study_id"] not in removed]
    for s in studies:
        s["rci_pct"] = rci(s)
    return studies, arms, changed


def main():
    corrections = read(ROOT / "audit/v1_1_corrections.csv")
    before = read(STUDIES)
    studies, arms, changed = apply(before, read(ARMS), corrections)
    sample = {r["study_id"] for r in read(ROOT / "audit/human_audit_sample_20pct.csv")}
    touched = {c["study_id"] for c in corrections if c["basis"] == "author_review"}
    for s in studies:
        if s["study_id"] in sample:
            s["human_audit_status"] = "author_review_corrected" if s["study_id"] in touched else "author_review_match"
    write(STUDIES, studies)
    write(ARMS, arms)
    print(f"{len(corrections)} correcciones, {changed} celdas cambiadas; {len(studies)} estudios, {len(arms)} filas")


if __name__ == "__main__":
    main()
