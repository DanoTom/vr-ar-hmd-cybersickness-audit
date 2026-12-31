# Hardware Reporting in HMD Cybersickness Research (2020–2026)

An open PRISMA-ScR scoping review and evidence matrix. It audits which head-mounted displays (HMDs) open-access cybersickness studies use, how completely they report hardware configuration, and how they score symptoms.

**Version:** 1.1 (30 December 2026) · **Author:** Daniel Tommasi ([ORCID 0009-0000-6782-6008](https://orcid.org/0009-0000-6782-6008)) · **DOI (v1.1):** [10.5281/zenodo.25801468](https://doi.org/10.5281/zenodo.25801468) · **All versions:** [10.5281/zenodo.25668764](https://doi.org/10.5281/zenodo.25668764) · [What changed](CHANGELOG.md)

[Manuscript](manuscript/paper.md) ([PDF](manuscript/vr_ar_hmd_cybersickness_audit_v1.1.pdf)) · [Executive brief (ES/EN)](manuscript/vr_ar_executive_brief.md) · [Protocol](PROTOCOL.md) · [Author review](audit/human_review_v1_1.md) · [Cross-model audit of v1.0 (in Spanish)](audit/opus_final_audit.md)

Companion pages: [English](https://vr.ar/research/hmd-cybersickness-matrix) · [Español](https://vr.ar/investigacion/mareo-visores-vr)

> **Validation status.** The data were extracted with LLM assistance and passed automated validation and a cross-model audit. For v1.1, one person, the author, reviewed 509 AI answers in a random sample of 53 studies, with the answers in view. **There has been no independent human audit.** The sample is included so that independent raters can do one; see [Contributing a human audit](#contributing-a-human-audit).

## Key findings

The corpus contains **263 studies**, **708 arm × instrument × timing rows**, and **270 study–HMD pairs** covering 42 headset models.

- **Hardware reporting is sparse.** The median applicability-adjusted Technical Reporting Completeness Index (`RCI_pct`) is 16.67% and the mean is 17.67%; 78 of 263 studies (29.7%) score 0%. Most of what is reported is display mode, usually through the word "immersive". Without that indicator the median is 0%, and 172 studies (65.4%) report none of the other parameters. No study reported an instrumental motion-to-photon latency measurement.
- **Hybrid headsets are often under-described.** They rose from 0% of study–HMD pairs in 2020 to 58.1% in 2026. Among 2026 hybrid-headset studies, 33 of 43 (76.7%) did not state whether content ran natively, over USB, or over Wi-Fi.
- **Hardware is several years old at publication.** Median headset age is 5.0 years overall and 6.0 years in 2026. Fresnel optics account for 81.1% of pairs and pancake optics for 13.0%.
- **SSQ scoring is often ambiguous.** Of 202 studies using the Simulator Sickness Questionnaire, 101 (50.0%) did not state which scoring formula they applied.
- **Direct headset comparisons are rare.** Six studies tested more than one HMD, and two of them printed comparable total scores.

Scores are summarized descriptively within homogeneous strata. **They do not support causal claims or rankings between headsets.** The search ran on 25 December 2026 and covers only full text available as Europe PMC XML or arXiv PDF. See [Limitations](manuscript/paper.md#5-limitations-and-ai-assisted-research-disclosure).

## Repository structure

```text
├── PROTOCOL.md                      Versioned protocol (v1.1)
├── data/
│   ├── hmd_specs_2020_2026.csv      Dataset A: 55 HMDs
│   ├── hmd_specs_provenance.csv     Source of every Dataset A cell
│   ├── studies_audit.csv            Dataset B: 263 studies (canonical)
│   ├── study_arms_outcomes.csv      Dataset C: 708 outcome rows (canonical)
│   ├── screening_log.csv            Full-text screening decisions
│   ├── extracted/                   Raw extraction output, batches 01–17 (JSON, as in v1.0)
│   └── raw/                         Deduplicated candidates and search manifest
├── prompts/                         Frozen extraction prompt and JSON Schema
├── scripts/                         Retrieval, screening, validation, analysis
├── results/                         Generated tables, figures, summary metrics
├── audit/                           Validation reports, samples, reviews, v1.1 corrections
├── manuscript/                      Paper (Markdown and PDF) and executive brief
└── tests/                           Pipeline tests
```

Datasets B and C link to Dataset A through `hmd_id` and to each other through `study_id`. `NR` means not reported and `NA` means not applicable. Column definitions are in `PROTOCOL.md`.

## Reproducing the results

The analysis needs only the files in this repository.

```bash
git clone https://github.com/DanoTom/vr-ar-hmd-cybersickness-audit.git
cd vr-ar-hmd-cybersickness-audit
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 scripts/05_analyze_and_plot.py
```

This regenerates the 12 tables in `results/tables/`, `results/summary_metrics.json`, and the four figures in `results/figures/` (PNG and SVG). The tables and the JSON should match the committed versions exactly; figure files can differ at byte level between Matplotlib versions. To check:

```bash
git diff --stat -- results/tables results/summary_metrics.json
```

To run the pipeline tests:

```bash
python3 tests/test_pipeline.py
```

The v1.1 data are the v1.0 data plus the cell-by-cell list in `audit/v1_1_corrections.csv`, applied by `scripts/07_apply_v1_1_corrections.py`. Running it again changes nothing.

**What cannot be reproduced from this repository alone.** Copyrighted full texts and the excerpts derived from them are not redistributed, so scripts `03`, `04`, and `04b` need the corpus to be retrieved again. LLM extraction is not deterministic. If you re-run the retrieval scripts, set `RESEARCH_CONTACT_EMAIL` to identify yourself to the APIs; otherwise they send this repository's URL.

## Contributing a human audit

The author review in v1.1 does not replace a blind audit. To do one, without looking at Dataset B, complete the empty `human_*` columns in `audit/human_audit_sample_20pct.csv` (53 studies, `seed=42`) against the source papers, then run:

```bash
python3 scripts/06_compute_interrater.py --evaluate audit/human_audit_sample_20pct.csv
```

The script reports Cohen's κ, Gwet's AC1, ICC(2,1), and numerical agreement. It gives a Stop/Go verdict only when every rating cell is filled (use `NR` or `NA` where applicable). Please report data errors through GitHub Issues, citing the `study_id`.

## Licenses

| Content | License |
| :--- | :--- |
| Code | [MIT](LICENSE) |
| Dataset A (`hmd_specs_*.csv`) | [CC BY-SA 4.0](DATA_LICENSE.md) |
| Datasets B and C, manuscript, results | [CC BY 4.0](DATA_LICENSE.md) |

Quotes and abstracts from third-party papers remain the property of their rights holders. See [`DATA_LICENSE.md`](DATA_LICENSE.md).

## Citation

> Tommasi, D. (2026). *Hardware Reporting Opacity, Optical Lag, and Psychometric Fragmentation in Open-Access Head-Mounted Display Cybersickness Research (2020–2026): A PRISMA-ScR Scoping Review and Open Evidence Matrix* (Version 1.1.0). Zenodo. https://doi.org/10.5281/zenodo.25801468

```bibtex
@misc{tommasi2026hmd_cybersickness_matrix,
  author    = {Tommasi, Daniel},
  title     = {Hardware Reporting Opacity, Optical Lag, and Psychometric Fragmentation in Open-Access Head-Mounted Display Cybersickness Research (2020--2026): A PRISMA-ScR Scoping Review and Open Evidence Matrix},
  year      = {2026},
  publisher = {Zenodo},
  version   = {1.1.0},
  doi       = {10.5281/zenodo.25801468},
  url       = {https://github.com/DanoTom/vr-ar-hmd-cybersickness-audit}
}
```

## Funding and competing interests

This research received no specific grant from any funding agency in the public, commercial, or not-for-profit sectors. The author is the founder of VR.AR (https://vr.ar), an independent bilingual XR information website. This study received no sponsorship, hardware, or input from any HMD manufacturer or commercial entity. VR.AR publishes headset buying guides and earns commissions on some purchases made through affiliate links on that site. The pages about this study carry no affiliate links.
