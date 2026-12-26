#!/usr/bin/env python3
"""Etapa 4A / §6.2: Exporta la muestra aleatoria pura del 20% para auditoría humana
(audit/human_audit_sample_20pct.csv, seed=42) y calcula concordancia inter-evaluador:
  - Variables categóricas/ternarias: acuerdo observado, kappa de Cohen y AC1 de Gwet.
  - Variables numéricas: ICC(2,1) (acuerdo absoluto, 2 vías aleatorias) y exactitud ±0.01.
  - Evalúa automáticamente el umbral Stop/Go de PROTOCOL.md §6.2 (kappa o AC1 >= 0.80; exactitud >= 95%).

Uso:
  python3 scripts/06_compute_interrater.py --export-sample
  python3 scripts/06_compute_interrater.py --evaluate audit/human_audit_sample_20pct.csv
  python3 scripts/06_compute_interrater.py --self-test
"""
import argparse
import csv
import json
import math
import random
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent

CAT_FIELDS = [
    ("design_type", "human_design_type"),
    ("experimental_intent", "human_experimental_intent"),
    ("rep_execution_mode", "human_rep_execution_mode"),
    ("rep_display_mode_vr_mr", "human_rep_display_mode_vr_mr"),
    ("rep_refresh_configured", "human_rep_refresh_configured"),
    ("rep_render_fps_or_reprojection", "human_rep_render_fps_or_reprojection"),
    ("rep_ipd_handling", "human_rep_ipd_handling"),
    ("rep_optics_eye_relief_fov", "human_rep_optics_eye_relief_fov"),
    ("rep_ergonomics_accessories_weight", "human_rep_ergonomics_accessories_weight"),
    ("rep_mtp_latency_measured", "human_rep_mtp_latency_measured"),
    ("primary_hmd_id", "human_primary_hmd_id"),
    ("primary_scale_formula", "human_primary_scale_formula"),
]

NUM_FIELDS = [
    ("n_total_analyzed", "human_n_total_analyzed"),
    ("primary_score_value", "human_primary_score_value"),
]


def cohen_kappa(a: list[str], b: list[str]) -> tuple[float, float]:
    """Devuelve (acuerdo_observado, kappa_de_Cohen)."""
    n = len(a)
    if n == 0:
        return float("nan"), float("nan")
    po = sum(x == y for x, y in zip(a, b)) / n
    cats = sorted(set(a) | set(b))
    ca, cb = Counter(a), Counter(b)
    pe = sum((ca[k] / n) * (cb[k] / n) for k in cats)
    if abs(1.0 - pe) < 1e-12:
        return po, 1.0 if abs(po - 1.0) < 1e-12 else 0.0
    return po, (po - pe) / (1.0 - pe)


def gwet_ac1(a: list[str], b: list[str]) -> float:
    """AC1 de Gwet (robusto ante prevalencia extrema / paradoja de kappa)."""
    n = len(a)
    if n == 0:
        return float("nan")
    po = sum(x == y for x, y in zip(a, b)) / n
    cats = sorted(set(a) | set(b))
    q = len(cats)
    if q <= 1:
        return 1.0 if abs(po - 1.0) < 1e-12 else 0.0
    ca, cb = Counter(a), Counter(b)
    pi = [(ca[k] + cb[k]) / (2.0 * n) for k in cats]
    pe = sum(p * (1.0 - p) for p in pi) / (q - 1)
    if abs(1.0 - pe) < 1e-12:
        return 1.0 if abs(po - 1.0) < 1e-12 else 0.0
    return (po - pe) / (1.0 - pe)


def icc_2_1(x: list[float], y: list[float]) -> float:
    """ICC(2,1) de Shrout & Fleiss (1979): dos vías aleatorias, medida única, acuerdo absoluto."""
    n = len(x)
    if n < 2:
        return float("nan")
    M = np.column_stack([np.asarray(x, dtype=float), np.asarray(y, dtype=float)])
    k = 2
    grand = M.mean()
    row_means = M.mean(axis=1, keepdims=True)
    col_means = M.mean(axis=0, keepdims=True)
    msr = k * np.sum((row_means - grand) ** 2) / (n - 1)
    msc = n * np.sum((col_means - grand) ** 2) / (k - 1)
    mse = np.sum((M - row_means - col_means + grand) ** 2) / ((n - 1) * (k - 1))
    denom = msr + (k - 1) * mse + k * (msc - mse) / n
    if abs(denom) < 1e-12:
        return 1.0 if np.allclose(x, y) else 0.0
    return float((msr - mse) / denom)


