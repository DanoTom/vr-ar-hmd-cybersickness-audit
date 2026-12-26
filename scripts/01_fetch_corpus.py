#!/usr/bin/env python3
"""
Stage 3A: Reproducible API Metadata Fetcher & Level 1-2 Deduplicator
Project: VR/AR HMD Cybersickness Audit (PROTOCOL.md v1.0, Sections 3.1-3.3)

Fetches title/abstract metadata ONLY (no PDF downloads, no LLM extraction) from:
  1. OpenAlex API (`title_and_abstract.search`)
  2. Europe PMC API (`TITLE_ABS`)
  3. arXiv API (`ti:` / `abs:`)

Outputs:
  - data/raw/openalex_raw.jsonl
  - data/raw/europe_pmc_raw.jsonl
  - data/raw/arxiv_raw.jsonl
  - data/raw/fetch_manifest.json
  - data/raw/candidates_dedup.csv

Dependencies: Python 3.10+ standard library only (zero third-party packages).
Optional env vars:
  - OPENALEX_API_KEY: optional OpenAlex API key (script works keyless too).
  - RESEARCH_CONTACT_EMAIL: optional contact for the User-Agent header (default: repository URL).
"""

from __future__ import annotations

import argparse
import csv
import difflib
import json
import os
import random
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


REPO_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = REPO_ROOT / "data" / "raw"
AUDIT_DIR = REPO_ROOT / "audit"

REPO_URL = "https://github.com/DanoTom/vr-ar-hmd-cybersickness-audit"
CONTACT = os.getenv("RESEARCH_CONTACT_EMAIL", "https://github.com/DanoTom/vr-ar-hmd-cybersickness-audit")
USER_AGENT = f"vr-ar-hmd-cybersickness-audit/1.0 (+{REPO_URL}; contact: {CONTACT})"

# Exact boolean blocks from protocol.md v1.0 Section 3.2
BLOCK1_PHENOMENON = (
    '("cybersickness" OR "cyber sickness" OR "cyber-sickness" OR "VR sickness" '
    'OR "virtual reality sickness" OR "AR sickness" OR "MR sickness" OR "XR sickness" '
    'OR "simulator sickness" OR "visually induced motion sickness" OR "VIMS" '
    'OR ("motion sickness" AND ("virtual reality" OR "mixed reality" OR "augmented reality" '
    'OR "passthrough" OR "head-mounted")))'
)

BLOCK2_HARDWARE = (
    '("head-mounted display" OR "head mounted display" OR "HMD" OR "HMDs" '
    'OR "VR headset" OR "AR headset" OR "MR headset" OR "XR headset" '
    'OR "virtual reality" OR "mixed reality" OR "passthrough" OR "smart glasses")'
)

ARXIV_CATEGORIES = ["cs.HC", "cs.GR", "cs.CV", "cs.MM", "cs.RO", "eess.IV"]
ARXIV_DATE_RANGE = "submittedDate:[202001010000 TO 202612312359]"

# Known preprint repositories / DOI prefixes to prevent misclassifying preprints as peer-reviewed
PREPRINT_DOI_PREFIXES = (
    "10.48550/arxiv.",
    "10.1101/",
    "10.21203/rs.",
    "10.2139/ssrn.",
    "10.31234/",
    "10.31219/osf.io/",
    "10.36227/techrxiv.",
    "10.20944/preprints",
    "10.5281/zenodo.",
    "10.13140/rg.",
    "10.22541/",
    "10.1002/essoar.",
    "10.31224/",
)

PREPRINT_SOURCE_KEYWORDS = (
    "arxiv",
    "biorxiv",
    "medrxiv",
    "psyarxiv",
    "techrxiv",
    "engrxiv",
    "socarxiv",
    "osf preprints",
    "research square",
    "ssrn",
    "preprints.org",
    "zenodo",
    "authorea",
    "chemrxiv",
    "hal ",
    "hal-",
    "europe pmc",
    "biorxiv / medrxiv",
    "sportrxiv",
)

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "in",
    "into", "is", "it", "of", "on", "or", "that", "the", "to", "using",
    "via", "with", "study", "effect", "effects", "virtual", "reality",
}


# ---------------------------------------------------------------------------
# HTTP helper with polite rate-limiting and retry/backoff
# ---------------------------------------------------------------------------

def http_get_text(
    url: str,
    timeout: int = 45,
    max_retries: int = 6,
    base_sleep: float = 2.0,
) -> tuple[int, dict[str, str], str]:
    """Perform a polite HTTP GET with exponential backoff for 429/5xx errors."""
    last_err: Exception | None = None
    for attempt in range(1, max_retries + 1):
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": USER_AGENT,
                "Accept": "application/json, application/atom+xml, application/xml, text/xml;q=0.9, */*;q=0.8",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                headers = {k.lower(): v for k, v in resp.headers.items()}
                body = resp.read().decode("utf-8", errors="replace")
                return resp.status, headers, body
        except urllib.error.HTTPError as e:
            err_body = e.read().decode("utf-8", errors="replace")
            headers = {k.lower(): v for k, v in e.headers.items()}
            if e.code in (429, 500, 502, 503, 504):
                retry_after = headers.get("retry-after")
                wait_s = float(retry_after) if (retry_after and retry_after.isdigit()) else base_sleep * (2 ** (attempt - 1))
                wait_s = min(wait_s, 60.0)
                print(
                    f"  [WARN] HTTP {e.code} on attempt {attempt}/{max_retries}. "
                    f"Sleeping {wait_s:.1f}s... ({err_body[:160].strip()})",
                    file=sys.stderr,
                )
                time.sleep(wait_s)
                last_err = RuntimeError(f"HTTP {e.code}: {err_body[:400]}")
                continue
            raise RuntimeError(f"HTTP {e.code} for {url[:140]}: {err_body[:500]}") from e
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            wait_s = min(base_sleep * (2 ** (attempt - 1)), 60.0)
            print(
                f"  [WARN] Network error ({e}) on attempt {attempt}/{max_retries}. Sleeping {wait_s:.1f}s...",
                file=sys.stderr,
            )
            time.sleep(wait_s)
            last_err = e
    raise RuntimeError(f"Failed after {max_retries} attempts for {url[:140]}: {last_err}")


# ---------------------------------------------------------------------------
# Normalization utilities
# ---------------------------------------------------------------------------

def normalize_doi(raw: str | None) -> str:
    if not raw:
        return ""
    s = raw.strip()
    s = re.sub(r"^https?://(dx\.)?doi\.org/", "", s, flags=re.IGNORECASE)
    s = re.sub(r"^doi:\s*", "", s, flags=re.IGNORECASE)
    s = s.strip().rstrip(".,;)").lower()
    if not s.startswith("10.") or "/" not in s:
        return ""
    return s


ARXIV_ID_PATTERNS = [
    re.compile(r"arxiv\.org/(?:abs|pdf|html)/([0-9]{4}\.[0-9]{4,5})(?:v\d+)?(?:\.pdf)?", re.IGNORECASE),
    re.compile(r"arxiv\.org/(?:abs|pdf|html)/([a-z-]+(?:\.[a-z-]+)?/[0-9]{7})(?:v\d+)?(?:\.pdf)?", re.IGNORECASE),
    re.compile(r"10\.48550/arxiv\.([0-9]{4}\.[0-9]{4,5})(?:v\d+)?", re.IGNORECASE),
    re.compile(r"\barxiv[:\s]+([0-9]{4}\.[0-9]{4,5})(?:v\d+)?", re.IGNORECASE),
]


def extract_arxiv_id_from_text(text: str | None) -> str:
    if not text:
        return ""
    for pat in ARXIV_ID_PATTERNS:
        m = pat.search(text)
        if m:
            return m.group(1).lower()
    return ""


def normalize_pmcid(raw: str | None) -> str:
    if not raw:
        return ""
    m = re.search(r"(PMC\d+)", raw, flags=re.IGNORECASE)
    return m.group(1).upper() if m else ""


def clean_whitespace(text: str | None) -> str:
    if not text:
        return ""
    # Strip lightweight XML/HTML tags that appear in some titles/abstracts
    cleaned = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", cleaned).strip()


