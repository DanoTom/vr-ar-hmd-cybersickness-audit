#!/usr/bin/env python3
"""Agrupa los candidatos que pasan a extracción en lotes de 20 con un extracto de hasta 24 KB por estudio.

El extracto prioriza, en este orden:
  1. Abstract;
  2. párrafos y tablas (fuera de OTHER) que mencionan HMDs comerciales, parámetros de hardware (rep_*)
     o las 6 escalas objetivo (SSQ, VRSQ, FMS, CSQ-VR, MISC, MSAQ);
  3. demografía, diseño, postura/locomoción, duración y abandonos en Methods/Results/Table;
  4. menciones de HMDs/escalas/indicadores que hayan caído en OTHER (p. ej. PDFs sin encabezados);
  5. resto de contenido relevante, dejando al final tablas/párrafos de otros cuestionarios
     (NASA-TLX, UEQ-S, IPQ, SAM, SUS, IMI, GEQ) y secciones OTHER.
`coverage` guarda cuántas menciones de cada indicador hay en el texto completo y cuántas entraron
al extracto: sin eso, un rep_* = 0 causado por el recorte sería indistinguible de una omisión del paper.
"""
import argparse
import csv
import hashlib
import json
import re
import sys
from pathlib import Path

from fulltext_utils import index_fulltext, load_blocks, pick, read_log, select

ROOT = Path(__file__).resolve().parent.parent
MAX_BYTES = 24_000
TABLE_BYTES = 4_500
CHUNK_BYTES = 900
ABSTRACT_QUOTA = 1_600

INDICATORS = {
    "rep_execution_mode": r"stand-?alone|untethered|tethered|air ?link|(?:oculus|quest|usb|steam) ?link|link cable|"
                          r"virtual desktop|wireless(?:ly)?|wi-?fi|stream(?:ed|ing)",
    "rep_display_mode_vr_mr": r"pass-?through|see-?through|mixed reality|augmented reality|fully immersive|opaque",
    "rep_refresh_configured": r"\d{2,3}(?:\.\d+)? ?hz\b|refresh rate",
    "rep_render_fps_or_reprojection": r"\bfps\b|frames? per second|frame ?-?rate|reprojection|space ?warp|dropped frames",
    "rep_ipd_handling": r"\bipd\b|inter-?pupillary",
    "rep_optics_eye_relief_fov": r"eye relief|field[- ]of[- ]view|\bfov\b|spacer|prescription (?:lens|insert)|lens insert",
    "rep_ergonomics_accessories_weight": r"head ?strap|elite strap|halo strap|counter-?weight|facial interface|face (?:cushion|cover)|"
                                         r"(?:mounted|attached|fixed) (?:on|to|onto) the (?:headset|hmd|head-mounted)",
}
INDICATOR_RX = {k: re.compile(v, re.I) for k, v in INDICATORS.items()}
HMD_RX = re.compile(
    r"\b(?:oculus|meta\s+quest|quest\s*(?:1|2|3s?|pro|ii|iii)|rift(?:\s*(?:cv1|dk[12]|s))?|oculus\s+go|"
    r"htc\s+vive|vive\s*(?:pro(?:\s*(?:2|eye))?|cosmos(?:\s+elite)?|focus(?:\s*(?:plus|\+|3|vision))?|xr\s+elite|flow)|"
    r"pico[\s-]*(?:neo[\s-]*[123]|g[123](?:\s*4k)?|4(?:\s*(?:pro|ultra|enterprise))?|goblin)|"
    r"valve\s+index|steam\s+frame|hp\s+reverb(?:\s+g[12](?:\s+omnicept)?)?|varjo\s*(?:aero|vr-?[123]|xr-?[134])|"
    r"pimax\s*(?:4k|5k|8k|artisan|crystal|vision)|playstation\s*vr|ps\s*vr\s*2?|hololens(?:\s*[12])?|"
    r"magic\s+leap(?:\s*[12]|\s+one)?|apple\s+vision\s+pro|samsung\s*(?:hmd\s*)?(?:odyssey\+?|galaxy\s+xr|gear\s*vr)|"
    r"lenovo\s+(?:explorer|mirage\s+solo|thinkreality)|epson\s+moverio|sensics\s+zsight|zsight|"
    r"bigscreen\s+beyond|dpvr|xtal|fove\s*0?|starvr)\b",
    re.I,
)
SCALE_RX = re.compile(
    r"\b(?:ssq|vrsq|fms|csq-?vr|csq|misc|msaq|"
    r"simulator\s+sickness\s+questionnaires?|virtual\s+reality\s+sickness\s+questionnaires?|"
    r"fast\s+motion\s+sickness|cybersickness\s+in\s+virtual\s+reality|misery\s+scale|"
    r"motion\s+illness\s+symptoms?\s+classification|motion\s+sickness\s+assessment\s+questionnaires?)\b",
    re.I,
)
EXTRA_HW_RX = re.compile(r"motion-to-photon|\blatency\b|\bstrap\b|headset|\bhmd\b|head-mounted", re.I)
DEMO_DESIGN_RX = re.compile(
    r"\b(?:participants?|subjects?|recruited|enrolled|sample|age|female|male|gender|sex|"
    r"vision|corrected-to-normal|withdr\w*|dropped?\s+out|dropout|discontinu\w*|attrition|excluded|"
    r"within-?subjects?|between-?subjects?|mixed[- ]factorial|counterbalanc\w*|"
    r"seated|sitting|standing|walking|supine|teleport\w*|joystick|locomotion|minutes?|duration|exposure|"
    r"cybersickness|simulator\s+sickness|vr\s+sickness|vims|nausea|oculomotor|disorientation)\b",
    re.I,
)
STAT_RX = re.compile(r"\bmean\b|median|\bsd\b|\biqr\b|±|\bm ?=", re.I)
OTHER_Q_RX = re.compile(
    r"\b(?:nasa[- ]?tlx|task\s+load\s+index|ueq-?s?|user\s+experience\s+questionnaire|"
    r"ipq|igroup\s+presence|\bsam\b|self-?assessment\s+manikin|\bsus\b|system\s+usability\s+scale|"
    r"\bimi\b|intrinsic\s+motivation|\bgeq\b|game\s+experience\s+questionnaire|"
    r"mini-?cex|mental\s+rotation\s+test|\bmrt\b|\bvviq\b|vividness\s+of\s+visual\s+imagery|"
    r"presence\s+questionnaire|\btam\s*3?\b|\bveq\b|virtual\s+embodiment\s+questionnaire)\b",
    re.I,
)
SENT_SPLIT_RX = re.compile(r"(?<=[.!?])\s+(?=[A-Z(\[])")
size = lambda s: len(s.encode("utf-8"))
hits = lambda rx, s: len(rx.findall(s))


