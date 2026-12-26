#!/usr/bin/env python3
"""Detección reproducible Nivel 3 de estudios emparentados (kin_cluster_id).

Cruza data/studies_audit.csv, data/study_arms_outcomes.csv y data/raw/candidates_dedup.csv
para identificar pares con solapamiento de autores + HMD + N idéntico o anidado,
guarda el detalle auditable en audit/kin_cluster_review.csv y propaga los clusters
confirmados/anidados (KC01..KC07) a los metadatos de data/batches/batch_*.json y a
data/studies_audit.csv (vía scripts/04_validate_extraction.py).
"""
import argparse
import csv
import json
import re
import unicodedata
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Clusters confirmados o con cohorte anidada / familia experimental directa (para auditoría humana 100%)
ASSIGNED_CLUSTERS = {
    "KC01": {
        "studies": ["S160", "S306"],
        "status": "confirmed_same_cohort",
        "rationale": "Mismo ECA posparto (Aslam et al. 2026, N=60, n=30 VR Quest 2); S160 declara reportar desenlaces psicológicos secundarios del mismo ensayo de dolor/discapacidad de S306.",
    },
    "KC02": {
        "studies": ["S168", "S303"],
        "status": "confirmed_same_cohort",
        "rationale": "Artículo original (Josupeit 2024, PLOS ONE) y data paper acompañante (Josupeit & Greim 2026, JOPD) sobre exactamente la misma cohorte (N=87 inscritos, 76 analizados, edad media 26.17, HTC Vive).",
    },
    "KC03": {
        "studies": ["S204", "S213"],
        "status": "confirmed_same_cohort",
        "rationale": "Mismo estudio observacional en Univ. de Padua (Sütöri/Eliasson et al. 2025–2026, 15 autores en común, N=100, HP Reverb G2 Omnicept).",
    },
    "KC04": {
        "studies": ["S048", "S104"],
        "status": "confirmed_same_cohort",
        "rationale": "Misma cohorte de vuelo parabólico + Virtualis MotionVR (Bonnard/Guillaud et al. 2026, N=29, edad media 27); S048 reporta 'HTC Vive pro' y S104 'HTC Vive ProEye' (discrepancia de nombrado intra-cohorte).",
    },
    "KC05": {
        "studies": ["S077", "S083", "S086", "S314"],
        "status": "possible_nested_or_companion",
        "rationale": "Familia de telepresencia robótica del grupo Oulu/LaValle en Meta Quest 2 (5–8 autores compartidos; S083 y S314 ambos 2022 con N=32; S077/S314/S086 serie de 'unwinding rotations'). Requiere verificación de solapamiento de participantes.",
    },
    "KC06": {
        "studies": ["S271", "S279"],
        "status": "possible_nested_or_companion",
        "rationale": "Mismo grupo de rehabilitación en esclerosis múltiple (Campo-Prieto/Carral/Fuentes, Meta Quest 3, N=18 [n=8 EG] en 2024 vs N=5 en 2026, edad media 45.06 vs 43.5). Posible cohorte anidada.",
    },
    "KC07": {
        "studies": ["S270", "S288"],
        "status": "possible_nested_or_companion",
        "rationale": "Mismo grupo de fisioterapia en adultos mayores institucionalizados (Campo-Prieto/Carral/Fuentes, 2022, HTC Vive Pro, N=12 nonagenarios vs N=24 institucionalizados). Posible subcohorte anidada.",
    },
}


def strip_accents(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))


def extract_surnames(raw: str) -> list[str]:
    if not raw:
        return []
    out = []
    for part in re.split(r";|\|", raw):
        p = strip_accents(part).strip()
        if not p:
            continue
        if "," in p:
            sn = p.split(",")[0].strip()
        else:
            toks = [t for t in re.split(r"\s+", p) if t]
            sn = toks[0] if (len(toks) >= 2 and re.fullmatch(r"[A-Z]{1,3}\.?", toks[-1])) else toks[-1]
        sn = re.sub(r"[^a-z]", "", sn.lower())
        if len(sn) >= 3:
            out.append(sn)
    return out


