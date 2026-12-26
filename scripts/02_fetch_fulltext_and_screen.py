#!/usr/bin/env python3
"""
Stage 3B: Reproducible Full-Text Fetcher & Deterministic Conservative Pre-Screener
Project: VR/AR HMD Cybersickness Audit (PROTOCOL.md v1.1, Amendment v1.1)

Scope:
  100% of candidates from data/raw/candidates_dedup.csv with oa_access_tier in
  {'epmc_jats_xml', 'arxiv_direct_pdf'} (N = 594: 465 EPMC JATS XML + 129 arXiv PDF).

Tasks:
  1. Download JATS XML from Europe PMC -> data/fulltext/xml/
     Download PDFs from arXiv         -> data/fulltext/pdf/
     (Polite per-host rate limiting, retries with backoff, resumable on disk.)
  2. Parse full text (xml.etree.ElementTree for JATS XML; pypdf + pdfplumber for PDFs)
     while cleanly separating bibliography/ref-list from article body.
  3. Apply conservative deterministic pre-screening (prioritizing high sensitivity):
       a) Exclude only unequivocal reviews / surveys / meta-analyses / protocols / editorials.
       b) Verify presence in full text (body/tables/abstract) of >= 1 valid scale
          (SSQ, VRSQ, FMS, CSQ-VR, MISC, MSAQ).
       c) Verify presence in full text (body/tables/abstract) of >= 1 identifiable
          commercial HMD (>60 models dictionary).
  4. Export compact LLM-ready snippet JSONs for passing papers -> data/snippets/{candidate_id}.json
  5. Export complete decision log -> data/screening_log.csv
  6. Export fixed-seed (seed=42) sample of 100 excluded papers -> audit/excluded_sample_for_human_check.csv
  7. Generate Stage 3B report -> audit/stage3b_screening_report.md

Dependencies: Python 3.10+ stdlib + pypdf + pdfplumber.
"""

from __future__ import annotations

import argparse
import csv
import json
import logging
import os
import random
import re
import signal
import sys
import time
import urllib.error
import urllib.request
import warnings
import xml.etree.ElementTree as ET
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pdfplumber
import pypdf

# Suppress noisy pypdf/pdfminer font/CMap warnings on academic LaTeX PDFs
warnings.filterwarnings("ignore")
for _log_name in ("pypdf", "pdfminer", "pdfplumber"):
    logging.getLogger(_log_name).setLevel(logging.CRITICAL)

REPO_ROOT = Path(__file__).resolve().parent.parent
RAW_CSV = REPO_ROOT / "data" / "raw" / "candidates_dedup.csv"
EPMC_RAW_JSONL = REPO_ROOT / "data" / "raw" / "europe_pmc_raw.jsonl"
XML_DIR = REPO_ROOT / "data" / "fulltext" / "xml"
PDF_DIR = REPO_ROOT / "data" / "fulltext" / "pdf"
SNIPPETS_DIR = REPO_ROOT / "data" / "snippets"
SCREENING_LOG_CSV = REPO_ROOT / "data" / "screening_log.csv"
EXCLUDED_SAMPLE_CSV = REPO_ROOT / "audit" / "excluded_sample_for_human_check.csv"
REPORT_MD = REPO_ROOT / "audit" / "stage3b_screening_report.md"

REPO_URL = "https://github.com/DanoTom/vr-ar-hmd-cybersickness-audit"
CONTACT = os.getenv("RESEARCH_CONTACT_EMAIL", "https://github.com/DanoTom/vr-ar-hmd-cybersickness-audit")
USER_AGENT = f"vr-ar-hmd-cybersickness-audit/1.1 (+{REPO_URL}; contact: {CONTACT})"


# ---------------------------------------------------------------------------
# Rule (a): Unequivocal Review / Survey / Meta-Analysis / Protocol Patterns
# ---------------------------------------------------------------------------

UNEQUIVOCAL_JATS_EXCLUDE_TYPES = {
    "review-article",
    "systematic-review",
    "editorial",
    "letter",
    "correction",
    "erratum",
    "retraction",
    "book-review",
    "study-protocol",
    "protocol",
    "commentary",
    "perspective",
    "opinion",
}

UNEQUIVOCAL_EPMC_PUBTYPES_EXCLUDE = {
    "review-article",
    "systematic review",
    "systematic-review",
    "meta-analysis",
    "clinical trial protocol",
    "study protocol",
    "editorial",
    "published erratum",
    "retraction of publication",
    "comment",
    "letter",
}

EPMC_EMPIRICAL_OVERRIDE_PUBTYPES = {
    "research-article",
    "randomized controlled trial",
    "clinical trial",
    "comparative study",
    "observational study",
}

TITLE_REVIEW_PROTOCOL_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    (
        "title_systematic_or_scoping_review",
        re.compile(
            r"\b(?:systematic|scoping|narrative|literature|umbrella|integrative|rapid|critical|"
            r"comprehensive|mini|state[- ]of[- ]the[- ]art)\s+review\b",
            re.IGNORECASE,
        ),
    ),
    (
        "title_meta_analysis",
        re.compile(r"\bmeta[- ]analys(?:is|es)\b", re.IGNORECASE),
    ),
    (
        "title_bibliometric",
        re.compile(r"\bbibliometric\s+(?:analysis|review|study|mapping)\b", re.IGNORECASE),
    ),
    (
        "title_literature_survey",
        re.compile(
            r"(?:\b(?:a|an|comprehensive|systematic)\s+survey\s+(?:of|on)\b|:\s*(?:a\s+)?survey\b|"
            r"\bsurvey\s+on\s+(?:cybersickness|vr\s+sickness|virtual\s+reality|motion\s+sickness))",
            re.IGNORECASE,
        ),
    ),
    (
        "title_review_colon_or_article",
        re.compile(
            r"(?:\breview\s+of\s+(?:the\s+)?literature\b|\breview\s+article\b|"
            r":\s*(?:a\s+|an\s+)?review\b|\breview\s+and\s+(?:future|research\s+agenda|challenges|perspectives|meta))",
            re.IGNORECASE,
        ),
    ),
    (
        "title_study_or_trial_protocol",
        re.compile(
            r"(?:\b(?:study|trial|clinical\s+trial|research)\s+protocol\b|"
            r"\bprotocol\s+for\s+(?:a|an)\s+(?:randomi[sz]ed|clinical|pilot|feasibility|controlled|prospective|scoping|systematic)\b|"
            r":\s*(?:a\s+)?(?:study\s+)?protocol\b)",
            re.IGNORECASE,
        ),
    ),
    (
        "title_editorial_or_erratum",
        re.compile(r"^(?:editorial|corrigendum|erratum|correction|retraction)\s*:", re.IGNORECASE),
    ),
]


# ---------------------------------------------------------------------------
# Rule (b): Valid Cybersickness Scale Patterns (High Sensitivity + Disambiguation)
# ---------------------------------------------------------------------------

SCALE_SPECS: dict[str, dict[str, Any]] = {
    "SSQ": {
        "full_patterns": [
            re.compile(r"\bsimulator\s+sickness\s+questionnaires?\b", re.IGNORECASE),
            re.compile(r"\bsimulation\s+sickness\s+questionnaires?\b", re.IGNORECASE),
            re.compile(r"\bkennedy(?:'s)?\s+simulator\s+sickness\b", re.IGNORECASE),
        ],
        "acronym_pattern": re.compile(r"\bSSQ(?:-[A-Z0-9]+)?\b"),
        "collision_patterns": [
            re.compile(r"\bsocial\s+support\s+questionnaire\b", re.IGNORECASE),
            re.compile(r"\bspeech,\s*spatial\s+and\s+qualities\b", re.IGNORECASE),
            re.compile(r"\bswallowing\s+status\s+questionnaire\b", re.IGNORECASE),
        ],
        "context_pattern": re.compile(
            r"\b(?:sickness|cybersickness|nausea|oculomotor|disorientation|kennedy|vims|symptom)\b",
            re.IGNORECASE,
        ),
    },
    "VRSQ": {
        "full_patterns": [
            re.compile(r"\bvirtual\s+reality\s+sickness\s+questionnaires?\b", re.IGNORECASE),
            re.compile(r"\bvr\s+sickness\s+questionnaires?\b", re.IGNORECASE),
        ],
        "acronym_pattern": re.compile(r"\bVRSQ\b"),
        "collision_patterns": [],
        "context_pattern": None,
    },
    "FMS": {
        "full_patterns": [
            re.compile(r"\bfast\s+motion\s+sickness(?:\s+scale)?\b", re.IGNORECASE),
            re.compile(r"\bfast\s+ms\s+scale\b", re.IGNORECASE),
        ],
        "acronym_pattern": re.compile(r"\bFMS\b"),
        "collision_patterns": [
            re.compile(r"\bfugl[- ]meyer\b", re.IGNORECASE),
            re.compile(r"\bfunctional\s+movement\s+screen\b", re.IGNORECASE),
            re.compile(r"\bfibromyalgia\s+syndrome\b", re.IGNORECASE),
            re.compile(r"\bfatigue\s+(?:management|measurement)\s+scale\b", re.IGNORECASE),
            re.compile(r"\bfine\s+motor\s+skills?\b", re.IGNORECASE),
            re.compile(r"\bflight\s+management\s+system\b", re.IGNORECASE),
            re.compile(r"\bfull\s+motion\s+simulator\b", re.IGNORECASE),
        ],
        "context_pattern": re.compile(
            r"\b(?:keshavarz|hecht|motion\s+sickness|cybersickness|vims|frank\s+sickness|0\s*[–-]\s*20|0\s+to\s+20)\b",
            re.IGNORECASE,
        ),
    },
    "CSQ-VR": {
        "full_patterns": [
            re.compile(r"\bcybersickness\s+(?:in\s+)?(?:virtual\s+reality|vr)\s+questionnaires?\b", re.IGNORECASE),
            re.compile(r"\bcybersickness\s+questionnaires?\b", re.IGNORECASE),
        ],
        "acronym_pattern": re.compile(r"\bCSQ-?VR\b"),
        "collision_patterns": [],
        "context_pattern": None,
        "secondary_acronym": re.compile(r"\bCSQ\b"),
        "secondary_context": re.compile(
            r"\b(?:cybersickness|kourtesis|stone\s*,?\s*\(?2017|vr\s+sickness|nausea|vestibular|oculomotor)\b",
            re.IGNORECASE,
        ),
    },
    "MISC": {
        "full_patterns": [
            re.compile(r"\bmotion\s+illness\s+symptoms?\s+classification\b", re.IGNORECASE),
            re.compile(r"\bmisery\s+scale\b", re.IGNORECASE),
        ],
        "acronym_pattern": re.compile(r"\bMISC\b"),
        "require_context_for_acronym": True,
        "collision_patterns": [],
        "context_pattern": re.compile(
            r"\b(?:misery|motion\s+illness|sickness|cybersickness|bos\s+et\s+al|reuten|nausea|vims)\b",
            re.IGNORECASE,
        ),
    },
    "MSAQ": {
        "full_patterns": [
            re.compile(r"\bmotion\s+sickness\s+assessment\s+questionnaires?\b", re.IGNORECASE),
        ],
        "acronym_pattern": re.compile(r"\bMSAQ\b"),
        "collision_patterns": [],
        "context_pattern": None,
    },
}


