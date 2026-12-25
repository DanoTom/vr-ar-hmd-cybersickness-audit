#!/usr/bin/env python3
"""Agrupa los candidatos que pasan a extracción en lotes de 20 con un extracto de hasta 10 KB por estudio.

El extracto prioriza, en este orden:
  1. frases que mencionan alguno de los indicadores rep_* en cualquier parte del texto completo;
  2. Apparatus/Methods, Results y tablas serializadas, con cupo por clase;
  3. lo más relevante de lo que quede.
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
MAX_BYTES = 10_000
TABLE_BYTES = 2_000
CHUNK_BYTES = 700
QUOTA = {"abstract": 700, "methods": 4_000, "results": 2_500, "table": 2_500}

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
RELEVANT = {
    "methods": r"headset|\bhmd\b|head-mounted|oculus|quest|vive|hololens|varjo|pico|index|participants?|\bage\b|female|"
               r"ssq|vrsq|fms|misc\b|msaq|csq|sickness|minutes|within-subject|between-subject|seated|standing|teleport|joystick",
    "results": r"ssq|vrsq|fms|misc\b|msaq|csq|sickness|\bmean\b|median|\bsd\b|\biqr\b|±|\bm ?=|withdr|dropped out|discontinu",
}
RELEVANT["table"] = RELEVANT["results"]
RELEVANT["abstract"] = RELEVANT["other"] = RELEVANT["methods"]
size = lambda s: len(s.encode("utf-8"))
hits = lambda rx, s: len(re.findall(rx, s, re.I))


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
    for sent in re.split(r"(?<=[.!?])\s+(?=[A-Z(\[])", text):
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
    units = []  # (orden, bloque, clase, título, texto, relevancia)
    for b_id, b in enumerate(blocks):
        cls = "table" if b.kind == "table" else b.cls
        units += [(len(units) + i, b_id, cls, b.title, t, hits(RELEVANT[cls], t)) for i, t in enumerate(chunk(b.text, b.kind))]
    chosen, used = {}, 0

    def add(u):
        nonlocal used
        cost = size(u[4]) + size(f"\n\n## [{u[2].upper()}] {u[3]}\n")  # cota superior: un encabezado por unidad
        if u[0] in chosen or used + cost > MAX_BYTES:
            return 0
        chosen[u[0]] = u
        used += cost
        return cost

    for rx in INDICATORS.values():
        ranked = sorted((u for u in units if hits(rx, u[4])), key=lambda u: (u[2] != "methods", -hits(rx, u[4]), u[0]))
        for u in ranked[:2]:
            add(u)
    by_rank = sorted(units, key=lambda u: (-u[5], u[0]))
    for cls, quota in QUOTA.items():
        spent = sum(size(u[4]) for u in chosen.values() if u[2] == cls)
        for u in by_rank:
            if u[2] == cls and u[5] and spent + size(u[4]) <= quota:
                spent += add(u)
    for u in by_rank:
        if u[5]:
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
    return snippet, {k: {"fulltext": hits(rx, full), "snippet": hits(rx, snippet)} for k, rx in INDICATORS.items()}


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
