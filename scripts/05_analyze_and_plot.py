#!/usr/bin/env python3
"""Etapa 4A: Análisis reproducible (PRISMA-ScR, RQ1, RQ2, RQ3) y figuras de publicación.

Entradas:
  - data/hmd_specs_2020_2026.csv (Dataset A)
  - data/studies_audit.csv (Dataset B — unidad exclusiva de PRISMA y RQ2)
  - data/study_arms_outcomes.csv (Dataset C — unidad de RQ3)
  - data/raw/candidates_dedup.csv (trazabilidad PRISMA-ScR 3,021)
  - data/screening_log.csv (embudo determinista 594 -> 332)
  - data/extracted/batch_*_extracted.json (motivos de los 68 excluidos tras lectura fina)
  - audit/no_commercial_hmd_audit.csv (46 registros marcados por regla como "modelo omitido")
  - audit/no_commercial_hmd_llm_adjudication.csv (segunda lectura de esos 46; sin verificación humana)
  - audit/validation_report_full_b01_b17.json (alertas psicométricas y de hardware de la extracción 1.0)
  - audit/v1_1_corrections.csv (correcciones de la 1.1; de acá salen el estudio retirado y los casos dudosos)

Salidas:
  - results/summary_metrics.json
  - results/tables/*.csv
  - results/figures/fig1_prisma_scr.{png,svg}
  - results/figures/fig2_hmd_distribution_and_lag.{png,svg}
  - results/figures/fig3_rci_heatmap_and_trend.{png,svg}
  - results/figures/fig4_outcomes_by_scale.{png,svg}
"""
import json
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUT_RES = ROOT / "results"
OUT_TAB = OUT_RES / "tables"
OUT_FIG = OUT_RES / "figures"

REP_COLS = [
    ("rep_execution_mode", "Execution / Connection"),
    ("rep_display_mode_vr_mr", "Display Mode (VR/MR)"),
    ("rep_refresh_configured", "Refresh Rate Configured"),
    ("rep_render_fps_or_reprojection", "Render FPS / Reproj."),
    ("rep_ipd_handling", "IPD Handling"),
    ("rep_optics_eye_relief_fov", "Optics / Eye Relief / FOV"),
    ("rep_ergonomics_accessories_weight", "Ergonomics / Accessories"),
]

# Paleta Okabe-Ito accesible para daltónicos
PALETTE = {
    "hybrid_standalone_pcvr": "#0072B2",
    "tethered_pcvr": "#D55E00",
    "standalone": "#009E73",
    "tethered_console": "#CC79A7",
    "mit_false": "#0072B2",
    "mit_true": "#E69F00",
    "reported": "#009E73",
    "omitted": "#D55E00",
    "na": "#BDBDBD",
    "journal": "#0072B2",
    "conference": "#E69F00",
    "preprint_repo": "#009E73",
}

ARCH_LABELS = {
    "hybrid_standalone_pcvr": "Hybrid (Standalone/PCVR)",
    "tethered_pcvr": "Tethered PCVR",
    "standalone": "Standalone (VR/AR)",
    "tethered_console": "Tethered Console",
}

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9.5,
    "axes.titlesize": 11,
    "axes.titleweight": "bold",
    "axes.labelsize": 9.5,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.facecolor": "white",
    "savefig.dpi": 300,
    "svg.fonttype": "none",
})


def count_adjudicated_omissions() -> int:
    """Registros marcados por regla que la segunda lectura confirmó como HMD sin modelo identificable."""
    adj = pd.read_csv(ROOT / "audit" / "no_commercial_hmd_llm_adjudication.csv", dtype=str, keep_default_na=False)
    return int((adj["llm_adjudication"] == "hmd_exposure_model_not_identified").sum())


def to_num(series):
    return pd.to_numeric(series.replace("NR", np.nan), errors="coerce")


def weighted_mean(vals, weights):
    mask = np.isfinite(vals) & np.isfinite(weights) & (weights > 0)
    if not mask.any():
        return float(np.nanmean(vals)) if np.isfinite(vals).any() else np.nan
    return float(np.average(vals[mask], weights=weights[mask]))


def weighted_median(vals, weights):
    mask = np.isfinite(vals) & np.isfinite(weights) & (weights > 0)
    if not mask.any():
        return float(np.nanmedian(vals)) if np.isfinite(vals).any() else np.nan
    v, w = vals[mask], weights[mask]
    order = np.argsort(v)
    v, w = v[order], w[order]
    cdf = np.cumsum(w) / np.sum(w)
    return float(v[np.searchsorted(cdf, 0.5)])


def save_fig(fig, stem: str):
    OUT_FIG.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_FIG / f"{stem}.png", dpi=300, bbox_inches="tight")
    fig.savefig(OUT_FIG / f"{stem}.svg", bbox_inches="tight")
    plt.close(fig)


def load_data():
    specs = pd.read_csv(ROOT / "data/hmd_specs_2020_2026.csv", keep_default_na=False)
    studies = pd.read_csv(ROOT / "data/studies_audit.csv", keep_default_na=False, dtype=str)
    arms = pd.read_csv(ROOT / "data/study_arms_outcomes.csv", keep_default_na=False, dtype=str)
    cands = pd.read_csv(ROOT / "data/raw/candidates_dedup.csv", keep_default_na=False)
    screen = pd.read_csv(ROOT / "data/screening_log.csv", keep_default_na=False)
    no_hmd = pd.read_csv(ROOT / "audit/no_commercial_hmd_audit.csv", keep_default_na=False)
    val_rep = json.loads((ROOT / "audit/validation_report_full_b01_b17.json").read_text(encoding="utf-8"))

    exclusions = []
    for bp in sorted((ROOT / "data/extracted").glob("batch_*_extracted.json")):
        doc = json.loads(bp.read_text(encoding="utf-8"))
        for e in doc.get("excluded_after_fine_reading", []):
            exclusions.append({"batch_id": doc["batch_id"], **e})
    corrections = pd.read_csv(ROOT / "audit/v1_1_corrections.csv", keep_default_na=False, dtype=str)
    for _, c in corrections[corrections["field"] == "included"].iterrows():
        exclusions.append({"batch_id": "v1.1", "study_id": c["study_id"], "category": "outside_date_window", "reason": c["note"]})
    excl_df = pd.DataFrame(exclusions)

    # Normalizar tipos numéricos/booleanos
    studies["publication_year"] = pd.to_numeric(studies["publication_year"], errors="coerce").astype(int)
    studies["rci_pct"] = pd.to_numeric(studies["rci_pct"], errors="coerce")
    studies["peer_reviewed_bool"] = studies["peer_reviewed"].astype(str).str.lower() == "true"
    studies["mtp_bool"] = studies["rep_mtp_latency_measured"].astype(str).str.lower() == "true"
    studies["data_collection_year_num"] = to_num(studies["data_collection_year"])

    arms["n_arm_num"] = to_num(arms["n_arm_analyzed"])
    arms["score_mean_num"] = to_num(arms["score_mean"])
    arms["score_sd_num"] = to_num(arms["score_sd"])
    arms["score_median_num"] = to_num(arms["score_median"])
    arms["score_iqr_num"] = to_num(arms["score_iqr"])
    arms["mitigation_bool"] = arms["mitigation_active"].astype(str).str.lower() == "true"
    specs["release_year_num"] = pd.to_numeric(specs["release_year"], errors="coerce")

    return specs, studies, arms, cands, screen, no_hmd, val_rep, excl_df, corrections