# ---------------------------------------------------------------------------
# Rule (c): Comprehensive Commercial HMD Dictionary (>60 models, 2014-2026)
# Ordered from most specific to more general to prevent substring shadowing.
# ---------------------------------------------------------------------------

HMD_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    # Meta / Oculus
    ("meta_quest_3s", re.compile(r"\b(?:meta\s+|oculus\s+)?quest\s*3s\b", re.IGNORECASE)),
    ("meta_quest_3", re.compile(r"\b(?:meta\s+|oculus\s+)?quest\s*(?:3|iii)\b(?!\s*s\b)|\b(?:meta|oculus)\s+quest\s*3\d\s+(?:headset|hmd|vr)\b", re.IGNORECASE)),
    ("meta_quest_pro", re.compile(r"\b(?:meta\s+|oculus\s+)?quest\s+pro\b", re.IGNORECASE)),
    ("meta_quest_2", re.compile(r"\b(?:meta\s+|oculus\s+)?quest\s*(?:2|ii)\b", re.IGNORECASE)),
    ("oculus_quest_1", re.compile(r"\b(?:oc+ulus|meta)\s+quest(?:\s*1|\s*i)?\b(?!\s*(?:2|3|3s|pro|ii|iii))", re.IGNORECASE)),
    ("oculus_rift_s", re.compile(r"\b(?:oc+ulus\s+)?rift\s*s\b", re.IGNORECASE)),
    ("oculus_rift_dk2", re.compile(r"\b(?:oc+ulus\s+)?(?:rift\s+)?dk\s*2\b", re.IGNORECASE)),
    ("oculus_rift_dk1", re.compile(r"\b(?:oc+ulus\s+)?(?:rift\s+)?dk\s*1\b", re.IGNORECASE)),
    ("oculus_rift_cv1", re.compile(r"\boc+ulus\s+rift(?:\s*cv\s*1)?\b(?!\s*(?:s\b|dk\s*[12]))|\boc+ulus\s+vr\s+cv\s*1\b", re.IGNORECASE)),
    ("oculus_go", re.compile(r"\boc+ulus\s+go\b", re.IGNORECASE)),
    # HTC Vive
    ("htc_vive_pro_eye", re.compile(r"\b(?:htc[\s,-]+)?vive\s+pro\s+eye\b", re.IGNORECASE)),
    ("htc_vive_pro_2", re.compile(r"\b(?:htc[\s,-]+)?vive\s+pro\s*2\b", re.IGNORECASE)),
    ("htc_vive_pro", re.compile(r"\b(?:htc[\s,-]+)?vive\s+pro\b(?!\s*(?:2\b|eye\b))", re.IGNORECASE)),
    ("htc_vive_cosmos", re.compile(r"\b(?:htc[\s,-]+)?vive\s+cosmos(?:\s+(?:elite|xr))?\b", re.IGNORECASE)),
    ("htc_vive_focus_vision", re.compile(r"\b(?:htc[\s,-]+)?vive\s+focus\s+vision\b", re.IGNORECASE)),
    ("htc_vive_focus_3", re.compile(r"\b(?:htc[\s,-]+)?vive\s+focus\s*3\b", re.IGNORECASE)),
    ("htc_vive_focus_plus", re.compile(r"\b(?:htc[\s,-]+)?vive\s+focus(?:\s*\+(?!\w)|\s+plus\b)", re.IGNORECASE)),
    ("htc_vive_focus", re.compile(r"\b(?:htc[\s,-]+)?vive\s+focus\b(?!\s*(?:3\b|\+|plus\b|vision\b))", re.IGNORECASE)),
    ("htc_vive_xr_elite", re.compile(r"\b(?:htc[\s,-]+)?vive\s+xr\s+elite\b", re.IGNORECASE)),
    ("htc_vive_flow", re.compile(r"\b(?:htc[\s,-]+)?vive\s+flow\b", re.IGNORECASE)),
    ("htc_vive", re.compile(r"\bhtc[\s,-]+vive\b(?!\s*(?:pro\b|cosmos\b|focus\b|xr\b|flow\b|tracker|controller|base\s+station|wand))|\bvive\s+(?:vr\s+)?(?:headset|hmd|device)\b|\bvive\s*\(\s*htc\b", re.IGNORECASE)),
    # Pico / ByteDance
    ("pico_4_ultra", re.compile(r"\bpico[\s-]*4\s+ultra\b", re.IGNORECASE)),
    ("pico_4_enterprise", re.compile(r"\bpico[\s-]*4\s+(?:enterprise|pro)\b", re.IGNORECASE)),
    ("pico_4", re.compile(r"\bpico[\s-]*4\b(?!\s*(?:ultra|enterprise|pro)\b)", re.IGNORECASE)),
    ("pico_neo_3", re.compile(r"\bpico\s+neo[\s-]*3(?:\s*(?:pro(?:\s+eye)?|link))?\b", re.IGNORECASE)),
    ("pico_neo_2", re.compile(r"\bpico\s+neo[\s-]*2(?:\s+eye)?\b", re.IGNORECASE)),
    ("pico_neo_1", re.compile(r"\bpico\s+neo(?:\s*1)?\b(?!\s*[\s-]*[23])", re.IGNORECASE)),
    ("pico_g3", re.compile(r"\bpico[\s-]*g3\b", re.IGNORECASE)),
    ("pico_g2", re.compile(r"\bpico[\s-]*g2(?:\s*4k)?\b", re.IGNORECASE)),
    ("pico_goblin", re.compile(r"\bpico\s+goblin\b", re.IGNORECASE)),
    ("pico_xr_unspecified", re.compile(r"\bpico\s+(?:vr|xr|headset|hmd|device)\b", re.IGNORECASE)),
    # Valve
    ("valve_index", re.compile(r"\bvalve\s+index\b", re.IGNORECASE)),
    # HP & Windows Mixed Reality
    ("hp_reverb_g2_omnicept", re.compile(r"\b(?:hp\s+)?reverb\s+(?:g2\s+omnicept|omnicept\s+g2)\b|\bhp\s+omnicept\b", re.IGNORECASE)),
    ("hp_reverb_g2", re.compile(r"\b(?:hp\s+)?reverb\s+g2\b(?!\s+omnicept\b)", re.IGNORECASE)),
    ("hp_reverb_g1", re.compile(r"\bhp\s+reverb(?:\s+g1|\s+pro)?\b(?!\s+(?:g2|omnicept)\b)|\breverb\s+g1\b", re.IGNORECASE)),
    ("hp_wmr", re.compile(r"\bhp\s+windows\s+mixed\s+reality\b", re.IGNORECASE)),
    ("samsung_odyssey_plus", re.compile(r"\b(?:samsung\s+)?(?:hmd\s+)?odyssey\s*(?:\+(?!\w)|plus\b)", re.IGNORECASE)),
    ("samsung_odyssey", re.compile(r"\bsamsung\s+(?:hmd\s+)?odyssey\b(?!\s*(?:\+|plus\b))", re.IGNORECASE)),
    ("lenovo_explorer", re.compile(r"\blenovo\s+explorer\b", re.IGNORECASE)),
    ("lenovo_mirage_solo", re.compile(r"\b(?:lenovo\s+)?mirage\s+solo\b", re.IGNORECASE)),
    ("lenovo_thinkreality", re.compile(r"\b(?:lenovo\s+)?thinkreality\s+(?:vrx|a3|a6)\b", re.IGNORECASE)),
    ("acer_wmr", re.compile(r"\bacer\s+(?:windows\s+mixed\s+reality|wmr|ah101|ojo)\b", re.IGNORECASE)),
    ("asus_wmr", re.compile(r"\basus\s+(?:windows\s+mixed\s+reality|hc102)\b", re.IGNORECASE)),
    ("dell_visor", re.compile(r"\bdell\s+visor\b", re.IGNORECASE)),
    # Apple
    ("apple_vision_pro", re.compile(r"\b(?:apple\s+)?vision\s+pro\b", re.IGNORECASE)),
    # Sony PlayStation VR
    ("sony_psvr2", re.compile(r"\b(?:playstation\s*vr\s*2|ps\s*vr\s*2|psvr\s*2)\b", re.IGNORECASE)),
    ("sony_psvr1", re.compile(r"\b(?:playstation\s*(?:4\s*)?(?:vr|virtual\s+reality)|ps\s*vr|psvr)\b(?!\s*2\b)", re.IGNORECASE)),
    # Varjo
    ("varjo_xr4", re.compile(r"\bvarjo\s+xr-?4\b", re.IGNORECASE)),
    ("varjo_xr3", re.compile(r"\bvarjo\s+xr-?3\b", re.IGNORECASE)),
    ("varjo_vr3", re.compile(r"\bvarjo\s+vr-?3\b", re.IGNORECASE)),
    ("varjo_vr2", re.compile(r"\bvarjo\s+vr-?2(?:\s+pro)?\b", re.IGNORECASE)),
    ("varjo_aero", re.compile(r"\bvarjo\s+aero\b", re.IGNORECASE)),
    ("varjo_other", re.compile(r"\bvarjo\s+(?:vr-?1|xr-?1|headset|hmd)\b", re.IGNORECASE)),
    # Pimax
    ("pimax_crystal", re.compile(r"\bpimax\s+crystal(?:\s+(?:light|super))?\b", re.IGNORECASE)),
    ("pimax_8k", re.compile(r"\bpimax\s+(?:vision\s+)?8k(?:\s*(?:x|\+(?!\w)|plus\b))?", re.IGNORECASE)),
    ("pimax_5k", re.compile(r"\bpimax\s+(?:vision\s+)?5k(?:\s*(?:super|\+(?!\w)|plus\b|xr\b))?", re.IGNORECASE)),
    ("pimax_other", re.compile(r"\bpimax\s+(?:4k|artisan|portal|headset|hmd)\b", re.IGNORECASE)),
    # Optical See-Through AR / Smart Glasses
    ("microsoft_hololens_2", re.compile(r"\b(?:microsoft\s+)?hololens\s*2\b", re.IGNORECASE)),
    ("microsoft_hololens_1", re.compile(r"\b(?:microsoft\s+)?hololens(?:\s*1)?\b(?!\s*2\b)", re.IGNORECASE)),
    ("magic_leap_2", re.compile(r"\bmagic\s+leap\s*2\b", re.IGNORECASE)),
    ("magic_leap_1", re.compile(r"\bmagic\s+leap(?:\s*1|\s+one)?\b(?!\s*2\b)", re.IGNORECASE)),
    ("epson_moverio", re.compile(r"\b(?:epson\s+)?moverio(?:\s+bt-?\d+)?\b", re.IGNORECASE)),
    ("xreal_nreal", re.compile(r"\b(?:nreal|xreal)\s+(?:light|air(?:\s*2(?:\s+pro|\s+ultra)?)?|one)\b", re.IGNORECASE)),
    ("vuzix", re.compile(r"\bvuzix\s+(?:blade|m300|m400|m4000|shield)\b", re.IGNORECASE)),
    ("google_glass", re.compile(r"\bgoogle\s+glass\b", re.IGNORECASE)),
    # Other Commercial VR/XR HMDs
    ("bigscreen_beyond", re.compile(r"\bbigscreen\s+beyond\b", re.IGNORECASE)),
    ("samsung_gear_vr", re.compile(r"\b(?:samsung\s+)?gear\s*vr\b", re.IGNORECASE)),
    ("samsung_galaxy_xr", re.compile(r"\b(?:samsung\s+)?galaxy\s+xr\b|\bproject\s+moohan\b", re.IGNORECASE)),
    ("google_daydream", re.compile(r"\b(?:google\s+)?daydream\s+view\b", re.IGNORECASE)),
    ("fove_0", re.compile(r"\bfove\s*(?:0|vr|headset|hmd)\b", re.IGNORECASE)),
    ("dpvr", re.compile(r"\bdpvr\s*(?:e3|e4|p1|p2|m2)?\b", re.IGNORECASE)),
    ("vrgineers_xtal", re.compile(r"\b(?:vrgineers\s+)?xtal(?:\s*3)?\b", re.IGNORECASE)),
    ("starvr", re.compile(r"\bstarvr(?:\s+one)?\b", re.IGNORECASE)),
    ("osvr_hdk", re.compile(r"\bosvr\s+hdk(?:\s*2)?\b", re.IGNORECASE)),
    ("sensics_nvis", re.compile(r"\b(?:sensics|nvis)\s+(?:sx111|sx60|st50|zsight|xsight)\b|\bzsight\b|\bnvisor\b", re.IGNORECASE)),
    ("meganex", re.compile(r"\bmeganex\b", re.IGNORECASE)),
    ("lynx_r1", re.compile(r"\blynx[- ]r1\b", re.IGNORECASE)),
    ("sony_hmz", re.compile(r"\bsony\s+hmz[- ]?t\d\b", re.IGNORECASE)),
    ("zeiss_vr_one", re.compile(r"\bzeiss\s+vr\s+one\b", re.IGNORECASE)),
    ("huawei_vr_glass", re.compile(r"\bhuawei\s+vr\s+glass\b", re.IGNORECASE)),
    # Conservative brand-level fallback (only recorded if no specific model matched for that vendor)
    ("meta_oculus_unspecified", re.compile(r"\b(?:oc+ulus|meta)\s+(?:vr\s+)?(?:headset|hmd|head-mounted)\b|\b(?:vr|virtual\s+reality)\s+headset\s*\(\s*oc+ulus\b", re.IGNORECASE)),
]


