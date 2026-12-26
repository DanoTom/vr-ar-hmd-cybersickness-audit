#!/usr/bin/env python3
"""
Stage 3D-1: Deterministic Batch Metadata Enricher
Crosses data/batches/batch_*.json with data/raw/candidates_dedup.csv by candidate_id
(derived from fulltext_file prefix, e.g. 'C1592_PMC11182690.xml' -> 'C1592') to populate:
  - metadata.source_db    <- primary_source_db
  - metadata.venue_type   <- venue_type
  - metadata.fulltext_url <- best_fulltext_url

Verifies that zero 'NR' values remain in those three fields across all 17 batches.
Pure Python standard library; no network, no LLM.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_BATCHES = ROOT / "data" / "batches"
DEFAULT_CANDIDATES = ROOT / "data" / "raw" / "candidates_dedup.csv"

VALID_SOURCE_DB = {"openalex", "europe_pmc", "arxiv"}
VALID_VENUE_TYPE = {"journal", "conference", "preprint_repo"}


def extract_candidate_id(item: dict) -> str:
    ft_file = str(item.get("fulltext_file") or "")
    m = re.match(r"^(C\d+)_", ft_file)
    if not m:
        raise ValueError(f"Cannot extract candidate_id from fulltext_file='{ft_file}' (study_id={item.get('study_id')})")
    return m.group(1)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--batches", type=Path, default=DEFAULT_BATCHES)
    ap.add_argument("--candidates", type=Path, default=DEFAULT_CANDIDATES)
    args = ap.parse_args()

    with args.candidates.open("r", encoding="utf-8", newline="") as fh:
        cand_map = {row["candidate_id"]: row for row in csv.DictReader(fh)}

    batch_files = sorted(args.batches.glob("batch_*.json"))
    if not batch_files:
        print(f"ERROR: No batch_*.json found in {args.batches}", file=sys.stderr)
        return 1

    total_items = 0
    enriched_counts = Counter()
    remaining_nr = Counter()
    source_dist = Counter()
    venue_dist = Counter()

    for bpath in batch_files:
        doc = json.loads(bpath.read_text(encoding="utf-8"))
        for item in doc["items"]:
            total_items += 1
            cid = extract_candidate_id(item)
            cand = cand_map.get(cid)
            if cand is None:
                raise KeyError(f"candidate_id '{cid}' (study_id={item.get('study_id')}) not found in {args.candidates}")

            meta = item["metadata"]
            src_db = (cand.get("primary_source_db") or "").strip()
            vtype = (cand.get("venue_type") or "").strip()
            ft_url = (cand.get("best_fulltext_url") or "").strip()

            if src_db not in VALID_SOURCE_DB:
                raise ValueError(f"{cid}: invalid primary_source_db='{src_db}'")
            if vtype not in VALID_VENUE_TYPE:
                raise ValueError(f"{cid}: invalid venue_type='{vtype}'")
            if not ft_url.startswith(("http://", "https://")):
                raise ValueError(f"{cid}: invalid best_fulltext_url='{ft_url}'")

            for key, val in (("source_db", src_db), ("venue_type", vtype), ("fulltext_url", ft_url)):
                if meta.get(key) in (None, "", "NR"):
                    enriched_counts[key] += 1
                meta[key] = val

            for key in ("source_db", "venue_type", "fulltext_url"):
                if meta.get(key) in (None, "", "NR"):
                    remaining_nr[key] += 1

            source_dist[meta["source_db"]] += 1
            venue_dist[meta["venue_type"]] += 1

        bpath.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    print(f"Lotes enriquecidos: {len(batch_files)} · estudios totales: {total_items}")
    print("Campos completados:", dict(enriched_counts))
    print("NR restantes ->", {k: remaining_nr[k] for k in ("source_db", "venue_type", "fulltext_url")})
    print("Distribución source_db:", dict(source_dist))
    print("Distribución venue_type:", dict(venue_dist))

    if any(remaining_nr.values()):
        print("ERROR: Quedaron campos NR tras el enriquecimiento.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