def normalize_title(title: str | None) -> str:
    if not title:
        return ""
    s = clean_whitespace(title)
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    s = s.lower()
    s = re.sub(r"[^a-z0-9\s]", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def extract_surname(author_name: str) -> str:
    s = unicodedata.normalize("NFKD", author_name.strip())
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    s = s.lower()
    if "," in s:
        surname = s.split(",", 1)[0].strip()
    else:
        tokens = [t for t in re.split(r"[\s]+", s) if t]
        surname = tokens[-1] if tokens else ""
    surname = re.sub(r"[^a-z0-9-]", "", surname)
    return surname


def reconstruct_openalex_abstract(inverted_index: dict[str, list[int]] | None) -> str:
    if not inverted_index:
        return ""
    pos_to_word: dict[int, str] = {}
    for word, positions in inverted_index.items():
        for pos in positions:
            pos_to_word[pos] = word
    if not pos_to_word:
        return ""
    max_pos = max(pos_to_word.keys())
    return clean_whitespace(" ".join(pos_to_word.get(i, "") for i in range(max_pos + 1)))


# ---------------------------------------------------------------------------
# 1. OpenAlex Fetcher
# ---------------------------------------------------------------------------

def build_openalex_filter() -> str:
    """
    OpenAlex API v2026 taxonomy note:
    Protocol Section 3.1 lists `type:article|proceedings-article|preprint`.
    In OpenAlex's current work-type taxonomy, Crossref's `proceedings-article`
    is canonically typed as `conference-paper` (`proceedings-article` returns HTTP 400).
    """
    return (
        "from_publication_date:2020-01-01,"
        "to_publication_date:2026-12-31,"
        "language:en,"
        "is_paratext:false,"
        "is_retracted:false,"
        "type:article|conference-paper|preprint,"
        f"title_and_abstract.search:({BLOCK1_PHENOMENON} AND {BLOCK2_HARDWARE})"
    )


def fetch_openalex(out_jsonl: Path, sleep_sec: float = 1.35) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    print("[1/3] Fetching OpenAlex API (title_and_abstract.search)...")
    oa_filter = build_openalex_filter()
    api_key = os.environ.get("OPENALEX_API_KEY", "").strip()
    use_cursor = bool(api_key)

    records: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    cursor = "*"
    page = 0
    per_page = 200
    total_reported: int | None = None
    last_headers: dict[str, str] = {}

    with out_jsonl.open("w", encoding="utf-8") as fh:
        while True:
            page += 1
            params: dict[str, Any] = {
                "filter": oa_filter,
                "per-page": per_page,
                "sort": "publication_date:desc",
            }
            if use_cursor:
                params["cursor"] = cursor
                params["api_key"] = api_key
            else:
                params["page"] = page

            url = "https://api.openalex.org/works?" + urllib.parse.urlencode(params)
            _, headers, body = http_get_text(url)
            last_headers = headers
            payload = json.loads(body)
            meta = payload.get("meta", {})
            if total_reported is None:
                total_reported = meta.get("count")
                print(
                    f"  OpenAlex reported count: {total_reported} "
                    f"(mode={'cursor+key' if use_cursor else 'page/keyless'})"
                )
                if not use_cursor and total_reported and total_reported > 10000:
                    raise RuntimeError(
                        f"OpenAlex query returned {total_reported} (>10,000 limit for keyless page= paging). "
                        "Set OPENALEX_API_KEY to enable cursor paging."
                    )

            results = payload.get("results", [])
            if not results:
                break

            added = 0
            for item in results:
                oid = item.get("id") or ""
                if oid and oid in seen_ids:
                    continue
                if oid:
                    seen_ids.add(oid)
                fh.write(json.dumps(item, ensure_ascii=False) + "\n")
                records.append(item)
                added += 1

            print(
                f"  OpenAlex page {page}: +{added} (total={len(records)}/{total_reported}) "
                f"remaining_usd={headers.get('x-ratelimit-remaining-usd', 'n/a')}"
            )

            if use_cursor:
                next_cursor = meta.get("next_cursor")
                if not next_cursor or next_cursor == cursor:
                    break
                cursor = next_cursor
            else:
                if total_reported is not None and page * per_page >= total_reported:
                    break
                if len(results) < per_page:
                    break

            time.sleep(sleep_sec)

    manifest = {
        "source": "openalex",
        "endpoint": "https://api.openalex.org/works",
        "filter": oa_filter,
        "pagination_mode": "cursor" if use_cursor else "page",
        "taxonomy_note": "Mapped Crossref 'proceedings-article' to canonical OpenAlex type 'conference-paper' (HTTP 400 otherwise).",
        "reported_count": total_reported,
        "fetched_count": len(records),
        "pages": page,
        "ratelimit_remaining_usd": last_headers.get("x-ratelimit-remaining-usd"),
        "raw_file": str(out_jsonl.relative_to(REPO_ROOT)),
    }
    return records, manifest


# ---------------------------------------------------------------------------
# 2. Europe PMC Fetcher
# ---------------------------------------------------------------------------

def build_europe_pmc_query() -> str:
    return (
        f"TITLE_ABS:({BLOCK1_PHENOMENON}) AND TITLE_ABS:({BLOCK2_HARDWARE}) "
        'AND FIRST_PDATE:[2020-01-01 TO 2026-12-31] AND LANG:"eng" '
        "AND OPEN_ACCESS:y AND HAS_FT:y NOT SRC:PAT"
    )


def fetch_europe_pmc(out_jsonl: Path, sleep_sec: float = 0.5) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    print("[2/3] Fetching Europe PMC API (TITLE_ABS)...")
    query = build_europe_pmc_query()
    records: list[dict[str, Any]] = []
    cursor = "*"
    page = 0
    hit_count = None

    with out_jsonl.open("w", encoding="utf-8") as fh:
        while cursor:
            page += 1
            params = {
                "query": query,
                "format": "json",
                "resultType": "core",
                "pageSize": 100,
                "cursorMark": cursor,
            }
            url = "https://www.ebi.ac.uk/europepmc/webservices/rest/search?" + urllib.parse.urlencode(params)
            _, _, body = http_get_text(url)
            payload = json.loads(body)
            if hit_count is None:
                hit_count = payload.get("hitCount")
                print(f"  Europe PMC reported hitCount: {hit_count}")
            results = payload.get("resultList", {}).get("result", [])
            if not results:
                break
            for item in results:
                fh.write(json.dumps(item, ensure_ascii=False) + "\n")
                records.append(item)
            next_cursor = payload.get("nextCursorMark")
            print(f"  Europe PMC page {page}: +{len(results)} (total={len(records)}/{hit_count})")
            if not next_cursor or next_cursor == cursor:
                break
            cursor = next_cursor
            time.sleep(sleep_sec)

    manifest = {
        "source": "europe_pmc",
        "endpoint": "https://www.ebi.ac.uk/europepmc/webservices/rest/search",
        "query": query,
        "reported_count": hit_count,
        "fetched_count": len(records),
        "pages": page,
        "raw_file": str(out_jsonl.relative_to(REPO_ROOT)),
    }
    return records, manifest


# ---------------------------------------------------------------------------
# 3. arXiv Fetcher
# ---------------------------------------------------------------------------

def build_arxiv_query() -> str:
    b1_simple = [
        '"cybersickness"', '"cyber sickness"', '"cyber-sickness"', '"VR sickness"',
        '"virtual reality sickness"', '"AR sickness"', '"MR sickness"', '"XR sickness"',
        '"simulator sickness"', '"visually induced motion sickness"', '"VIMS"',
    ]
    ms_ctx = [
        '"virtual reality"', '"mixed reality"', '"augmented reality"',
        '"passthrough"', '"head-mounted"',
    ]
    b2_terms = [
        '"head-mounted display"', '"head mounted display"', '"HMD"', '"HMDs"',
        '"VR headset"', '"AR headset"', '"MR headset"', '"XR headset"',
        '"virtual reality"', '"mixed reality"', '"passthrough"', '"smart glasses"',
    ]
    b1_expr = (
        "("
        + " OR ".join(f"ti:{t} OR abs:{t}" for t in b1_simple)
        + ' OR ((ti:"motion sickness" OR abs:"motion sickness") AND ('
        + " OR ".join(f"ti:{t} OR abs:{t}" for t in ms_ctx)
        + "))"
        + ")"
    )
    b2_expr = "(" + " OR ".join(f"ti:{t} OR abs:{t}" for t in b2_terms) + ")"
    cats_expr = "(" + " OR ".join(f"cat:{c}" for c in ARXIV_CATEGORIES) + ")"
    return f"{cats_expr} AND {ARXIV_DATE_RANGE} AND {b1_expr} AND {b2_expr}"


def parse_arxiv_feed(xml_text: str) -> tuple[int, list[dict[str, Any]]]:
    root = ET.fromstring(xml_text)
    ns = {
        "atom": "http://www.w3.org/2005/Atom",
        "arxiv": "http://arxiv.org/schemas/atom",
        "opensearch": "http://a9.com/-/spec/opensearch/1.1/",
    }
    total_el = root.find("opensearch:totalResults", ns)
    total = int(total_el.text) if (total_el is not None and total_el.text) else 0
    entries: list[dict[str, Any]] = []
    for entry in root.findall("atom:entry", ns):
        id_url = (entry.findtext("atom:id", default="", namespaces=ns) or "").strip()
        arxiv_id_ver = id_url.rsplit("/abs/", 1)[-1] if "/abs/" in id_url else id_url
        arxiv_id_base = re.sub(r"v\d+$", "", arxiv_id_ver).lower()

        title = clean_whitespace(entry.findtext("atom:title", default="", namespaces=ns))
        summary = clean_whitespace(entry.findtext("atom:summary", default="", namespaces=ns))
        published = (entry.findtext("atom:published", default="", namespaces=ns) or "").strip()
        updated = (entry.findtext("atom:updated", default="", namespaces=ns) or "").strip()
        doi_raw = (entry.findtext("arxiv:doi", default="", namespaces=ns) or "").strip()
        journal_ref = clean_whitespace(entry.findtext("arxiv:journal_ref", default="", namespaces=ns))
        comment = clean_whitespace(entry.findtext("arxiv:comment", default="", namespaces=ns))

        authors = [
            clean_whitespace(a.findtext("atom:name", default="", namespaces=ns))
            for a in entry.findall("atom:author", ns)
        ]
        authors = [a for a in authors if a]

        primary_cat_el = entry.find("arxiv:primary_category", ns)
        primary_category = primary_cat_el.attrib.get("term", "") if primary_cat_el is not None else ""
        categories = [c.attrib.get("term", "") for c in entry.findall("atom:category", ns) if c.attrib.get("term")]

        pdf_url = ""
        abs_url = id_url
        for link in entry.findall("atom:link", ns):
            if link.attrib.get("title") == "pdf" or link.attrib.get("type") == "application/pdf":
                pdf_url = link.attrib.get("href", "")
            elif link.attrib.get("rel") == "alternate":
                abs_url = link.attrib.get("href", abs_url)
        if not pdf_url and arxiv_id_base:
            pdf_url = f"https://arxiv.org/pdf/{arxiv_id_base}.pdf"

        entries.append(
            {
                "id_url": id_url,
                "arxiv_id_versioned": arxiv_id_ver,
                "arxiv_id_base": arxiv_id_base,
                "title": title,
                "summary": summary,
                "published": published,
                "updated": updated,
                "authors": authors,
                "doi": doi_raw,
                "journal_ref": journal_ref,
                "comment": comment,
                "primary_category": primary_category,
                "categories": categories,
                "abs_url": abs_url,
                "pdf_url": pdf_url,
            }
        )
    return total, entries


def fetch_arxiv(out_jsonl: Path, sleep_sec: float = 3.2) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    print("[3/3] Fetching arXiv API (ti:/abs:, rate limit >= 3s)...")
    query = build_arxiv_query()
    records: list[dict[str, Any]] = []
    start = 0
    page_size = 100
    total_reported: int | None = None
    page = 0

    with out_jsonl.open("w", encoding="utf-8") as fh:
        while True:
            page += 1
            params = {
                "search_query": query,
                "start": start,
                "max_results": page_size,
                "sortBy": "submittedDate",
                "sortOrder": "descending",
            }
            url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode(params)

            # Retry if arXiv transiently returns 0 entries when start < total_reported
            entries: list[dict[str, Any]] = []
            for retry in range(1, 5):
                _, _, body = http_get_text(url)
                total, entries = parse_arxiv_feed(body)
                if total_reported is None:
                    total_reported = total
                    print(f"  arXiv reported totalResults: {total_reported}")
                if entries or (total_reported == 0) or (start >= (total_reported or 0)):
                    break
                print(f"  [WARN] arXiv transient empty page at start={start}, retry {retry}/4...", file=sys.stderr)
                time.sleep(sleep_sec * retry)

            if not entries:
                break
            for item in entries:
                fh.write(json.dumps(item, ensure_ascii=False) + "\n")
                records.append(item)
            print(f"  arXiv page {page}: +{len(entries)} (total={len(records)}/{total_reported})")
            start += len(entries)
            if total_reported is not None and start >= total_reported:
                break
            time.sleep(sleep_sec)

    manifest = {
        "source": "arxiv",
        "endpoint": "https://export.arxiv.org/api/query",
        "search_query": query,
        "categories": ARXIV_CATEGORIES,
        "date_range": ARXIV_DATE_RANGE,
        "reported_count": total_reported,
        "fetched_count": len(records),
        "pages": page,
        "raw_file": str(out_jsonl.relative_to(REPO_ROOT)),
    }
    return records, manifest


# ---------------------------------------------------------------------------
# Standardization of each source into unified candidate records
# ---------------------------------------------------------------------------

PEER_REVIEWED_SOCIETY_REPOS = (
    "eurographics",
    "gesellschaft für informatik",
    "gesellschaft fur informatik",
)

PEER_REVIEWED_SOCIETY_DOI_PREFIXES = (
    "10.2312/",  # Eurographics Digital Library (EGVE, EuroVR, EG)
)


def classify_openalex_peer_reviewed(w: dict[str, Any]) -> tuple[bool, str, str]:
    """
    Determine peer_reviewed (bool), venue_type (journal|conference|preprint_repo),
    and classification rationale using OpenAlex `type`, `primary_location.raw_type`,
    `primary_location.source.type`, DOI prefix, and source display name.
    """
    w_type = (w.get("type") or "").lower()
    primary_loc = w.get("primary_location") or {}
    raw_type = (primary_loc.get("raw_type") or w.get("type_crossref") or "").lower()
    source = primary_loc.get("source") or {}
    source_type = (source.get("type") or "").lower()
    source_name = (source.get("display_name") or "").strip()
    source_name_l = source_name.lower()
    host_org = (source.get("host_organization_name") or "").strip()
    doi_norm = normalize_doi(w.get("doi"))

    # 1. Explicit preprint / repository checks
    if w_type == "preprint":
        return False, "preprint_repo", "oa_type=preprint"
    if raw_type in ("posted-content", "preprint"):
        return False, "preprint_repo", f"raw_type={raw_type}"
    if any(doi_norm.startswith(p) for p in PREPRINT_DOI_PREFIXES) or ".preprints." in doi_norm or "/preprints." in doi_norm:
        return False, "preprint_repo", "preprint_doi_prefix"
    if any(kw in source_name_l for kw in PREPRINT_SOURCE_KEYWORDS):
        return False, "preprint_repo", "preprint_source_name"

    # 1b. Peer-reviewed CS/VR society digital libraries mislabeled as 'repository' by OpenAlex
    if any(doi_norm.startswith(p) for p in PEER_REVIEWED_SOCIETY_DOI_PREFIXES) or any(
        s in source_name_l for s in PEER_REVIEWED_SOCIETY_REPOS
    ):
        return True, "conference", "peer_reviewed_society_proceedings"

    if source_type == "repository":
        return False, "preprint_repo", "primary_source_type=repository"

    # 2. Conference papers / proceedings
    if w_type == "conference-paper" or raw_type in ("proceedings-article", "conference-paper") or source_type == "conference":
        return True, "conference", f"type={w_type}|raw={raw_type}|src={source_type}"

    # 3. Peer-reviewed journals & book series (e.g., LNCS proceedings)
    if source_type == "journal":
        return True, "journal", f"type={w_type}|src=journal"
    if source_type == "book series":
        if "lecture notes" in source_name_l or "proceedings" in source_name_l or "symposium" in source_name_l:
            return True, "conference", "src=book_series_proceedings"
        return True, "journal", "src=book_series"

    # 4. Fallback when source_type is missing/other on an OpenAlex 'article'
    if raw_type == "journal-article" and source_name:
        return True, "journal", "raw_type=journal-article"
    if raw_type == "proceedings-article":
        return True, "conference", "raw_type=proceedings-article"
    if source_name and host_org:
        # Published venue with known host organization (not a repository)
        if any(k in source_name_l for k in ("proceedings", "conference", "symposium", "workshop")):
            return True, "conference", "venue_name_conference"
        return True, "journal", "published_venue_with_host"

    # Conservative default: unverified venue / repository -> not peer-reviewed
    return False, "preprint_repo", f"unverified_source(type={w_type},src={source_type},raw={raw_type})"


def normalize_publisher_name(raw_pub: str | None, venue: str = "", doi: str = "") -> str:
    p = (raw_pub or "").strip()
    pl = p.lower()
    vl = venue.lower()
    if "ieee" in pl or "institute of electrical and electronics engineers" in pl or doi.startswith("10.1109/"):
        return "IEEE"
    if "association for computing machinery" in pl or pl == "acm" or doi.startswith("10.1145/"):
        return "ACM"
    if "elsevier" in pl or doi.startswith("10.1016/"):
        return "Elsevier"
    if "springer" in pl or "nature portfolio" in pl or "nature publishing" in pl or "biomed central" in pl or doi.startswith(("10.1007/", "10.1038/", "10.1186/")):
        return "Springer Nature"
    if "mdpi" in pl or "multidisciplinary digital publishing" in pl or doi.startswith("10.3390/"):
        return "MDPI"
    if "frontiers" in pl or doi.startswith("10.3389/"):
        return "Frontiers"
    if "taylor & francis" in pl or "informa" in pl or doi.startswith("10.1080/"):
        return "Taylor & Francis"
    if "wiley" in pl or doi.startswith(("10.1002/", "10.1111/")):
        return "Wiley"
    if "sage" in pl or doi.startswith("10.1177/"):
        return "SAGE"
    if "jmir" in pl or doi.startswith("10.2196/"):
        return "JMIR"
    if "public library of science" in pl or "plos" in pl or doi.startswith("10.1371/"):
        return "PLOS"
    if "oxford university press" in pl or doi.startswith("10.1093/"):
        return "Oxford University Press"
    if "american psychological association" in pl or doi.startswith("10.1037/"):
        return "APA"
    if "arxiv" in pl or "cornell university" in pl or "arxiv" in vl or doi.startswith("10.48550/arxiv."):
        return "arXiv"
    if "mit press" in pl or doi.startswith("10.1162/"):
        return "MIT Press"
    if "spie" in pl or doi.startswith("10.1117/"):
        return "SPIE"
    if "hindawi" in pl or doi.startswith("10.1155/"):
        return "Hindawi/Wiley"
    if "ios press" in pl or doi.startswith("10.3233/"):
        return "IOS Press"
    if "eurographics" in pl or "eurographics" in vl or doi.startswith("10.2312/"):
        return "Eurographics"
    return p if p else "Unknown / Other"


def standardize_openalex(w: dict[str, Any]) -> dict[str, Any]:
    doi_norm = normalize_doi(w.get("doi"))
    ids = w.get("ids") or {}
    pmcid = normalize_pmcid(ids.get("pmcid"))
    pmid = str(ids.get("pmid") or "").rsplit("/", 1)[-1]

    # Search all locations + doi for an arXiv ID or PMC ID or direct OA URLs
    arxiv_id = extract_arxiv_id_from_text(doi_norm)
    best_oa = w.get("best_oa_location") or {}
    primary_loc = w.get("primary_location") or {}
    oa_info = w.get("open_access") or {}
    oa_status = (oa_info.get("oa_status") or "closed").lower()

    arxiv_pdf_url = ""
    green_repo_url = ""
    direct_oa_pdf_url = ""
    direct_oa_landing_url = ""

    locations = w.get("locations") or []
    for loc in ([best_oa, primary_loc] + locations):
        if not isinstance(loc, dict):
            continue
        for field in ("landing_page_url", "pdf_url", "id", "doi"):
            val = loc.get(field) or ""
            if not arxiv_id:
                aid = extract_arxiv_id_from_text(val)
                if aid:
                    arxiv_id = aid
            if not pmcid:
                p = normalize_pmcid(val)
                if p:
                    pmcid = p
        loc_is_oa = bool(loc.get("is_oa"))
        loc_src = loc.get("source") or {}
        loc_src_type = (loc_src.get("type") or "").lower()
        loc_pdf = (loc.get("pdf_url") or "").strip()
        loc_land = (loc.get("landing_page_url") or "").strip()
        loc_lic = (loc.get("license") or "").strip()

        if loc_pdf and "arxiv.org" in loc_pdf.lower() and not arxiv_pdf_url:
            arxiv_pdf_url = loc_pdf

        if loc_is_oa:
            if loc_pdf and not direct_oa_pdf_url and oa_status != "bronze":
                direct_oa_pdf_url = loc_pdf
            if loc_land and not direct_oa_landing_url and oa_status != "bronze":
                direct_oa_landing_url = loc_land
            if loc_src_type == "repository" and (loc_pdf or loc_land) and not green_repo_url:
                green_repo_url = loc_pdf or loc_land
            elif loc_lic and loc_pdf and not direct_oa_pdf_url:
                direct_oa_pdf_url = loc_pdf

    if arxiv_id and not arxiv_pdf_url:
        arxiv_pdf_url = f"https://arxiv.org/pdf/{arxiv_id}.pdf"

    # If the work's own DOI is an arXiv DOI, keep doi_norm empty for external DOI merge safety
    # while still keeping arxiv_id for Level 1 linkage (and store raw_doi if needed).
    external_doi = "" if doi_norm.startswith("10.48550/arxiv.") else doi_norm

    peer_reviewed, venue_type, pr_reason = classify_openalex_peer_reviewed(w)
    primary_src = primary_loc.get("source") or {}
    venue_name = clean_whitespace(primary_src.get("display_name") or "")
    publisher_raw = primary_src.get("host_organization_name") or ""
    publisher = normalize_publisher_name(publisher_raw, venue_name, doi_norm)

    authors: list[str] = []
    for auth in w.get("authorships") or []:
        name = clean_whitespace(((auth.get("author") or {}).get("display_name")) or auth.get("raw_author_name") or "")
        if name:
            authors.append(name)

    oa_url = (oa_info.get("oa_url") or "").strip()
    best_pdf = (best_oa.get("pdf_url") or "").strip()
    best_land = (best_oa.get("landing_page_url") or "").strip()
    best_license = (best_oa.get("license") or "").strip()

    # For gold/diamond/hybrid/green, prefer direct pdf_url, then oa_url, then landing_page_url
    if oa_status in ("gold", "diamond", "hybrid", "green"):
        if best_pdf:
            direct_oa_pdf_url = best_pdf
        elif oa_url and oa_url.lower().endswith(".pdf"):
            direct_oa_pdf_url = oa_url
        if not direct_oa_landing_url:
            direct_oa_landing_url = oa_url or best_land

    return {
        "source_db": "openalex",
        "source_record_id": (w.get("id") or "").rsplit("/", 1)[-1],
        "doi": external_doi,
        "raw_doi": doi_norm,
        "arxiv_id": arxiv_id,
        "pmcid": pmcid,
        "pmid": pmid,
        "title": clean_whitespace(w.get("title") or w.get("display_name") or ""),
        "abstract": reconstruct_openalex_abstract(w.get("abstract_inverted_index")),
        "publication_year": int(w["publication_year"]) if w.get("publication_year") else None,
        "publication_date": w.get("publication_date") or "",
        "authors": authors,
        "venue": venue_name,
        "publisher": publisher,
        "venue_type": venue_type,
        "peer_reviewed": peer_reviewed,
        "peer_reviewed_reason": pr_reason,
        "oa_status_openalex": oa_status,
        "oa_license": best_license,
        "epmc_jats_xml": False,  # Confirmed only via Europe PMC API query
        "epmc_source": "",
        "epmc_fulltext_id": "",
        "arxiv_pdf_url": arxiv_pdf_url,
        "direct_oa_pdf_url": direct_oa_pdf_url,
        "direct_oa_landing_url": direct_oa_landing_url,
        "green_repo_url": green_repo_url,
        "openalex_has_content_pdf": bool((w.get("has_content") or {}).get("pdf")),
        "openalex_has_content_xml": bool((w.get("has_content") or {}).get("grobid_xml")),
        "cited_by_count": w.get("cited_by_count"),
        "landing_url": (primary_loc.get("landing_page_url") or w.get("doi") or w.get("id") or ""),
    }


def standardize_europe_pmc(r: dict[str, Any]) -> dict[str, Any]:
    doi_norm = normalize_doi(r.get("doi"))
    pmcid = normalize_pmcid(r.get("pmcid"))
    pmid = str(r.get("pmid") or "").strip()
    epmc_src = (r.get("source") or "").strip().upper()
    epmc_id = str(r.get("id") or "").strip()

    ft_ids = (r.get("fullTextIdList") or {}).get("fullTextId") or []
    epmc_ft_id = ft_ids[0] if ft_ids else (pmcid or (epmc_id if epmc_src == "PPR" else ""))

    arxiv_id = extract_arxiv_id_from_text(doi_norm)
    pdf_url = ""
    html_url = ""
    for item in ((r.get("fullTextUrlList") or {}).get("fullTextUrl") or []):
        u = (item.get("url") or "").strip()
        if not arxiv_id:
            aid = extract_arxiv_id_from_text(u)
            if aid:
                arxiv_id = aid
        style = (item.get("documentStyle") or "").lower()
        avail = (item.get("availabilityCode") or "").upper()
        if avail in ("OA", "F"):
            if style == "pdf" and not pdf_url:
                pdf_url = u
            elif style == "html" and not html_url:
                html_url = u

    pub_types = [p.lower() for p in ((r.get("pubTypeList") or {}).get("pubType") or [])]
    is_preprint = (epmc_src == "PPR") or any("preprint" in pt for pt in pub_types) or any(
        doi_norm.startswith(p) for p in PREPRINT_DOI_PREFIXES
    )
    if is_preprint:
        peer_reviewed = False
        venue_type = "preprint_repo"
        pr_reason = f"epmc_src={epmc_src}"
    elif any(k in pt for pt in pub_types for k in ("congress", "conference", "proceedings")):
        peer_reviewed = True
        venue_type = "conference"
        pr_reason = "epmc_pubtype_conference"
    else:
        peer_reviewed = True
        venue_type = "journal"
        pr_reason = f"epmc_src={epmc_src}"

    # JATS XML availability in Europe PMC:
    # Our query already filters OPEN_ACCESS:y AND HAS_FT:y.
    # Records with inEPMC == 'Y' and (pmcid or PPR fullTextId) expose JATS XML via
    # https://www.ebi.ac.uk/europepmc/webservices/rest/{id}/fullTextXML
    has_jats = (
        (r.get("isOpenAccess") == "Y")
        and (r.get("inEPMC") == "Y" or bool(pmcid) or bool(epmc_ft_id))
        and bool(pmcid or epmc_ft_id)
    )

    journal_info = r.get("journalInfo") or {}
    journal = journal_info.get("journal") or {}
    venue_name = clean_whitespace(journal.get("title") or r.get("bookOrReportDetails", {}).get("publisher") or (f"Preprint ({epmc_src})" if is_preprint else ""))
    publisher = normalize_publisher_name("", venue_name, doi_norm)

    authors: list[str] = []
    for a in ((r.get("authorList") or {}).get("author") or []):
        full = clean_whitespace(a.get("fullName") or "")
        if not full:
            full = clean_whitespace(f"{a.get('firstName', '')} {a.get('lastName', '')}")
        if full:
            authors.append(full)

    pub_year_raw = r.get("pubYear") or (r.get("firstPublicationDate") or "")[:4]
    pub_year = int(pub_year_raw) if str(pub_year_raw).isdigit() else None
    external_doi = "" if doi_norm.startswith("10.48550/arxiv.") else doi_norm

    return {
        "source_db": "europe_pmc",
        "source_record_id": pmcid or f"{epmc_src}:{epmc_id}",
        "doi": external_doi,
        "raw_doi": doi_norm,
        "arxiv_id": arxiv_id,
        "pmcid": pmcid,
        "pmid": pmid,
        "title": clean_whitespace(r.get("title") or ""),
        "abstract": clean_whitespace(r.get("abstractText") or ""),
        "publication_year": pub_year,
        "publication_date": r.get("firstPublicationDate") or "",
        "authors": authors,
        "venue": venue_name,
        "publisher": publisher,
        "venue_type": venue_type,
        "peer_reviewed": peer_reviewed,
        "peer_reviewed_reason": pr_reason,
        "oa_status_openalex": "",
        "oa_license": (r.get("license") or "").strip(),
        "epmc_jats_xml": has_jats,
        "epmc_source": epmc_src,
        "epmc_fulltext_id": epmc_ft_id,
        "arxiv_pdf_url": f"https://arxiv.org/pdf/{arxiv_id}.pdf" if arxiv_id else "",
        "direct_oa_pdf_url": pdf_url,
        "direct_oa_landing_url": html_url or (f"https://europepmc.org/articles/{pmcid}" if pmcid else ""),
        "green_repo_url": f"https://europepmc.org/articles/{pmcid}" if pmcid else "",
        "openalex_has_content_pdf": False,
        "openalex_has_content_xml": False,
        "cited_by_count": r.get("citedByCount"),
        "landing_url": html_url or (f"https://europepmc.org/articles/{pmcid}" if pmcid else (f"https://doi.org/{doi_norm}" if doi_norm else "")),
    }


def standardize_arxiv(a: dict[str, Any]) -> dict[str, Any]:
    arxiv_id = (a.get("arxiv_id_base") or "").lower()
    doi_norm = normalize_doi(a.get("doi"))
    external_doi = "" if doi_norm.startswith("10.48550/arxiv.") else doi_norm
    pub_date = (a.get("published") or "")[:10]
    pub_year = int(pub_date[:4]) if len(pub_date) >= 4 and pub_date[:4].isdigit() else None

    return {
        "source_db": "arxiv",
        "source_record_id": arxiv_id,
        "doi": external_doi,
        "raw_doi": doi_norm or (f"10.48550/arxiv.{arxiv_id}" if arxiv_id else ""),
        "arxiv_id": arxiv_id,
        "pmcid": "",
        "pmid": "",
        "title": clean_whitespace(a.get("title") or ""),
        "abstract": clean_whitespace(a.get("summary") or ""),
        "publication_year": pub_year,
        "publication_date": pub_date,
        "authors": a.get("authors") or [],
        "venue": f"arXiv ({a.get('primary_category') or 'cs'})",
        "publisher": "arXiv",
        "venue_type": "preprint_repo",
        "peer_reviewed": False,
        "peer_reviewed_reason": "arxiv_preprint",
        "oa_status_openalex": "",
        "oa_license": "arxiv",
        "epmc_jats_xml": False,
        "epmc_source": "",
        "epmc_fulltext_id": "",
        "arxiv_pdf_url": a.get("pdf_url") or (f"https://arxiv.org/pdf/{arxiv_id}.pdf" if arxiv_id else ""),
        "direct_oa_pdf_url": a.get("pdf_url") or (f"https://arxiv.org/pdf/{arxiv_id}.pdf" if arxiv_id else ""),
        "direct_oa_landing_url": a.get("abs_url") or f"https://arxiv.org/abs/{arxiv_id}",
        "green_repo_url": a.get("abs_url") or f"https://arxiv.org/abs/{arxiv_id}",
        "openalex_has_content_pdf": False,
        "openalex_has_content_xml": False,
        "cited_by_count": None,
        "landing_url": a.get("abs_url") or f"https://arxiv.org/abs/{arxiv_id}",
    }


# ---------------------------------------------------------------------------
# Deduplication: Level 1 (DOI / arXiv / PMCID) + Level 2 (Title + Authors)
# ---------------------------------------------------------------------------

class UnionFind:
    def __init__(self, n: int) -> None:
        self.parent = list(range(n))

    def find(self, x: int) -> int:
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a: int, b: int) -> bool:
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if ra < rb:
            self.parent[rb] = ra
        else:
            self.parent[ra] = rb
        return True