# Keywords for snippet paragraph ranking
HW_METHOD_KEYWORDS = re.compile(
    r"\b(?:head-mounted|head mounted|hmd|headset|visor|apparatus|equipment|hardware|"
    r"refresh\s+rate|\d{2,3}\s*hz|frame\s+rate|\d{2,3}\s*fps|reprojection|asw|appsw|"
    r"ipd|interpupillary|field\s+of\s+view|\bfov\b|eye\s+relief|spacer|lens|lenses|"
    r"fresnel|pancake|aspheric|passthrough|see-through|strap|headstrap|counterweight|"
    r"weight|grams|\bg\b|ergonomic|glasses|spectacles|eyewear|corrective|vision|"
    r"standalone|tethered|pcvr|air\s*link|oculus\s+link|quest\s+link|steamvr|openxr|"
    r"unity|unreal|locomotion|teleport|seated|standing|walking|participants|subjects|"
    r"exposure|duration|minutes|latency|motion-to-photon)\b",
    re.IGNORECASE,
)

OUTCOME_RESULT_KEYWORDS = re.compile(
    r"\b(?:ssq|vrsq|fms|csq-?vr|csq|misc|msaq|simulator\s+sickness|virtual\s+reality\s+sickness|"
    r"fast\s+motion\s+sickness|cybersickness|motion\s+sickness|vims|misery\s+scale|"
    r"nausea|oculomotor|disorientation|total\s+score|subscale|kennedy|bouchard|keshavarz|kourtesis|"
    r"baseline|pre-exposure|post-exposure|pre-vr|post-vr|delta|change\s+score|"
    r"dropout|drop-out|withdrew|withdraw|terminated|discontinued|attrition|completed|"
    r"mean|median|sd|iqr|interquartile|standard\s+deviation|standard\s+error|±)\b",
    re.IGNORECASE,
)

TABLE_RELEVANCE_KEYWORDS = re.compile(
    r"\b(?:ssq|vrsq|fms|csq|misc|msaq|sickness|nausea|oculomotor|disorientation|"
    r"quest|vive|rift|pico|index|reverb|hololens|varjo|pimax|vision\s+pro|psvr|hmd|headset|"
    r"refresh|hz|fov|ipd|condition|locomotion|mean|median|sd|iqr|participants|dropout|baseline)\b",
    re.IGNORECASE,
)


# ---------------------------------------------------------------------------
# HTTP Download Helpers (Polite, Resumable, Retrying)
# ---------------------------------------------------------------------------

def download_bytes(url: str, timeout: int = 45, max_retries: int = 5, base_sleep: float = 2.0) -> tuple[bool, int, bytes, str]:
    last_err = ""
    last_code = 0
    for attempt in range(1, max_retries + 1):
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": USER_AGENT,
                "Accept": "application/xml, text/xml, application/pdf, */*;q=0.8",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = resp.read()
                return True, resp.status, data, ""
        except urllib.error.HTTPError as e:
            last_code = e.code
            last_err = f"HTTP {e.code}"
            if e.code in (429, 500, 502, 503, 504):
                ra = e.headers.get("Retry-After")
                wait_s = float(ra) if (ra and ra.isdigit()) else min(base_sleep * (2 ** (attempt - 1)), 60.0)
                if e.code == 429:
                    wait_s = max(wait_s, 10.0)
                time.sleep(wait_s)
                continue
            return False, e.code, b"", f"HTTP {e.code}"
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            last_err = str(e)[:120]
            time.sleep(min(base_sleep * (2 ** (attempt - 1)), 30.0))
    return False, last_code, b"", last_err


def validate_xml_file(path: Path) -> bool:
    if not path.exists() or path.stat().st_size < 400:
        return False
    try:
        ET.parse(path)
        return True
    except ET.ParseError:
        return False


def validate_pdf_file(path: Path) -> bool:
    if not path.exists() or path.stat().st_size < 2000:
        return False
    try:
        with path.open("rb") as fh:
            head = fh.read(32)
        return b"%PDF" in head
    except OSError:
        return False


def fetch_epmc_batch(
    epmc_rows: list[dict[str, str]],
    sleep_sec: float = 0.20,
    workers: int = 6,
) -> dict[str, dict[str, Any]]:
    import threading
    results: dict[str, dict[str, Any]] = {}
    total = len(epmc_rows)
    lock = threading.Lock()
    counters = {"done": 0, "downloaded": 0, "cached": 0, "failed": 0}

    def fetch_one(row: dict[str, str]) -> tuple[str, dict[str, Any]]:
        cid = row["candidate_id"]
        pmcid = row["pmcid"] or row["epmc_fulltext_id"]
        out_path = XML_DIR / f"{cid}_{pmcid}.xml"
        url = f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid}/fullTextXML"

        if validate_xml_file(out_path):
            res = {"status": "ok_cached", "path": out_path, "url": url, "error": ""}
            tag = "cached"
        else:
            ok, code, data, err = download_bytes(url, timeout=45, max_retries=5, base_sleep=1.5)
            if ok and data and len(data) >= 400:
                try:
                    ET.fromstring(data)
                    out_path.write_bytes(data)
                    res = {"status": "ok_downloaded", "path": out_path, "url": url, "error": ""}
                    tag = "downloaded"
                except ET.ParseError as pe:
                    res = {"status": "failed_invalid_xml", "path": None, "url": url, "error": str(pe)[:100]}
                    tag = "failed"
            else:
                res = {"status": f"failed_{code or 'net'}", "path": None, "url": url, "error": err}
                tag = "failed"
            time.sleep(sleep_sec)

        with lock:
            counters["done"] += 1
            counters[tag] += 1
            if counters["done"] % 40 == 0 or counters["done"] == total:
                print(
                    f"  [EPMC XML] {counters['done']}/{total} "
                    f"(downloaded={counters['downloaded']}, cached={counters['cached']}, failed={counters['failed']})",
                    flush=True,
                )
        return cid, res

    with ThreadPoolExecutor(max_workers=max(1, workers)) as subpool:
        for cid, res in subpool.map(fetch_one, epmc_rows):
            results[cid] = res
    return results


