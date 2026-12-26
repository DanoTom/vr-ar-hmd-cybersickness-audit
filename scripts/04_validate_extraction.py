#!/usr/bin/env python3
"""Valida las extracciones y compila data/studies_audit.csv y data/study_arms_outcomes.csv. Sin LLM ni red.

Entrada: data/extractions/*.json, con
  {"batch_id": "batch_01", "extraction_model": "...", "prompt_hash": "<sha256>", "results": [<objeto por estudio>]}

Tres salidas posibles por hallazgo:
  error       el estudio se rechaza entero y no llega a ningún CSV (esquema, citas, claves foráneas).
  quarantine  la fila del brazo es matemáticamente imposible (MR-04): queda en el reporte, no en el CSV.
              El estudio sí entra a studies_audit.csv, marcado targeted_outlier.
  warning     se compila y se informa. Los de TARGETED marcan targeted_outlier.
Código de salida: 0 sin rechazos ni cuarentena, 1 si los hay.
"""
import argparse
import csv
import hashlib
import json
import math
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent.parent
REP = ["rep_execution_mode", "rep_display_mode_vr_mr", "rep_refresh_configured", "rep_render_fps_or_reprojection",
       "rep_ipd_handling", "rep_optics_eye_relief_fov", "rep_ergonomics_accessories_weight"]
# MR-04: cotas cerradas por fórmula para puntajes absolutos. None = sin cota cerrada en el protocolo.
BOUNDS = {
    "SSQ_kennedy_weighted_0_235.62": (0, 235.62), "SSQ_raw_sum_0_48": (0, 48), "SSQ_item_mean_0_3": (0, 3),
    "SSQ_subscale_sum_misweighted_0_651.84": (0, 651.84), "SSQ_subscale_mean_0_217.28": (0, 217.28),
    "SSQ_likert_1_4_variant": (1, 64),  # media por ítem 1-4 o suma 16-64: cota laxa que cubre ambas
    "SSQ_unspecified_ambiguous": (0, 651.84),
    "VRSQ_kim_0_100": (0, 100), "VRSQ_raw_0_27": (0, 27), "FMS_0_20": (0, 20), "FMS_0_10": (0, 10),
    "CSQ_VR_6_42": (6, 42), "MISC_0_10": (0, 10), "MSAQ_other": None, "other_documented": None,
}
TARGETED = {"SSQ_AMBIGUOUS", "REP_ZERO_OUTSIDE_SNIPPET", "MODE_VS_ARCHITECTURE"}
EPS = 1e-6
is_num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)


def norm(text):
    text = unicodedata.normalize("NFKC", text).translate(str.maketrans("‐‑‒–—−“”‘’", "------\"\"''"))
    return re.sub(r"\s+", " ", text).strip().lower()


def numbers(text):
    return [abs(float(t)) for t in re.findall(r"\d*\.?\d+", norm(text).replace(",", "."))]


def applicability(hmds):
    """Un indicador es NA solo si no aplica a NINGÚN visor del estudio. Especificación NR = se asume aplicable."""
    na = {
        "rep_execution_mode": all(h["architecture"] != "hybrid_standalone_pcvr" for h in hmds),
        "rep_display_mode_vr_mr": all(h["passthrough_type"] == "none" for h in hmds),
        "rep_refresh_configured": all(h["is_refresh_configurable"] == "false" for h in hmds),
        "rep_ipd_handling": all(h["ipd_mechanism"] == "fixed" for h in hmds),
    }
    return {k: na.get(k, False) for k in REP}


def rci(study):
    applicable = [study[k] for k in REP if study[k] != "NA"]
    return round(100 * sum(v == 1 for v in applicable) / len(applicable), 2)


def check_bounds(arm):
    """MR-04. Devuelve los motivos por los que la fila es matemáticamente imposible."""
    bounds = BOUNDS[arm["scale_formula_enum"]]
    if bounds is None:
        return []
    lo, hi = bounds
    if arm["score_timing"] == "delta_post_minus_pre":
        lo, hi = lo - hi, hi - lo
    out = []
    for key in ("score_mean", "score_median"):
        v = arm[key]
        if is_num(v) and not lo - EPS <= v <= hi + EPS:
            hint = " (compatible con suma de subescalas ponderadas, 0-651.84)" if arm["scale_formula_enum"].startswith("SSQ_kennedy") and hi < v <= 651.84 else ""
            out.append(f"{key}={v} fuera de [{lo:g}, {hi:g}]{hint}")
    n = arm["n_arm_analyzed"]
    if is_num(arm["score_sd"]) and is_num(n) and n > 1:
        limit = (hi - lo) / 2 * math.sqrt(n / (n - 1))  # Popoviciu, SD muestral
        if arm["score_sd"] > limit + EPS:
            out.append(f"score_sd={arm['score_sd']} supera el máximo posible {limit:.2f} para n={n}")
    if is_num(arm["score_iqr"]) and arm["score_iqr"] > hi - lo + EPS:
        out.append(f"score_iqr={arm['score_iqr']} supera el rango de la escala")
    return out