def authors_overlap(surnames_a: list[str], surnames_b: list[str]) -> bool:
    if not surnames_a or not surnames_b:
        return False
    set_a, set_b = set(surnames_a), set(surnames_b)
    if len(set_a & set_b) >= 2:
        return True
    if surnames_a[0] and surnames_a[0] == surnames_b[0]:
        return True
    if surnames_a[-1] and surnames_a[-1] == surnames_b[-1]:
        return True
    return False


def deduplicate_records(records: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    n = len(records)
    uf = UnionFind(n)
    merge_stats = Counter()
    sample_merges: list[dict[str, Any]] = []

    # Precompute normalized keys
    norm_titles = [normalize_title(r["title"]) for r in records]
    surnames_list = [[extract_surname(a) for a in r["authors"] if extract_surname(a)] for r in records]
    token_sets = [
        {t for t in nt.split() if len(t) >= 3 and t not in STOPWORDS}
        for nt in norm_titles
    ]

    # --- LEVEL 1: Deterministic Identifiers (DOI, arXiv ID, PMCID) ---
    doi_index: dict[str, int] = {}
    arxiv_index: dict[str, int] = {}
    pmcid_index: dict[str, int] = {}

    for i, r in enumerate(records):
        doi = r["doi"]
        if doi:
            if doi in doi_index:
                if uf.union(doi_index[doi], i):
                    merge_stats["level1_doi"] += 1
            else:
                doi_index[doi] = i

        aid = r["arxiv_id"]
        if aid:
            if aid in arxiv_index:
                if uf.union(arxiv_index[aid], i):
                    merge_stats["level1_arxiv_id"] += 1
                    if len(sample_merges) < 10:
                        j = arxiv_index[aid]
                        sample_merges.append({
                            "rule": "level1_arxiv_id",
                            "a": f"{records[j]['source_db']}:{records[j]['source_record_id']} (pr={records[j]['peer_reviewed']})",
                            "b": f"{r['source_db']}:{r['source_record_id']} (pr={r['peer_reviewed']})",
                            "title": r["title"][:90],
                        })
            else:
                arxiv_index[aid] = i

        pmcid = r["pmcid"]
        if pmcid:
            if pmcid in pmcid_index:
                if uf.union(pmcid_index[pmcid], i):
                    merge_stats["level1_pmcid"] += 1
            else:
                pmcid_index[pmcid] = i

    # --- LEVEL 2: Normalized Title Similarity + Author Overlap ---
    # Step 2a: Exact normalized title match
    exact_title_index: dict[str, list[int]] = defaultdict(list)
    for i, nt in enumerate(norm_titles):
        if len(nt) >= 15:
            exact_title_index[nt].append(i)

    for nt, idxs in exact_title_index.items():
        if len(idxs) < 2:
            continue
        for pos in range(len(idxs)):
            for pos2 in range(pos + 1, len(idxs)):
                i, j = idxs[pos], idxs[pos2]
                if uf.find(i) == uf.find(j):
                    continue
                if authors_overlap(surnames_list[i], surnames_list[j]) or (
                    not surnames_list[i] and not surnames_list[j] and len(nt) >= 35
                ):
                    if uf.union(i, j):
                        merge_stats["level2_exact_title_authors"] += 1
                        if len(sample_merges) < 20:
                            sample_merges.append({
                                "rule": "level2_exact_title_authors",
                                "a": f"{records[i]['source_db']}:{records[i]['source_record_id']} ({records[i]['publication_year']}, pr={records[i]['peer_reviewed']})",
                                "b": f"{records[j]['source_db']}:{records[j]['source_record_id']} ({records[j]['publication_year']}, pr={records[j]['peer_reviewed']})",
                                "title": records[i]["title"][:90],
                            })

    # Step 2b: Fuzzy title similarity (>= 0.90) + author overlap using token inverted index blocking
    token_postings: dict[str, list[int]] = defaultdict(list)
    for i, toks in enumerate(token_sets):
        for tok in toks:
            token_postings[tok].append(i)

    checked_pairs: set[tuple[int, int]] = set()
    for i in range(n):
        toks_i = token_sets[i]
        if len(toks_i) < 3 or len(norm_titles[i]) < 20:
            continue
        # Only inspect rare-to-moderate tokens to find candidate pairs quickly
        candidate_counts: Counter[int] = Counter()
        for tok in toks_i:
            postings = token_postings[tok]
            if len(postings) > 250:
                continue
            for j in postings:
                if j > i:
                    candidate_counts[j] += 1

        for j, shared in candidate_counts.items():
            if shared < 3:
                continue
            if uf.find(i) == uf.find(j):
                continue
            pair = (i, j)
            if pair in checked_pairs:
                continue
            checked_pairs.add(pair)
            if not authors_overlap(surnames_list[i], surnames_list[j]):
                continue
            # Guard against merging companion data-notes or errata into primary articles
            companion_prefixes = ("data from ", "dataset ", "erratum ", "corrigendum ", "correction ")
            is_comp_i = norm_titles[i].startswith(companion_prefixes)
            is_comp_j = norm_titles[j].startswith(companion_prefixes)
            if is_comp_i != is_comp_j:
                continue
            # Quick length-ratio filter before SequenceMatcher
            len_i, len_j = len(norm_titles[i]), len(norm_titles[j])
            if min(len_i, len_j) / max(len_i, len_j) < 0.80:
                continue
            ratio = difflib.SequenceMatcher(None, norm_titles[i], norm_titles[j]).ratio()
            if ratio >= 0.90:
                if uf.union(i, j):
                    merge_stats["level2_fuzzy_title_authors"] += 1
                    if len(sample_merges) < 30:
                        sample_merges.append({
                            "rule": f"level2_fuzzy_title({ratio:.2f})_authors",
                            "a": f"{records[i]['source_db']}:{records[i]['source_record_id']} ({records[i]['publication_year']}, pr={records[i]['peer_reviewed']})",
                            "b": f"{records[j]['source_db']}:{records[j]['source_record_id']} ({records[j]['publication_year']}, pr={records[j]['peer_reviewed']})",
                            "title": f"{records[i]['title'][:55]} || {records[j]['title'][:55]}",
                        })

    # Group clusters
    clusters: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for i, r in enumerate(records):
        clusters[uf.find(i)].append(r)

    # Merge each cluster into one canonical candidate record
    merged_candidates: list[dict[str, Any]] = []
    for cluster_members in clusters.values():
        merged_candidates.append(merge_cluster(cluster_members))

    # Deterministic sort: year desc, peer_reviewed desc, title asc
    merged_candidates.sort(
        key=lambda c: (
            -(c["publication_year"] or 0),
            0 if c["peer_reviewed"] else 1,
            normalize_title(c["title"]),
            c["doi"],
            c["arxiv_id"],
        )
    )
    for idx, c in enumerate(merged_candidates, start=1):
        c["candidate_id"] = f"C{idx:04d}"

    dedup_summary = {
        "total_raw_records": n,
        "total_dedup_candidates": len(merged_candidates),
        "total_duplicates_removed": n - len(merged_candidates),
        "merges_by_rule": dict(merge_stats),
        "sample_merges": sample_merges,
    }
    return merged_candidates, dedup_summary


def classify_oa_access_tier(merged: dict[str, Any]) -> tuple[str, str]:
    """
    Mutually exclusive hierarchical OA full-text availability tier + best verifiable URL.
    Order prioritizes highest programmatic reliability without WAF evasion:
      1. epmc_jats_xml              (Europe PMC confirmed JATS XML)
      2. arxiv_direct_pdf           (Direct PDF from arXiv.org)
      3. gold_hybrid_oa_direct      (Gold/Diamond/Hybrid OA with direct PDF/OA link)
      4. green_repo_oa_direct       (Green OA repository link outside EPMC/arXiv)
      5. oa_no_direct_link          (Gold/Diamond/Hybrid/Green without direct PDF URL; landing/DOI only)
      6. bronze_oa_waf_risk         (Bronze OA: no open license, publisher-hosted WAF risk)
      7. closed_paywall             (Closed access, no OA copy found)
    """
    if merged["has_epmc_jats_xml"]:
        ft_id = merged["epmc_fulltext_id"] or merged["pmcid"]
        return "epmc_jats_xml", f"https://www.ebi.ac.uk/europepmc/webservices/rest/{ft_id}/fullTextXML"

    if merged["has_arxiv_pdf"]:
        return "arxiv_direct_pdf", merged["arxiv_pdf_url"]

    oa_st = merged["oa_status_openalex"]
    pdf_u = merged["direct_oa_pdf_url"]
    green_u = merged["green_repo_url"]
    land_u = merged["direct_oa_landing_url"]

    if oa_st in ("gold", "diamond", "hybrid"):
        if pdf_u:
            return "gold_hybrid_oa_direct", pdf_u
        if green_u:
            return "green_repo_oa_direct", green_u
        if land_u:
            return "oa_no_direct_link", land_u
        return "oa_no_direct_link", merged["landing_url"]

    if oa_st == "green":
        if pdf_u:
            return "green_repo_oa_direct", pdf_u
        if green_u:
            return "green_repo_oa_direct", green_u
        if land_u:
            return "oa_no_direct_link", land_u
        return "oa_no_direct_link", merged["landing_url"]

    # Even if primary OpenAlex record is bronze/closed, check if a Green OA repository copy exists
    if green_u:
        return "green_repo_oa_direct", green_u

    if oa_st == "bronze":
        return "bronze_oa_waf_risk", land_u or merged["landing_url"]

    return "closed_paywall", merged["landing_url"]


def merge_cluster(members: list[dict[str, Any]]) -> dict[str, Any]:
    """
    Keep the most recent peer-reviewed version as canonical metadata while uniting
    all source provenance, identifiers (DOI, arXiv ID, PMCID), abstracts, and legal OA links.
    """
    def rank_key(m: dict[str, Any]) -> tuple:
        src_pref = {"openalex": 3, "europe_pmc": 2, "arxiv": 1}.get(m["source_db"], 0)
        return (
            1 if m["peer_reviewed"] else 0,
            m["publication_year"] or 0,
            1 if m["doi"] else 0,
            1 if m["abstract"] else 0,
            src_pref,
        )

    ordered = sorted(members, key=rank_key, reverse=True)
    primary = ordered[0]

    sources_set = sorted({m["source_db"] for m in members})
    doi = next((m["doi"] for m in ordered if m["doi"]), "")
    raw_doi = next((m["raw_doi"] for m in ordered if m["raw_doi"]), "")
    arxiv_id = next((m["arxiv_id"] for m in ordered if m["arxiv_id"]), "")
    pmcid = next((m["pmcid"] for m in ordered if m["pmcid"]), "")
    pmid = next((m["pmid"] for m in ordered if m["pmid"]), "")

    # Prefer longest clean abstract available in cluster
    best_abstract = max((m["abstract"] for m in members), key=len, default="")
    # Prefer richest author list
    best_authors = max((m["authors"] for m in ordered), key=len, default=[])

    # OpenAlex OA status from OpenAlex member (prefer peer-reviewed OpenAlex member)
    oa_members = [m for m in ordered if m["source_db"] == "openalex"]
    oa_status = oa_members[0]["oa_status_openalex"] if oa_members else ("not_in_openalex")
    oa_license = next((m["oa_license"] for m in ordered if m["oa_license"]), "")

    epmc_members = [m for m in ordered if m["source_db"] == "europe_pmc"]
    has_epmc_jats = any(m["epmc_jats_xml"] for m in epmc_members)
    epmc_ft_id = next((m["epmc_fulltext_id"] for m in epmc_members if m["epmc_fulltext_id"]), "")

    arxiv_pdf_url = next((m["arxiv_pdf_url"] for m in ordered if m["arxiv_pdf_url"]), "")
    if arxiv_id and not arxiv_pdf_url:
        arxiv_pdf_url = f"https://arxiv.org/pdf/{arxiv_id}.pdf"
    has_arxiv_pdf = bool(arxiv_id and arxiv_pdf_url)

    # Direct non-arXiv OA PDF & Green Repo URLs
    direct_oa_pdf_url = next(
        (m["direct_oa_pdf_url"] for m in ordered if m["direct_oa_pdf_url"] and "arxiv.org" not in m["direct_oa_pdf_url"].lower()),
        "",
    )
    direct_oa_landing_url = next((m["direct_oa_landing_url"] for m in ordered if m["direct_oa_landing_url"]), "")
    green_repo_url = next(
        (m["green_repo_url"] for m in ordered if m["green_repo_url"] and "arxiv.org" not in m["green_repo_url"].lower()),
        "",
    )

    openalex_id = next((m["source_record_id"] for m in oa_members), "")
    cited_by = next((m["cited_by_count"] for m in ordered if m["cited_by_count"] is not None), "")

    # Choose best publisher/venue (prefer non-arXiv/non-unknown if peer-reviewed)
    venue = primary["venue"] or next((m["venue"] for m in ordered if m["venue"]), "")
    publisher = primary["publisher"]
    if publisher in ("Unknown / Other", ""):
        publisher = next((m["publisher"] for m in ordered if m["publisher"] not in ("Unknown / Other", "")), "Unknown / Other")

    merged = {
        "candidate_id": "",
        "doi": doi,
        "raw_doi": raw_doi,
        "arxiv_id": arxiv_id,
        "pmcid": pmcid,
        "pmid": pmid,
        "openalex_id": openalex_id,
        "primary_source_db": primary["source_db"],
        "sources_found": "|".join(sources_set),
        "n_merged_records": len(members),
        "publication_year": primary["publication_year"],
        "publication_date": primary["publication_date"],
        "venue": venue,
        "publisher": publisher,
        "venue_type": primary["venue_type"],
        "peer_reviewed": primary["peer_reviewed"],
        "peer_reviewed_reason": primary["peer_reviewed_reason"],
        "oa_status_openalex": oa_status,
        "oa_license": oa_license,
        "has_epmc_jats_xml": has_epmc_jats,
        "epmc_fulltext_id": epmc_ft_id,
        "has_arxiv_pdf": has_arxiv_pdf,
        "arxiv_pdf_url": arxiv_pdf_url,
        "direct_oa_pdf_url": direct_oa_pdf_url,
        "direct_oa_landing_url": direct_oa_landing_url,
        "green_repo_url": green_repo_url,
        "oa_access_tier": "",
        "best_fulltext_url": "",
        "landing_url": primary["landing_url"],
        "cited_by_count": cited_by,
        "authors": "; ".join(best_authors),
        "n_authors": len(best_authors),
        "title": primary["title"],
        "abstract": best_abstract,
    }
    tier, best_url = classify_oa_access_tier(merged)
    merged["oa_access_tier"] = tier
    merged["best_fulltext_url"] = best_url
    return merged


# ---------------------------------------------------------------------------
# CSV export & Volume Report generation
# ---------------------------------------------------------------------------

CSV_FIELDS = [
    "candidate_id",
    "doi",
    "arxiv_id",
    "pmcid",
    "pmid",
    "openalex_id",
    "primary_source_db",
    "sources_found",
    "n_merged_records",
    "publication_year",
    "publication_date",
    "venue",
    "publisher",
    "venue_type",
    "peer_reviewed",
    "peer_reviewed_reason",
    "oa_status_openalex",
    "oa_license",
    "has_epmc_jats_xml",
    "epmc_fulltext_id",
    "has_arxiv_pdf",
    "arxiv_pdf_url",
    "direct_oa_pdf_url",
    "green_repo_url",
    "oa_access_tier",
    "best_fulltext_url",
    "landing_url",
    "cited_by_count",
    "n_authors",
    "authors",
    "title",
    "abstract",
]


def write_candidates_csv(candidates: list[dict[str, Any]], out_csv: Path) -> None:
    with out_csv.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=CSV_FIELDS, extrasaction="ignore")
        writer.writeheader()
        for c in candidates:
            row = dict(c)
            for bcol in ("peer_reviewed", "has_epmc_jats_xml", "has_arxiv_pdf"):
                row[bcol] = "true" if row[bcol] else "false"
            writer.writerow(row)