def fetch_arxiv_batch(arxiv_rows: list[dict[str, str]], sleep_sec: float = 1.6) -> dict[str, dict[str, Any]]:
    results: dict[str, dict[str, Any]] = {}
    total = len(arxiv_rows)
    fetched = 0
    cached = 0
    failed = 0
    for idx, row in enumerate(arxiv_rows, start=1):
        cid = row["candidate_id"]
        aid = row["arxiv_id"].strip()
        aid_safe = aid.replace("/", "_")
        out_path = PDF_DIR / f"{cid}_{aid_safe}.pdf"
        url = f"https://arxiv.org/pdf/{aid}.pdf"

        if validate_pdf_file(out_path):
            cached += 1
            results[cid] = {"status": "ok_cached", "path": out_path, "url": url, "error": ""}
            continue

        ok, code, data, err = download_bytes(url, timeout=60, max_retries=5, base_sleep=3.0)
        if ok and data and len(data) >= 2000 and b"%PDF" in data[:32]:
            out_path.write_bytes(data)
            fetched += 1
            results[cid] = {"status": "ok_downloaded", "path": out_path, "url": url, "error": ""}
        else:
            # Fallback to original arxiv_pdf_url if different
            alt_url = (row.get("arxiv_pdf_url") or "").strip()
            if alt_url and alt_url != url:
                time.sleep(sleep_sec)
                ok2, code2, data2, err2 = download_bytes(alt_url, timeout=60, max_retries=3, base_sleep=3.0)
                if ok2 and data2 and len(data2) >= 2000 and b"%PDF" in data2[:32]:
                    out_path.write_bytes(data2)
                    fetched += 1
                    results[cid] = {"status": "ok_downloaded", "path": out_path, "url": alt_url, "error": ""}
                    if idx % 20 == 0 or idx == total:
                        print(f"  [arXiv PDF] {idx}/{total} (downloaded={fetched}, cached={cached}, failed={failed})", flush=True)
                    time.sleep(sleep_sec)
                    continue
            failed += 1
            status_tag = "failed_not_pdf" if ok else f"failed_{code or 'net'}"
            results[cid] = {"status": status_tag, "path": None, "url": url, "error": err or "non-PDF payload"}

        if idx % 20 == 0 or idx == total:
            print(f"  [arXiv PDF] {idx}/{total} (downloaded={fetched}, cached={cached}, failed={failed})", flush=True)
        time.sleep(sleep_sec)
    return results


# ---------------------------------------------------------------------------
# Full-Text Parsing: JATS XML & arXiv PDF
# ---------------------------------------------------------------------------

def norm_ws(s: str) -> str:
    if not s:
        return ""
    s = re.sub(r"[\u2010\u2011\u2012\u2013\u2014\u2015\u2212]", "-", s)
    s = re.sub(r"[®™©]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def strip_ns(tag: str) -> str:
    return tag.rsplit("}", 1)[-1] if "}" in tag else tag


SPACE_BOUNDARY_TAGS = {"xref", "sup", "sub", "break", "br", "td", "th", "p", "title", "label"}


def elem_text(el: ET.Element | None) -> str:
    if el is None:
        return ""
    parts: list[str] = []

    def _collect(node: ET.Element) -> None:
        tag = strip_ns(node.tag)
        if tag in SPACE_BOUNDARY_TAGS:
            parts.append(" ")
        if node.text:
            parts.append(node.text)
        for ch in node:
            _collect(ch)
            if ch.tail:
                parts.append(ch.tail)
        if tag in SPACE_BOUNDARY_TAGS:
            parts.append(" ")

    _collect(el)
    return norm_ws("".join(parts))


def parse_jats_table(tw: ET.Element) -> dict[str, Any]:
    t_id = tw.attrib.get("id", "")
    label = ""
    caption = ""
    foot_notes: list[str] = []
    headers: list[list[str]] = []
    rows: list[list[str]] = []

    for child in tw:
        tag = strip_ns(child.tag)
        if tag == "label":
            label = elem_text(child)
        elif tag == "caption":
            caption = elem_text(child)
        elif tag == "table-wrap-foot":
            ft = elem_text(child)
            if ft:
                foot_notes.append(ft)

    for tbl in tw.iter():
        if strip_ns(tbl.tag) != "table":
            continue
        for sec in tbl:
            stag = strip_ns(sec.tag)
            if stag == "thead":
                for tr in sec:
                    if strip_ns(tr.tag) == "tr":
                        cells = [elem_text(c) for c in tr if strip_ns(c.tag) in ("th", "td")]
                        if any(cells):
                            headers.append(cells)
            elif stag == "tbody":
                for tr in sec:
                    if strip_ns(tr.tag) == "tr":
                        cells = [elem_text(c) for c in tr if strip_ns(c.tag) in ("th", "td")]
                        if any(cells):
                            rows.append(cells)
            elif stag == "tr":
                cells = [elem_text(c) for c in sec if strip_ns(c.tag) in ("th", "td")]
                if any(cells):
                    rows.append(cells)

    return {
        "table_id": t_id,
        "label": label,
        "caption": caption,
        "headers": headers,
        "rows": rows[:60],  # cap overly massive tables
        "n_rows_total": len(rows),
        "footnotes": " ".join(foot_notes)[:600],
    }


def table_to_search_text(tbl: dict[str, Any]) -> str:
    parts = [tbl.get("label", ""), tbl.get("caption", ""), tbl.get("footnotes", "")]
    for r in tbl.get("headers", []):
        parts.append(" | ".join(r))
    for r in tbl.get("rows", []):
        parts.append(" | ".join(r))
    return "\n".join(p for p in parts if p)


def parse_jats_xml(xml_path: Path) -> dict[str, Any]:
    tree = ET.parse(xml_path)
    root = tree.getroot()

    # Locate <article> element
    article = root if strip_ns(root.tag) == "article" else None
    if article is None:
        for el in root.iter():
            if strip_ns(el.tag) == "article":
                article = el
                break
    if article is None:
        article = root

    article_type = (article.attrib.get("article-type") or "").strip().lower()

    # Article subject categories from <article-categories>
    subj_groups: list[str] = []
    for el in article.iter():
        if strip_ns(el.tag) == "subject":
            txt = elem_text(el)
            if txt:
                subj_groups.append(txt.lower())

    # Abstract paragraphs
    abstract_paras: list[str] = []
    for el in article.iter():
        if strip_ns(el.tag) == "abstract":
            for p in el.iter():
                if strip_ns(p.tag) == "p":
                    t = elem_text(p)
                    if t:
                        abstract_paras.append(t)
            if not abstract_paras:
                t = elem_text(el)
                if t:
                    abstract_paras.append(t)
            break

    # Body paragraphs (recursive over <sec>, excluding <table-wrap> and <ref-list>)
    body_paras: list[dict[str, str]] = []
    tables: list[dict[str, Any]] = []
    seen_table_ids: set[str] = set()

    def walk_body(node: ET.Element, sec_stack: list[str]) -> None:
        tag = strip_ns(node.tag)
        if tag in ("ref-list", "back"):
            return
        if tag == "table-wrap":
            tbl = parse_jats_table(node)
            tid = tbl["table_id"] or f"tbl_{len(tables) + 1}"
            if tid not in seen_table_ids:
                seen_table_ids.add(tid)
                tables.append(tbl)
            return
        if tag == "fig":
            fig_lbl = ""
            fig_cap = ""
            for ch in node:
                ctag = strip_ns(ch.tag)
                if ctag == "label":
                    fig_lbl = elem_text(ch)
                elif ctag == "caption":
                    fig_cap = elem_text(ch)
            if fig_cap:
                sec_name = " > ".join(sec_stack) if sec_stack else "Body"
                body_paras.append({"section": f"{sec_name} [{fig_lbl or 'Figure'}]", "text": fig_cap})
            return
        if tag == "sec":
            sec_title = ""
            for ch in node:
                if strip_ns(ch.tag) == "title":
                    sec_title = elem_text(ch)
                    break
            next_stack = sec_stack + ([sec_title] if sec_title else [])
            for ch in node:
                if strip_ns(ch.tag) != "title":
                    walk_body(ch, next_stack)
            return
        if tag == "p":
            txt = elem_text(node)
            if txt and len(txt) >= 15:
                sec_name = " > ".join(sec_stack) if sec_stack else "Body"
                body_paras.append({"section": sec_name, "text": txt})
            return
        for ch in node:
            walk_body(ch, sec_stack)

    for child in article:
        ctag = strip_ns(child.tag)
        if ctag == "body":
            walk_body(child, [])
        elif ctag == "floats-group":
            for sub in child:
                if strip_ns(sub.tag) == "table-wrap":
                    tbl = parse_jats_table(sub)
                    tid = tbl["table_id"] or f"tbl_{len(tables) + 1}"
                    if tid not in seen_table_ids:
                        seen_table_ids.add(tid)
                        tables.append(tbl)
        elif ctag == "back":
            # Keep appendices if present, but exclude <ref-list>
            for sub in child:
                stag = strip_ns(sub.tag)
                if stag in ("app-group", "app", "notes"):
                    walk_body(sub, ["Appendix"])

    # Reference list text (strictly separated)
    ref_parts: list[str] = []
    for el in article.iter():
        if strip_ns(el.tag) == "ref-list":
            ref_parts.append(elem_text(el))
    ref_text = "\n".join(ref_parts)

    table_texts = [table_to_search_text(t) for t in tables]
    body_text = "\n\n".join(
        abstract_paras + [p["text"] for p in body_paras] + table_texts
    )
    word_count_body = len(body_text.split())

    return {
        "parse_status": "ok" if word_count_body >= 150 else "stub_or_empty",
        "article_type": article_type,
        "subjects": subj_groups,
        "abstract_text": " ".join(abstract_paras),
        "body_paragraphs": body_paras,
        "tables": tables,
        "body_text": body_text,
        "ref_text": ref_text,
        "word_count_body": word_count_body,
    }


REF_HEADING_RE = re.compile(
    r"(?m)^\s*(?:\d+\.?\s+)?(?:references|bibliography|works\s+cited)\s*$",
    re.IGNORECASE,
)
APPENDIX_HEADING_RE = re.compile(
    r"(?m)^\s*(?:appendix|appendices|supplementary\s+material)\b",
    re.IGNORECASE,
)


def parse_arxiv_pdf(pdf_path: Path) -> dict[str, Any]:
    reader = pypdf.PdfReader(str(pdf_path))
    pages_text: list[tuple[int, str]] = []
    for pno, page in enumerate(reader.pages, start=1):
        try:
            txt = page.extract_text() or ""
        except Exception:
            txt = ""
        # Stitch hyphenated line breaks cleanly
        txt = re.sub(r"-\s*\n\s*", "", txt)
        pages_text.append((pno, txt))

    full_joined = "\n\n".join(f"\n<<<PAGE:{pno}>>>\n{t}" for pno, t in pages_text)
    if len(full_joined.split()) < 150:
        return {
            "parse_status": "stub_or_empty",
            "article_type": "preprint_pdf",
            "subjects": [],
            "abstract_text": "",
            "body_paragraphs": [],
            "tables": [],
            "body_text": full_joined,
            "ref_text": "",
            "word_count_body": len(full_joined.split()),
            "pages_text": pages_text,
        }

    # Conservatively split off References ONLY if heading appears in latter half of doc
    ref_text = ""
    body_portion = full_joined
    matches = list(REF_HEADING_RE.finditer(full_joined))
    if matches:
        # Use last standalone References heading that starts after 45% of text
        for m in reversed(matches):
            if m.start() >= int(0.45 * len(full_joined)):
                tail = full_joined[m.start():]
                app_m = APPENDIX_HEADING_RE.search(tail)
                if app_m:
                    ref_text = tail[:app_m.start()]
                    body_portion = full_joined[:m.start()] + "\n\n" + tail[app_m.start():]
                else:
                    ref_text = tail
                    body_portion = full_joined[:m.start()]
                break

    # Split body_portion into page-tagged paragraphs
    body_paragraphs: list[dict[str, str]] = []
    cur_page = 1
    for chunk in re.split(r"(<<<PAGE:\d+>>>)", body_portion):
        pm = re.match(r"<<<PAGE:(\d+)>>>", chunk)
        if pm:
            cur_page = int(pm.group(1))
            continue
        # Split on blank lines or double newlines; if single huge page block, split by ~600 char sentence chunks
        raw_paras = re.split(r"\n\s*\n+", chunk)
        for rp in raw_paras:
            cleaned = norm_ws(rp)
            if len(cleaned) < 25:
                continue
            if len(cleaned) > 1600:
                # Split long flat-extracted PDF page text into sentence windows (~900 chars)
                sentences = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9])", cleaned)
                buf = ""
                for s in sentences:
                    if len(buf) + len(s) + 1 > 950 and buf:
                        body_paragraphs.append({"section": f"Page {cur_page}", "text": buf})
                        buf = s
                    else:
                        buf = f"{buf} {s}".strip() if buf else s
                if buf:
                    body_paragraphs.append({"section": f"Page {cur_page}", "text": buf})
            else:
                body_paragraphs.append({"section": f"Page {cur_page}", "text": cleaned})

    body_text = "\n\n".join(p["text"] for p in body_paragraphs)
    return {
        "parse_status": "ok",
        "article_type": "preprint_pdf",
        "subjects": [],
        "abstract_text": "",
        "body_paragraphs": body_paragraphs,
        "tables": [],  # Extracted lazily with pdfplumber ONLY for passing papers
        "body_text": body_text,
        "ref_text": ref_text,
        "word_count_body": len(body_text.split()),
        "pages_text": pages_text,
    }


