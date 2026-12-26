# Hardware Reporting in HMD Cybersickness Research (2020–2026)

An open PRISMA-ScR scoping review and evidence matrix. It audits which head-mounted displays (HMDs) open-access cybersickness studies use, how completely they report hardware configuration, and how they score symptoms.

**Version:** 1.0 · **Author:** Daniel Tommasi · **DOI:** [10.5281/zenodo.25668765](https://doi.org/10.5281/zenodo.25668765)

[Manuscript](manuscript/paper.md) ([PDF](manuscript/vr_ar_hmd_cybersickness_audit_v1.0.pdf)) · [Executive brief (ES/EN)](manuscript/vr_ar_executive_brief.md) · [Protocol](PROTOCOL.md) · [Audit report (in Spanish)](audit/opus_final_audit.md)

> **Validation status.** The data were extracted with LLM assistance and passed automated validation and a cross-model audit. **They have not been audited by humans.** A frozen random 20% sample is included so that independent raters can do so; see [Contributing a human audit](#contributing-a-human-audit).

## Key findings

The corpus contains **264 studies**, **710 arm × instrument × timing rows**, and **271 study–HMD pairs** covering 42 headset models.

- **Hardware reporting is sparse.** The mean applicability-adjusted Technical Reporting Completeness Index (`RCI_pct`) is 10.73% and the median is 0%. No applicable parameter was found in 147 of 264 studies (55.7%), and no study reported an instrumental motion-to-photon latency measurement.
- **Hybrid headsets are often under-described.** They rose from 0% of study–HMD pairs in 2020 to 58.1% in 2026. Among 2026 hybrid-headset studies, 33 of 43 (76.7%) did not state whether content ran natively, over USB, or over Wi-Fi.
- **Hardware is several years old at publication.** Median headset age is 5.0 years overall and 6.0 years in 2026. Fresnel optics account for 59.8% of pairs and pancake optics for 12.9%.
- **SSQ scoring is often ambiguous.** Of 203 studies using the Simulator Sickness Questionnaire, 121 (59.6%) did not state which scoring formula they applied.
- **Direct headset comparisons are rare.** Six studies tested more than one HMD, and two of them printed comparable total scores.

Scores are summarized descriptively within homogeneous strata. **They do not support causal claims or rankings between headsets.** The search ran on 25 December 2026 and covers only full text available as Europe PMC XML or arXiv PDF. See [Limitations](manuscript/paper.md#5-limitations-and-ai-assisted-research-disclosure), including one retained study (`S106`) that falls outside the eligibility window.

## Repository structure

```text
├── PROTOCOL.md                      Versioned protocol (v1.1)
├── data/
│   ├── hmd_specs_2020_2026.csv      Dataset A: 55 HMDs
│   ├── hmd_specs_provenance.csv     Source of every Dataset A cell
│   ├── studies_audit.csv            Dataset B: 264 studies (canonical)
│   ├── study_arms_outcomes.csv      Dataset C: 710 outcome rows (canonical)
│   ├── screening_log.csv            Full-text screening decisions
│   ├── extracted/                   Raw extraction output, batches 01–17 (JSON)
│   └── raw/                         Deduplicated candidates and search manifest
├── prompts/                         Frozen extraction prompt and JSON Schema
├── scripts/                         Retrieval, screening, validation, analysis
├── results/                         Generated tables, figures, summary metrics
├── audit/                           Validation reports, samples, audit report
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

This regenerates the 11 tables in `results/tables/`, `results/summary_metrics.json`, and the four figures in `results/figures/` (PNG and SVG). The tables and the JSON should match the committed versions exactly; figure files can differ at byte level between Matplotlib versions. To check:

```bash
git diff --stat -- results/tables results/summary_metrics.json
```

To run the pipeline tests:

```bash
python3 tests/test_pipeline.py
```

**What cannot be reproduced from this repository alone.** Copyrighted full texts and the excerpts derived from them are not redistributed, so scripts `03`, `04`, and `04b` need the corpus to be retrieved again. LLM extraction is not deterministic. If you re-run the retrieval scripts, set `RESEARCH_CONTACT_EMAIL` to identify yourself to the APIs; otherwise they send this repository's URL.

## Contributing a human audit

Complete the empty `human_*` columns in `audit/human_audit_sample_20pct.csv` (53 studies, `seed=42`) against the source papers, then run:

```bash
python3 scripts/06_compute_interrater.py --evaluate audit/human_audit_sample_20pct.csv
```

The script reports Cohen's κ, Gwet's AC1, ICC(2,1), and numerical agreement. It gives a Stop/Go verdict only when every rating cell is filled (use `NR` or `NA` where applicable). Results are planned for v1.1. Please report data errors through GitHub Issues, citing the `study_id`.

## Licenses

| Content | License |
| :--- | :--- |
| Code | [MIT](LICENSE) |
| Dataset A (`hmd_specs_*.csv`) | [CC BY-SA 4.0](DATA_LICENSE.md) |
| Datasets B and C, manuscript, results | [CC BY 4.0](DATA_LICENSE.md) |

Quotes and abstracts from third-party papers remain the property of their rights holders. See [`DATA_LICENSE.md`](DATA_LICENSE.md).

## Citation

> Tommasi, D. (2026). *Hardware Reporting Opacity, Optical Lag, and Psychometric Fragmentation in Open-Access Head-Mounted Display Cybersickness Research (2020–2026): A PRISMA-ScR Scoping Review and Open Evidence Matrix* (Version 1.0). Zenodo. https://doi.org/10.5281/zenodo.25668765

```bibtex
@misc{tommasi2026hmd_cybersickness_matrix,
  author    = {Tommasi, Daniel},
  title     = {Hardware Reporting Opacity, Optical Lag, and Psychometric Fragmentation in Open-Access Head-Mounted Display Cybersickness Research (2020--2026): A PRISMA-ScR Scoping Review and Open Evidence Matrix},
  year      = {2026},
  publisher = {Zenodo},
  version   = {1.0},
  doi       = {10.5281/zenodo.25668765},
  url       = {https://github.com/DanoTom/vr-ar-hmd-cybersickness-audit}
}
```

## Funding and competing interests

This research received no specific grant from any funding agency in the public, commercial, or not-for-profit sectors. The author is the founder of VR.AR (https://vr.ar), an independent bilingual XR information website. This study received no sponsorship, hardware, or input from any HMD manufacturer or commercial entity.