def check_study(res, item, specs):
    """Reglas que el JSON Schema no puede expresar. Devuelve (hallazgos, filas de brazo listas, motivos de cuarentena)."""
    found, rows, held = [], [], []
    say = lambda sev, code, msg: found.append({"severity": sev, "code": code, "detail": msg})
    study, source = res["study"], norm(item["snippet"])
    quotes = study["quote_reporting_evidence"]

    for key in REP + ["rep_mtp_latency_measured"]:
        flag = study[key] in (1, True)
        if flag and key not in quotes:
            say("error", "REP_WITHOUT_QUOTE", key)
        if not flag and key in quotes:
            say("error", "QUOTE_WITHOUT_REP", key)
    for key, q in quotes.items():
        if norm(q) not in source:
            say("error", "QUOTE_NOT_FOUND", f"{key}: {q[:80]}")

    hmds, seen = [], set()
    for a in res["arms"]:
        tag = f"{a['arm_id']}/{a['instrument']}/{a['score_timing']}"
        if tag in seen:
            say("error", "DUPLICATE_ARM_ROW", tag)
        seen.add(tag)
        hmd = specs.get(a["hmd_id"])
        if hmd is None:
            say("error", "HMD_NOT_IN_DATASET_A", f"{tag}: '{a['hmd_model_reported']}' -> {a['hmd_id']}")
        else:
            hmds.append(hmd)
        for key in ("quote_hardware", "quote_outcome"):
            if norm(a[key]) not in source:
                say("error", "QUOTE_NOT_FOUND", f"{tag} {key}: {a[key][:80]}")
        if norm(a["hmd_model_reported"]) not in norm(a["quote_hardware"]):
            say("warning", "MODEL_NOT_IN_QUOTE", f"{tag}: {a['hmd_model_reported']}")
        scores = {k: v for k, v in a.items() if k.startswith("score_") and is_num(v)}
        printed = numbers(a["quote_outcome"])
        for k, v in scores.items():
            if not any(abs(abs(v) - p) < EPS for p in printed):
                say("error", "SCORE_NOT_IN_QUOTE", f"{tag}: {k}={v}")
        if a["score_source_location"] == "figure_only_unextractable" and scores:
            say("error", "SCORE_FROM_FIGURE", tag)
        if not scores and a["score_source_location"] != "figure_only_unextractable":
            say("warning", "NO_SCORE", tag)
        prefix = a["scale_formula_enum"].split("_")[0]
        if prefix != "other" and prefix != a["instrument"].split("_")[0]:
            say("error", "FORMULA_VS_INSTRUMENT", f"{tag}: {a['scale_formula_enum']}")
        if is_num(a["score_sd"]) and is_num(a["score_se_raw"]):
            say("error", "SD_AND_SE", tag)
        if is_num(a["score_q1_raw"]) and is_num(a["score_q3_raw"]) and a["score_q3_raw"] < a["score_q1_raw"]:
            say("error", "Q3_BELOW_Q1", tag)
        if a["scale_formula_enum"] == "SSQ_unspecified_ambiguous":
            say("warning", "SSQ_AMBIGUOUS", tag)
        if is_num(a["n_arm_analyzed"]) and is_num(study["n_total_analyzed"]) and a["n_arm_analyzed"] > study["n_total_analyzed"]:
            say("warning", "ARM_N_ABOVE_TOTAL", tag)
        hz = a["refresh_hz_configured"]
        if is_num(hz) and study["rep_refresh_configured"] == 0:
            say("error", "ARM_VS_REP", f"{tag}: refresh_hz_configured={hz} con rep_refresh_configured=0")
        if hmd:
            rates = hmd["refresh_rates_supported_hz"]
            if is_num(hz) and rates != "NR" and f"{hz:g}" not in rates.split("|"):
                say("warning", "REFRESH_NOT_SUPPORTED", f"{tag}: {hz:g} Hz no figura en {rates}")
            mode, arch = a["execution_connection_mode"], hmd["architecture"]
            if (mode in ("native_standalone", "ar_standalone") and arch.startswith("tethered")) or (mode == "console_tethered" and arch != "tethered_console"):
                say("warning", "MODE_VS_ARCHITECTURE", f"{tag}: {mode} con {arch}")
            if mode != "NR" and arch == "hybrid_standalone_pcvr" and study["rep_execution_mode"] == 0:
                say("error", "ARM_VS_REP", f"{tag}: execution_connection_mode={mode} con rep_execution_mode=0")

    if not any(f["severity"] == "error" for f in found):
        na = applicability(hmds)
        for key in REP:
            cov = item.get("coverage", {}).get(key, {})
            if study[key] == 0 and not na[key] and cov.get("fulltext", 0) > cov.get("snippet", 0):
                say("warning", "REP_ZERO_OUTSIDE_SNIPPET", f"{key}: {cov['fulltext'] - cov['snippet']} menciones fuera del extracto")
        for a in res["arms"]:
            row = dict(a, study_id=study["study_id"], sd_converted_from_se=False)
            if is_num(a["score_se_raw"]):
                if is_num(a["n_arm_analyzed"]):
                    row.update(score_sd=round(a["score_se_raw"] * math.sqrt(a["n_arm_analyzed"]), 4), sd_converted_from_se=True)
                else:
                    say("warning", "SE_WITHOUT_N", a["arm_id"])
            if not is_num(a["score_iqr"]) and is_num(a["score_q1_raw"]) and is_num(a["score_q3_raw"]):
                row["score_iqr"] = round(a["score_q3_raw"] - a["score_q1_raw"], 4)
            for extra in ("score_se_raw", "score_q1_raw", "score_q3_raw"):
                row.pop(extra)
            why = check_bounds(row)
            if why:
                say("quarantine", "MR04_OUT_OF_BOUNDS", f"{a['arm_id']}/{a['instrument']}/{a['score_timing']}: " + "; ".join(why))
                held.append(row)
            else:
                rows.append(row)
        study.update({k: "NA" for k in REP if na[k]})
        study["quote_reporting_evidence"] = {k: v for k, v in quotes.items() if not na.get(k, False)}
    return found, rows, held