def chunk(text, kind):
    """Parte en frases (o filas) sin cortar por la mitad."""
    if kind == "table":
        out, used = [], 0
        for i, line in enumerate(text.split("\n")):
            if used + size(line) + 1 <= TABLE_BYTES:
                out.append(line)
                used += size(line) + 1
            elif i < 2:  # título o encabezado desmedido: no aporta
                continue
        return ["\n".join(out)] if out else []
    chunks, cur = [], ""
    for sent in SENT_SPLIT_RX.split(text):
        while size(sent) > CHUNK_BYTES:  # frase desmedida (texto de PDF sin puntuación): cortar en un espacio
            cut = sent[:CHUNK_BYTES // 2].rfind(" ") if " " in sent[:CHUNK_BYTES // 2] else CHUNK_BYTES // 2
            chunks += [c for c in (cur, sent[:cut]) if c]
            cur, sent = "", sent[cut:].strip()
        if cur and size(cur) + size(sent) + 1 > CHUNK_BYTES:
            chunks.append(cur)
            cur = sent
        else:
            cur = f"{cur} {sent}".strip()
    return chunks + ([cur] if cur else [])


def make_snippet(blocks):
    # Cada unidad guarda: (orden, bloque, clase, título, texto, rel, hmd, scale, hw, demo, other_q, ind_counts)
    units = []
    ind_keys = list(INDICATOR_RX)
    for b_id, b in enumerate(blocks):
        cls = "table" if b.kind == "table" else b.cls
        for t in chunk(b.text, b.kind):
            ind_c = tuple(hits(INDICATOR_RX[k], t) for k in ind_keys)
            hmd = hits(HMD_RX, t)
            scale = hits(SCALE_RX, t)
            hw = sum(ind_c) + hits(EXTRA_HW_RX, t)
            demo = hits(DEMO_DESIGN_RX, t)
            stat = hits(STAT_RX, t) if cls in ("results", "table") else 0
            other_q = hits(OTHER_Q_RX, t)
            rel = hmd + scale + hw + demo + stat
            units.append((len(units), b_id, cls, b.title, t, rel, hmd, scale, hw, demo, other_q, ind_c))
    chosen, used = {}, 0

    def add(u):
        nonlocal used
        cost = size(u[4]) + size(f"\n\n## [{u[2].upper()}] {u[3]}\n")  # cota superior: un encabezado por unidad
        if u[0] in chosen or used + cost > MAX_BYTES:
            return 0
        chosen[u[0]] = u
        used += cost
        return cost

    is_core = lambda u: u[2] in ("methods", "results", "table")
    is_other_q_only = lambda u: u[10] > 0 and u[6] == 0 and u[7] == 0 and sum(u[11]) == 0

    # Nivel 1: Abstract (hasta ABSTRACT_QUOTA)
    spent_abs = 0
    for u in units:
        if u[2] == "abstract" and spent_abs + size(u[4]) <= ABSTRACT_QUOTA:
            spent_abs += add(u)

    # Nivel 2: HMDs comerciales en Methods / Results / Table (prioridad máxima)
    for u in sorted((u for u in units if is_core(u) and u[6] > 0),
                    key=lambda u: (u[2] != "methods", -u[6], -(u[7] + u[8]), u[0])):
        add(u)

    # Nivel 3: 6 escalas objetivo en Table / Results / Methods (tablas y resultados primero)
    cls_scale_pri = {"table": 0, "results": 1, "methods": 2}
    for u in sorted((u for u in units if is_core(u) and u[7] > 0),
                    key=lambda u: (cls_scale_pri[u[2]], -u[7], -u[5], u[0])):
        add(u)

    # Nivel 4: Indicadores rep_* (hasta 4 mejores unidades por indicador, priorizando Methods > Results/Table > Other)
    cls_ind_pri = {"methods": 0, "results": 1, "table": 1, "abstract": 2, "other": 3}
    for idx in range(len(ind_keys)):
        ranked = sorted((u for u in units if u[11][idx] > 0),
                        key=lambda u: (cls_ind_pri[u[2]], is_other_q_only(u), -u[11][idx], u[0]))
        for u in ranked[:4]:
            add(u)

    # Nivel 5: Demografía, diseño, postura/locomoción, duración y abandonos en Methods/Results/Table (sin tablas de otros cuestionarios)
    for u in sorted((u for u in units if is_core(u) and u[9] > 0 and not is_other_q_only(u)),
                    key=lambda u: (u[2] == "table", -u[9], -u[5], u[0])):
        add(u)

    # Nivel 6: HMDs, escalas o parámetros de hardware que hayan caído en OTHER (p. ej. PDFs con encabezados no estándar)
    for u in sorted((u for u in units if u[2] == "other" and (u[6] > 0 or u[7] > 0 or sum(u[11]) > 0)),
                    key=lambda u: (-(u[6] + u[7]), -u[8], u[0])):
        add(u)

    # Nivel 7: Resto de Methods / Results / Table relevantes que no sean cuestionarios ajenos
    for u in sorted((u for u in units if is_core(u) and u[5] > 0 and not is_other_q_only(u)),
                    key=lambda u: (-u[5], u[0])):
        add(u)

    # Nivel 8 (último recurso): tablas/párrafos de otros cuestionarios y secciones OTHER relevantes
    for u in sorted((u for u in units if u[5] > 0),
                    key=lambda u: (u[2] == "other", is_other_q_only(u), -u[5], u[0])):
        add(u)

    parts, head, prev = [], None, None
    for u in sorted(chosen.values()):
        if (u[2], u[3]) != head:
            head = (u[2], u[3])
            parts.append(f"## [{u[2].upper()}] {u[3]}".rstrip())
            prev = None
        if prev is not None and prev[1] == u[1] and u[0] == prev[0] + 1 and u[2] != "table":
            parts[-1] += " " + u[4]  # trozos contiguos del mismo párrafo vuelven a ser texto corrido
        else:
            parts.append(u[4])
        prev = u
    snippet = "\n\n".join(parts)
    full = "\n".join(b.text for b in blocks)
    return snippet, {k: {"fulltext": hits(rx, full), "snippet": hits(rx, snippet)} for k, rx in INDICATOR_RX.items()}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--log", type=Path, default=ROOT / "data/screening_log.csv")
    ap.add_argument("--fulltext", type=Path, default=ROOT / "data/fulltext")
    ap.add_argument("--specs", type=Path, default=ROOT / "data/hmd_specs_2020_2026.csv")
    ap.add_argument("--prompt", type=Path, default=ROOT / "prompts/extract_study_v1.md")
    ap.add_argument("--schema", type=Path, default=ROOT / "prompts/extraction_schema.json")
    ap.add_argument("--out", type=Path, default=ROOT / "data/batches")
    ap.add_argument("--decision-col")
    ap.add_argument("--include-value", action="append", help="valor(es) que significan 'pasa a extracción'")
    ap.add_argument("--batch-size", type=int, default=20)
    ap.add_argument("--expect", type=int, help="aborta si la cantidad de candidatos no es esta")
    a = ap.parse_args()

    wanted = {v.lower() for v in a.include_value or ["include", "included", "eligible", "pass", "passed", "candidate"]}
    rows = select(read_log(a.log), a.decision_col, wanted, "decision")
    if a.expect and len(rows) != a.expect:
        sys.exit(f"Se esperaban {a.expect} candidatos y hay {len(rows)}. No se escribió nada.")

    find, items, failed = index_fulltext(a.fulltext), [], []
    has_ids = all(pick(r, "study_id") for r in rows)
    rows.sort(key=lambda r: (pick(r, "study_id") if has_ids else "", pick(r, "doi") or pick(r, "arxiv_id"), pick(r, "title")))
    for i, row in enumerate(rows, 1):
        sid = pick(row, "study_id") if has_ids else f"S{i:03d}"
        path = find(row)
        try:
            snippet, coverage = make_snippet(load_blocks(path)) if path else ("", {})
        except Exception as exc:  # un archivo corrupto no debe frenar al resto
            snippet, coverage = "", {}
            print(f"  {sid}: {type(exc).__name__}: {exc}", file=sys.stderr)
        if not snippet:
            failed.append((sid, pick(row, "doi") or pick(row, "title"), "sin archivo" if not path else "sin texto utilizable"))
            continue
        meta = {f: pick(row, f) or "NR" for f in ("doi", "arxiv_id", "source_db", "publication_year", "venue_type", "peer_reviewed",
                                                  "kin_cluster_id", "doi_verified", "fulltext_url", "fulltext_format")}
        items.append({"study_id": sid, "title": pick(row, "title"), "metadata": meta, "fulltext_file": path.name,
                      "snippet_bytes": size(snippet), "coverage": coverage, "snippet": snippet})

    with open(a.specs, encoding="utf-8", newline="") as fh:
        hmd_ids = [r["hmd_id"] for r in csv.DictReader(fh)]
    sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    a.out.mkdir(parents=True, exist_ok=True)
    for old in a.out.glob("batch_*.json"):
        old.unlink()
    batches = [items[i:i + a.batch_size] for i in range(0, len(items), a.batch_size)]
    for n, batch in enumerate(batches, 1):
        doc = {"batch_id": f"batch_{n:02d}", "prompt_file": a.prompt.name, "prompt_hash": sha(a.prompt),
               "schema_hash": sha(a.schema), "hmd_ids": hmd_ids, "items": batch}
        (a.out / f"batch_{n:02d}.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    print(f"Candidatos: {len(rows)} · en lotes: {len(items)} · lotes: {len(batches)} · sin texto: {len(failed)}")
    if items:
        sizes = sorted(i["snippet_bytes"] for i in items)
        print(f"Extracto: mediana {sizes[len(sizes) // 2]} B, máximo {sizes[-1]} B")
        for f in ("source_db", "publication_year", "venue_type", "peer_reviewed", "fulltext_url", "fulltext_format"):
            missing = sum(i["metadata"][f] == "NR" for i in items)
            if missing:
                print(f"  metadato faltante {f}: {missing}")
    for f in failed:
        print("  SIN TEXTO", *f, sep=" | ")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