def build_prisma(cands, screen, studies, arms, excl_df, no_hmd):
    # Paywall / Bronze OA (tiers 6 & 7)
    paywall_mask = cands["oa_access_tier"].isin(["closed_paywall", "bronze_oa_waf_risk"])
    paywall_df = cands[paywall_mask].copy()
    paywall_df["publisher_clean"] = paywall_df["publisher"].fillna("Unknown / Other").replace("", "Unknown / Other")
    pub_counts = (
        paywall_df.groupby("publisher_clean")
        .agg(
            total=("candidate_id", "count"),
            paywall_closed=("oa_access_tier", lambda s: int((s == "closed_paywall").sum())),
            bronze_oa=("oa_access_tier", lambda s: int((s == "bronze_oa_waf_risk").sum())),
        )
        .sort_values("total", ascending=False)
        .reset_index()
    )
    pub_counts["pct_of_unretrievable"] = (100 * pub_counts["total"] / len(paywall_df)).round(2)
    pub_counts.to_csv(OUT_TAB / "prisma_not_retrieved_by_publisher.csv", index=False)

    # Agrupación legible de los excluidos tras lectura fina
    def group_excl(cat):
        if "no_validated_scale" in cat or "ml_binarized" in cat:
            return "No validated target scale administered / binary ML only"
        if "unspecified_hmd" in cat:
            return "HMD model unspecified (brand-only or omitted)"
        if "unstratified_hmd" in cat:
            return "Multiple HMDs pooled unstratified across arms"
        if "smartphone_vr" in cat:
            return "Smartphone-encased VR only (e.g., Samsung Gear VR)"
        if "secondary" in cat:
            return "Secondary ML / data re-analysis without new HMD collection"
        if "no_hmd" in cat or "no_commercial_hmd" in cat:
            return "Non-HMD display (CAVE, curved TV, trackers only)"
        if "protocol" in cat or "wip" in cat:
            return "Protocol / WIP without empirical outcome data"
        if "outside_date_window" in cat:
            return "Published before 2020 (removed in v1.1)"
        if "sample_size" in cat:
            return "Sample size below threshold (N < 5)"
        if "review" in cat or "simulation" in cat:
            return "Non-empirical review or network simulation"
        return cat

    excl_df = excl_df.copy()
    excl_df["reason_group"] = excl_df["category"].map(group_excl)
    excl_tab = (
        excl_df.groupby("reason_group")
        .agg(
            n_studies=("study_id", "count"),
            raw_categories=("category", lambda s: "; ".join(sorted(set(s)))),
            study_ids=("study_id", lambda s: ", ".join(sorted(s))),
        )
        .sort_values("n_studies", ascending=False)
        .reset_index()
    )
    excl_tab["pct_of_excluded"] = (100 * excl_tab["n_studies"] / len(excl_df)).round(1)
    excl_tab.to_csv(OUT_TAB / "prisma_exclusions_fine_reading.csv", index=False)

    sc_counts = screen["decision"].value_counts().to_dict()
    sc_reasons = screen["exclusion_reason"].value_counts().to_dict()
    no_hmd_omitted = int((no_hmd["class"] == "b_model_omitted").sum())
    no_hmd_other = int((no_hmd["class"] == "c_other_display").sum())
    no_hmd_adjudicated = count_adjudicated_omissions()
    n_dl_fail = int(sc_reasons.get("download_failed", 0))

    prisma_steps = [
        ("records_raw_api", 3562, "OpenAlex (2,974) + Europe PMC (466) + arXiv (122)"),
        ("duplicates_removed_l1_l2", 541, "DOI / arXiv-DOI / PMCID / Title+Author deduplication"),
        ("records_deduplicated", int(len(cands)), "Unique English records 2020–2026 in candidates_dedup.csv"),
        ("reports_not_retrieved_paywall_bronze", int(len(paywall_df)), "Paywall/Closed (1,055) + Bronze OA WAF risk (100)"),
        ("reports_out_of_v1_1_structured_oa_scope", int(len(cands) - len(paywall_df) - len(screen)), "Heterogeneous publisher OA PDFs/landings outside EPMC JATS + arXiv"),
        ("reports_in_stage3b_scope", int(len(screen)), "100% EPMC JATS XML (465) + arXiv direct PDF (129)"),
        ("reports_download_failed", n_dl_fail, "EPMC HTTP 500 (PMC11324333)"),
        ("reports_downloaded_and_parsed", int(len(screen) - n_dl_fail), "464 EPMC JATS XML + 129 arXiv PDF"),
        ("excluded_stage3b_review_protocol", int(sc_reasons.get("review_survey_or_protocol", 0)), "Deterministic screen: review/survey/meta-analysis/protocol"),
        ("excluded_stage3b_no_target_scale", int(sc_reasons.get("no_valid_scale", 0)), "Deterministic screen: no SSQ/VRSQ/FMS/CSQ-VR/MISC/MSAQ in body"),
        ("excluded_stage3b_no_commercial_hmd", int(sc_reasons.get("no_commercial_hmd", 0)), f"{no_hmd_omitted} rule-flagged as HMD model not found ({no_hmd_adjudicated} upheld on LLM re-reading) + {no_hmd_other} rule-flagged as other displays"),
        ("passed_to_fulltext_extraction", int(sc_counts.get("pass_to_extraction", 0)), "17 extraction batches (24 KB prioritized snippets)"),
        ("excluded_after_fine_reading", int(len(excl_df)), "Detailed breakdown in prisma_exclusions_fine_reading.csv"),
        ("included_studies_final", int(len(studies)), f"{len(arms)} arm×instrument×timing rows; 0 rejected; 0 quarantined"),
    ]
    prisma_df = pd.DataFrame(prisma_steps, columns=["stage", "count", "notes"])
    prisma_df.to_csv(OUT_TAB / "prisma_flow.csv", index=False)

    # Figura 1: Diagrama PRISMA-ScR + barras horizontales de Paywall/Bronze por editorial
    fig = plt.figure(figsize=(14.5, 7.2))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.45, 1.0], wspace=0.42)
    ax = fig.add_subplot(gs[0])
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")

    def draw_box(x, y, w, h, text, fc="#F4F8FB", ec="#0072B2", lw=1.2, fontsize=8.3, bold=False):
        box = mpatches.FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.12,rounding_size=0.15",
            facecolor=fc, edgecolor=ec, linewidth=lw
        )
        ax.add_patch(box)
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
                fontsize=fontsize, fontweight="bold" if bold else "normal", color="#1A1A1A")

    def arrow(x1, y1, x2, y2):
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="-|>", color="#4A4A4A", lw=1.15))

    # Columna izquierda (flujo principal)
    draw_box(0.15, 8.85, 5.15, 0.9, "Identification (APIs, 2020–2026, English)\nOpenAlex 2,974 · EPMC 466 · arXiv 122\nRaw records: n = 3,562", fc="#EBF3FA", bold=True)
    draw_box(0.15, 7.35, 5.15, 0.85, "Deduplicated Catalog (Levels 1 & 2)\nUnique records: n = 3,021\n(−541 duplicates removed)", fc="#EBF3FA")
    draw_box(0.15, 5.65, 5.15, 0.95, "Structured OA Scope (Amendment v1.1)\nEPMC JATS XML (465) + arXiv PDF (129)\nIn scope: n = 594  |  Downloaded: n = 593", fc="#EBF3FA")
    draw_box(0.15, 3.85, 5.15, 0.9, "Deterministic Full-Text Screening (Stage 3B)\nPassed to Extraction: n = 332\n(248 EPMC XML + 84 arXiv PDF)", fc="#EBF3FA")
    draw_box(0.15, 1.80, 5.15, 1.1, f"Included Studies (v1.1): n = {len(studies)}\n{len(arms)} arm × instrument × timing rows\n7 kin clusters flagged (16 studies)\n6 multi-HMD head-to-head studies", fc="#E6F5EF", ec="#009E73", lw=1.8, bold=True)

    # Columna derecha (descartes)
    ec = dict(zip(excl_tab["reason_group"], excl_tab["n_studies"]))
    n_hmd_unspec_pool = ec.get("HMD model unspecified (brand-only or omitted)", 0) + ec.get("Multiple HMDs pooled unstratified across arms", 0)
    draw_box(5.95, 7.10, 3.9, 1.35, "Not Retrieved / Out of Scope\nn = 2,427\n• Paywall / Bronze OA: 1,155\n• Other publisher OA\n  (outside EPMC and arXiv): 1,272", fc="#FFF5EB", ec="#D55E00", fontsize=7.8)
    draw_box(5.95, 5.68, 3.9, 0.85, "Download Failed\nn = 1\n• EPMC HTTP 500 (PMC11324333)", fc="#FFF5EB", ec="#D55E00", fontsize=7.8)
    draw_box(5.95, 3.68, 3.9, 1.25, "Excluded in Stage 3B (n = 261)\n• Review / protocol: 65\n• No target scale in body: 138\n• No commercial HMD: 58\n  (46 rule-flagged as model not\n  found; 24 upheld on re-reading)", fc="#FFF5EB", ec="#D55E00", fontsize=7.8)
    draw_box(5.95, 1.65, 3.9, 1.45,
             f"Excluded After Fine Reading (n = {len(excl_df)})\n"
             f"• No validated target scale: {ec.get('No validated target scale administered / binary ML only', 0)}\n"
             f"• Unspecified (8) / pooled HMD (8): {n_hmd_unspec_pool}\n"
             f"• Secondary ML / re-analysis: {ec.get('Secondary ML / data re-analysis without new HMD collection', 0)}\n"
             f"• Protocol/WIP ({ec.get('Protocol / WIP without empirical outcome data', 0)}), N<5 ({ec.get('Sample size below threshold (N < 5)', 0)}), Gear VR ({ec.get('Smartphone-encased VR only (e.g., Samsung Gear VR)', 0)}),\n"
             f"  Non-HMD ({ec.get('Non-HMD display (CAVE, curved TV, trackers only)', 0)}), Review/Sim ({ec.get('Non-empirical review or network simulation', 0)}),\n"
             f"  Before 2020 ({ec.get('Published before 2020 (removed in v1.1)', 0)})",
             fc="#FFF5EB", ec="#D55E00", fontsize=7.5)

    # Flechas verticales y laterales
    arrow(2.72, 8.85, 2.72, 8.20)
    arrow(2.72, 7.35, 2.72, 6.60)
    arrow(2.72, 5.65, 2.72, 4.75)
    arrow(2.72, 3.85, 2.72, 2.90)
    arrow(5.30, 7.77, 5.95, 7.77)
    arrow(5.30, 6.10, 5.95, 6.10)
    arrow(5.30, 4.30, 5.95, 4.30)
    arrow(5.30, 2.35, 5.95, 2.35)
    ax.set_title("A. PRISMA-ScR Evidence Flow (2020–2026)", loc="left", pad=8)

    # Panel B: Top editoriales en Paywall / Bronze OA (n = 1,155)
    ax2 = fig.add_subplot(gs[1])
    top_pub = pub_counts.head(10).iloc[::-1]
    y = np.arange(len(top_pub))
    ax2.barh(y, top_pub["paywall_closed"], color="#D55E00", label="Paywall / Closed (n=1,055)")
    ax2.barh(y, top_pub["bronze_oa"], left=top_pub["paywall_closed"], color="#E69F00", label="Bronze OA / WAF risk (n=100)")
    ax2.set_yticks(y)
    ax2.set_yticklabels([p if len(p) <= 28 else p[:26] + "…" for p in top_pub["publisher_clean"]], fontsize=8.5)
    ax2.set_xlabel("Unretrievable Records (n)")
    ax2.set_title("B. Reports Not Retrieved by Publisher (n = 1,155)", loc="left", pad=8)
    for i, (_, r) in enumerate(top_pub.iterrows()):
        ax2.text(r["total"] + 6, i, f"{int(r['total'])} ({r['pct_of_unretrievable']:.1f}%)", va="center", fontsize=8)
    ax2.set_xlim(0, top_pub["total"].max() * 1.32)
    ax2.legend(loc="lower right", frameon=False, fontsize=8)
    ax2.grid(axis="x", linestyle="--", alpha=0.35)

    save_fig(fig, "fig1_prisma_scr")

    return {
        "raw_api": 3562,
        "deduplicated": int(len(cands)),
        "paywall_and_bronze_oa": int(len(paywall_df)),
        "top_unretrievable_publishers": pub_counts.head(5)[["publisher_clean", "total", "pct_of_unretrievable"]].to_dict("records"),
        "stage3b_scope": int(len(screen)),
        "stage3b_downloaded": int(len(screen) - n_dl_fail),
        "stage3b_passed": int(sc_counts.get("pass_to_extraction", 0)),
        "stage3b_no_commercial_hmd_model_rule_flagged": no_hmd_omitted,
        "stage3b_no_commercial_hmd_model_omission_upheld": no_hmd_adjudicated,
        "excluded_after_fine_reading": int(len(excl_df)),
        "included_studies": int(len(studies)),
        "included_arm_rows": int(len(arms)),
    }