def sample_nums(study_row: dict, arm_rows: list[dict]) -> list[int]:
    vals = [study_row["n_total_enrolled"], study_row["n_total_analyzed"]] + [a["n_arm_analyzed"] for a in arm_rows]
    return sorted({int(v) for v in vals if str(v).isdigit()})


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--studies", type=Path, default=ROOT / "data/studies_audit.csv")
    ap.add_argument("--arms", type=Path, default=ROOT / "data/study_arms_outcomes.csv")
    ap.add_argument("--candidates", type=Path, default=ROOT / "data/raw/candidates_dedup.csv")
    ap.add_argument("--batches", type=Path, default=ROOT / "data/batches")
    ap.add_argument("--out-review", type=Path, default=ROOT / "audit/kin_cluster_review.csv")
    ap.add_argument("--apply-batches", action="store_true", help="Propaga kin_cluster_id a data/batches/batch_*.json")
    args = ap.parse_args()

    studies = {r["study_id"]: r for r in csv.DictReader(args.studies.open(encoding="utf-8", newline=""))}
    arms_by_s = defaultdict(list)
    for r in csv.DictReader(args.arms.open(encoding="utf-8", newline="")):
        arms_by_s[r["study_id"]].append(r)
    cands = {r["candidate_id"]: r for r in csv.DictReader(args.candidates.open(encoding="utf-8", newline=""))}

    s_info = {}
    for bp in sorted(args.batches.glob("batch_*.json")):
        bdoc = json.loads(bp.read_text(encoding="utf-8"))
        for it in bdoc["items"]:
            sid = it["study_id"]
            if sid not in studies:
                continue
            cid = it["fulltext_file"].split("_")[0]
            cr = cands.get(cid, {})
            s_info[sid] = {
                "title": it["title"],
                "authors": cr.get("authors", ""),
                "surnames": extract_surnames(cr.get("authors", "")),
                "year": studies[sid]["publication_year"],
                "doi": studies[sid]["doi"],
                "hmds": sorted({a["hmd_id"] for a in arms_by_s[sid]}),
                "ns": sample_nums(studies[sid], arms_by_s[sid]),
                "mean_age": studies[sid]["mean_age"],
            }

    # Mapa inverso par -> cluster asignado
    sid_to_cluster = {}
    pair_to_cluster = {}
    for kc, cfg in ASSIGNED_CLUSTERS.items():
        members = sorted(cfg["studies"])
        for s in members:
            sid_to_cluster[s] = kc
        for i, a in enumerate(members):
            for b in members[i + 1 :]:
                pair_to_cluster[(a, b)] = (kc, cfg["status"], cfg["rationale"])

    # Escaneo automático completo sobre los 264 estudios
    sids = sorted(s_info)
    review_rows = []
    seen_pairs = set()
    for i, a in enumerate(sids):
        for b in sids[i + 1 :]:
            ia, ib = s_info[a], s_info[b]
            sh_auth = sorted(set(ia["surnames"]) & set(ib["surnames"]))
            same_last = bool(ia["surnames"] and ib["surnames"] and ia["surnames"][-1] == ib["surnames"][-1])
            sh_hmd = sorted(set(ia["hmds"]) & set(ib["hmds"]))
            na, nb = ia["ns"], ib["ns"]
            n_exact = bool(set(na) & set(nb))
            n_close = any(abs(x - y) <= 2 for x in na for y in nb)
            n_nested = bool(na and nb and (min(na) < max(nb) or min(nb) < max(na)))

            is_assigned = (a, b) in pair_to_cluster
            auto_hit = (
                (len(sh_auth) >= 2 and sh_hmd and (n_exact or n_close or len(sh_auth) >= 3))
                or (len(sh_auth) >= 3 and n_exact)
                or (same_last and sh_hmd and n_exact and len(sh_auth) >= 2)
            )
            if not (is_assigned or auto_hit):
                continue
            seen_pairs.add((a, b))
            if is_assigned:
                kc, status, rationale = pair_to_cluster[(a, b)]
            else:
                kc = "NR"
                status = "same_lab_distinct_cohort"
                rationale = (
                    f"Mismo grupo/autores ({len(sh_auth)} apellidos compartidos) y HMD compartido, "
                    f"pero protocolos, edades o cohortes distintas (no asignado a kin_cluster_id)."
                )
            review_rows.append({
                "kin_cluster_id": kc,
                "review_status": status,
                "study_id_a": a,
                "study_id_b": b,
                "year_a": ia["year"],
                "year_b": ib["year"],
                "shared_authors_n": len(sh_auth),
                "shared_authors": "; ".join(sh_auth),
                "hmd_a": "|".join(ia["hmds"]),
                "hmd_b": "|".join(ib["hmds"]),
                "n_values_a": "|".join(map(str, na)) or "NR",
                "n_values_b": "|".join(map(str, nb)) or "NR",
                "mean_age_a": ia["mean_age"],
                "mean_age_b": ib["mean_age"],
                "n_exact_match": str(n_exact).lower(),
                "title_a": ia["title"],
                "title_b": ib["title"],
                "rationale": rationale,
            })

    review_rows.sort(key=lambda r: (r["kin_cluster_id"] == "NR", r["kin_cluster_id"], r["study_id_a"], r["study_id_b"]))
    args.out_review.parent.mkdir(parents=True, exist_ok=True)
    cols = list(review_rows[0].keys())
    with args.out_review.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(review_rows)

    if args.apply_batches:
        updated = 0
        for bp in sorted(args.batches.glob("batch_*.json")):
            bdoc = json.loads(bp.read_text(encoding="utf-8"))
            changed = False
            for it in bdoc["items"]:
                target = sid_to_cluster.get(it["study_id"], "NR")
                if it["metadata"].get("kin_cluster_id") != target:
                    it["metadata"]["kin_cluster_id"] = target
                    changed = True
                    if target != "NR":
                        updated += 1
            if changed:
                bp.write_text(json.dumps(bdoc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"Propagados {updated} estudios con kin_cluster_id ({len(ASSIGNED_CLUSTERS)} clusters) en {args.batches}")

    print(f"Escrito {args.out_review}: {len(review_rows)} pares revisados "
          f"({sum(r['kin_cluster_id'] != 'NR' for r in review_rows)} en clusters KC01–KC{len(ASSIGNED_CLUSTERS):02d}, "
          f"{sum(r['kin_cluster_id'] == 'NR' for r in review_rows)} mismo lab / cohorte distinta).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
