#!/usr/bin/env python3
"""Audita los excluidos por `no_commercial_hmd` y separa tres casos:

  a_alias_missing    el texto nombra un modelo comercial concreto: falso negativo del diccionario
  b_model_omitted    usa un HMD (término genérico o marca sola) sin nombrar el modelo
  c_other_display    CAVE, pantalla, móvil, encuesta u otro: exclusión correcta

Ignora la bibliografía: una cita a "HTC Vive" no prueba que el estudio lo haya usado. Tampoco prueba
uso una mención en la introducción, por eso `a` y `b` salen con contexto para revisión humana.
No toca el diccionario de 02_fetch_fulltext_and_screen.py: propone los alias.
"""
import argparse
import csv
import re
import sys
from collections import Counter
from pathlib import Path

from fulltext_utils import index_fulltext, load_blocks, pick, read_log, select

ROOT = Path(__file__).resolve().parent.parent
SEP = r"[\s\-_]*"
# Modelo concreto, con separadores y sufijos laxos para capturar alias que un diccionario literal pierde.
MODELS = SEP.join
MODEL_RX = r"(?<!\w)(?:" + "|".join([
    MODELS(["(?:oculus|meta|facebook)?", r"quest", r"(?:pro|3s|[123])\b"]), MODELS(["oculus", "(?:quest|rift|go)"]) + r"(?:[\s\-]*(?:s|cv1|dk[12]))?\b",
    MODELS(["gear", r"vr\b"]), MODELS(["vive", r"(?:pro|cosmos|focus|xr|elite|flow|eye|tracker)\b"]) + r"(?:[\s\-]*(?:eye|elite|vision|plus|[23]))*",
    MODELS(["(?:oculus|meta|facebook)", r"quest\b"]), MODELS(["rift", r"(?:s|cv1|dk[12])\b"]),
    MODELS(["htc", r"vive\b"]) + r"(?:[\s\-]*(?:pro|cosmos|focus|xr|elite|flow|eye|vision|plus|[23])\b)*", MODELS(["valve", r"index\b"]), MODELS(["(?:hp)?", "reverb"]) + r"(?:[\s\-]*g2)?\b",
    MODELS(["pico", r"(?:g2|neo|[1-4]e?|ultra|goblin)\b"]) + r"(?:[\s\-]*(?:[23]|pro|eye|ultra|enterprise))*",
    MODELS(["(?:playstation|ps)", "vr"]) + r"\s*2?\b", MODELS([r"varjo(?:['’]s)?", r"(?:aero|xr|vr)"]) + r"(?:[\s\-]*[1-4])?",
    MODELS(["pimax", r"(?:crystal|[58]k|artisan|vision|dream)"]), MODELS(["hololens"]) + r"(?:\s*2)?", MODELS(["magic", "leap"]) + r"(?:\s*(?:one|[12]))?",
    MODELS(["(?:apple)?", "vision", r"pro\b"]), MODELS(["lenovo", "(?:explorer|mirage|thinkreality)"]), MODELS(["samsung", r"(?:hmd\s+)?odyssey"]) + r"\+?",
    MODELS(["dpvr"]), MODELS(["(?:xreal|nreal)"]), MODELS(["fove"]) + r"(?:\s*0)?\b", MODELS(["steam", r"frame\b"]), MODELS(["bigscreen", "beyond"]),
]) + ")"
GENERIC_RX = r"\bHMDs?\b|head-?\s?mounted\s+displays?|\b(?:vr|ar|mr|xr|virtual reality|mixed reality)\s+(?:headset|goggles|glasses|helmet)s?|\bheadsets?\b"
# Sensibles a mayúsculas: "Meta" no es "meta-analysis", "HP" no es "hp", "Index" suelto no cuenta.
BRAND_RX = r"\b(?:Oculus|Meta(?!-)(?! (?:analy|regress))|HTC|Vive|VIVE|Pico|PICO|Valve|HP|Sony|Varjo|Pimax|Apple|Lenovo|Samsung|DPVR|XREAL|FOVE|Quest)\b"
# Marcas que solo fabrican visores: nombrarlas sin modelo ya indica un HMD (caso b).
HMD_ONLY = {"Oculus", "Vive", "VIVE", "Varjo", "Pimax", "DPVR", "XREAL", "FOVE"}
OTHER_RX = r"\bCAVE\b|cardboard|smartphone|desktop (?:monitor|display)|projection screen|projector|questionnaire survey|online survey|driving simulator"


def contexts(rx, text, flags=0, limit=3):
    return [re.sub(r"\s+", " ", text[max(0, m.start() - 70):m.end() + 70]) for m, _ in zip(re.finditer(rx, text, flags), range(limit))]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--log", type=Path, default=ROOT / "data/screening_log.csv")
    ap.add_argument("--fulltext", type=Path, default=ROOT / "data/fulltext")
    ap.add_argument("--reason-col")
    ap.add_argument("--reason", default="no_commercial_hmd")
    ap.add_argument("--out", type=Path, default=ROOT / "audit/no_commercial_hmd_audit.csv")
    a = ap.parse_args()
    rows, find, out = select(read_log(a.log), a.reason_col, {a.reason}, "reason"), index_fulltext(a.fulltext), []
    for row in rows:
        path = find(row)
        text = "\n".join(b.text for b in load_blocks(path)) if path else ""
        models = Counter(re.sub(r"[\s\-_]+", " ", m.group()).strip().lower() for m in re.finditer(MODEL_RX, text, re.I))
        generic, brands = len(re.findall(GENERIC_RX, text, re.I)), Counter(re.findall(BRAND_RX, text))
        cls = "unreadable" if not text else "a_alias_missing" if models else "b_model_omitted" if generic or HMD_ONLY & set(brands) else "c_other_display"
        shown = contexts(MODEL_RX, text, re.I) if models else contexts(GENERIC_RX, text, re.I) or contexts(BRAND_RX, text)
        out.append({"doi": pick(row, "doi") or pick(row, "arxiv_id"), "title": pick(row, "title"), "class": cls,
                    "models_found": "; ".join(f"{k} ({n})" for k, n in models.most_common()), "generic_hits": generic,
                    "brands": "; ".join(f"{k} ({n})" for k, n in brands.most_common()),
                    "other_display_hits": len(re.findall(OTHER_RX, text)), "context": " … ".join(shown), "human_verdict": ""})
    out.sort(key=lambda r: (r["class"], r["doi"]))
    a.out.parent.mkdir(parents=True, exist_ok=True)
    with open(a.out, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, list(out[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    print(f"{len(out)} auditados:", dict(Counter(r["class"] for r in out)))
    alias = Counter(m.split(" (")[0] for r in out for m in r["models_found"].split("; ") if m)
    print("Alias a revisar contra el diccionario:", dict(alias.most_common()))


if __name__ == "__main__":
    sys.exit(main())