def analyze_rq1(specs, studies, arms):
    # Unidad primaria: par único (study_id, hmd_id)
    pairs = arms[["study_id", "hmd_id"]].drop_duplicates().merge(
        studies[["study_id", "publication_year", "data_collection_year_num", "peer_reviewed_bool", "venue_type"]],
        on="study_id", how="left"
    ).merge(
        specs[["hmd_id", "manufacturer", "model_name", "release_year_num", "architecture", "lens_type", "display_type", "weight_g_full_headworn"]],
        on="hmd_id", how="left"
    )
    pairs["hmd_age_at_pub"] = pairs["publication_year"] - pairs["release_year_num"]
    pairs["hmd_age_at_collect"] = pairs["data_collection_year_num"] - pairs["release_year_num"]

    # Tabla 1: Top HMDs por par único (study_id, hmd_id)
    arm_counts = arms.groupby("hmd_id").size().rename("arm_rows")
    hmd_tab = (
        pairs.groupby(["hmd_id", "model_name", "manufacturer", "release_year_num", "architecture", "lens_type", "display_type"])
        .agg(unique_studies=("study_id", "nunique"))
        .reset_index()
        .merge(arm_counts, on="hmd_id", how="left")
        .sort_values(["unique_studies", "arm_rows"], ascending=False)
    )
    hmd_tab["pct_of_studies"] = (100 * hmd_tab["unique_studies"] / len(studies)).round(2)
    hmd_tab["pct_of_pairs"] = (100 * hmd_tab["unique_studies"] / len(pairs)).round(2)
    hmd_tab.to_csv(OUT_TAB / "rq1_hmd_counts.csv", index=False)

    # Tabla 2: Arquitecturas por año (2020–2026)
    arch_order = ["tethered_pcvr", "hybrid_standalone_pcvr", "standalone", "tethered_console"]
    arch_yr = pd.crosstab(pairs["publication_year"], pairs["architecture"]).reindex(columns=arch_order, fill_value=0)
    arch_yr["total_pairs"] = arch_yr.sum(axis=1)
    for col in arch_order:
        arch_yr[f"{col}_pct"] = (100 * arch_yr[col] / arch_yr["total_pairs"]).round(1)
    arch_yr.reset_index().to_csv(OUT_TAB / "rq1_architecture_by_year.csv", index=False)

    # Tabla 3: Antigüedad condicionada al año de publicación t (sin sesgo de truncamiento derecho)
    lag_rows = []
    for yr, grp in pairs.groupby("publication_year"):
        ages = grp["hmd_age_at_pub"].dropna()
        pr = grp[grp["peer_reviewed_bool"]]["hmd_age_at_pub"].dropna()
        npr = grp[~grp["peer_reviewed_bool"]]["hmd_age_at_pub"].dropna()
        lag_rows.append({
            "publication_year": int(yr),
            "n_pairs": int(len(ages)),
            "median_age_yr": round(float(ages.median()), 2),
            "q1_age_yr": round(float(ages.quantile(0.25)), 2),
            "q3_age_yr": round(float(ages.quantile(0.75)), 2),
            "mean_age_yr": round(float(ages.mean()), 2),
            "pct_le_2yr": round(float(100 * (ages <= 2).mean()), 1),
            "pct_ge_4yr": round(float(100 * (ages >= 4).mean()), 1),
            "n_peer_reviewed": int(len(pr)),
            "median_age_peer_reviewed": round(float(pr.median()), 2) if len(pr) else np.nan,
            "n_preprint": int(len(npr)),
            "median_age_preprint": round(float(npr.median()), 2) if len(npr) else np.nan,
        })
    lag_df = pd.DataFrame(lag_rows)
    lag_df.to_csv(OUT_TAB / "rq1_hardware_lag_by_year.csv", index=False)

    # Sensibilidad por año de recolección declarado
    coll = pairs.dropna(subset=["hmd_age_at_collect"])
    coll_lag_summary = {
        "n_pairs_with_collection_year": int(len(coll)),
        "median_age_at_collection_yr": round(float(coll["hmd_age_at_collect"].median()), 2) if len(coll) else None,
        "median_age_at_pub_same_subset_yr": round(float(coll["hmd_age_at_pub"].median()), 2) if len(coll) else None,
        "median_pub_minus_collection_delay_yr": round(float((coll["publication_year"] - coll["data_collection_year_num"]).median()), 2) if len(coll) else None,
    }

    # Figura 2: 3 paneles (Top 15 HMDs, Evolución de arquitecturas, Rezago condicionado por año t)
    fig = plt.figure(figsize=(14.5, 5.3))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.25, 1.05, 1.15], wspace=0.30)

    # Panel A: Top 15 HMDs
    ax1 = fig.add_subplot(gs[0])
    top15 = hmd_tab.head(15).iloc[::-1]
    colors_a = [PALETTE.get(a, "#777777") for a in top15["architecture"]]
    y = np.arange(len(top15))
    ax1.barh(y, top15["unique_studies"], color=colors_a, edgecolor="white", linewidth=0.5)
    ax1.set_yticks(y)
    ax1.set_yticklabels([f"{r['model_name']} ({int(r['release_year_num'])})" for _, r in top15.iterrows()], fontsize=8.2)
    ax1.set_xlabel("Unique Studies (study–HMD pairs)")
    ax1.set_title(f"A. Top 15 Commercial HMDs (N = {len(pairs)} pairs)", loc="left", pad=8)
    for i, (_, r) in enumerate(top15.iterrows()):
        ax1.text(r["unique_studies"] + 1.0, i, f"{int(r['unique_studies'])} ({r['pct_of_studies']:.1f}%)", va="center", fontsize=7.6)
    ax1.set_xlim(0, top15["unique_studies"].max() * 1.32)
    ax1.grid(axis="x", linestyle="--", alpha=0.35)

    # Panel B: Arquitectura por año (100% apilado con conteo encima)
    ax2 = fig.add_subplot(gs[1])
    yrs = arch_yr.index.values
    bottom = np.zeros(len(yrs))
    for col in arch_order:
        vals = arch_yr[f"{col}_pct"].values
        ax2.bar(yrs, vals, bottom=bottom, color=PALETTE[col], width=0.68, label=ARCH_LABELS[col], edgecolor="white", linewidth=0.5)
        bottom += vals
    for yr, tot in zip(yrs, arch_yr["total_pairs"].values):
        ax2.text(yr, 102, f"n={int(tot)}", ha="center", va="bottom", fontsize=7.8, color="#333333")
    ax2.set_ylim(0, 114)
    ax2.set_xticks(yrs)
    ax2.set_ylabel("Share of Study–HMD Pairs (%)")
    ax2.set_xlabel("Publication Year")
    ax2.set_title("B. HMD Architecture Mix (2020–2026)", loc="left", pad=8)
    ax2.legend(loc="lower center", bbox_to_anchor=(0.5, -0.32), ncol=2, frameon=False, fontsize=7.8)
    ax2.grid(axis="y", linestyle="--", alpha=0.30)

    # Panel C: Antigüedad condicionada al año t
    ax3 = fig.add_subplot(gs[2])
    x = lag_df["publication_year"].values
    ax3.fill_between(x, lag_df["q1_age_yr"], lag_df["q3_age_yr"], color="#0072B2", alpha=0.18, label="IQR (Q1–Q3)")
    ax3.plot(x, lag_df["median_age_yr"], "-o", color="#0072B2", lw=2.2, markersize=6, label="Median HMD age (all)")
    pr_mask = lag_df["n_preprint"] >= 3
    if pr_mask.any():
        ax3.plot(x[pr_mask], lag_df.loc[pr_mask, "median_age_preprint"], "--s", color="#009E73", lw=1.5, markersize=5, label="Median age (preprints, n≥3)")
    for _, r in lag_df.iterrows():
        yr_i = int(r["publication_year"])
        dy = -24 if yr_i == 2024 else (10 if yr_i != 2022 else -24)
        ax3.annotate(f"{r['median_age_yr']:.1f}y\n({r['pct_ge_4yr']:.0f}%≥4y)",
                     (r["publication_year"], r["median_age_yr"]),
                     textcoords="offset points", xytext=(0, dy), ha="center", fontsize=7.0, color="#1A1A1A")
    ax3.set_xticks(x)
    ax3.set_ylim(0, max(lag_df["q3_age_yr"].max() + 2.2, 8.8))
    ax3.set_ylabel("HMD Age at Publication (pub_year − release_year)")
    ax3.set_xlabel("Publication Year (t)")
    ax3.set_title("C. Conditioned Hardware Lag by Year t", loc="left", pad=8)
    ax3.legend(loc="upper left", frameon=False, fontsize=7.8)
    ax3.grid(axis="y", linestyle="--", alpha=0.35)

    save_fig(fig, "fig2_hmd_distribution_and_lag")

    overall_age = pairs["hmd_age_at_pub"].dropna()
    return {
        "unique_study_hmd_pairs": int(len(pairs)),
        "distinct_hmds_used": int(pairs["hmd_id"].nunique()),
        "top5_hmds": hmd_tab.head(5)[["hmd_id", "model_name", "unique_studies", "pct_of_studies"]].to_dict("records"),
        "architecture_totals": pairs["architecture"].value_counts().to_dict(),
        "lens_type_totals": pairs["lens_type"].value_counts().to_dict(),
        "overall_hmd_age_median_yr": round(float(overall_age.median()), 2),
        "overall_hmd_age_iqr_yr": [round(float(overall_age.quantile(0.25)), 2), round(float(overall_age.quantile(0.75)), 2)],
        "overall_hmd_age_mean_yr": round(float(overall_age.mean()), 2),
        "overall_pct_le_2yr": round(float(100 * (overall_age <= 2).mean()), 1),
        "overall_pct_ge_4yr": round(float(100 * (overall_age >= 4).mean()), 1),
        "collection_year_sensitivity": coll_lag_summary,
    }