class _PdfTimeout(Exception):
    pass


def _alarm_handler(_signum: int, _frame: Any) -> None:
    raise _PdfTimeout()


def extract_pdf_tables_targeted(
    pdf_path: Path,
    pages_text: list[tuple[int, str]],
    timeout_sec: int = 10,
) -> list[dict[str, Any]]:
    """Extract tables via pdfplumber only on pages explicitly citing a Table + relevant keywords."""
    target_pages = [
        pno for pno, txt in pages_text
        if re.search(r"\btable\s+(?:\d+|[IVX]+)\b", txt, re.IGNORECASE)
        and TABLE_RELEVANCE_KEYWORDS.search(txt)
    ][:8]
    extracted: list[dict[str, Any]] = []
    if not target_pages:
        return extracted

    prev_handler = signal.signal(signal.SIGALRM, _alarm_handler)
    signal.alarm(timeout_sec)
    try:
        with pdfplumber.open(str(pdf_path)) as pdf:
            for pno in target_pages:
                if pno < 1 or pno > len(pdf.pages):
                    continue
                page = pdf.pages[pno - 1]
                raw_tables = page.extract_tables() or []
                for tidx, rtbl in enumerate(raw_tables, start=1):
                    clean_rows = [
                        [norm_ws(cell or "") for cell in row]
                        for row in rtbl
                        if row and any((cell or "").strip() for cell in row)
                    ]
                    if len(clean_rows) < 2 or max(len(r) for r in clean_rows) < 2:
                        continue
                    t_obj = {
                        "table_id": f"p{pno}_t{tidx}",
                        "label": f"Page {pno} Table {tidx}",
                        "caption": "",
                        "headers": [clean_rows[0]],
                        "rows": clean_rows[1:45],
                        "n_rows_total": len(clean_rows) - 1,
                        "footnotes": "",
                    }
                    if TABLE_RELEVANCE_KEYWORDS.search(table_to_search_text(t_obj)):
                        extracted.append(t_obj)
    except (_PdfTimeout, Exception):
        pass
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, prev_handler)
    return extracted


# ---------------------------------------------------------------------------
# Deterministic Pre-Screening Detectors (Rules a, b, c)
# ---------------------------------------------------------------------------

def detect_unequivocal_review_or_protocol(
    title: str,
    jats_article_type: str,
    epmc_pubtypes: list[str],
) -> tuple[bool, str]:
    epmc_pt_set = {p.lower() for p in epmc_pubtypes}
    has_empirical_override = bool(epmc_pt_set & EPMC_EMPIRICAL_OVERRIDE_PUBTYPES)

    # 1. Title check (strongest & applies uniformly across EPMC and arXiv)
    # Protect rare hybrid titles explicitly announcing an empirical/user study alongside a review
    hybrid_empirical_title = bool(
        re.search(r"\b(?:and\s+(?:an?\s+)?(?:empirical|experimental|user)\s+study|pilot\s+study)\b", title, re.IGNORECASE)
    )
    if not hybrid_empirical_title:
        for reason_tag, pat in TITLE_REVIEW_PROTOCOL_PATTERNS:
            if pat.search(title):
                return True, reason_tag

    # 2. JATS XML article-type check
    if jats_article_type in UNEQUIVOCAL_JATS_EXCLUDE_TYPES and not has_empirical_override:
        return True, f"jats_type:{jats_article_type}"

    # 3. Europe PMC pubTypeList check
    matched_epmc = sorted(epmc_pt_set & UNEQUIVOCAL_EPMC_PUBTYPES_EXCLUDE)
    if matched_epmc and not has_empirical_override:
        return True, f"epmc_pubtype:{'|'.join(matched_epmc)}"

    return False, ""


def detect_scales(text: str) -> dict[str, dict[str, Any]]:
    found: dict[str, dict[str, Any]] = {}
    if not text:
        return found

    for scale_name, spec in SCALE_SPECS.items():
        matched_terms: set[str] = set()
        total_hits = 0

        # 1. Full name patterns (unambiguous)
        for fp in spec["full_patterns"]:
            hits = fp.findall(text)
            if hits:
                total_hits += len(hits)
                matched_terms.update(h.lower() for h in hits[:5])

        # 2. Acronym pattern (with disambiguation if collision terms exist or required)
        acr_pat: re.Pattern[str] = spec["acronym_pattern"]
        acr_matches = list(acr_pat.finditer(text))
        if acr_matches:
            has_collision = any(cp.search(text) for cp in spec.get("collision_patterns", []))
            require_ctx = bool(spec.get("require_context_for_acronym")) or has_collision
            ctx_pat: re.Pattern[str] | None = spec.get("context_pattern")

            valid_acr_hits = 0
            if not require_ctx or total_hits > 0:
                valid_acr_hits = len(acr_matches)
            elif ctx_pat is not None:
                for m in acr_matches:
                    window = text[max(0, m.start() - 260): min(len(text), m.end() + 260)]
                    if ctx_pat.search(window):
                        valid_acr_hits += 1
            if valid_acr_hits > 0:
                total_hits += valid_acr_hits
                matched_terms.add(scale_name)

        # 3. Secondary acronym (e.g., bare CSQ when paired with cybersickness/Kourtesis/Stone)
        sec_pat: re.Pattern[str] | None = spec.get("secondary_acronym")
        sec_ctx: re.Pattern[str] | None = spec.get("secondary_context")
        if sec_pat is not None and sec_ctx is not None:
            sec_matches = list(sec_pat.finditer(text))
            valid_sec = 0
            for m in sec_matches:
                window = text[max(0, m.start() - 220): min(len(text), m.end() + 220)]
                if sec_ctx.search(window):
                    valid_sec += 1
            if valid_sec > 0:
                total_hits += valid_sec
                matched_terms.add("CSQ(context)")

        if total_hits > 0:
            found[scale_name] = {
                "count": total_hits,
                "matched_terms": sorted(matched_terms),
            }
    return found