def export_sample(studies_path: Path, arms_path: Path, batches_dir: Path, out_path: Path, frac: float, seed: int) -> int:
    studies = list(csv.DictReader(studies_path.open(encoding="utf-8", newline="")))
    arms_by_s = defaultdict(list)
    for r in csv.DictReader(arms_path.open(encoding="utf-8", newline="")):
        arms_by_s[r["study_id"]].append(r)

    titles = {}
    if batches_dir.exists():
        for bp in sorted(batches_dir.glob("batch_*.json")):
            for it in json.loads(bp.read_text(encoding="utf-8"))["items"]:
                titles[it["study_id"]] = it["title"]

    rng = random.Random(seed)
    k = max(1, round(len(studies) * frac))
    sampled = sorted(rng.sample(studies, k), key=lambda r: r["study_id"])

    rows = []
    for st in sampled:
        sid = st["study_id"]
        s_arms = arms_by_s[sid]
        # Elegir brazo primario (priorizando post_absolute con puntaje numérico)
        scored = [a for a in s_arms if a["score_mean"] != "NR" or a["score_median"] != "NR"]
        primary = next((a for a in scored if a["score_timing"] == "post_absolute"), scored[0] if scored else s_arms[0])
        p_val = primary["score_mean"] if primary["score_mean"] != "NR" else (primary["score_median"] if primary["score_median"] != "NR" else "NR")
        p_stat = "mean" if primary["score_mean"] != "NR" else ("median" if primary["score_median"] != "NR" else "NR")

        row = {
            "study_id": sid,
            "doi": st["doi"],
            "arxiv_id": st["arxiv_id"],
            "publication_year": st["publication_year"],
            "venue_type": st["venue_type"],
            "fulltext_url": st["fulltext_url"],
            "title": titles.get(sid, ""),
            "kin_cluster_id": st["kin_cluster_id"],
            "existing_audit_flag": st["human_audit_sample"],
            "n_total_enrolled": st["n_total_enrolled"],
            "n_total_analyzed": st["n_total_analyzed"],
            "design_type": st["design_type"],
            "experimental_intent": st["experimental_intent"],
            "rep_execution_mode": st["rep_execution_mode"],
            "rep_display_mode_vr_mr": st["rep_display_mode_vr_mr"],
            "rep_refresh_configured": st["rep_refresh_configured"],
            "rep_render_fps_or_reprojection": st["rep_render_fps_or_reprojection"],
            "rep_ipd_handling": st["rep_ipd_handling"],
            "rep_optics_eye_relief_fov": st["rep_optics_eye_relief_fov"],
            "rep_ergonomics_accessories_weight": st["rep_ergonomics_accessories_weight"],
            "rep_mtp_latency_measured": st["rep_mtp_latency_measured"],
            "rci_pct": st["rci_pct"],
            "quote_reporting_evidence": st["quote_reporting_evidence"],
            "n_arm_rows": len(s_arms),
            "all_hmd_ids": "|".join(sorted({a["hmd_id"] for a in s_arms})),
            "primary_arm_id": primary["arm_id"],
            "primary_hmd_id": primary["hmd_id"],
            "primary_instrument": primary["instrument"],
            "primary_scale_formula": primary["scale_formula_enum"],
            "primary_score_timing": primary["score_timing"],
            "primary_score_stat": p_stat,
            "primary_score_value": p_val,
            "primary_quote_hardware": primary["quote_hardware"],
            "primary_quote_outcome": primary["quote_outcome"],
        }
        for _, hcol in CAT_FIELDS + NUM_FIELDS:
            row[hcol] = ""
        row["human_audit_status"] = ""
        row["human_notes"] = ""
        rows.append(row)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"Exportada muestra aleatoria pura 20% (seed={seed}): {len(rows)}/{len(studies)} estudios ({100*len(rows)/len(studies):.1f}%) -> {out_path}")
    return 0