def analyze_rq2(studies, arms, no_hmd, val_rep, corrections):
    # Tabla 1: Indicadores rep_* + rep_mtp_latency_measured
    ind_rows = []
    for col, label in REP_COLS:
        s = studies[col].astype(str)
        n1 = int((s == "1").sum())
        n0 = int((s == "0").sum())
        nna = int((s == "NA").sum())
        app = n1 + n0
        ind_rows.append({
            "indicator": col,
            "label": label,
            "reported_1": n1,
            "omitted_0": n0,
            "not_applicable_NA": nna,
            "applicable_n": app,
            "reported_pct_of_applicable": round(100 * n1 / app, 2) if app else 0.0,
            "omitted_pct_of_applicable": round(100 * n0 / app, 2) if app else 0.0,
        })
    # Variable avanzada fuera de RCI
    mtp1 = int(studies["mtp_bool"].sum())
    mtp0 = int((~studies["mtp_bool"]).sum())
    ind_rows.append({
        "indicator": "rep_mtp_latency_measured",
        "label": "MTP Latency Measured (adv.)",
        "reported_1": mtp1,
        "omitted_0": mtp0,
        "not_applicable_NA": 0,
        "applicable_n": len(studies),
        "reported_pct_of_applicable": round(100 * mtp1 / len(studies), 2),
        "omitted_pct_of_applicable": round(100 * mtp0 / len(studies), 2),
    })
    ind_df = pd.DataFrame(ind_rows)
    ind_df.to_csv(OUT_TAB / "rq2_rci_by_indicator.csv", index=False)

    # Tabla 2: RCI por año y por venue_type
    yr_rows = []
    for yr, g in studies.groupby("publication_year"):
        yr_rows.append({
            "stratum_type": "publication_year",
            "stratum": str(int(yr)),
            "n_studies": int(len(g)),
            "rci_mean": round(float(g["rci_pct"].mean()), 2),
            "rci_sd": round(float(g["rci_pct"].std(ddof=1)), 2) if len(g) > 1 else 0.0,
            "rci_median": round(float(g["rci_pct"].median()), 2),
            "rci_q1": round(float(g["rci_pct"].quantile(0.25)), 2),
            "rci_q3": round(float(g["rci_pct"].quantile(0.75)), 2),
            "pct_rci_zero": round(float(100 * (g["rci_pct"] == 0).mean()), 1),
            "pct_rci_ge_50": round(float(100 * (g["rci_pct"] >= 50).mean()), 1),
        })
    for vt in ["journal", "conference", "preprint_repo"]:
        g = studies[studies["venue_type"] == vt]
        if len(g):
            yr_rows.append({
                "stratum_type": "venue_type",
                "stratum": vt,
                "n_studies": int(len(g)),
                "rci_mean": round(float(g["rci_pct"].mean()), 2),
                "rci_sd": round(float(g["rci_pct"].std(ddof=1)), 2) if len(g) > 1 else 0.0,
                "rci_median": round(float(g["rci_pct"].median()), 2),
                "rci_q1": round(float(g["rci_pct"].quantile(0.25)), 2),
                "rci_q3": round(float(g["rci_pct"].quantile(0.75)), 2),
                "pct_rci_zero": round(float(100 * (g["rci_pct"] == 0).mean()), 1),
                "pct_rci_ge_50": round(float(100 * (g["rci_pct"] >= 50).mean()), 1),
            })
    yr_venue_df = pd.DataFrame(yr_rows)
    yr_venue_df.to_csv(OUT_TAB / "rq2_rci_by_year_and_venue.csv", index=False)

    # Tabla 2b (v1.1): el índice depende de una regla de lectura (qué cuenta como "modo de visualización").
    # Se informa con ese indicador, sin él, y contando al revés los casos dudosos de la relectura.
    def rci_of(df, cols):
        ok = df[cols].isin(["0", "1"]).sum(axis=1)
        return 100 * (df[cols] == "1").sum(axis=1) / ok

    cols = [c for c, _ in REP_COLS]
    no_display = [c for c in cols if c != "rep_display_mode_vr_mr"]
    doubtful = corrections[(corrections["table"] == "studies") & (corrections["field"] == "rep_display_mode_vr_mr") & (corrections["doubtful"] == "1")]["study_id"]
    strict = studies.copy()
    strict.loc[strict["study_id"].isin(doubtful), "rep_display_mode_vr_mr"] = "0"
    reviewed = studies["human_audit_status"].str.startswith("author_review")
    variants = [
        ("all_seven_indicators", rci_of(studies, cols), studies),
        ("doubtful_display_mode_counted_as_omitted", rci_of(strict, cols), studies),
        ("without_display_mode", rci_of(studies, no_display), studies),
        ("author_reviewed_sample_all_seven", rci_of(studies[reviewed], cols), studies[reviewed]),
        ("author_reviewed_sample_without_display_mode", rci_of(studies[reviewed], no_display), studies[reviewed]),
    ]
    sens_rows = []
    for name, v, base in variants:
        for stratum, idx in [("overall", base.index)] + [(str(y), g.index) for y, g in base.groupby("publication_year")]:
            x = v.loc[idx]
            sens_rows.append({
                "variant": name, "stratum": stratum, "n_studies": int(len(x)),
                "rci_mean": round(float(x.mean()), 2), "rci_sd": round(float(x.std(ddof=1)), 2) if len(x) > 1 else 0.0,
                "rci_median": round(float(x.median()), 2), "rci_q1": round(float(x.quantile(0.25)), 2), "rci_q3": round(float(x.quantile(0.75)), 2),
                "n_rci_zero": int((x == 0).sum()), "pct_rci_zero": round(float(100 * (x == 0).mean()), 1),
            })
    sens_df = pd.DataFrame(sens_rows)
    sens_df.to_csv(OUT_TAB / "rq2_rci_sensitivity.csv", index=False)

    # Tabla 3: Anomalías psicométricas y de reporte documental (RQ2)
    ssq_arms = arms[arms["instrument"] == "SSQ"]
    ssq_studies_n = int(ssq_arms["study_id"].nunique())
    ssq_amb_arms = ssq_arms[ssq_arms["scale_formula_enum"] == "SSQ_unspecified_ambiguous"]
    ssq_dw_sids = sorted(
        arms[(arms["instrument"] == "SSQ") & ((arms["score_mean_num"] > 235.62) | (arms["score_median_num"] > 235.62))]["study_id"].unique().tolist()
    )
    ssq_misw_sids = sorted(arms[arms["scale_formula_enum"] == "SSQ_subscale_sum_misweighted_0_651.84"]["study_id"].unique().tolist())
    ssq_other_sids = sorted(arms[(arms["instrument"] == "SSQ") & (arms["scale_formula_enum"] == "other_documented")]["study_id"].unique().tolist())
    fig_only_arms = arms[arms["score_source_location"] == "figure_only_unextractable"]
    no_score_arms = arms[(arms["score_mean"] == "NR") & (arms["score_median"] == "NR") & (arms["score_source_location"] != "figure_only_unextractable")]
    ref_not_sup_sids = sorted({
        sid for sid, info in val_rep["studies"].items()
        for f in info["findings"] if f["code"] == "REFRESH_NOT_SUPPORTED"
    } & set(arms[arms["refresh_hz_configured"] != "NR"]["study_id"]))
    rep_out_sids = sorted({
        sid for sid, info in val_rep["studies"].items()
        for f in info["findings"] if f["code"] == "REP_ZERO_OUTSIDE_SNIPPET"
    })
    kin_studies = studies[studies["kin_cluster_id"] != "NR"]
    omitted_hmd_n = int((no_hmd["class"] == "b_model_omitted").sum())

    anom_rows = [
        ("SSQ_unspecified_ambiguous", int(ssq_amb_arms["study_id"].nunique()), int(len(ssq_amb_arms)),
         f"{100*ssq_amb_arms['study_id'].nunique()/ssq_studies_n:.1f}% of {ssq_studies_n} SSQ studies omit scoring formula (auto-excluded from RQ3)"),
        ("SSQ_double_weighted_gt_235.62", len(ssq_dw_sids),
         int(((arms["instrument"] == "SSQ") & ((arms["score_mean_num"] > 235.62) | (arms["score_median_num"] > 235.62))).sum()),
         f"Double-weighted SSQ scores exceeding Kennedy max 235.62: {', '.join(ssq_dw_sids)}"),
        ("SSQ_subscale_sum_misweighted_0_651.84", len(ssq_misw_sids),
         int((arms["scale_formula_enum"] == "SSQ_subscale_sum_misweighted_0_651.84").sum()),
         f"Explicitly sums weighted subscales instead of Kennedy x3.74: {', '.join(ssq_misw_sids)}"),
        ("SSQ_other_documented_nonstandard", len(ssq_other_sids),
         int(((arms["instrument"] == "SSQ") & (arms["scale_formula_enum"] == "other_documented")).sum()),
         "Non-standard SSQ variants (0–179.52, 5-pt Likert, log10-transformed, pediatric CSSQ/Peds SSQ, double-weighted)"),
        ("figure_only_unextractable", int(fig_only_arms["study_id"].nunique()), int(len(fig_only_arms)),
         "Quantitative outcomes plotted exclusively in figures without printed values"),
        ("no_total_score_printed_NO_SCORE", int(no_score_arms["study_id"].nunique()), int(len(no_score_arms)),
         "Subscales only, qualitative summaries, external supplement CSV, or PDF table omission"),
        ("REFRESH_NOT_SUPPORTED", len(ref_not_sup_sids), int((arms["study_id"].isin(ref_not_sup_sids) & (arms["refresh_hz_configured"] != "NR")).sum()),
         f"Extracted Hz not listed for the stated HMD in Dataset A (see audit/opus_final_audit.md): {', '.join(ref_not_sup_sids)}"),
        ("REP_ZERO_OUTSIDE_SNIPPET", len(rep_out_sids), int(val_rep["summary"]["codes"].get("warning:REP_ZERO_OUTSIDE_SNIPPET", 0)),
         "Coverage guardrail hits outside 24 KB snippet (mostly intro/background or FPS=First-Person Shooter)"),
        ("kin_cluster_overlap_flagged", int(len(kin_studies)), int(kin_studies["kin_cluster_id"].nunique()),
         f"{len(kin_studies)} studies grouped into {kin_studies['kin_cluster_id'].nunique()} Level-3 kin clusters (KC01–KC07); human verification pending"),
        ("stage3b_hmd_model_not_identified", count_adjudicated_omissions(), count_adjudicated_omissions(),
         f"HMD-exposure studies with no identifiable model after LLM re-reading of the {omitted_hmd_n} rule-flagged Stage 3B records (audit/no_commercial_hmd_llm_adjudication.csv; no human verification)"),
    ]
    anom_df = pd.DataFrame(anom_rows, columns=["anomaly_type", "n_studies", "n_rows_or_clusters", "description"])
    anom_df.to_csv(OUT_TAB / "rq2_psychometric_and_reporting_anomalies.csv", index=False)

    # Figura 3: 3 paneles (A: Distribución RCI_pct, B: Mapa de calor de omisiones por año × parámetro, C: Tendencia 2020–2026 + Venue)
    fig = plt.figure(figsize=(16.2, 5.6))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.0, 1.45, 1.15], wspace=0.52)

    # Panel A: Distribución de RCI_pct
    ax1 = fig.add_subplot(gs[0])
    bins = [-0.1, 0.1, 15, 30, 45, 60, 75, 100.1]
    labels_b = ["0%", "1–15%", "16–30%", "31–45%", "46–60%", "61–75%", "76–100%"]
    cats = pd.cut(studies["rci_pct"], bins=bins, labels=labels_b)
    cnts = cats.value_counts().reindex(labels_b, fill_value=0)
    bar_cols = ["#D55E00"] + ["#0072B2"] * (len(labels_b) - 1)
    x_pos = np.arange(len(labels_b))
    ax1.bar(x_pos, cnts.values, color=bar_cols, edgecolor="white", width=0.72)
    for i, c in enumerate(cnts.values):
        if c > 0:
            ax1.text(i, c + 2.5, f"{c}\n({100*c/len(studies):.0f}%)", ha="center", va="bottom", fontsize=7.5)
    ax1.set_xticks(x_pos)
    ax1.set_xticklabels(labels_b, rotation=28, ha="right", fontsize=8)
    ax1.set_ylim(0, cnts.max() * 1.24)
    ax1.set_ylabel(f"Number of Studies (N = {len(studies)})")
    ax1.set_xlabel("Applicability-Adjusted RCI (%)")
    ax1.set_title("A. Distribution of Hardware RCI (%)", loc="left", pad=8)
    ax1.text(0.97, 0.94,
             f"Mean: {studies['rci_pct'].mean():.1f}%\nMedian: {studies['rci_pct'].median():.1f}%\nIQR: {studies['rci_pct'].quantile(0.25):.1f}–{studies['rci_pct'].quantile(0.75):.1f}%\nZero-report: {100*(studies['rci_pct']==0).mean():.1f}%",
             transform=ax1.transAxes, ha="right", va="top", fontsize=7.9,
             bbox=dict(boxstyle="round,pad=0.35", facecolor="#F8F9FA", edgecolor="#CCCCCC"))
    ax1.grid(axis="y", linestyle="--", alpha=0.35)

    # Panel B: Mapa de calor de tasa de OMISIÓN (% de aplicables omitidos) por parámetro × año (2020–2026) + Overall
    ax2 = fig.add_subplot(gs[1])
    years = sorted(studies["publication_year"].unique())
    all_inds = REP_COLS + [("rep_mtp_latency_measured", "MTP Latency (adv.)")]
    mat = np.zeros((len(all_inds), len(years) + 1))
    for r_i, (col, _) in enumerate(all_inds):
        for c_i, yr in enumerate(years):
            g = studies[studies["publication_year"] == yr]
            if col == "rep_mtp_latency_measured":
                mat[r_i, c_i] = 100.0 * (~g["mtp_bool"]).mean()
            else:
                s = g[col].astype(str)
                app = s.isin(["0", "1"])
                mat[r_i, c_i] = 100.0 * (s[app] == "0").mean() if app.any() else np.nan
        # Columna final: Overall
        if col == "rep_mtp_latency_measured":
            mat[r_i, -1] = 100.0 * (~studies["mtp_bool"]).mean()
        else:
            s = studies[col].astype(str)
            app = s.isin(["0", "1"])
            mat[r_i, -1] = 100.0 * (s[app] == "0").mean()

    im = ax2.imshow(mat, cmap="YlOrRd", vmin=20, vmax=100, aspect="auto")
    ax2.set_xticks(np.arange(len(years) + 1))
    ax2.set_xticklabels([str(y) for y in years] + ["All"], fontsize=8.2)
    ax2.set_yticks(np.arange(len(all_inds)))
    ax2.set_yticklabels([lbl for _, lbl in all_inds], fontsize=8.2)
    for r_i in range(mat.shape[0]):
        for c_i in range(mat.shape[1]):
            val = mat[r_i, c_i]
            if np.isfinite(val):
                txt_col = "white" if val >= 82 else "#1A1A1A"
                weight = "bold" if c_i == mat.shape[1] - 1 else "normal"
                ax2.text(c_i, r_i, f"{val:.0f}%", ha="center", va="center", color=txt_col, fontsize=7.5, fontweight=weight)
            else:
                ax2.text(c_i, r_i, "NA", ha="center", va="center", color="#777777", fontsize=7.2)
    ax2.axvline(len(years) - 0.5, color="white", lw=2.5)
    ax2.set_title("B. Omission Rate (%) Among Applicable Studies", loc="left", pad=8)
    cbar = fig.colorbar(im, ax=ax2, fraction=0.042, pad=0.03)
    cbar.set_label("Omitted (%)", fontsize=8)
    cbar.ax.tick_params(labelsize=7.5)

    # Panel C: Tendencia anual + Contraste por Venue
    ax3 = fig.add_subplot(gs[2])
    yr_sub = yr_venue_df[yr_venue_df["stratum_type"] == "publication_year"].copy()
    yr_sub["yr"] = yr_sub["stratum"].astype(int)
    ax3.fill_between(yr_sub["yr"], yr_sub["rci_q1"], yr_sub["rci_q3"], color="#0072B2", alpha=0.16, label="IQR (Q1–Q3)")
    ax3.plot(yr_sub["yr"], yr_sub["rci_mean"], "-o", color="#0072B2", lw=2.0, markersize=5.5, label="Mean RCI (%)")
    ax3.plot(yr_sub["yr"], yr_sub["rci_median"], "--^", color="#D55E00", lw=1.6, markersize=5.5, label="Median RCI (%)")
    sens = pd.read_csv(OUT_TAB / "rq2_rci_sensitivity.csv", dtype={"stratum": str})
    nd = sens[(sens["variant"] == "without_display_mode") & (sens["stratum"] != "overall")]
    ax3.plot(nd["stratum"].astype(int), nd["rci_mean"], ":s", color="#4D4D4D", lw=1.6, markersize=4.5, label="Mean RCI without the display-mode indicator (%)")
    ax3.set_xticks(yr_sub["yr"])
    ax3.set_ylim(-2, 56)
    ax3.set_xlabel("Publication Year")
    ax3.set_ylabel("RCI (%)")
    ax3.set_title("C. Temporal Trend & Venue Contrast", loc="left", pad=8)
    ax3.grid(axis="y", linestyle="--", alpha=0.35)
    ax3.legend(loc="upper left", frameon=False, fontsize=7.5)

    # Inset comparativo Journal vs Conference vs Preprint (sin solapar leyenda)
    ven_sub = yr_venue_df[yr_venue_df["stratum_type"] == "venue_type"].set_index("stratum")
    ven_lines = ["Venue Mean / Med RCI:"]
    for vt, short in [("journal", "Journal"), ("conference", "Conf."), ("preprint_repo", "Preprint")]:
        if vt in ven_sub.index:
            r = ven_sub.loc[vt]
            ven_lines.append(f"• {short} (n={int(r['n_studies'])}): {r['rci_mean']:.1f}% / {r['rci_median']:.1f}%")
    ax3.text(0.98, 0.79, "\n".join(ven_lines), transform=ax3.transAxes, ha="right", va="top", fontsize=7.2,
             bbox=dict(boxstyle="round,pad=0.32", facecolor="#F8F9FA", edgecolor="#CCCCCC"))

    save_fig(fig, "fig3_rci_heatmap_and_trend")

    return {
        "rci_mean": round(float(studies["rci_pct"].mean()), 2),
        "rci_sd": round(float(studies["rci_pct"].std(ddof=1)), 2),
        "rci_median": round(float(studies["rci_pct"].median()), 2),
        "rci_iqr": [round(float(studies["rci_pct"].quantile(0.25)), 2), round(float(studies["rci_pct"].quantile(0.75)), 2)],
        "rci_max": round(float(studies["rci_pct"].max()), 2),
        "pct_rci_zero": round(float(100 * (studies["rci_pct"] == 0).mean()), 1),
        "n_rci_zero": int((studies["rci_pct"] == 0).sum()),
        "n_rci_gt_zero": int((studies["rci_pct"] > 0).sum()),
        "n_mtp_latency_measured": mtp1,
        "sensitivity": sens_df[sens_df["stratum"] == "overall"].drop(columns="stratum").to_dict("records"),
        "n_doubtful_display_mode": int(len(doubtful)),
        "by_venue": yr_venue_df[yr_venue_df["stratum_type"] == "venue_type"][["stratum", "n_studies", "rci_mean", "rci_median", "pct_rci_zero"]].to_dict("records"),
        "by_indicator": ind_df[["indicator", "applicable_n", "reported_1", "reported_pct_of_applicable", "omitted_pct_of_applicable"]].to_dict("records"),
        "ssq_studies_total": ssq_studies_n,
        "ssq_ambiguous_studies": int(ssq_amb_arms["study_id"].nunique()),
        "ssq_ambiguous_rows": int(len(ssq_amb_arms)),
        "ssq_double_weighted_studies": ssq_dw_sids,
        "refresh_not_supported_studies": ref_not_sup_sids,
    }