def detect_hmds(text: str) -> dict[str, dict[str, Any]]:
    found: dict[str, dict[str, Any]] = {}
    if not text:
        return found

    for hmd_id, pat in HMD_PATTERNS:
        if hmd_id == "meta_oculus_unspecified":
            # Only trigger generic Meta/Oculus fallback if no specific Meta/Oculus model matched
            if any(k.startswith(("meta_", "oculus_")) for k in found):
                continue
        if hmd_id == "pico_xr_unspecified":
            if any(k.startswith("pico_") for k in found):
                continue

        hits = pat.findall(text)
        if hits:
            literals = sorted({norm_ws(h) for h in hits})[:8]
            found[hmd_id] = {
                "count": len(hits),
                "matched_literals": literals,
            }
    return found


# ---------------------------------------------------------------------------
# Compact Snippet Builder for Passing Candidates
# ---------------------------------------------------------------------------

def build_snippet_package(
    row: dict[str, str],
    parsed: dict[str, Any],
    fulltext_path: Path,
    fulltext_format: str,
    detected_scales: dict[str, Any],
    detected_hmds: dict[str, Any],
) -> dict[str, Any]:
    # Build combined HMD regex for paragraph scoring
    hmd_literals = [
        lit for info in detected_hmds.values() for lit in info["matched_literals"]
    ]
    hmd_lit_re = (
        re.compile("|".join(re.escape(x) for x in sorted(set(hmd_literals), key=len, reverse=True)), re.IGNORECASE)
        if hmd_literals
        else None
    )
    scale_terms = [
        t for sname, info in detected_scales.items() for t in ([sname] + info["matched_terms"])
        if not t.endswith("(context)")
    ]
    scale_re = (
        re.compile(r"\b(?:" + "|".join(re.escape(x) for x in sorted(set(scale_terms), key=len, reverse=True)) + r")\b", re.IGNORECASE)
        if scale_terms
        else None
    )

    hw_scored: list[tuple[int, int, dict[str, str]]] = []
    out_scored: list[tuple[int, int, dict[str, str]]] = []

    for idx, p in enumerate(parsed["body_paragraphs"]):
        sec = p["section"]
        txt = p["text"]
        sec_l = sec.lower()

        # Score hardware / methods relevance
        hw_score = 0
        if hmd_lit_re and hmd_lit_re.search(txt):
            hw_score += 6
        if any(k in sec_l for k in ("method", "apparatus", "hardware", "device", "equipment", "participant", "experiment", "setup", "procedure", "material")):
            hw_score += 3
        hw_kw_hits = len(set(m.lower() for m in HW_METHOD_KEYWORDS.findall(txt)))
        hw_score += min(hw_kw_hits, 6)
        if hw_score >= 4:
            hw_scored.append((hw_score, idx, p))

        # Score outcome / scale / results relevance
        out_score = 0
        if scale_re and scale_re.search(txt):
            out_score += 6
        if any(k in sec_l for k in ("result", "finding", "outcome", "evaluation", "analysis", "sickness", "question", "measure", "metric")):
            out_score += 3
        out_kw_hits = len(set(m.lower() for m in OUTCOME_RESULT_KEYWORDS.findall(txt)))
        out_score += min(out_kw_hits, 6)
        if out_score >= 4:
            out_scored.append((out_score, idx, p))

    def select_top_in_order(scored: list[tuple[int, int, dict[str, str]]], max_paras: int = 28, max_chars: int = 26000) -> list[dict[str, str]]:
        # Pick top-scoring paragraphs, then restore original document reading order
        top = sorted(scored, key=lambda x: (-x[0], x[1]))[:max_paras]
        top.sort(key=lambda x: x[1])
        out: list[dict[str, str]] = []
        total_chars = 0
        for _, _, para in top:
            plen = len(para["text"])
            if total_chars + plen > max_chars and out:
                break
            out.append(para)
            total_chars += plen
        return out

    hw_paras = select_top_in_order(hw_scored)
    out_paras = select_top_in_order(out_scored)

    # Filter tables to relevant ones (or keep all if <= 6)
    all_tables = parsed["tables"]
    if len(all_tables) <= 6:
        rel_tables = all_tables
    else:
        rel_tables = [t for t in all_tables if TABLE_RELEVANCE_KEYWORDS.search(table_to_search_text(t))][:10]

    return {
        "candidate_id": row["candidate_id"],
        "doi": row["doi"],
        "arxiv_id": row["arxiv_id"],
        "pmcid": row["pmcid"],
        "publication_year": int(row["publication_year"]) if row["publication_year"].isdigit() else None,
        "peer_reviewed": row["peer_reviewed"] == "true",
        "venue_type": row["venue_type"],
        "venue": row["venue"],
        "publisher": row["publisher"],
        "oa_access_tier": row["oa_access_tier"],
        "best_fulltext_url": row["best_fulltext_url"],
        "fulltext_file": str(fulltext_path.relative_to(REPO_ROOT)),
        "fulltext_format": fulltext_format,
        "article_type": parsed["article_type"],
        "word_count_body": parsed["word_count_body"],
        "title": row["title"],
        "abstract": parsed["abstract_text"] or row["abstract"],
        "detected_scales": detected_scales,
        "detected_hmds": detected_hmds,
        "hardware_methods_paragraphs": hw_paras,
        "outcome_results_paragraphs": out_paras,
        "relevant_tables": rel_tables,
    }


# ---------------------------------------------------------------------------
# Report Generator (audit/stage3b_screening_report.md)
# ---------------------------------------------------------------------------