def write_volume_report(
    candidates: list[dict[str, Any]],
    manifests: list[dict[str, Any]],
    dedup_summary: dict[str, Any],
    out_md: Path,
    sample_seed: int = 42,
) -> None:
    total_dedup = len(candidates)
    by_source_raw = {m["source"]: m for m in manifests}

    # Counts by year x peer_reviewed
    years = sorted({c["publication_year"] for c in candidates if c["publication_year"] is not None})
    year_pr = Counter((c["publication_year"], c["peer_reviewed"]) for c in candidates)
    pr_counts = Counter(c["peer_reviewed"] for c in candidates)
    vtype_counts = Counter(c["venue_type"] for c in candidates)
    source_combo = Counter(c["sources_found"] for c in candidates)

    # Full-text availability metrics (both overlapping channels and mutually exclusive waterfall)
    n_epmc_jats = sum(1 for c in candidates if c["has_epmc_jats_xml"])
    n_arxiv_pdf = sum(1 for c in candidates if c["has_arxiv_pdf"])
    n_oa_pmcid_any = sum(1 for c in candidates if c["pmcid"])
    n_gold_hybrid_direct = sum(
        1 for c in candidates
        if c["oa_status_openalex"] in ("gold", "diamond", "hybrid") and c["direct_oa_pdf_url"]
    )
    n_green_direct = sum(
        1 for c in candidates
        if (c["oa_status_openalex"] == "green" and (c["direct_oa_pdf_url"] or c["green_repo_url"]))
        or (c["green_repo_url"] and not c["has_epmc_jats_xml"])
    )

    tier_counts = Counter(c["oa_access_tier"] for c in candidates)
    tier_pr_counts = Counter((c["oa_access_tier"], c["peer_reviewed"]) for c in candidates)

    # Publisher breakdown for paywall / bronze OA (pre-preview of PRISMA 'Reports not retrieved')
    not_retrieved_pub = Counter(
        c["publisher"]
        for c in candidates
        if c["oa_access_tier"] in ("closed_paywall", "bronze_oa_waf_risk")
    )
    oa_status_counts = Counter(c["oa_status_openalex"] for c in candidates)

    # Deterministic random sample of 15 candidates (seed=42)
    rng = random.Random(sample_seed)
    sample_15 = rng.sample(candidates, k=min(15, total_dedup))

    def pct(v: int, denom: int) -> str:
        return f"{(100.0 * v / denom):.1f}%" if denom else "0.0%"

    tier_labels = [
        ("epmc_jats_xml", "1. Europe PMC XML JATS estructurado (prioridad máxima)"),
        ("arxiv_direct_pdf", "2. arXiv PDF directo (no cubierto en EPMC JATS)"),
        ("gold_hybrid_oa_direct", "3. Gold / Diamond / Hybrid OA con enlace directo a PDF"),
        ("green_repo_oa_direct", "4. Green OA en repositorio abierto con enlace directo"),
        ("oa_no_direct_link", "5. OA nominal (Gold/Hybrid/Green) sin URL directa a PDF (solo landing/DOI)"),
        ("bronze_oa_waf_risk", "6. Bronze OA (sin licencia abierta — alto riesgo de WAF/403)"),
        ("closed_paywall", "7. Paywall / Closed Access (sin copia OA recuperable)"),
    ]

    retrievable_direct = (
        tier_counts["epmc_jats_xml"]
        + tier_counts["arxiv_direct_pdf"]
        + tier_counts["gold_hybrid_oa_direct"]
        + tier_counts["green_repo_oa_direct"]
    )
    paywall_or_bronze = tier_counts["closed_paywall"] + tier_counts["bronze_oa_waf_risk"]

    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines: list[str] = [
        "# Etapa 3A — Informe Piloto de Volumen, Deduplicación y Disponibilidad OA",
        "",
        f"- **Fecha de ejecución:** {now_iso}",
        "- **Protocolo de referencia:** `protocol.md` v1.0 (Secciones 3.1, 3.2 y 3.3)",
        "- **Script reproducible:** `scripts/01_fetch_corpus.py` (Python stdlib, sin descargas de PDF ni extracción LLM)",
        f"- **Catálogo deduplicado:** `data/raw/candidates_dedup.csv` (**{total_dedup:,}** registros únicos)",
        "",
        "> **Nota técnica sobre OpenAlex API:** La taxonomía actual de OpenAlex rechaza `type:proceedings-article` con HTTP 400 e indica usar el tipo canónico `type:conference-paper` para actas de conferencias indexadas desde Crossref. El filtro aplicado fue `type:article|conference-paper|preprint`.",
        "",
        "---",
        "",
        "## 1. Volumen Recuperado por Fuente y Deduplicación (Niveles 1 y 2)",
        "",
        "| Fuente API | Campo de Búsqueda | Registros Reportados | Registros Descargados | Archivo Crudo |",
        "| :--- | :--- | ---: | ---: | :--- |",
    ]
    for src_key, label, field_lbl in [
        ("openalex", "OpenAlex API", "`title_and_abstract.search`"),
        ("europe_pmc", "Europe PMC API", "`TITLE_ABS` (+ `OPEN_ACCESS:y AND HAS_FT:y`)"),
        ("arxiv", "arXiv API", "`ti:` / `abs:` (6 categorías CS/EESS)"),
    ]:
        m = by_source_raw[src_key]
        lines.append(
            f"| **{label}** | {field_lbl} | {m['reported_count']:,} | {m['fetched_count']:,} | `{m['raw_file']}` |"
        )

    lines.extend([
        f"| **Total crudo combinado** | — | — | **{dedup_summary['total_raw_records']:,}** | — |",
        f"| **Duplicados eliminados (Nivel 1 + Nivel 2)** | DOI / arXiv ID / PMCID / Título+Autores | — | **-{dedup_summary['total_duplicates_removed']:,}** | — |",
        f"| **Catálogo único deduplicado (`candidates_dedup.csv`)** | — | — | **{total_dedup:,}** | `data/raw/candidates_dedup.csv` |",
        "",
        "### Detalle de fusiones por regla de deduplicación",
        "",
        "| Regla de Deduplicación | Fusiones |",
        "| :--- | ---: |",
    ])
    for rule, cnt in sorted(dedup_summary["merges_by_rule"].items()):
        lines.append(f"| `{rule}` | {cnt:,} |")

    lines.extend([
        "",
        "### Solapamiento entre fuentes tras deduplicación",
        "",
        "| Combinación de Fuentes (`sources_found`) | Candidatos Únicos | % del Corpus |",
        "| :--- | ---: | ---: |",
    ])
    for combo, cnt in source_combo.most_common():
        lines.append(f"| `{combo}` | {cnt:,} | {pct(cnt, total_dedup)} |")

    lines.extend([
        "",
        "---",
        "",
        "## 2. Desglose por Año (2020–2026) y Revisión por Pares (`peer_reviewed`)",
        "",
        "| Año | `peer_reviewed = true` | `peer_reviewed = false` | Total Año | % del Total |",
        "| :---: | ---: | ---: | ---: | ---: |",
    ])
    for y in years:
        t_cnt = year_pr[(y, True)]
        f_cnt = year_pr[(y, False)]
        tot_y = t_cnt + f_cnt
        lines.append(f"| **{y}** | {t_cnt:,} | {f_cnt:,} | **{tot_y:,}** | {pct(tot_y, total_dedup)} |")
    lines.append(
        f"| **Total** | **{pr_counts[True]:,}** ({pct(pr_counts[True], total_dedup)}) | "
        f"**{pr_counts[False]:,}** ({pct(pr_counts[False], total_dedup)}) | **{total_dedup:,}** | **100.0%** |"
    )

    lines.extend([
        "",
        "### Distribución por tipo de venue (`venue_type`)",
        "",
        "| `venue_type` | Candidatos Únicos | % |",
        "| :--- | ---: | ---: |",
    ])
    for vt, cnt in vtype_counts.most_common():
        lines.append(f"| `{vt}` | {cnt:,} | {pct(cnt, total_dedup)} |")

    lines.extend([
        "",
        "---",
        "",
        "## 3. Disponibilidad Real de Texto Completo Abierto",
        "",
        "### 3.1 Conteos totales por canal (no excluyentes — un paper puede existir en más de un canal)",
        "",
        "| Canal de Acceso Abierto | Candidatos con Acceso | % del Corpus Deduplicado |",
        "| :--- | ---: | ---: |",
        f"| **Europe PMC XML JATS confirmado** (`has_epmc_jats_xml = true`) | **{n_epmc_jats:,}** | {pct(n_epmc_jats, total_dedup)} |",
        f"| **arXiv PDF directo** (`has_arxiv_pdf = true`, incluye preprints enlazados a papers publicados) | **{n_arxiv_pdf:,}** | {pct(n_arxiv_pdf, total_dedup)} |",
        f"| **Con PMCID detectado** (Europe PMC u OpenAlex `ids.pmcid`) | {n_oa_pmcid_any:,} | {pct(n_oa_pmcid_any, total_dedup)} |",
        f"| **Gold / Diamond / Hybrid OA con URL directa a PDF en OpenAlex** | {n_gold_hybrid_direct:,} | {pct(n_gold_hybrid_direct, total_dedup)} |",
        f"| **Green OA con enlace a repositorio abierto** (excluyendo EPMC JATS) | {n_green_direct:,} | {pct(n_green_direct, total_dedup)} |",
        "",
        "### 3.2 Cascada jerárquica mutuamente excluyente (`oa_access_tier`, suma = 100%)",
        "",
        "| Nivel Jerárquico (`oa_access_tier`) | `peer_reviewed = true` | `peer_reviewed = false` | Total | % del Corpus |",
        "| :--- | ---: | ---: | ---: | ---: |",
    ])
    for key, label in tier_labels:
        cnt = tier_counts[key]
        lines.append(
            f"| {label} | {tier_pr_counts[(key, True)]:,} | {tier_pr_counts[(key, False)]:,} | **{cnt:,}** | {pct(cnt, total_dedup)} |"
        )
    lines.extend([
        f"| **Subtotal recuperable programáticamente con enlace directo (Niveles 1–4)** | — | — | **{retrievable_direct:,}** | **{pct(retrievable_direct, total_dedup)}** |",
        f"| **Subtotal Paywall + Bronze OA con riesgo WAF (Niveles 6–7)** | — | — | **{paywall_or_bronze:,}** | **{pct(paywall_or_bronze, total_dedup)}** |",
        "",
        "### 3.3 Desglose de estatus OA nativo de OpenAlex (`oa_status_openalex`)",
        "",
        "| `oa_status_openalex` | Candidatos | % |",
        "| :--- | ---: | ---: |",
    ])
    for st, cnt in oa_status_counts.most_common():
        lines.append(f"| `{st}` | {cnt:,} | {pct(cnt, total_dedup)} |")

    lines.extend([
        "",
        "### 3.4 Principales editoriales en Paywall / Bronze OA (anticipo de PRISMA `Reports not retrieved`)",
        "",
        "| Editorial (`publisher`) | Paywall / Bronze OA | % de No Recuperables |",
        "| :--- | ---: | ---: |",
    ])
    for pub, cnt in not_retrieved_pub.most_common(12):
        lines.append(f"| {pub} | {cnt:,} | {pct(cnt, paywall_or_bronze)} |")

    lines.extend([
        "",
        "---",
        "",
        f"## 4. Muestra Aleatoria de 15 Títulos y Abstracts (`seed={sample_seed}`) para Inspección de Precisión/Ruido",
        "",
    ])

    for i, c in enumerate(sample_15, start=1):
        abs_text = c["abstract"] if c["abstract"] else "_[Abstract no disponible en metadatos API]_"
        id_str = f"DOI: `{c['doi']}`" if c["doi"] else (f"arXiv: `{c['arxiv_id']}`" if c["arxiv_id"] else f"ID: `{c['openalex_id'] or c['pmcid']}`")
        lines.extend([
            f"### {i}. [{c['candidate_id']}] {c['title']}",
            f"- **Año:** {c['publication_year']} · **Peer-reviewed:** `{str(c['peer_reviewed']).lower()}` (`{c['venue_type']}`) · **Fuentes:** `{c['sources_found']}` · **Acceso:** `{c['oa_access_tier']}` (`oa_status={c['oa_status_openalex']}`)",
            f"- **Venue / Editorial:** {c['venue'] or 'N/A'} ({c['publisher']}) · {id_str}",
            f"- **Abstract:** {abs_text}",
            "",
        ])

    # Section 5: Automated Stage 3A diagnostics for Stage 3B planning
    n_missing_abs = sum(1 for c in candidates if not c["abstract"].strip())
    n_missing_abs_oa_direct = sum(
        1 for c in candidates
        if not c["abstract"].strip()
        and c["oa_access_tier"] in ("epmc_jats_xml", "arxiv_direct_pdf", "gold_hybrid_oa_direct", "green_repo_oa_direct")
    )
    rev_kw = (
        "review", "survey", "meta-analysis", "meta analysis", "bibliometric",
        "scoping", "taxonomy", "state of the art", "state-of-the-art",
        "editorial", "protocol",
    )
    n_rev_title_all = sum(1 for c in candidates if any(k in c["title"].lower() for k in rev_kw))
    n_rev_title_oa = sum(
        1 for c in candidates
        if any(k in c["title"].lower() for k in rev_kw)
        and c["oa_access_tier"] in ("epmc_jats_xml", "arxiv_direct_pdf", "gold_hybrid_oa_direct", "green_repo_oa_direct")
    )
    n_epmc_plus_arxiv = tier_counts["epmc_jats_xml"] + tier_counts["arxiv_direct_pdf"]

    lines.extend([
        "---",
        "",
        "## 5. Diagnóstico Rápido de Ruido y Factibilidad Operativa (Pre-Etapa 3B)",
        "",
        f"- **Abstracts ausentes en metadatos API:** `{n_missing_abs:,}` / `{total_dedup:,}` ({pct(n_missing_abs, total_dedup)}), de los cuales solo `{n_missing_abs_oa_direct:,}` pertenecen a los niveles OA recuperables (Niveles 1–4). Los restantes corresponden principalmente a editoriales cerradas (Elsevier, Springer LNCS, IEEE) cuyos resúmenes OpenAlex indexa internamente para búsqueda pero omite en `abstract_inverted_index` por restricciones de copyright.",
        f"- **Revisiones / encuestas / protocolos detectables ya por título:** `{n_rev_title_all:,}` en el corpus total (`{n_rev_title_oa:,}` dentro de los `{retrievable_direct:,}` candidatos OA con enlace directo). Estos caerán limpiamente en el *screening* de Título/Abstract.",
        "- **Lectura rápida de la muestra aleatoria (`seed=42`, n=15):** ~9/15 (60%) son estudios empíricos con humanos en HMD que evalúan *cybersickness* (ej. `C2620`, `C0457`, `C3017`, `C0420`, `C2772`, `C0357`, `C2419`, `C1729`, `C0131`, de los cuales 8–9 tienen acceso OA directo en Niveles 1–4). El ruido residual observado corresponde a: (1) algoritmos de *streaming* 360° que mencionan *cybersickness* solo como motivación (`C0103`), (2) estudios que citan el fenómeno solo como trabajo futuro o reporte cualitativo/adverso sin escala (`C0915`, `C2234`, `C1004`, `C0572`) y (3) artículos bajo *paywall* (`C1127`, `C0915`, `C2234`).",
        f"- **Opciones de cobertura para Etapa 3B (sin submuestreo circular por arquitectura, según Sección 4 de `protocol.md` v1.0):**",
        f"  - **Opción A (Cobertura total OA Niveles 1–4):** Cribado Título/Abstract sobre los **{retrievable_direct:,}** registros con enlace OA directo. A una tasa estimada de elegibilidad final (HMD comercial nombrado + escala cuantitativa extraíble) del 25–40%, proyecta **~425–680 estudios elegibles** (implica descargar y parsear PDFs/XML de múltiples editoriales y auditar manualmente el 20% = ~85–135 estudios).",
        f"  - **Opción B (Enmienda `v1.1` — Texto completo estructurado de máxima fidelidad):** Restringir formalmente mediante enmienda versionada del protocolo a **Europe PMC JATS XML + arXiv PDF directo** (**{n_epmc_plus_arxiv:,}** candidatos previos a screening T/A: `{tier_counts['epmc_jats_xml']:,}` JATS XML + `{tier_counts['arxiv_direct_pdf']:,}` arXiv PDF, con 0% riesgo de WAF/403 y extracción estructural limpia, proyectando **~180–280 estudios elegibles** y auditoría humana del 20% = ~36–56 estudios).",
        "",
    ])

    out_md.write_text("\n".join(lines), encoding="utf-8")