def evaluate_audit(csv_path: Path, out_json: Path | None) -> int:
    rows = list(csv.DictReader(csv_path.open(encoding="utf-8", newline="")))
    report = {"file": str(csv_path), "n_rows_total": len(rows), "categorical": {}, "numeric": {}, "stop_go_pass": True}

    print(f"=== Evaluación Inter-Evaluador ({csv_path.name}, N={len(rows)}) ===")
    print("\n[Categóricas / Ternarias — Umbral Stop/Go: kappa >= 0.80 o AC1 >= 0.80]")
    for acol, hcol in CAT_FIELDS:
        pairs = [(r[acol].strip(), r[hcol].strip()) for r in rows if r.get(hcol, "").strip() != ""]
        if not pairs:
            continue
        a, b = [p[0] for p in pairs], [p[1] for p in pairs]
        po, kap = cohen_kappa(a, b)
        ac1 = gwet_ac1(a, b)
        passed = (kap >= 0.80) or (ac1 >= 0.80)
        report["stop_go_pass"] &= passed
        report["categorical"][acol] = {
            "n_rated": len(pairs), "agreement_pct": round(100 * po, 2),
            "cohen_kappa": round(kap, 4), "gwet_ac1": round(ac1, 4), "pass": passed,
        }
        print(f"  {acol:35s} n={len(pairs):2d} | Po={100*po:5.1f}% | kappa={kap:6.3f} | AC1={ac1:6.3f} | {'PASS' if passed else 'AUDIT_100%'}")

    print("\n[Numéricas — Umbral Stop/Go: exactitud ±0.01 >= 95%]")
    for acol, hcol in NUM_FIELDS:
        pairs = []
        exact_nr = 0
        total_rated = 0
        for r in rows:
            hv = r.get(hcol, "").strip()
            if hv == "":
                continue
            total_rated += 1
            av = r[acol].strip()
            if av == "NR" and hv == "NR":
                exact_nr += 1
            else:
                try:
                    pairs.append((float(av), float(hv)))
                except ValueError:
                    pass
        if total_rated == 0:
            continue
        xs, ys = [p[0] for p in pairs], [p[1] for p in pairs]
        within_tol = sum(abs(x - y) <= 0.01 + 1e-9 for x, y in pairs) + exact_nr
        acc = 100.0 * within_tol / total_rated
        icc = icc_2_1(xs, ys) if len(pairs) >= 2 else float("nan")
        passed = acc >= 95.0
        report["stop_go_pass"] &= passed
        report["numeric"][acol] = {
            "n_rated": total_rated, "n_numeric_pairs": len(pairs),
            "icc_2_1": None if math.isnan(icc) else round(icc, 4),
            "accuracy_pm_0_01_pct": round(acc, 2), "pass": passed,
        }
        icc_str = f"{icc:.3f}" if not math.isnan(icc) else "NA"
        print(f"  {acol:35s} n={total_rated:2d} (num={len(pairs):2d}) | ICC(2,1)={icc_str:>6s} | acc(±0.01)={acc:5.1f}% | {'PASS' if passed else 'AUDIT_100%'}")

    # Sin planilla completa no hay veredicto: una celda vacía no cuenta como acuerdo.
    missing = {h: n for _, h in CAT_FIELDS + NUM_FIELDS
               if (n := sum(r.get(h, "").strip() == "" for r in rows)) or not rows}
    report["missing_human_ratings"] = missing
    if missing:
        report["stop_go_pass"] = False

    if out_json:
        out_json.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"\nReporte guardado en {out_json}")
    if missing:
        print(f"\nVEREDICTO STOP/GO: INCOMPLETO ({sum(missing.values())} celdas human_* vacías en {len(missing)} columnas; sin veredicto)")
        return 2
    print(f"\nVEREDICTO STOP/GO: {'GO (PASS)' if report['stop_go_pass'] else 'STOP (AUDITAR COLUMNAS FALLIDAS AL 100%)'}")
    return 0 if report["stop_go_pass"] else 1


def self_test() -> int:
    # Caso extremo de alta prevalencia (paradoja de kappa): 48 '0'-'0', 1 '0'-'1', 1 '1'-'0'
    a = ["0"] * 49 + ["1"]
    b = ["0"] * 48 + ["1", "0"]
    po, kap = cohen_kappa(a, b)
    ac1 = gwet_ac1(a, b)
    assert abs(po - 0.96) < 1e-6, f"po={po}"
    assert kap < 0.0 and ac1 > 0.95, f"Expected kappa paradox resolved by AC1: kappa={kap}, ac1={ac1}"

    # ICC(2,1) con concordancia perfecta y casi perfecta
    x = [10.0, 20.5, 31.2, 45.0, 60.1]
    y = [10.0, 20.5, 31.2, 45.0, 60.1]
    assert abs(icc_2_1(x, y) - 1.0) < 1e-9
    y2 = [10.01, 20.49, 31.21, 45.0, 60.1]
    assert icc_2_1(x, y2) > 0.9999
    print(f"Self-test OK: Po={po:.2f}, kappa={kap:.3f}, AC1={ac1:.3f} (paradoja verificada), ICC={icc_2_1(x, y2):.6f}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--export-sample", action="store_true", help="Genera audit/human_audit_sample_20pct.csv (seed=42)")
    ap.add_argument("--evaluate", type=Path, help="Evalúa el CSV completado por el auditor humano")
    ap.add_argument("--out-report", type=Path, help="Ruta JSON opcional para guardar el reporte de concordancia")
    ap.add_argument("--studies", type=Path, default=ROOT / "data/studies_audit.csv")
    ap.add_argument("--arms", type=Path, default=ROOT / "data/study_arms_outcomes.csv")
    ap.add_argument("--batches", type=Path, default=ROOT / "data/batches")
    ap.add_argument("--out-sample", type=Path, default=ROOT / "audit/human_audit_sample_20pct.csv")
    ap.add_argument("--frac", type=float, default=0.20)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--self-test", action="store_true", help="Verifica fórmulas de kappa, AC1 e ICC(2,1)")
    args = ap.parse_args()

    if args.self_test:
        return self_test()
    if args.export_sample:
        return export_sample(args.studies, args.arms, args.batches, args.out_sample, args.frac, args.seed)
    if args.evaluate:
        return evaluate_audit(args.evaluate, args.out_report)
    ap.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