def analyze_rq3(specs, studies, arms):
    # Enriquecer brazos con specs de Dataset A y año de estudio
    df = arms.merge(
        specs[["hmd_id", "model_name", "manufacturer", "architecture", "lens_type", "display_type", "weight_g_full_headworn", "release_year_num"]],
        on="hmd_id", how="left"
    ).merge(
        studies[["study_id", "doi", "publication_year", "design_type", "experimental_intent", "kin_cluster_id"]],
        on="study_id", how="left"
    )

    # 1. Sub-tabla dedicada a estudios intra-papel head-to-head multi-HMD
    hmd_n = df.groupby("study_id")["hmd_id"].nunique()
    h2h_ids = sorted(hmd_n[hmd_n >= 2].index.tolist())
    h2h = df[df["study_id"].isin(h2h_ids)].sort_values(["study_id", "arm_id", "instrument", "score_timing"]).copy()
    h2h_cols = [
        "study_id", "doi", "publication_year", "design_type", "experimental_intent",
        "arm_id", "cohort_group_id", "n_arm_analyzed", "hmd_id", "model_name",
        "architecture", "lens_type", "display_type", "weight_g_full_headworn",
        "mode_vr_mr", "locomotion_type", "exposure_min", "mitigation_active",
        "instrument", "scale_formula_enum", "score_timing",
        "score_mean", "score_sd", "score_median", "score_iqr", "score_source_location", "quote_outcome",
    ]
    h2h[h2h_cols].to_csv(OUT_TAB / "head_to_head_multi_hmd.csv", index=False)

    # 2. Tabla RQ3 estrictamente separada por (instrument, scale_formula_enum, score_timing, central_tendency)
    # Excluye automáticamente SSQ_unspecified_ambiguous según PROTOCOL.md §6.2
    clean = df[df["scale_formula_enum"] != "SSQ_unspecified_ambiguous"].copy()
    summary_rows = []
    for central, col_val in [("mean", "score_mean_num"), ("median", "score_median_num")]:
        sub = clean[clean[col_val].notna()].copy()
        for (inst, form, timing), g in sub.groupby(["instrument", "scale_formula_enum", "score_timing"]):
            for strat_label, sg in [("overall", g)] + [
                (f"mitigation={str(m).lower()}", mg) for m, mg in g.groupby("mitigation_bool")
            ] + [
                (f"arch={a}", ag) for a, ag in g.groupby("architecture")
            ]:
                vals = sg[col_val].values.astype(float)
                wts = sg["n_arm_num"].values.astype(float)
                summary_rows.append({
                    "instrument": inst,
                    "scale_formula_enum": form,
                    "score_timing": timing,
                    "central_tendency": central,
                    "stratum": strat_label,
                    "n_arm_rows": int(len(sg)),
                    "n_unique_studies": int(sg["study_id"].nunique()),
                    "n_arms_with_n": int(np.isfinite(wts).sum()),
                    "total_n_arm_sum": int(np.nansum(wts)) if np.isfinite(wts).any() else 0,
                    "unweighted_mean": round(float(np.mean(vals)), 2),
                    "unweighted_median": round(float(np.median(vals)), 2),
                    "weighted_mean_by_n": round(weighted_mean(vals, wts), 2),
                    "weighted_median_by_n": round(weighted_median(vals, wts), 2),
                    "min_score": round(float(np.min(vals)), 2),
                    "max_score": round(float(np.max(vals)), 2),
                })
    rq3_df = pd.DataFrame(summary_rows).sort_values(
        ["instrument", "scale_formula_enum", "score_timing", "central_tendency", "stratum"]
    )
    rq3_df.to_csv(OUT_TAB / "rq3_outcomes_summary.csv", index=False)

    # 3. Figura 4: 6 paneles estrictamente homogéneos (sin SSQ_unspecified_ambiguous, sin tests sobre brazos dependientes)
    panels = [
        ("A. SSQ Kennedy (0–235.62)\npost_absolute · Mean", "SSQ", "SSQ_kennedy_weighted_0_235.62", ["post_absolute"], "score_mean_num", "Mean SSQ Score"),
        ("B. SSQ Kennedy (0–235.62)\npost_absolute · Median", "SSQ", "SSQ_kennedy_weighted_0_235.62", ["post_absolute"], "score_median_num", "Median SSQ Score"),
        ("C. SSQ Raw Sum (0–48)\npost_absolute · Mean", "SSQ", "SSQ_raw_sum_0_48", ["post_absolute"], "score_mean_num", "Mean SSQ Raw Score"),
        ("D. VRSQ Kim (0–100)\npost_absolute · Mean", "VRSQ", "VRSQ_kim_0_100", ["post_absolute"], "score_mean_num", "Mean VRSQ Score"),
        ("E. CSQ-VR (6–42)\npost_absolute · Mean", "CSQ_VR", "CSQ_VR_6_42", ["post_absolute"], "score_mean_num", "Mean CSQ-VR Score"),
        ("F. FMS (0–20)\nin_situ_peak / final / post · Mean", "FMS", "FMS_0_20", ["in_situ_peak", "in_situ_final", "post_absolute"], "score_mean_num", "Mean FMS Score"),
    ]

    fig, axes = plt.subplots(2, 3, figsize=(15.0, 8.6))
    rng = np.random.default_rng(42)

    for ax, (title, inst, form, timings, col_val, ylabel) in zip(axes.flat, panels):
        sub = clean[
            (clean["instrument"] == inst)
            & (clean["scale_formula_enum"] == form)
            & (clean["score_timing"].isin(timings))
            & (clean[col_val].notna())
        ].copy()

        if len(timings) > 1:
            # Panel F: agrupar por score_timing para no mezclar in_situ_peak, in_situ_final y post_absolute
            groups = [(t, sub[sub["score_timing"] == t]) for t in timings if len(sub[sub["score_timing"] == t]) > 0]
            x_labels = [t.replace("in_situ_", "in-situ\n").replace("post_absolute", "post\nabsolute") for t, _ in groups]
        else:
            arch_order = ["tethered_pcvr", "hybrid_standalone_pcvr", "standalone", "tethered_console"]
            groups = [(a, sub[sub["architecture"] == a]) for a in arch_order if len(sub[sub["architecture"] == a]) > 0]
            x_labels = [
                a.replace("hybrid_standalone_pcvr", "Hybrid\n(SA/PCVR)")
                 .replace("tethered_pcvr", "Tethered\nPCVR")
                 .replace("standalone", "Standalone")
                 .replace("tethered_console", "Console")
                for a, _ in groups
            ]

        for xi, (_, g) in enumerate(groups):
            vals = g[col_val].values.astype(float)
            ns = g["n_arm_num"].fillna(20.0).values.astype(float)
            sizes = np.clip(ns * 2.2, 24, 240)
            jitter = rng.uniform(-0.18, 0.18, size=len(g))
            for v, sz, jit, mit in zip(vals, sizes, jitter, g["mitigation_bool"].values):
                ax.scatter(
                    xi + jit, v, s=sz,
                    color=PALETTE["mit_true"] if mit else PALETTE["mit_false"],
                    alpha=0.72, edgecolors="#1A1A1A", linewidths=0.6, zorder=3
                )
            # Diamante con resumen ponderado por n_arm_analyzed
            w_center = weighted_median(vals, g["n_arm_num"].values.astype(float)) if "median" in col_val else weighted_mean(vals, g["n_arm_num"].values.astype(float))
            ax.scatter([xi], [w_center], marker="D", s=62, color="#111111", zorder=5)
            ax.text(xi, ax.get_ylim()[0], "", fontsize=1)

        ax.set_xticks(range(len(groups)))
        ax.set_xticklabels([f"{lbl}\n(k={len(g)}, s={g['study_id'].nunique()})" for lbl, (_, g) in zip(x_labels, groups)], fontsize=8)
        ax.set_ylabel(ylabel, fontsize=8.8)
        ax.set_title(f"{title} (k={len(sub)}, s={sub['study_id'].nunique()})", loc="left", fontsize=9.6, pad=6)
        ax.grid(axis="y", linestyle="--", alpha=0.35)

    handles = [
        plt.Line2D([0], [0], marker="o", color="w", markerfacecolor=PALETTE["mit_false"], markeredgecolor="#1A1A1A", markersize=7.5, label="Mitigation inactive (control / baseline)"),
        plt.Line2D([0], [0], marker="o", color="w", markerfacecolor=PALETTE["mit_true"], markeredgecolor="#1A1A1A", markersize=7.5, label="Mitigation active"),
        plt.Line2D([0], [0], marker="D", color="w", markerfacecolor="#111111", markersize=7, label="n-weighted center (mean / median)"),
    ]
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, -0.01), ncol=3, frameon=False, fontsize=9)
    fig.suptitle("RQ3: Descriptive Score Distributions in Psychometrically Homogeneous Strata\n(Bubble area ∝ n_arm_analyzed; SSQ_unspecified_ambiguous excluded; no cross-arm inferential tests)",
                 fontsize=11.5, fontweight="bold", y=1.01)
    fig.tight_layout(rect=[0, 0.04, 1, 0.96])
    save_fig(fig, "fig4_outcomes_by_scale")

    # Resumen clave RQ3 para summary_metrics.json
    key_strata = {}
    for _, r in rq3_df[rq3_df["stratum"] == "overall"].iterrows():
        if r["n_arm_rows"] >= 7:
            k = f"{r['instrument']}|{r['scale_formula_enum']}|{r['score_timing']}|{r['central_tendency']}"
            key_strata[k] = {
                "n_arm_rows": int(r["n_arm_rows"]),
                "n_unique_studies": int(r["n_unique_studies"]),
                "weighted_mean_by_n": r["weighted_mean_by_n"],
                "weighted_median_by_n": r["weighted_median_by_n"],
                "unweighted_mean": r["unweighted_mean"],
                "unweighted_median": r["unweighted_median"],
            }

    return {
        "dropout_handling_rows": arms["dropout_handling"].value_counts().to_dict(),
        "head_to_head_multi_hmd_count": len(h2h_ids),
        "head_to_head_study_ids": h2h_ids,
        "clean_scored_arm_rows_excl_ambiguous": int(len(clean[(clean["score_mean_num"].notna()) | (clean["score_median_num"].notna())])),
        "excluded_ambiguous_scored_rows": int(len(df[(df["scale_formula_enum"] == "SSQ_unspecified_ambiguous") & ((df["score_mean_num"].notna()) | (df["score_median_num"].notna()))])),
        "key_homogeneous_strata": key_strata,
    }