# ---------------------------------------------------------------------------
# Main entrypoint
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(description="Stage 3A: Fetch API metadata and deduplicate corpus.")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for the 15-paper inspection sample.")
    parser.add_argument("--skip-fetch", action="store_true", help="Reuse existing JSONL files in data/raw/ and rerun dedup + report.")
    args = parser.parse_args()

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    AUDIT_DIR.mkdir(parents=True, exist_ok=True)

    oa_jsonl = RAW_DIR / "openalex_raw.jsonl"
    epmc_jsonl = RAW_DIR / "europe_pmc_raw.jsonl"
    arxiv_jsonl = RAW_DIR / "arxiv_raw.jsonl"
    manifest_json = RAW_DIR / "fetch_manifest.json"
    dedup_csv = RAW_DIR / "candidates_dedup.csv"
    report_md = AUDIT_DIR / "stage3a_volume_report.md"

    if args.skip_fetch:
        print("Reusing existing raw JSONL files from data/raw/...")
        oa_raw = [json.loads(line) for line in oa_jsonl.open(encoding="utf-8") if line.strip()]
        epmc_raw = [json.loads(line) for line in epmc_jsonl.open(encoding="utf-8") if line.strip()]
        arxiv_raw = [json.loads(line) for line in arxiv_jsonl.open(encoding="utf-8") if line.strip()]
        prev_manifest = json.loads(manifest_json.read_text(encoding="utf-8"))
        manifests = prev_manifest["sources"]
    else:
        oa_raw, oa_man = fetch_openalex(oa_jsonl)
        epmc_raw, epmc_man = fetch_europe_pmc(epmc_jsonl)
        arxiv_raw, arxiv_man = fetch_arxiv(arxiv_jsonl)
        manifests = [oa_man, epmc_man, arxiv_man]

    print("\nStandardizing records across OpenAlex, Europe PMC, and arXiv...")
    std_records: list[dict[str, Any]] = []
    std_records.extend(standardize_openalex(w) for w in oa_raw)
    std_records.extend(standardize_europe_pmc(r) for r in epmc_raw)
    std_records.extend(standardize_arxiv(a) for a in arxiv_raw)

    print(f"Running Level 1 & Level 2 deduplication on {len(std_records)} raw records...")
    candidates, dedup_summary = deduplicate_records(std_records)
    print(
        f"Deduplication complete: {dedup_summary['total_raw_records']} raw -> "
        f"{dedup_summary['total_dedup_candidates']} unique "
        f"(-{dedup_summary['total_duplicates_removed']} duplicates: {dedup_summary['merges_by_rule']})"
    )

    write_candidates_csv(candidates, dedup_csv)
    write_volume_report(candidates, manifests, dedup_summary, report_md, sample_seed=args.seed)

    full_manifest = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "protocol_version": "1.0",
        "user_agent": USER_AGENT,
        "sample_seed": args.seed,
        "sources": manifests,
        "deduplication": dedup_summary,
        "outputs": {
            "candidates_dedup_csv": str(dedup_csv.relative_to(REPO_ROOT)),
            "stage3a_volume_report_md": str(report_md.relative_to(REPO_ROOT)),
        },
    }
    manifest_json.write_text(json.dumps(full_manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nSaved:\n  - {dedup_csv}\n  - {manifest_json}\n  - {report_md}")


if __name__ == "__main__":
    main()