def write_stage3b_report(
    log_rows: list[dict[str, Any]],
    snippet_sizes_kb: list[float],
    excluded_sample_count: int,
    sample_seed: int,
    out_md: Path,
) -> None:
    total = len(log_rows)
    by_tier = Counter(r["oa_access_tier"] for r in log_rows)
    dl_ok = Counter(
        r["oa_access_tier"] for r in log_rows if r["download_status"].startswith("ok_")
    )
    dl_fail_rows = [r for r in log_rows if not r["download_status"].startswith("ok_")]
    parse_fail_rows = [
        r for r in log_rows
        if r["download_status"].startswith("ok_") and r["exclusion_reason"] == "parse_failed_or_stub"
    ]

    decision_counts = Counter(r["decision"] for r in log_rows)
    excl_counts = Counter(r["exclusion_reason"] for r in log_rows if r["decision"] != "pass_to_extraction")
    excl_by_tier = Counter(
        (r["exclusion_reason"], r["oa_access_tier"])
        for r in log_rows if r["decision"] != "pass_to_extraction"
    )
    pass_rows = [r for r in log_rows if r["decision"] == "pass_to_extraction"]
    pass_by_tier = Counter(r["oa_access_tier"] for r in pass_rows)
    pass_by_year = Counter(r["publication_year"] for r in pass_rows)
    pass_by_pr = Counter(r["peer_reviewed"] for r in pass_rows)

    # Top HMDs & Scale distribution among passing papers
    hmd_pass_counter: Counter[str] = Counter()
    hmd_all_parsed_counter: Counter[str] = Counter()
    scale_pass_counter: Counter[str] = Counter()
    scale_combo_pass: Counter[str] = Counter()
    n_multi_hmd_pass = 0
    n_tables_with_pass = 0

    for r in log_rows:
        hmds = [h for h in r["detected_hmds"].split("|") if h]
        for h in hmds:
            hmd_all_parsed_counter[h] += 1
        if r["decision"] == "pass_to_extraction":
            for h in hmds:
                hmd_pass_counter[h] += 1
            if len(hmds) >= 2:
                n_multi_hmd_pass += 1
            scales = sorted(s for s in r["detected_scales"].split("|") if s)
            for s in scales:
                scale_pass_counter[s] += 1
            if scales:
                scale_combo_pass["+".join(scales)] += 1
            if int(r["n_tables_extracted"]) > 0:
                n_tables_with_pass += 1

    # Refs-only diagnostics
    n_scale_refs_only = sum(1 for r in log_rows if r["exclusion_reason"] == "no_valid_scale" and r["scales_in_refs_only"])
    n_hmd_refs_only = sum(1 for r in log_rows if r["exclusion_reason"] == "no_commercial_hmd" and r["hmds_in_refs_only"])

    def pct(v: int, d: int) -> str:
        return f"{100.0 * v / d:.1f}%" if d else "0.0%"

    avg_kb = sum(snippet_sizes_kb) / len(snippet_sizes_kb) if snippet_sizes_kb else 0.0
    tot_mb = sum(snippet_sizes_kb) / 1024.0
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    lines: list[str] = [
        "# Etapa 3B — Informe de Descarga de Texto Completo y Pre-Screening Determinista",
        "",
        f"- **Fecha de ejecución:** {now_iso}",
        "- **Protocolo vigente:** `PROTOCOL.md` v1.1 (Enmienda v1.1 — 100% Europe PMC JATS XML + arXiv PDF directo)",
        "- **Script reproducible:** `scripts/02_fetch_fulltext_and_screen.py` (Python puro + `pypdf`/`pdfplumber`, sin extracción LLM)",
        f"- **Log completo de cribado:** `data/screening_log.csv` (**{total}** candidatos evaluados)",
        f"- **Muestra aleatoria de excluidos para auditoría humana (`seed={sample_seed}`):** `audit/excluded_sample_for_human_check.csv` (**{excluded_sample_count}** registros)",
        "",
        "---",
        "",
        "## 1. Descarga y Parseo de Texto Completo (Exitosas vs. Fallidas)",
        "",
        "| Estrato OA | Total en Alcance | Descargas Exitosas | Descargas Fallidas | Stub / Error de Parseo | Textos Completos Válidos |",
        "| :--- | ---: | ---: | ---: | ---: | ---: |",
    ]

    for tier, label in [
        ("epmc_jats_xml", "Europe PMC JATS XML"),
        ("arxiv_direct_pdf", "arXiv PDF directo"),
    ]:
        t_tot = by_tier[tier]
        t_ok = dl_ok[tier]
        t_dl_fail = t_tot - t_ok
        t_parse_fail = sum(1 for r in parse_fail_rows if r["oa_access_tier"] == tier)
        t_valid = t_ok - t_parse_fail
        lines.append(
            f"| **{label}** | {t_tot} | {t_ok} ({pct(t_ok, t_tot)}) | {t_dl_fail} | {t_parse_fail} | **{t_valid}** ({pct(t_valid, t_tot)}) |"
        )

    tot_ok = sum(dl_ok.values())
    tot_dl_fail = len(dl_fail_rows)
    tot_parse_fail = len(parse_fail_rows)
    tot_valid = tot_ok - tot_parse_fail
    lines.append(
        f"| **Total Etapa 3B** | **{total}** | **{tot_ok}** ({pct(tot_ok, total)}) | **{tot_dl_fail}** | **{tot_parse_fail}** | **{tot_valid}** ({pct(tot_valid, total)}) |"
    )

    if dl_fail_rows or parse_fail_rows:
        lines.extend(["", "### Detalle de fallos de descarga o parseo", ""])
        for r in (dl_fail_rows + parse_fail_rows)[:25]:
            lines.append(
                f"- `{r['candidate_id']}` ({r['oa_access_tier']}, {r['pmcid'] or r['arxiv_id']}): `{r['download_status']}` / `{r['exclusion_reason']}` — {r['title'][:90]}"
            )

    lines.extend([
        "",
        "---",
        "",
        "## 2. Embudo Determinista de Pre-Screening (N = 594)",
        "",
        "El cribado aplica tres filtros conservadores secuenciales sobre el texto completo **excluyendo la bibliografía (`<ref-list>` / `References`)** para evitar falsos positivos por citas a Kennedy (1993) o a visores en trabajos relacionados:",
        "",
        "| Etapa del Embudo | Europe PMC XML | arXiv PDF | Total | % de 594 |",
        "| :--- | ---: | ---: | ---: | ---: |",
        f"| **0. Candidatos en alcance (Enmienda v1.1)** | {by_tier['epmc_jats_xml']} | {by_tier['arxiv_direct_pdf']} | **{total}** | 100.0% |",
        f"| − Descartados: fallo de descarga (`download_failed`) | -{excl_by_tier[('download_failed', 'epmc_jats_xml')]} | -{excl_by_tier[('download_failed', 'arxiv_direct_pdf')]} | -{excl_counts['download_failed']} | {pct(excl_counts['download_failed'], total)} |",
        f"| − Descartados: texto vacío / stub (`parse_failed_or_stub`) | -{excl_by_tier[('parse_failed_or_stub', 'epmc_jats_xml')]} | -{excl_by_tier[('parse_failed_or_stub', 'arxiv_direct_pdf')]} | -{excl_counts['parse_failed_or_stub']} | {pct(excl_counts['parse_failed_or_stub'], total)} |",
        f"| − Descartados (a): revisión / encuesta / meta-análisis / protocolo inequívoco | -{excl_by_tier[('review_survey_or_protocol', 'epmc_jats_xml')]} | -{excl_by_tier[('review_survey_or_protocol', 'arxiv_direct_pdf')]} | -{excl_counts['review_survey_or_protocol']} | {pct(excl_counts['review_survey_or_protocol'], total)} |",
        f"| − Descartados (b): sin escala psicométrica válida en cuerpo/tablas | -{excl_by_tier[('no_valid_scale', 'epmc_jats_xml')]} | -{excl_by_tier[('no_valid_scale', 'arxiv_direct_pdf')]} | -{excl_counts['no_valid_scale']} | {pct(excl_counts['no_valid_scale'], total)} |",
        f"| − Descartados (c): sin HMD comercial identificable en cuerpo/tablas | -{excl_by_tier[('no_commercial_hmd', 'epmc_jats_xml')]} | -{excl_by_tier[('no_commercial_hmd', 'arxiv_direct_pdf')]} | -{excl_counts['no_commercial_hmd']} | {pct(excl_counts['no_commercial_hmd'], total)} |",
        f"| **TOTAL FINAL QUE PASA A EXTRACCIÓN (`pass_to_extraction`)** | **{pass_by_tier['epmc_jats_xml']}** | **{pass_by_tier['arxiv_direct_pdf']}** | **{len(pass_rows)}** | **{pct(len(pass_rows), total)}** |",
        "",
        f"> **Control de contaminación bibliográfica:** `{n_scale_refs_only}` descartados por falta de escala sí citaban alguna escala **únicamente** en su lista de referencias, y `{n_hmd_refs_only}` descartados por falta de HMD solo mencionaban un visor en referencias. Separar `<ref-list>` / `References` evitó arrastrar ese ruido a extracción.",
        "",
        "### Distribución temporal y por revisión por pares de los candidatos que pasan a extracción",
        "",
        "| Año | Candidatos `pass_to_extraction` | % |",
        "| :---: | ---: | ---: |",
    ])

    for y in sorted(pass_by_year.keys()):
        lines.append(f"| **{y}** | {pass_by_year[y]} | {pct(pass_by_year[y], len(pass_rows))} |")

    lines.extend([
        "",
        f"- **Estatus `peer_reviewed` en `pass_to_extraction`:** `true` = **{pass_by_pr['true']}** ({pct(pass_by_pr['true'], len(pass_rows))}) · `false` = **{pass_by_pr['false']}** ({pct(pass_by_pr['false'], len(pass_rows))}).",
        f"- **Candidatos potenciales *head-to-head* / multi-HMD (≥ 2 modelos comerciales detectados en texto):** **{n_multi_hmd_pass}** estudios.",
        f"- **Paquetes compactos generados (`data/snippets/*.json`):** **{len(pass_rows)}** archivos · tamaño promedio = **{avg_kb:.1f} KB** · total = **{tot_mb:.2f} MB** (`{n_tables_with_pass}` paquetes incluyen tablas estructuradas serializadas).",
        "",
        "---",
        "",
        "## 3. Top 15 HMDs Comerciales Detectados en Pre-Screening",
        "",
        "*(Nota: un estudio puede mencionar más de un HMD comercial —por ejemplo en comparaciones head-to-head o antecedentes—; la confirmación del visor efectivamente utilizado en el experimento se realizará en la Etapa 4 con `quote_hardware`.)*",
        "",
        "| # | `hmd_id` (Diccionario Canónico) | En `pass_to_extraction` (n) | % de Passing | En Todos los Textos Parseados (n) |",
        "| :---: | :--- | ---: | ---: | ---: |",
    ])

    for rank, (hmd_id, cnt) in enumerate(hmd_pass_counter.most_common(15), start=1):
        lines.append(
            f"| {rank} | `{hmd_id}` | **{cnt}** | {pct(cnt, len(pass_rows))} | {hmd_all_parsed_counter[hmd_id]} |"
        )

    lines.extend([
        "",
        "---",
        "",
        "## 4. Distribución de Escalas Psicométricas Detectadas (`pass_to_extraction`)",
        "",
        "### 4.1 Frecuencia por instrumento (no excluyente)",
        "",
        "| Escala | Estudios `pass_to_extraction` | % de Passing |",
        "| :--- | ---: | ---: |",
    ])
    for scale_name, cnt in scale_pass_counter.most_common():
        lines.append(f"| **{scale_name}** | {cnt} | {pct(cnt, len(pass_rows))} |")

    lines.extend([
        "",
        "### 4.2 Combinaciones de escalas detectadas por estudio",
        "",
        "| Combinación de Escalas | Estudios | % |",
        "| :--- | ---: | ---: |",
    ])
    for combo, cnt in scale_combo_pass.most_common(15):
        lines.append(f"| `{combo}` | {cnt} | {pct(cnt, len(pass_rows))} |")

    lines.extend([
        "",
        "---",
        "",
        "## 5. Auditoría Humana de Sensibilidad (Muestra de Excluidos)",
        "",
        f"- Se exportó una muestra aleatoria reproducible (`seed={sample_seed}`) de **{excluded_sample_count}** registros excluidos a `audit/excluded_sample_for_human_check.csv` (incluye motivo de exclusión, escalas/HMDs detectados en cuerpo vs. solo referencias, título, abstract y ruta local al XML/PDF descargado).",
        "- Conforme a la Sección 6.2 (Barrera 5) de `PROTOCOL.md` v1.1, la auditoría manual de esta muestra verificará que la sensibilidad (*recall*) del pre-screening determinista sea ≥ 95% antes de congelar los descartes finales en PRISMA-ScR.",
        "",
    ])

    out_md.write_text("\n".join(lines), encoding="utf-8")


