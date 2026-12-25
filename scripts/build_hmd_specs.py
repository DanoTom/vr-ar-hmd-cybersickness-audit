#!/usr/bin/env python3
"""Compila data/hmd_specs_2020_2026.csv (Dataset A, sección 5.1) desde la procedencia por celda.

Fuente única de verdad: data/hmd_specs_provenance.csv (hmd_id, field, value, source_type,
source_url, evidence, verified_date). Para corregir un dato se edita esa tabla y se recompila.
Todo campo sin fila de procedencia sale como NR. Este script solo calcula:
is_refresh_configurable, ppd_geom_h_calc, secondary_source_url y el 0 de weight_g_external_pack.
"""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COLUMNS = """hmd_id manufacturer model_name release_year architecture lens_type display_type res_w_px res_h_px
refresh_rates_supported_hz is_refresh_configurable fov_claimed_deg fov_claimed_axis fov_h_rendered_hmdq_deg
fov_v_rendered_hmdq_deg stereo_overlap_deg fov_h_optical_measured_deg ppd_peak_claimed ppd_geom_h_calc
weight_g_visor_only weight_g_full_headworn weight_g_external_pack ipd_mechanism ipd_range_mm passthrough_type
source_url secondary_source_url spec_notes verified_date""".split()
# Campos con regla estricta: solo se aceptan de estas fuentes.
STRICT = {
    "fov_h_rendered_hmdq_deg": {"hmdq"},
    "fov_v_rendered_hmdq_deg": {"hmdq"},
    "stereo_overlap_deg": {"hmdq"},
    "fov_h_optical_measured_deg": {"peer_reviewed"},
    "weight_g_visor_only": {"official", "peer_reviewed"},
}


def build(prov_path):
    hmds = {}
    for r in csv.DictReader(open(prov_path, encoding="utf-8", newline="")):
        hid, field, value = r["hmd_id"], r["field"], r["value"]
        if field not in COLUMNS:
            sys.exit(f"Campo desconocido en procedencia: {hid}.{field}")
        if value != "NR" and field in STRICT and r["source_type"] not in STRICT[field]:
            sys.exit(f"{hid}.{field}: fuente '{r['source_type']}' no admitida para un campo metrológico")
        row = hmds.setdefault(hid, {"hmd_id": hid})
        if field in row:
            sys.exit(f"Procedencia duplicada: {hid}.{field}")
        row[field] = value
        row["verified_date"] = max(row.get("verified_date", ""), r["verified_date"])
        if r["source_type"] == "hmdq":
            row["secondary_source_url"] = r["source_url"]
    for row in hmds.values():
        rates = row.get("refresh_rates_supported_hz", "NR")
        row["is_refresh_configurable"] = "NR" if rates == "NR" else str("|" in rates).lower()
        row.setdefault("weight_g_external_pack", "0")
        try:
            row["ppd_geom_h_calc"] = f"{int(row['res_w_px']) / float(row['fov_h_rendered_hmdq_deg']):.2f}"
        except (KeyError, ValueError):
            pass
    return [{c: row.get(c) or "NR" for c in COLUMNS} for _, row in sorted(hmds.items())]


if __name__ == "__main__":
    rows = build(ROOT / "data/hmd_specs_provenance.csv")
    with open(ROOT / "data/hmd_specs_2020_2026.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, COLUMNS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} modelos")
    for c in COLUMNS:
        nr = sum(r[c] == "NR" for r in rows)
        if nr:
            print(f"  {c}: {nr} NR")