def compile_study(study, item, doc, found):
    meta = dict(item["metadata"])
    for key in ("doi_verified", "peer_reviewed"):
        meta[key] = {"true": True, "1": True, "false": False, "0": False}.get(str(meta[key]).lower(), meta[key])
    if meta["doi_verified"] == "NR":
        meta["doi_verified"] = False  # sin verificar no es verificado
    meta["publication_year"] = int(meta["publication_year"]) if str(meta["publication_year"]).isdigit() else meta["publication_year"]
    targeted = any(f["severity"] == "quarantine" or f["code"] in TARGETED for f in found)
    return {**meta, **study, "rci_pct": rci(study), "extraction_model": doc["extraction_model"], "prompt_hash": doc["prompt_hash"],
            "human_audit_sample": "targeted_outlier" if targeted else "kin_check" if meta["kin_cluster_id"] != "NR" else "not_sampled",
            "human_audit_status": "not_sampled"}


def cell(v):
    if isinstance(v, bool):
        return str(v).lower()
    return json.dumps(v, ensure_ascii=False, sort_keys=True) if isinstance(v, dict) else v


def write_csv(path, columns, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(columns)
        w.writerows([cell(r[c]) for c in columns] for r in rows)


def check_protocol(schema, path):
    """Compara las columnas de las tablas 5.1, 5.2 y 5.3 del protocolo con el esquema y con el CSV del Dataset A."""
    text, ok = path.read_text(encoding="utf-8"), True
    with open(ROOT / "data/hmd_specs_2020_2026.csv", encoding="utf-8", newline="") as fh:
        specs_columns = next(csv.reader(fh))
    ours = {"5.1": specs_columns, "5.2": list(schema["$defs"]["studies_audit_row"]["properties"]),
            "5.3": list(schema["$defs"]["study_arms_outcomes_row"]["properties"])}
    version = re.search(r"\*\*Versión:\*\*\s*(\S+)", text)
    print(f"{path.name} v{version[1] if version else '?'}")
    for sec, have in ours.items():
        body = re.split(r"\n#", text.split(f"### {sec} ")[1])[0]
        want = [c for ln in body.splitlines() if ln.startswith("| `") for c in re.findall(r"`(\w+)`", ln.split("|")[1])]
        same = want == have
        ok &= same
        print(f"  {sec}: {len(want)} columnas, " + ("coincide" if same else f"DIFIERE · faltan {sorted(set(want) - set(have))} · sobran {sorted(set(have) - set(want))}"))
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--batches", type=Path, default=ROOT / "data/batches")
    ap.add_argument("--extractions", type=Path, default=ROOT / "data/extractions")
    ap.add_argument("--specs", type=Path, default=ROOT / "data/hmd_specs_2020_2026.csv")
    ap.add_argument("--schema", type=Path, default=ROOT / "prompts/extraction_schema.json")
    ap.add_argument("--prompt", type=Path, default=ROOT / "prompts/extract_study_v1.md")
    ap.add_argument("--out", type=Path, default=ROOT / "data", help="carpeta de los dos CSV")
    ap.add_argument("--report", type=Path, default=ROOT / "audit/extraction_validation_report.json")
    ap.add_argument("--check-protocol", type=Path, metavar="PROTOCOL.md", help="solo compara columnas con el protocolo y termina")
    a = ap.parse_args()
    schema = json.loads(a.schema.read_text(encoding="utf-8"))
    if a.check_protocol:
        return check_protocol(schema, a.check_protocol)

    root_v = Draft202012Validator(schema)
    study_v, arm_v = (Draft202012Validator(schema["$defs"][d]) for d in ("studies_audit_row", "study_arms_outcomes_row"))
    prompt_hash = hashlib.sha256(a.prompt.read_bytes()).hexdigest()
    with open(a.specs, encoding="utf-8", newline="") as fh:
        specs = {r["hmd_id"]: r for r in csv.DictReader(fh)}
    items = {i["study_id"]: i for p in sorted(a.batches.glob("batch_*.json")) for i in json.loads(p.read_text(encoding="utf-8"))["items"]}
    files = sorted(a.extractions.glob("*.json"))
    if not items or not files:
        sys.exit(f"Nada para validar: {len(items)} estudios en {a.batches}, {len(files)} archivos en {a.extractions}")

    studies, arms, report = {}, [], {}
    for path in files:
        doc = json.loads(path.read_text(encoding="utf-8"))
        for i, res in enumerate(doc["results"]):
            sid = res.get("study", {}).get("study_id") if isinstance(res, dict) else None
            key = sid if sid in items and sid not in report else f"{path.name}#{i}"
            err = lambda code, msg: {"severity": "error", "code": code, "detail": msg}
            found, rows, held = [], [], []
            if sid not in items:
                found.append(err("UNKNOWN_STUDY", str(sid)))
            elif sid in report:
                found.append(err("DUPLICATE_STUDY", sid))
            elif doc.get("prompt_hash") != prompt_hash:
                found.append(err("PROMPT_HASH_MISMATCH", str(doc.get("prompt_hash"))[:12]))
            else:
                found += [err("SCHEMA", f"{e.json_path}: {e.message[:160]}") for e in root_v.iter_errors(res)]
                if not found:
                    found, rows, held = check_study(res, items[sid], specs)
            if not any(f["severity"] == "error" for f in found):
                row = compile_study(res["study"], items[sid], doc, found)
                found += [err("ROW_SCHEMA", f"{e.json_path}: {e.message[:160]}") for e in study_v.iter_errors(row)]
                found += [err("ROW_SCHEMA", f"{r['arm_id']} {e.json_path}: {e.message[:160]}") for r in rows + held for e in arm_v.iter_errors(r)]
                if not any(f["severity"] == "error" for f in found):
                    studies[sid] = row
                    arms += rows
            status = "rejected" if any(f["severity"] == "error" for f in found) else "compiled"
            report[key] = {"file": path.name, "status": status, "findings": found, **({"quarantined_arms": held} if held else {})}

    order = lambda cols: list(schema["$defs"][cols]["properties"])
    write_csv(a.out / "studies_audit.csv", order("studies_audit_row"), [studies[s] for s in sorted(studies)])
    write_csv(a.out / "study_arms_outcomes.csv", order("study_arms_outcomes_row"),
              sorted(arms, key=lambda r: (r["study_id"], int(r["arm_id"][1:]), r["instrument"], r["score_timing"])))
    pending = sorted(set(items) - set(report))
    codes = Counter(f"{f['severity']}:{f['code']}" for r in report.values() for f in r["findings"])
    rejected = sorted(k for k, r in report.items() if r["status"] == "rejected")
    held_n = sum(len(r.get("quarantined_arms", [])) for r in report.values())
    a.report.parent.mkdir(parents=True, exist_ok=True)
    a.report.write_text(json.dumps({"summary": {"compiled": len(studies), "rejected": rejected, "arms": len(arms), "quarantined_arms": held_n,
                                                "pending": pending, "codes": dict(sorted(codes.items()))}, "studies": report},
                                   ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"Compilados: {len(studies)} estudios, {len(arms)} filas de brazo · rechazados: {len(rejected)} · en cuarentena: {held_n} filas · pendientes: {len(pending)}")
    for code, n in sorted(codes.items()):
        print(f"  {code}: {n}")
    return 1 if rejected or held_n else 0


if __name__ == "__main__":
    sys.exit(main())