def participants(studies):
    n = to_num(studies["n_total_analyzed"])
    # KC01–KC04: misma cohorte (audit/kin_cluster_review.csv). Se cuenta una sola vez, con el N mayor.
    same = studies["kin_cluster_id"].isin(["KC01", "KC02", "KC03", "KC04"])
    dup = sum(float(n[g.index].sum() - n[g.index].max()) for _, g in studies[same].groupby("kin_cluster_id") if n[g.index].notna().any())
    return {
        "n_studies_reporting_n": int(n.notna().sum()),
        "sum_analyzed": int(n.sum()),
        "sum_analyzed_without_confirmed_duplicates": int(n.sum() - dup),
        "median_n": float(n.median()),
        "iqr_n": [float(n.quantile(0.25)), float(n.quantile(0.75))],
        "by_intent": studies["experimental_intent"].value_counts().to_dict(),
        "by_design": studies["design_type"].value_counts().to_dict(),
        "peer_reviewed": int(studies["peer_reviewed_bool"].sum()),
        "by_format": studies["fulltext_format"].value_counts().to_dict(),
        "participant_vision_screened": int((studies["participant_vision_screened"].str.lower() == "true").sum()),
    }


def main() -> int:
    OUT_TAB.mkdir(parents=True, exist_ok=True)
    OUT_FIG.mkdir(parents=True, exist_ok=True)
    specs, studies, arms, cands, screen, no_hmd, val_rep, excl_df, corrections = load_data()

    metrics = {
        "protocol_version": "1.1",
        "data_version": "1.1",
        "prisma": build_prisma(cands, screen, studies, arms, excl_df, no_hmd),
        "rq1": analyze_rq1(specs, studies, arms),
        "rq2": analyze_rq2(studies, arms, no_hmd, val_rep, corrections),
        "rq3": analyze_rq3(specs, studies, arms),
        "participants": participants(studies),
        "kin_clusters": {
            "n_clusters": int(studies[studies["kin_cluster_id"] != "NR"]["kin_cluster_id"].nunique()),
            "n_studies_in_clusters": int((studies["kin_cluster_id"] != "NR").sum()),
            "clusters": {
                kc: sorted(g["study_id"].tolist())
                for kc, g in studies[studies["kin_cluster_id"] != "NR"].groupby("kin_cluster_id")
            },
        },
    }
    (OUT_RES / "summary_metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Generado {OUT_RES / 'summary_metrics.json'}")
    print(f"Tablas en {OUT_TAB}: {len(list(OUT_TAB.glob('*.csv')))} CSV")
    print(f"Figuras en {OUT_FIG}: {len(list(OUT_FIG.glob('*.png')))} PNG + {len(list(OUT_FIG.glob('*.svg')))} SVG")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