# ---------------------------------------------------------------------------
# Main Pipeline
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(description="Stage 3B: Fetch full texts (EPMC XML + arXiv PDF) and run conservative pre-screening.")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for 100-excluded human check sample.")
    parser.add_argument("--skip-download", action="store_true", help="Skip HTTP downloads and parse files already on disk.")
    parser.add_argument("--epmc-sleep", type=float, default=0.20, help="Delay (sec) per worker between Europe PMC XML downloads.")
    parser.add_argument("--epmc-workers", type=int, default=6, help="Polite concurrent workers for Europe PMC fullTextXML.")
    parser.add_argument("--arxiv-sleep", type=float, default=1.5, help="Delay (sec) between arXiv PDF downloads.")
    args = parser.parse_args()

    XML_DIR.mkdir(parents=True, exist_ok=True)
    PDF_DIR.mkdir(parents=True, exist_ok=True)
    SNIPPETS_DIR.mkdir(parents=True, exist_ok=True)

    # Load 594 in-scope candidates
    all_rows = list(csv.DictReader(RAW_CSV.open(encoding="utf-8")))
    scope_rows = [r for r in all_rows if r["oa_access_tier"] in ("epmc_jats_xml", "arxiv_direct_pdf")]
    epmc_rows = [r for r in scope_rows if r["oa_access_tier"] == "epmc_jats_xml"]
    arxiv_rows = [r for r in scope_rows if r["oa_access_tier"] == "arxiv_direct_pdf"]
    print(f"Loaded {len(scope_rows)} in-scope candidates ({len(epmc_rows)} EPMC JATS XML + {len(arxiv_rows)} arXiv PDF).", flush=True)

    # Load EPMC pubTypeList map from raw JSONL
    epmc_pubtype_map: dict[str, list[str]] = {}
    if EPMC_RAW_JSONL.exists():
        for line in EPMC_RAW_JSONL.open(encoding="utf-8"):
            if not line.strip():
                continue
            rec = json.loads(line)
            pmcid = (rec.get("pmcid") or "").upper()
            pts = (rec.get("pubTypeList") or {}).get("pubType") or []
            if pmcid:
                epmc_pubtype_map[pmcid] = pts

    # Step 1: Download full texts (concurrently across the two distinct hosts)
    dl_map: dict[str, dict[str, Any]] = {}
    if args.skip_download:
        print("Skipping downloads (--skip-download); indexing existing local XML/PDF files...", flush=True)
        for r in epmc_rows:
            cid = r["candidate_id"]
            pmcid = r["pmcid"] or r["epmc_fulltext_id"]
            p = XML_DIR / f"{cid}_{pmcid}.xml"
            dl_map[cid] = {
                "status": "ok_cached" if validate_xml_file(p) else "failed_missing",
                "path": p if validate_xml_file(p) else None,
                "url": r["best_fulltext_url"],
                "error": "" if validate_xml_file(p) else "missing_on_disk",
            }
        for r in arxiv_rows:
            cid = r["candidate_id"]
            aid = r["arxiv_id"].strip().replace("/", "_")
            p = PDF_DIR / f"{cid}_{aid}.pdf"
            dl_map[cid] = {
                "status": "ok_cached" if validate_pdf_file(p) else "failed_missing",
                "path": p if validate_pdf_file(p) else None,
                "url": f"https://arxiv.org/pdf/{r['arxiv_id'].strip()}.pdf",
                "error": "" if validate_pdf_file(p) else "missing_on_disk",
            }
    else:
        print(f"Starting polite full-text download (EPMC workers={args.epmc_workers}, arXiv sequential)...", flush=True)
        with ThreadPoolExecutor(max_workers=2) as pool:
            fut_epmc = pool.submit(fetch_epmc_batch, epmc_rows, args.epmc_sleep, args.epmc_workers)
            fut_arxiv = pool.submit(fetch_arxiv_batch, arxiv_rows, args.arxiv_sleep)
            dl_map.update(fut_epmc.result())
            dl_map.update(fut_arxiv.result())
        print("All downloads finished.\n", flush=True)

    # Clear old snippets to guarantee clean 1-to-1 sync with current screening run
    for old_snip in SNIPPETS_DIR.glob("*.json"):
        old_snip.unlink()

    # Step 2 & 3: Parse full text, run conservative deterministic screening, build snippets
    print("Parsing full texts and running deterministic pre-screening...", flush=True)
    log_rows: list[dict[str, Any]] = []
    snippet_sizes_kb: list[float] = []

    for idx, row in enumerate(scope_rows, start=1):
        cid = row["candidate_id"]
        tier = row["oa_access_tier"]
        dl_info = dl_map[cid]
        ft_path: Path | None = dl_info["path"]
        ft_fmt = "jats_xml" if tier == "epmc_jats_xml" else "pdf"

        base_log: dict[str, Any] = {
            "candidate_id": cid,
            "doi": row["doi"],
            "arxiv_id": row["arxiv_id"],
            "pmcid": row["pmcid"],
            "publication_year": row["publication_year"],
            "peer_reviewed": row["peer_reviewed"],
            "oa_access_tier": tier,
            "venue": row["venue"],
            "title": row["title"],
            "download_status": dl_info["status"],
            "download_error": dl_info["error"],
            "fulltext_path": str(ft_path.relative_to(REPO_ROOT)) if ft_path else "",
            "fulltext_format": ft_fmt,
            "article_type_detected": "",
            "word_count_body": 0,
            "is_review_or_protocol": "false",
            "review_reason": "",
            "detected_scales": "",
            "scales_in_refs_only": "",
            "detected_hmds": "",
            "hmds_in_refs_only": "",
            "n_tables_extracted": 0,
            "snippet_path": "",
            "decision": "",
            "exclusion_reason": "",
        }

        if not ft_path or not dl_info["status"].startswith("ok_"):
            base_log["decision"] = "excluded"
            base_log["exclusion_reason"] = "download_failed"
            log_rows.append(base_log)
            continue

        # Parse full text
        try:
            parsed = parse_jats_xml(ft_path) if ft_fmt == "jats_xml" else parse_arxiv_pdf(ft_path)
        except Exception as exc:
            base_log["download_error"] = f"parse_err:{str(exc)[:100]}"
            base_log["decision"] = "excluded"
            base_log["exclusion_reason"] = "parse_failed_or_stub"
            log_rows.append(base_log)
            continue

        base_log["article_type_detected"] = parsed["article_type"]
        base_log["word_count_body"] = parsed["word_count_body"]

        if parsed["parse_status"] != "ok":
            base_log["decision"] = "excluded"
            base_log["exclusion_reason"] = "parse_failed_or_stub"
            log_rows.append(base_log)
            continue

        # Combine title + CSV abstract + parsed body text for conservative high-sensitivity matching
        search_body = f"{row['title']}\n\n{row['abstract']}\n\n{parsed['body_text']}"
        ref_text = parsed["ref_text"]

        # Detect all 3 signals up front (logged transparently regardless of which funnel step triggers)
        epmc_pts = epmc_pubtype_map.get(row["pmcid"].upper(), []) if row["pmcid"] else []
        is_rev, rev_reason = detect_unequivocal_review_or_protocol(row["title"], parsed["article_type"], epmc_pts)
        scales_body = detect_scales(search_body)
        scales_refs = detect_scales(ref_text)
        scales_refs_only = sorted(set(scales_refs.keys()) - set(scales_body.keys()))

        hmds_body = detect_hmds(search_body)
        hmds_refs = detect_hmds(ref_text)
        hmds_refs_only = sorted(set(hmds_refs.keys()) - set(hmds_body.keys()))

        base_log["is_review_or_protocol"] = "true" if is_rev else "false"
        base_log["review_reason"] = rev_reason
        base_log["detected_scales"] = "|".join(sorted(scales_body.keys()))
        base_log["scales_in_refs_only"] = "|".join(scales_refs_only)
        base_log["detected_hmds"] = "|".join(sorted(hmds_body.keys()))
        base_log["hmds_in_refs_only"] = "|".join(hmds_refs_only)

        # Sequential conservative funnel
        if is_rev:
            base_log["decision"] = "excluded"
            base_log["exclusion_reason"] = "review_survey_or_protocol"
            log_rows.append(base_log)
            continue

        if not scales_body:
            base_log["decision"] = "excluded"
            base_log["exclusion_reason"] = "no_valid_scale"
            log_rows.append(base_log)
            continue

        if not hmds_body:
            base_log["decision"] = "excluded"
            base_log["exclusion_reason"] = "no_commercial_hmd"
            log_rows.append(base_log)
            continue

        # Passed pre-screening! For arXiv PDFs, also run targeted pdfplumber table extraction
        if ft_fmt == "pdf" and parsed.get("pages_text"):
            parsed["tables"] = extract_pdf_tables_targeted(ft_path, parsed["pages_text"])

        snippet = build_snippet_package(row, parsed, ft_path, ft_fmt, scales_body, hmds_body)
        snip_path = SNIPPETS_DIR / f"{cid}.json"
        snip_text = json.dumps(snippet, indent=2, ensure_ascii=False)
        snip_path.write_text(snip_text, encoding="utf-8")
        snippet_sizes_kb.append(len(snip_text.encode("utf-8")) / 1024.0)

        base_log["n_tables_extracted"] = len(snippet["relevant_tables"])
        base_log["snippet_path"] = str(snip_path.relative_to(REPO_ROOT))
        base_log["decision"] = "pass_to_extraction"
        base_log["exclusion_reason"] = ""
        log_rows.append(base_log)

        if idx % 100 == 0 or idx == len(scope_rows):
            n_pass_so_far = sum(1 for r in log_rows if r["decision"] == "pass_to_extraction")
            print(f"  [Screen] {idx}/{len(scope_rows)} processed (pass_to_extraction={n_pass_so_far})", flush=True)

    # Step 4: Write data/screening_log.csv
    log_fields = list(log_rows[0].keys()) if log_rows else []
    with SCREENING_LOG_CSV.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=log_fields)
        writer.writeheader()
        writer.writerows(log_rows)

    # Step 5: Export fixed-seed sample of 100 excluded records for human sensitivity audit
    abstract_map = {r["candidate_id"]: r["abstract"] for r in scope_rows}
    excluded_rows = [r for r in log_rows if r["decision"] != "pass_to_extraction"]
    rng = random.Random(args.seed)
    k_sample = min(100, len(excluded_rows))
    sampled_excluded = rng.sample(excluded_rows, k=k_sample)
    sampled_excluded.sort(key=lambda r: r["candidate_id"])

    audit_fields = [
        "candidate_id",
        "doi",
        "arxiv_id",
        "pmcid",
        "publication_year",
        "peer_reviewed",
        "oa_access_tier",
        "decision",
        "exclusion_reason",
        "review_reason",
        "detected_scales",
        "scales_in_refs_only",
        "detected_hmds",
        "hmds_in_refs_only",
        "word_count_body",
        "fulltext_path",
        "venue",
        "title",
        "abstract",
        "human_judgment",
        "human_notes",
    ]
    with EXCLUDED_SAMPLE_CSV.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=audit_fields)
        writer.writeheader()
        for r in sampled_excluded:
            out_r = {k: r.get(k, "") for k in audit_fields}
            out_r["abstract"] = abstract_map.get(r["candidate_id"], "")
            out_r["human_judgment"] = ""
            out_r["human_notes"] = ""
            writer.writerow(out_r)

    # Step 6: Write audit/stage3b_screening_report.md
    write_stage3b_report(log_rows, snippet_sizes_kb, k_sample, args.seed, REPORT_MD)

    n_pass = sum(1 for r in log_rows if r["decision"] == "pass_to_extraction")
    n_excl = len(excluded_rows)
    print(f"\nStage 3B complete: {len(log_rows)} screened -> {n_pass} pass_to_extraction, {n_excl} excluded.")
    print(f"Saved:\n  - {SCREENING_LOG_CSV}\n  - {EXCLUDED_SAMPLE_CSV} (n={k_sample})\n  - {REPORT_MD}\n  - {SNIPPETS_DIR}/ ({n_pass} JSON files)")


if __name__ == "__main__":
    main()
