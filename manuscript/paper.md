# Hardware Reporting Opacity, Optical Lag, and Psychometric Fragmentation in Open-Access Head-Mounted Display Cybersickness Research (2020–2026): A PRISMA-ScR Scoping Review and Open Evidence Matrix

**Author:** Daniel Tommasi  
**Affiliation:** VR.AR Open XR Research Initiative  
**Protocol Version:** v1.1 (frozen pre-extraction; `PROTOCOL.md`)  
**Version:** 1.1 (30 December 2026). Changes from v1.0 are listed in `CHANGELOG.md`  
**DOI (all versions):** https://doi.org/10.5281/zenodo.25668764  
**Repository:** https://github.com/DanoTom/vr-ar-hmd-cybersickness-audit  
**Companion page:** https://vr.ar/research/hmd-cybersickness-matrix  

---

## Abstract

**Background:** Landmark systematic reviews of cybersickness in virtual reality (VR) head-mounted displays (HMDs) primarily synthesized 2013–2019 tethered PC-VR systems with Fresnel optics and fixed refresh rates. Between 2020 and 2026, commercial extended reality (XR) hardware transitioned rapidly toward standalone and hybrid (standalone/PC-VR) architectures, pancake optics, selectable refresh rates (72–120 Hz), and color video passthrough for mixed reality (MR). Whether cybersickness reporting has kept pace with these hardware variables has not, to our knowledge, been audited.

**Objectives:** Following PRISMA-ScR guidelines, this scoping review audits the 2020–2026 open-access literature to quantify: (1) commercial HMD distribution, architectural transition, optics coverage, and publication-conditioned hardware lag (RQ1); (2) applicability-adjusted technical hardware reporting completeness (`RCI_pct`) and psychometric scoring integrity (RQ2); and (3) stratified descriptive cybersickness score distributions within psychometrically homogeneous strata alongside intra-paper multi-HMD head-to-head evidence (RQ3).

**Methods:** We queried OpenAlex, Europe PMC, and arXiv (2020–2026, English) using a brand-neutral two-stage strategy to prevent brand-seeding bias, retrieving 3,562 raw records (3,021 unique after Level 1–2 deduplication). Under pre-extraction Amendment v1.1, full-text screening exhaustively covered 100% of the programmatically auditable, WAF-free open-access stratum (465 Europe PMC JATS XML + 129 arXiv direct PDFs = 594 candidates; 593 downloaded), while preserving full PRISMA traceability of 1,155 paywall/Bronze OA records by publisher. Data were extracted into a normalized three-table relational schema (Dataset A: 55 commercial HMDs with separated claimed vs. rendered field-of-view fields; Dataset B: study-level audit; Dataset C: arm × instrument × timing outcomes). LLM-assisted extraction was checked by automated validation (verbatim quote matching, closed-schema validation, psychometric bounds, and zero-imputation rules) and by a cross-model audit. For this version (v1.1), the author reviewed the AI answers against the source text in a frozen random sample of 53 studies, and an AI re-read the rest of the corpus for the two fields where that review found most errors. There was no blind or independent human extraction, so no inter-rater agreement is reported.

**Results:** After deterministic screening (332 passed) and exclusions (69), **263 empirical studies** were included (708 arm × instrument × timing rows; 10,367 analyzed participants summed across the 227 studies reporting sample size, or 10,131 after removing confirmed duplicate cohorts; 94.3% peer-reviewed). Across **270 unique study–HMD pairs** spanning **42 commercial HMDs**, `Meta Quest 2` (50 studies, 19.0%), `HTC Vive` (29, 11.0%), `HTC Vive Pro Eye` (28, 10.6%), `HTC Vive Pro` (23, 8.7%), `Oculus Rift CV1` (22, 8.4%), and `Meta Quest 3` (22, 8.4%) dominated. Hybrid architectures rose from 0.0% in 2020 to 58.1% in 2026 (while tethered PC-VR declined from 90.0% to 28.4%), yet pancake optics appeared in only 35/270 pairs (13.0%, versus 219/270 [81.1%] Fresnel). Median hardware age at publication was 5.0 years (IQR 3.0–6.0; 70.7% ≥4 years), rising to 6.0 years in 2026, with a 2.0-year median collection-to-publication delay among 41 pairs reporting data-collection year. Technical hardware reporting was sparse: median `RCI_pct` was **16.67%** (IQR 0.0–25.0%, max 75.0%), mean **17.67%** (SD 15.62%), and **78/263 studies (29.7%) scored 0%**. This result depends on one indicator: display mode was reported by 144 of 223 applicable studies, usually through the word "immersive". Without it, the median is **0.00%**, the mean 9.82%, and 172 studies (65.4%) score 0%. Omission among applicable studies was 64.65% for execution/connection mode, 88.28% for IPD handling, 92.78% for optics/eye-relief/FOV, 93.16% for ergonomics/accessories, 93.54% for effective FPS/reprojection, and 93.75% for configured refresh rate; motion-to-photon latency was instrumentally measured in **0/263 studies**. Omission of execution/connection mode among hybrid-headset studies was 30.0% in 2022 (3/10) and 76.7% in 2026 (33/43). Psychometrically, **101/202 SSQ studies (50.0%; 260 rows)** did not state a scoring formula (`SSQ_unspecified_ambiguous`), 2 studies printed double-weighted scores exceeding Kennedy's 235.62 ceiling, and 1 summed weighted subscales (`0–651.84`). Within homogeneous strata, descriptive $n$-weighted post-exposure means were 23.76 (`SSQ` Kennedy 0–235.62; $k=55$ rows, 29 studies), 8.77 (`SSQ` raw 0–48; $k=17$, 10 studies), 18.36 (`VRSQ` Kim 0–100; $k=22$, 13 studies), and 12.43 (`CSQ-VR` 6–42; $k=19$, 9 studies). Only **6 multi-HMD head-to-head studies** were identified (2 with direct quantitative total scores).

**Conclusions:** In the audited open-access stratum, 2020–2026 cybersickness studies relied largely on Fresnel hardware released several years before publication and often omitted the runtime, optical, and scoring parameters needed for replication. We release an open, machine-readable relational evidence matrix and propose a pragmatic *Minimum Hardware Reporting Checklist for XR Cybersickness Studies* for authors and peer reviewers.

**Keywords:** cybersickness, virtual reality, mixed reality, head-mounted displays, scoping review, PRISMA-ScR, reporting completeness, Simulator Sickness Questionnaire, reproducibility, open data

---

## 1. Introduction

Cybersickness—a constellation of oculomotor, disorientation, and nausea symptoms induced by exposure to immersive head-mounted displays (HMDs)—remains a primary barrier to the clinical, industrial, and consumer adoption of extended reality (XR) systems (Stanney et al., 2020; Caserman et al., 2021). Foundational systematic reviews and meta-analyses established critical baselines regarding content, locomotion, exposure duration, and individual susceptibility (Saredakis et al., 2020; Stanney et al., 2020; Caserman et al., 2021). However, those syntheses overwhelmingly drew upon 2013–2019 empirical studies conducted on first-generation tethered PC-VR devices—predominantly Oculus Rift DK2/CV1 and HTC Vive—characterized by Fresnel lenses, fixed refresh rates (typically 90 Hz), direct DisplayPort/HDMI video pipelines, and opaque VR presentation.

Between 2020 and 2026, commercial XR hardware underwent a structural transformation across four dimensions directly implicated in sensory conflict and visual discomfort:
1. **Compute and transport architecture:** The proliferation of standalone and hybrid standalone/PC-VR headsets (e.g., Meta Quest 2/3/Pro, Pico Neo3/4, HTC Vive XR Elite) introduced multiple execution pipelines within the exact same physical visor—native mobile SoC rendering, compressed USB video streaming (e.g., Quest Link), and compressed wireless Wi-Fi streaming (e.g., Air Link, Virtual Desktop)—each exhibiting distinct latency, compression, frame-pacing, and reprojection profiles.
2. **Optical engineering:** Pancake (folded catadioptric) optics, aspheric lenses, and optical waveguides began replacing conventional Fresnel lenses, altering form factor, center-of-mass torque, peripheral geometric distortion, glare, and effective field of view (FOV) (Sauer et al., 2022).
3. **Configurable temporal parameters:** Modern consumer HMDs shifted from fixed refresh rates to user- or SDK-selectable modes spanning 72, 80, 90, and 120 Hz, frequently paired with asynchronous reprojection algorithms (e.g., Asynchronous Spacewarp [ASW], Application SpaceWarp [AppSW]) that decouple rendered application frame rate from panel refresh.
4. **Mixed-reality passthrough:** High-resolution color RGB video passthrough (e.g., Meta Quest 3, Varjo XR-3/XR-4, Apple Vision Pro) introduced reprojection warps, stereo camera baseline offsets, and video passthrough latency that differ fundamentally from both opaque VR and optical see-through augmented reality (AR) waveguides (e.g., HoloLens 2, Magic Leap 1).

Despite this hardware diversification, recent reviews continue to highlight inconsistent empirical findings across studies, attributing part of the variance to unmeasured technical and ergonomic confounders—including actual configured refresh rate, effective frame rate, interpupillary distance (IPD) mismatch, eye relief, facial interface spacers, head-strap mass distribution, and hardware-to-content execution pipelines (Caserman et al., 2021; Sauer et al., 2022). Independent open metrology is also scarce: when compiling Dataset A we could source a rendered horizontal FOV for 25 of 55 headsets and an optical-bench horizontal FOV for none, which leaves researchers dependent on manufacturer claims that may refer to horizontal, diagonal, rendered, or optically visible FOV.

Compounding hardware opacity is well-documented psychometric fragmentation in cybersickness measurement. The Simulator Sickness Questionnaire (SSQ; Kennedy et al., 1993) remains dominant despite ongoing critiques regarding its military-simulator weighting, zero-baseline assumption, and factor structure in modern VR (Bouchard et al., 2007, 2021; Bimberg et al., 2020; Brown et al., 2022). Newer instruments—the Virtual Reality Sickness Questionnaire (VRSQ; Kim et al., 2018), Fast Motion Sickness Scale (FMS; Keshavarz & Hecht, 2011), and Cybersickness in Virtual Reality Questionnaire (CSQ-VR; Kourtesis et al., 2023)—coexist alongside multiple incompatible SSQ scoring conventions (Kennedy weighted `0–235.62`, raw item sum `0–48`, 1–4 Likert variants, and erroneous subscale sums up to `651.84`).

To our knowledge, no open, machine-readable scoping review links 2020–2026 empirical cybersickness studies to a standardized specification table separating manufacturer claims from independently measured values, or quantifies applicability-adjusted technical reporting completeness across this hardware transition. To address this gap, we conducted a PRISMA-ScR scoping review structured around three research questions:

- **RQ1 (Hardware Distribution and Lag):** Which commercial HMD models, architectures, and optical designs dominate 2020–2026 open-access empirical cybersickness studies (primary unit: unique `[study_id, hmd_id]` pair), and what is the hardware age conditioned on publication year $t \in [2020, 2026]$?
- **RQ2 (Technical Reporting Completeness and Psychometric Integrity):** What is the applicability-adjusted Technical Reporting Completeness Index (`RCI_pct`; exclusive unit: unique study) across seven reproducible hardware configuration parameters plus instrumental motion-to-photon (MTP) latency measurement, how does reporting vary across years and publication venues, and what is the prevalence of psychometric scoring ambiguities and hardware specification anomalies?
- **RQ3 (Stratified Descriptive Outcomes and Head-to-Head Evidence):** Within strictly homogeneous psychometric strata (identical instrument, scoring formula, measurement timing, and central-tendency statistic), what are the $n$-weighted descriptive score distributions across HMD architectures and mitigation status, and what evidence emerges from intra-paper multi-HMD head-to-head evaluations? *(In strict accordance with our frozen protocol, cross-study synthesis is descriptive only; no causal inference is drawn across heterogeneous studies).*

---

## 2. Methods

This scoping review followed the PRISMA Extension for Scoping Reviews (PRISMA-ScR; Tricco et al., 2018) and a version-controlled protocol (`PROTOCOL.md`, frozen at v1.1 prior to full-text download and extraction). The protocol was versioned publicly in the study repository but was not registered in an external registry such as OSF; deviations from it are declared in Section 2.6. All retrieval, screening, validation, and statistical analysis scripts are publicly archived in the study repository.

### 2.1 Search Strategy, Open APIs, and Brand-Neutral Two-Stage Retrieval

Searches were run on 25 December 2026, so the 2026 publication year is not complete. All bibliographic collection used documented open academic APIs with rate-limiting and polite user-agent identification—strictly without web scraping or circumvention of publisher web application firewalls (WAF/Cloudflare):
1. **OpenAlex API:** Filtered deterministically to `from_publication_date:2020-01-01,to_publication_date:2026-12-31,language:en,is_paratext:false,is_retracted:false,type:article|conference-paper|preprint`. Peer-review status (`peer_reviewed`) was determined explicitly from document type and `primary_location.source.type` (`journal` or `conference` vs. `repository`/`posted-content`), never assumed from database membership.
2. **Europe PMC API (including PMC):** Filtered to `FIRST_PDATE:[2020-01-01 TO 2026-12-31] AND LANG:"eng" AND OPEN_ACCESS:y AND HAS_FT:y NOT SRC:PAT`, tagging `SRC:PPR` preprints as `peer_reviewed = false` and prioritizing structured JATS XML full text.
3. **arXiv API:** Restricted to `cat:cs.HC OR cat:cs.GR OR cat:cs.CV OR cat:cs.MM OR cat:cs.RO OR cat:eess.IV` with `submittedDate:[202001010000 TO 202612312359]`, tagged as `peer_reviewed = false` unless linked to a peer-reviewed DOI during deduplication.

To prevent circular brand-seeding bias in RQ1 and avoid false negatives from abstracts that omit specific headset models or questionnaire acronyms, retrieval followed a **two-stage architecture**:
- **Stage 1 (API Title/Abstract Search — Brand-Neutral):** Combined an expanded phenomenon block (`"cybersickness"`, `"cyber sickness"`, `"cyber-sickness"`, `"VR sickness"`, `"virtual reality sickness"`, `"AR sickness"`, `"MR sickness"`, `"XR sickness"`, `"simulator sickness"`, `"visually induced motion sickness"`, `"VIMS"`, or `"motion sickness"` paired with XR/HMD terms) with a category-neutral hardware block (`"head-mounted display"`, `"HMD"`, `"VR/AR/MR/XR headset"`, `"virtual reality"`, `"mixed reality"`, `"passthrough"`, `"smart glasses"`), executed symmetrically across title and abstract fields in all three APIs.
- **Stage 2 (Full-Text Verification):** Detection of commercial HMD models (dictionary exceeding 40 commercial devices) and validated target cybersickness instruments (`SSQ`, `VRSQ`, `FMS`, `CSQ-VR`, `MISC`, `MSAQ`) occurred exclusively on downloaded full text.

The primary corpus was formally restricted to English-language empirical studies to maintain alignment between query terms and eligibility criteria.

### 2.2 Amendment v1.1 (Post-Pilot Volume Calibration)

Prior to full-text acquisition, a volume pilot (`scripts/01_fetch_corpus.py`, logged in `audit/stage3a_volume_report.md`) recovered 3,562 raw API records and 3,021 deduplicated unique records. Two traceable operational amendments were frozen in `PROTOCOL.md` v1.1 before downloading any full text:
1. **OpenAlex Taxonomy Mapping:** OpenAlex returned HTTP 400 for Crossref's `proceedings-article` label because its canonical type is `conference-paper`; the deterministic API filter was updated to `type:article|conference-paper|preprint` (capturing 956 conference papers within 2,974 OpenAlex records).
2. **Reproducible Structured Open-Access Scope (Zero Architecture Subsampling):** Rather than stratifying or subsampling by HMD architecture or brand—or scraping heterogeneous publisher portals protected by WAF—Stage 3B exhaustively targeted **100% of the programmatically auditable, WAF-free full-text stratum**: all **465 Europe PMC JATS XML** records (`epmc_jats_xml`) plus all **129 arXiv direct PDF** records not already covered by Europe PMC (`arxiv_direct_pdf`, comprising 84 green-OA versions of peer-reviewed papers and 45 preprints), totaling **594 candidates**. All 3,021 deduplicated records were retained in `data/raw/candidates_dedup.csv` to audit `Reports not retrieved` by publisher and OA status in PRISMA-ScR.

### 2.3 Eligibility Criteria and Three-Level Deduplication

Studies were eligible if they: (1) reported original empirical human-participant research ($N \ge 5$); (2) were published in English between 2020-01-01 and 2026-12-31 within the structured open-access full-text scope; (3) identified at least one specific commercial HMD model (excluding CAVE systems, 2D/3D desktop monitors, DIY prototypes, unstratified multi-HMD pools, and smartphone-encased viewers such as Google Cardboard and Samsung Gear VR); and (4) administered at least one validated quantitative cybersickness scale (`SSQ`, `VRSQ`, `FMS`, `CSQ-VR`, `MISC`, or `MSAQ`), excluding secondary machine-learning re-analyses without new HMD data collection and binary-only ML classification papers without scale outcomes.

Deduplication proceeded across three levels:
- **Level 1 (Identifiers):** Lowercase normalized DOI matching, PMCID matching, and `arXiv ID` $\leftrightarrow$ `DOI` linkage via OpenAlex/Crossref metadata without requiring year equality, retaining the peer-reviewed version when both existed.
- **Level 2 (Bibliographic Metadata):** Normalized title similarity combined with author overlap ($\ge 2$ shared authors or matching first/last author).
- **Level 3 (Kin Studies / Cohort Overlap):** A script (`scripts/04b_detect_kin_clusters.py`) scanned all included studies for shared authors, identical HMD models, and identical or nested sample sizes $N$ to list candidate pairs. AI agents then reviewed those pairs and assigned the clusters (`kin_cluster_id`: `KC01`–`KC07`), which are recorded as fixed assignments in the script; no human verification is recorded yet. Clusters are flagged, not removed, so that users can run their own sensitivity analyses.

### 2.4 Normalized Three-Table Relational Schema and Licensing

To prevent double-counting multi-arm within-subjects studies and decouple device specifications from experimental conditions, all curated data are stored in First Normal Form across three open CSV tables (`data/`):

1. **Dataset A — `data/hmd_specs_2020_2026.csv` (`1 row = 1 commercial HMD model`, 55 devices):** Separates manufacturer specifications (`fov_claimed_deg`, `fov_claimed_axis`, `ppd_peak_claimed`, `refresh_rates_supported_hz`, `is_refresh_configurable`, `ipd_mechanism`, `passthrough_type`, `weight_g_visor_only`, `weight_g_full_headworn`, `weight_g_external_pack`) from independent OpenVR/OpenXR rendered metrology (`fov_h_rendered_hmdq_deg`, `fov_v_rendered_hmdq_deg`, `stereo_overlap_deg`, `ppd_geom_h_calc` computed deterministically), with full provenance logged in `data/hmd_specs_provenance.csv`. Unverified metrological cells are encoded as `NR`. Rendered horizontal FOV is available for 25/55 devices and visor-only weight for 1/55; the column reserved for optical-bench FOV (`fov_h_optical_measured_deg`) is `NR` for all 55. Lens type is recorded for all but two devices (`Samsung Odyssey+`, `Sensics zSight`); v1.1 added it for eight older headsets from teardowns and published reviews.
2. **Dataset B — `data/studies_audit.csv` (`1 row = 1 unique empirical study`, 263 studies):** Exclusive unit of analysis for PRISMA counts and RQ2 (`RCI_pct`). Records bibliographic identifiers, `publication_year`, `data_collection_year`, `venue_type`, `peer_reviewed`, `kin_cluster_id`, sample demographics (`n_total_enrolled`, `n_total_analyzed`, `n_total_dropouts`, `mean_age`, `female_pct`), `design_type`, `experimental_intent`, `participant_vision_screened` (intentionally decoupled from HMD optics), the seven ternary/binary reporting indicators (`rep_*`), `rep_mtp_latency_measured`, script-computed `rci_pct`, and verbatim `quote_reporting_evidence`.
3. **Dataset C — `data/study_arms_outcomes.csv` (`1 row = 1 experimental arm × 1 instrument × 1 timing`, 708 rows):** Linked via foreign keys `study_id` and `hmd_id`. Uses `cohort_group_id` to identify arms sharing human participants in within-subjects or mixed designs, preventing pseudoreplication. Records `n_arm_analyzed`, `n_arm_dropouts`, `dropout_handling`, `execution_connection_mode`, `refresh_hz_configured`, `mode_vr_mr`, `locomotion_type`, `posture`, `mitigation_active`, `exposure_min`, closed-vocabulary `instrument`, `scale_formula_enum`, `score_timing`, strictly separated `score_mean`/`score_sd` vs. `score_median`/`score_iqr`, `score_source_location` (prohibiting visual estimation from unlabelled figures via `figure_only_unextractable`), and separate verbatim quotes (`quote_hardware`, `quote_outcome`).

**Licensing:** Because Dataset A incorporates compatible independent metrology referencing open hardware specification databases (including `hmdgdb` / `risa2000/hmdq` derivatives), **Dataset A (`hmd_specs_2020_2026.csv` and `hmd_specs_provenance.csv`) is released under CC BY-SA 4.0**. Original curated evidence tables **Datasets B and C (`studies_audit.csv`, `study_arms_outcomes.csv`) and the manuscript are released under CC BY 4.0**. All Python collection, validation, and analysis scripts are released under the **MIT License**.

### 2.5 Mathematical Definition of `RCI_pct` and Automated Extraction Safeguards

To ensure fair comparison across heterogeneous headset capabilities—e.g., not penalizing an HTC Vive study for omitting standalone vs. PC-VR connection mode, or a fixed-90 Hz headset for omitting refresh-rate selection—applicability states (`NA`) for four conditional indicators (`rep_execution_mode` = `NA` unless `architecture == hybrid_standalone_pcvr`; `rep_display_mode_vr_mr` = `NA` if `passthrough_type == none`; `rep_refresh_configured` = `NA` if `is_refresh_configurable == false`; `rep_ipd_handling` = `NA` if `ipd_mechanism == fixed`) were assigned deterministically by script (`scripts/04_validate_extraction.py`) joining Dataset B with Dataset A. Three universal indicators (`rep_render_fps_or_reprojection`, `rep_optics_eye_relief_fov`, `rep_ergonomics_accessories_weight`) apply to all HMDs. Instrumental latency measurement (`rep_mtp_latency_measured`) was tracked separately outside the basic denominator so specialized optical-sensor requirements would not artificially depress baseline scores.

For each study $i$, the Applicability-Adjusted Technical Reporting Completeness Index ($\text{RCI}_{\text{pct}}$) was computed strictly by script as:

$$\text{RCI}_{\text{pct}, i} = 100 \times \frac{\sum_{k=1}^{7} \mathbb{I}(\text{rep}_{i,k} = 1)}{\sum_{k=1}^{7} \mathbb{I}(\text{rep}_{i,k} \in \{0, 1\})}$$

where $\mathbb{I}(\cdot)$ is the indicator function over the seven basic reporting variables.

Extraction from prioritized 24 KB full-text excerpts (`scripts/03_prepare_batches.py`, prioritizing hardware/methods paragraphs, target-scale results, and serialized tables over non-target questionnaires) operated under **four automated safeguards**:
1. **Zero parametric completion:** Unreported fields are strictly encoded as `NR` or `0`; visual estimation of data points from unlabelled plots is prohibited (`figure_only_unextractable`).
2. **Decoupled verbatim evidence:** Every arm row requires verified literal substrings from the source document in `quote_hardware` and `quote_outcome` ($\le 400$ chars each), and every `rep_* == 1` flag requires a literal quote in `quote_reporting_evidence`, verified by deterministic substring matching (`scripts/04_validate_extraction.py`).
3. **Closed JSON Schema, HMD foreign-key enforcement, and psychometric bounds:** Every batch output is validated against `prompts/extraction_schema.json`. Unknown HMDs trigger blocking `HMD_NOT_IN_DATASET_A` errors. Range checks enforce scale ceilings (e.g., `SSQ_kennedy_weighted_0_235.62` $\in [0, 235.62]$ for `post_absolute`; `VRSQ_kim_0_100` $\in [0, 100]$; `FMS_0_20` $\in [0, 20]$; `CSQ_VR_6_42` $\in [6, 42]$), automatically flagging out-of-range totals and refresh values not listed for the HMD in Dataset A (`REFRESH_NOT_SUPPORTED`). Records classified as `SSQ_unspecified_ambiguous` are excluded automatically from RQ3 quantitative distributions and audited in RQ2.
4. **Full-text coverage guardrail:** A deterministic scan (`REP_ZERO_OUTSIDE_SNIPPET`) checks whether any `rep_* == 0` study contained hardware keywords outside its 24 KB excerpt, flagging candidates for inspection.

All studies were extracted with the same frozen prompt (`prompts/extract_study_v1.md`, SHA-256 `32c0004e8e2ab75cb709ff96040f837d1811a3847d3d67c83fb2b5cf7dcf8185`). These safeguards confirm that evidence exists in the source and that values are admissible; they do not confirm that a passage was interpreted correctly.

**Two rules clarified in v1.1.** The prompt left two decisions open, and v1.0 had resolved them inconsistently:
- *Display mode* (`rep_display_mode_vr_mr`) counts as reported if the text calls the environment, system, or experience used in the experiment immersive or opaque (or says that participants were immersed in it), or if it states passthrough, AR, or MR. "VR headset", statements about immersive VR in general or in other studies, and immersion as a questionnaire score do not count. Because this is a low bar, every `RCI_pct` result is also reported without this indicator.
- *SSQ formula* counts as Kennedy-weighted if the text states the weights, the 3.74 factor, or the 235.62 maximum, or says that scores were calculated following Kennedy or its scoring procedure. Citing Kennedy only as the source of the questionnaire does not count.

### 2.6 Validation Status of v1.1 and Protocol Deviations

1. **Automated validation.** `scripts/04_validate_extraction.py` checked schema conformity, foreign keys, verbatim quotes, psychometric bounds, `NA` applicability, and `RCI_pct` for all v1.0 records (264 studies, 710 rows). The v1.1 changes are applied by a separate script with one row per changed cell (`scripts/07_apply_v1_1_corrections.py`, `audit/v1_1_corrections.csv`).
2. **Targeted review of critical anomalies.** Candidate kin clusters were reviewed pair by pair by AI agents, with rationales in `audit/kin_cluster_review.csv`. Out-of-range SSQ totals (`S132`, `S133`, `S175`) and unlisted refresh values (`S109`, `S254`, `S302`), flagged in `audit/validation_report_full_b01_b17.json`, were checked against the source papers during the cross-model audit.
3. **Adversarial cross-model audit of v1.0 (`audit/opus_final_audit.md`).** A model from a different family than the one used for extraction recomputed the reported statistics from the CSV files, resolved all 264 identifiers (249 DOIs, 15 arXiv-only records), and re-downloaded all 264 full texts to re-check quotes. It located 710/710 hardware quotes, 710/710 outcome quotes (703 as contiguous text, 5 as separate segments, and 2 by manual comparison of one table header), and 163/163 reporting-evidence quotes. This audit is independent of the extraction and the manuscript draft but not of the pipeline: Claude models also contributed to the validation scripts, the extraction prompt and schema, and the initial version of Dataset A.
4. **Author review of a random sample (new in v1.1).** One person, the author, reviewed the AI answers for the 53 studies of the frozen 20% sample (`audit/human_audit_sample_20pct.csv`, `seed=42`; all 53 remain in the corpus). For each of 509 answers, a review page showed the question, the rule, the answer, and passages of the article selected by AI; the author marked it as correct, wrong, or doubtful, using the passages, a link to the article, and text search. In 34 of the 509, two AI readings differed and the author chose between them without being told which one was published. A further 171 "not reported" answers in the same studies were confirmed only by an automated text search and are counted apart. The review led to **36 corrected values in 28 of the 53 studies**; 20 of the 36 are the display-mode indicator. It was fast: the median recorded time per answer fell from 9 seconds in the first batch to 1.5 in the last, and earlier reading of the articles was not timed. Method, times, and every answer are in `audit/human_review_v1_1.md` and `audit/human_review_v1_1.csv`.
5. **AI re-reading of the other 210 studies (new in v1.1).** Because the review found that display mode and SSQ formula were the fields most often wrong, an AI re-read them in the studies outside the sample where v1.0 had recorded "not reported" (152 and 97 texts). This changed display mode in 87 studies and the SSQ formula in 16. The remaining changes in v1.1 come from documentary checks (Section 5.1). No person reviewed these changes; 11 display-mode decisions and 4 formula decisions are marked as doubtful in the corrections file.

**Deviations from the protocol.** Section 6 of the protocol specified human Stop/Go checks before synthesis: $\ge 95\%$ screening recall on a sample of exclusions, and $\kappa$/AC1 $\ge 0.80$ with $\ge 95\%$ numerical exactness on a random 20% of included studies, read blind. The review described in point 4 is not that check: the reviewer saw the AI answers, is the author of the study, and worked alone. **We therefore report no agreement statistic and no accuracy estimate.** The exclusion sample (`audit/excluded_sample_for_human_check.csv`, 100 records) has not been reviewed. Both frozen samples and the script that computes Cohen's $\kappa$, Gwet's AC1 (Gwet, 2008), and ICC(2,1) (Shrout & Fleiss, 1979) (`scripts/06_compute_interrater.py`) remain available for an independent audit.

### 2.7 Statistical Analysis Plan

All summary statistics, CSV tables (`results/tables/`), and publication figures (`results/figures/`) were generated reproducibly by `scripts/05_analyze_and_plot.py`. In RQ1, the primary unit is the unique `(study_id, hmd_id)` pair; hardware age (`publication_year - release_year`) is conditioned on each publication year $t \in [2020, 2026]$ to limit right-truncation artifacts, with sensitivity checks against `data_collection_year` and peer-reviewed vs. preprint strata. In RQ2, `RCI_pct` and per-indicator omission rates are calculated strictly at the unique study level ($N=263$). `RCI_pct` is reported with all seven indicators, without the display-mode indicator, and with doubtful display-mode decisions counted as omitted (`results/tables/rq2_rci_sensitivity.csv`). In RQ3, omnibus rank tests (Mann-Whitney $U$, Kruskal-Wallis) across non-independent experimental arms are explicitly prohibited to prevent pseudoreplication; instead, scores are summarized strictly within homogeneous `(instrument, scale_formula_enum, score_timing, central_tendency)` strata using `n_arm_analyzed`-weighted means and medians, stratified by architecture and `mitigation_active`, supplemented by a dedicated intra-paper multi-HMD head-to-head table.

---

## 3. Results

### 3.1 PRISMA-ScR Flow, Publisher Open-Access Barrier, and Level-3 Kin Clusters

API retrieval returned **3,562 raw records** (OpenAlex: 2,974; Europe PMC: 466; arXiv: 122). Level 1–2 deduplication removed 541 duplicates, yielding **3,021 unique English-language records** published between 2020 and 2026 (Figure 1, Table 1). Of these, **2,427 records** fell outside the programmatically auditable structured open-access stratum: **1,155** were blocked by paywalls (`1,055` closed paywall) or WAF-protected Bronze OA portals (`100`), and **1,272** were hosted across heterogeneous external publisher sites outside Europe PMC JATS XML and arXiv.

The publisher audit of the 1,155 unretrievable paywall/Bronze OA records reveals pronounced concentration among core computing and engineering publishers (Figure 1, right panel; Table 1): **IEEE accounted for 417 records (36.10%; 416 closed, 1 Bronze)**, followed by **Springer Nature (180; 15.58%)**, **ACM (108; 9.35%; 73 closed, 35 Bronze)**, **Elsevier (89; 7.71%)**, **Unknown/Other (83; 7.19%)**, and **Taylor & Francis (60; 5.19%)**. Together, IEEE, Springer Nature, ACM, and Elsevier represented 68.74% (794/1,155) of these records.

Within the exhaustive Stage 3B scope (**594 candidates**: 465 Europe PMC JATS XML + 129 arXiv direct PDFs), 1 Europe PMC XML request failed permanently (`PMC11324333`, HTTP 500), leaving **593 full texts downloaded and parsed** (464 JATS XML + 129 PDFs; 99.8% retrieval success). Deterministic full-text screening excluded **261 records**: 65 reviews/surveys/protocols, 138 lacking any target quantitative scale in the main body, and 58 in which no dictionary-listed commercial HMD was detected. A rule-based classifier split those 58 into 46 with no model found and 12 involving other displays (`audit/no_commercial_hmd_audit.csv`). Because the rule cannot tell omission from other causes, the cross-model audit re-read the 46 (`audit/no_commercial_hmd_llm_adjudication.csv`): **24 were HMD-exposure studies whose text identified no specific model** (19 without brand or supplier, 5 with brand, supplier, or viewer type only); 9 named a device absent from the detection dictionary (e.g., Shinecon VR G034A, eSight, Sedakit X1); 7 involved no HMD exposure; 3 used secondary or pooled data; 1 was a protocol; and 2 were unclear. This is a single-reader LLM adjudication that awaits human verification.

The remaining **332 candidates** (248 JATS XML + 84 arXiv PDFs) entered full-text extraction across 17 batches. Fine reading excluded 68 studies and v1.1 removed one more, for **69 exclusions** (Table 1): 19 (27.5%) administered no validated target scale or reported binary ML classification only; 9 (13.0%) were secondary ML or dataset re-analyses without new HMD collection; 8 (11.6%) left the HMD model unspecified (brand-only or omitted); 8 (11.6%) pooled multiple HMDs unstratified across arms; 7 (10.1%) were protocols or works-in-progress lacking empirical outcomes; 6 (8.7%) had $N < 5$; 5 (7.2%) used smartphone-encased VR only (Samsung Gear VR); 4 (5.8%) used non-HMD displays (CAVE, curved TV, or trackers only); 2 (2.9%) were non-empirical reviews or network simulations; and 1 (1.4%), `S106`, was published in 2018, outside the eligibility window (it had entered through a 2025 arXiv record).

The corpus comprises **263 included empirical studies** and **708 arm × instrument × timing rows** (203 [77.2%] JATS XML; 60 [22.8%] arXiv PDF; 248 [94.3%] peer-reviewed, 15 [5.7%] preprints). Across the 227 studies reporting analyzed sample size, reported samples sum to **10,367 analyzed participants** (median $N = 30.0$, IQR 18.0–46.5). This sum counts overlapping cohorts once per paper; removing the duplicates in the confirmed kin clusters below gives **10,131**. By experimental intent, 167 studies (63.5%) were `application_evaluation`, 62 (23.6%) `provocation_induction`, and 34 (12.9%) `mitigation_intervention`. By design, 93 (35.4%) were `within_subjects`, 80 (30.4%) `single_arm`, 51 (19.4%) `between_subjects`, and 39 (14.8%) `mixed_factorial`.

**Table 1. PRISMA-ScR Flow Summary, Fine-Reading Exclusions, and Top Paywall/Bronze OA Publishers.**

| Stage / Category | Count | Share / Detail |
| :--- | ---: | :--- |
| **A. PRISMA-ScR Selection Funnel** | | |
| Raw API records (2020–2026, English) | 3,562 | OpenAlex (2,974) + Europe PMC (466) + arXiv (122) |
| Duplicates removed (Levels 1 & 2) | 541 | DOI, arXiv–DOI, PMCID, Title+Author |
| Deduplicated unique catalog | 3,021 | Preserved in `candidates_dedup.csv` |
| — Not retrieved: Paywall / Bronze OA | 1,155 | 1,055 closed paywall + 100 Bronze OA WAF risk |
| — Out of v1.1 structured OA scope | 1,272 | Heterogeneous external publisher OA portals |
| In Stage 3B structured OA scope | 594 | 465 Europe PMC JATS XML + 129 arXiv PDF |
| — Download failed | 1 | `PMC11324333` (HTTP 500) |
| Downloaded and parsed full texts | 593 | 464 JATS XML + 129 PDFs (99.8% success) |
| — Excluded Stage 3B: Review / protocol | 65 | Deterministic screening |
| — Excluded Stage 3B: No target scale | 138 | No SSQ/VRSQ/FMS/CSQ-VR/MISC/MSAQ in body |
| — Excluded Stage 3B: No commercial HMD | 58 | 46 rule-flagged as model not found (24 upheld on re-reading) + 12 other displays |
| Passed to full-text extraction | 332 | 248 EPMC XML + 84 arXiv PDF (17 batches) |
| — Excluded after fine reading | 69 | Breakdown in Panel B |
| **Included studies (v1.1)** | **263** | **708 arm × instrument × timing rows** |
| **B. Fine-Reading Exclusions ($n = 69$)** | | |
| No validated target scale / binary ML only | 19 | 27.5% of fine-reading exclusions |
| Secondary ML / data re-analysis | 9 | 13.0% |
| HMD model unspecified (brand-only/omitted) | 8 | 11.6% |
| Multiple HMDs pooled unstratified | 8 | 11.6% |
| Protocol / WIP without empirical data | 7 | 10.1% |
| Sample size below threshold ($N < 5$) | 6 | 8.7% |
| Smartphone-encased VR only (Gear VR) | 5 | 7.2% |
| Non-HMD display | 4 | 5.8% |
| Non-empirical review or simulation | 2 | 2.9% |
| Published before 2020 (`S106`, removed in v1.1) | 1 | 1.4% |
| **C. Top Publishers in Paywall / Bronze OA ($n = 1{,}155$)** | | |
| IEEE | 417 | 36.10% (416 closed, 1 Bronze) |
| Springer Nature | 180 | 15.58% (178 closed, 2 Bronze) |
| ACM | 108 | 9.35% (73 closed, 35 Bronze) |
| Elsevier | 89 | 7.71% (82 closed, 7 Bronze) |
| Unknown / Other | 83 | 7.19% (52 closed, 31 Bronze) |
| Taylor & Francis | 60 | 5.19% (59 closed, 1 Bronze) |

![PRISMA-ScR Flow Diagram and Publisher Open-Access Barrier](../results/figures/fig1_prisma_scr.png)

*Figure 1. PRISMA-ScR scoping review flow diagram (left) and top publishers contributing to the 1,155 paywall/Bronze OA unretrievable reports (right).*

**Level-3 Kin Clusters (`KC01`–`KC07`):** Agent review of 32 candidate pairs (`audit/kin_cluster_review.csv`) flagged **7 kin clusters encompassing 16 studies**: four pairs classified as the same cohort—`KC01` (`S160` Aslam et al., 2026 ↔ `S306` Aslam et al., 2026), `KC02` (`S168` Josupeit, 2024 ↔ `S303` Josupeit & Greim, 2026 data descriptor), `KC03` (`S204` Sütöri et al., 2025 ↔ `S213` Eliasson et al., 2026), and `KC04` (`S048` Bonnard et al., 2026 ↔ `S104` Bonnard et al., 2026)—plus three possible nested/companion laboratory families (`KC05`: `S077, S083, S086, S314`; `KC06`: `S271↔S279`; `KC07`: `S270↔S288`). Notably, `KC04` exposed an intra-cohort hardware-naming inconsistency across companion papers from the same experiment (`HTC Vive pro` in `S048` vs. `HTC Vive ProEye` in `S104`), showing that device naming can differ even between papers on the same cohort.

---

### 3.2 RQ1: HMD Distribution, Optics, Hybrid Shift, and Conditioned Hardware Lag

Across the 263 included studies, **270 unique `(study_id, hmd_id)` pairs** spanned **42 distinct commercial HMDs** (out of 55 cataloged in Dataset A). Concentration was pronounced: the top six headsets accounted for **64.4% (174/270)** of all study–HMD pairs (Table 2; Figure 2A). `Meta Quest 2` (released 2020) was the single most studied device (**50 studies, 19.01%** of 263 studies), followed by three 2016–2019 tethered PC-VR headsets—`HTC Vive` (**29, 11.03%**), `HTC Vive Pro Eye` (**28, 10.65%**), and `HTC Vive Pro` (**23, 8.75%**)—alongside `Oculus Rift CV1` (**22, 8.37%**) and `Meta Quest 3` (**22, 8.37%**). Recent flagship devices remained rare: `Apple Vision Pro` appeared in only 2 studies (0.76%), `Varjo XR-4` in 2 (0.76%), `HTC Vive Focus Vision` in 1 (0.38%), and `HTC Vive XR Elite` in 1 (0.38%).

**Table 2. Top 12 Commercial HMDs in 2020–2026 Open-Access Cybersickness Studies (Unit: Unique `[study_id, hmd_id]` Pair, $N = 270$ Pairs Across 263 Studies).**

| Rank | HMD Model | Release | Architecture | Lens Type | Display | Unique Studies | % of 263 Studies | Arm Rows |
| :---: | :--- | :---: | :--- | :--- | :--- | ---: | ---: | ---: |
| 1 | Meta Quest 2 (Oculus Quest 2) | 2020 | Hybrid (Standalone/PC-VR) | Fresnel | LCD | 50 | 19.01% | 109 |
| 2 | HTC Vive | 2016 | Tethered PC-VR | Fresnel | OLED | 29 | 11.03% | 119 |
| 3 | HTC Vive Pro Eye | 2019 | Tethered PC-VR | Fresnel | OLED | 28 | 10.65% | 68 |
| 4 | HTC Vive Pro | 2018 | Tethered PC-VR | Fresnel | OLED | 23 | 8.75% | 45 |
| 5 | Oculus Rift CV1 | 2016 | Tethered PC-VR | Fresnel | OLED | 22 | 8.37% | 87 |
| 6 | Meta Quest 3 | 2023 | Hybrid (Standalone/PC-VR) | Pancake | LCD | 22 | 8.37% | 51 |
| 7 | Oculus Rift S | 2019 | Tethered PC-VR | Fresnel | LCD | 9 | 3.42% | 24 |
| 8 | HTC Vive Pro 2 | 2021 | Tethered PC-VR | Fresnel | LCD | 8 | 3.04% | 34 |
| 9 | Oculus Quest | 2019 | Hybrid (Standalone/PC-VR) | Fresnel | OLED | 8 | 3.04% | 17 |
| 10 | Oculus Go | 2018 | Standalone | Fresnel | LCD | 8 | 3.04% | 14 |
| 11 | Meta Quest Pro | 2022 | Hybrid (Standalone/PC-VR) | Pancake | Mini-LED LCD | 6 | 2.28% | 10 |
| 12 | Pico Neo3 Pro | 2021 | Hybrid (Standalone/PC-VR) | Fresnel | LCD | 6 | 2.28% | 9 |

*Note: unversioned names were mapped to the base commercial model: 10 of the 22 studies counted under Oculus Rift CV1 say only "Oculus Rift". Lens type for HTC Vive Pro and Oculus Rift CV1 was `NR` in v1.0; v1.1 records Fresnel, with the source in `data/hmd_specs_provenance.csv`. The CV1 lens is a hybrid Fresnel design.*

**Architectural Transition and Optics:** Across the full 2020–2026 period, `tethered_pcvr` accounted for **142/270 pairs (52.6%)**, `hybrid_standalone_pcvr` for **99 (36.7%)**, `standalone` for **28 (10.4%)**, and `tethered_console` (`PlayStation VR`) for **1 (0.4%)**. The mix changed over time (Figure 2B; Table 3): tethered PC-VR fell from **90.0% in 2020** (9/10) to **28.4% in 2026** (21/74), although not in every year (e.g., 58.1% in 2023 and 65.0% in 2024), whereas hybrid standalone/PC-VR devices rose from **0.0% in 2020** and **7.7% in 2021** to **49.0% in 2025** (25/51) and **58.1% in 2026** (43/74).

Pancake optics appeared later than the standalone/hybrid transition. Across all 270 pairs, **Fresnel lenses accounted for 219 pairs (81.1%)**, **pancake lenses for only 35 pairs (13.0%)**, aspheric optics for 8 (3.0%), waveguides for 5 (1.9%), other optics for 1 (0.4%), and 2 (0.7%) could not be verified. Pancake optics did not appear in a single included study until 2024 (6/40 pairs, 15.0%), remained at 7/51 (13.7%) in 2025, and reached 22/74 (29.7%) in 2026—meaning that even in 2026, six in ten pairs (44/74, 59.5%) still used Fresnel optics.

**Publication-Conditioned Hardware Lag:** Conditioning hardware age (`publication_year - release_year`) on each publication year $t$ shows a persistent lag (Table 3; Figure 2C). Overall median HMD age at publication was **5.0 years** (IQR **3.0–6.0**, mean **4.80 years**): only **11.5%** of pairs used hardware $\le 2$ years old, whereas **70.7%** used hardware $\ge 4$ years old. Median age rose from 4.0 years in 2020 (mean 3.10) and 3.0 years in 2022 (mean 3.89, buoyed by early `Meta Quest 2` adoption) to **5.0 years** across 2023–2025 and **6.0 years** in 2026 (only 1.4% $\le 2$ years old; 73.0% $\ge 4$ years old). In 2026, the few preprints ($n = 7$ pairs) had a median hardware age of 5.0 years, against 6.0 for peer-reviewed publications. Sensitivity analysis on the **41 study–HMD pairs (40 studies)** that explicitly declared `data_collection_year` suggests that publication delay contributes to this lag: median HMD age was **3.0 years at data collection** versus **5.0 years at publication** in the exact same subset (median collection-to-publication delay = **2.0 years**).

**Table 3. Annual Architecture Transition and Publication-Conditioned Hardware Age (2020–2026, $N = 270$ Unique Study–HMD Pairs).**

| Year | Pairs ($n$) | Tethered PC-VR (%) | Hybrid (%) | Standalone (%) | Median Age (yr) | IQR (yr) | Mean Age (yr) | $\le 2$ yr (%) | $\ge 4$ yr (%) |
| :---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: | ---: | ---: |
| 2020 | 10 | 90.0% | 0.0% | 10.0% | 4.0 | 2.0–4.0 | 3.10 | 40.0% | 60.0% |
| 2021 | 26 | 73.1% | 7.7% | 15.4% | 4.5 | 2.0–5.0 | 3.65 | 30.8% | 53.8% |
| 2022 | 38 | 73.7% | 26.3% | 0.0% | 3.0 | 3.0–6.0 | 3.89 | 18.4% | 44.7% |
| 2023 | 31 | 58.1% | 22.6% | 19.4% | 5.0 | 4.0–7.0 | 4.97 | 0.0% | 80.6% |
| 2024 | 40 | 65.0% | 30.0% | 5.0% | 5.0 | 4.0–6.0 | 5.05 | 15.0% | 77.5% |
| 2025 | 51 | 41.2% | 49.0% | 9.8% | 5.0 | 4.0–6.0 | 5.27 | 9.8% | 86.3% |
| 2026 | 74 | 28.4% | 58.1% | 13.5% | 6.0 | 3.0–7.0 | 5.35 | 1.4% | 73.0% |
| **Total** | **270** | **52.6%** | **36.7%** | **10.4%** | **5.0** | **3.0–6.0** | **4.80** | **11.5%** | **70.7%** |

*Note: One `tethered_console` pair (PlayStation VR, 3.8% of 2021; 0.4% overall) is omitted as a separate column for conciseness.*

![HMD Distribution, Architectural Shift, and Hardware Lag](../results/figures/fig2_hmd_distribution_and_lag.png)

*Figure 2. RQ1 results across 270 unique `(study_id, hmd_id)` pairs: (A) Top commercial HMDs by study count; (B) annual evolution of headset architectures (2020–2026); and (C) publication-conditioned hardware age distribution showing median age rising to 6.0 years in 2026.*

---

### 3.3 RQ2: Hardware Reporting Opacity (`RCI_pct`), Hybrid Execution Blind Spot, Venue Contrast, and Psychometric Anomalies

Most of the 263 included studies reported few of the audited hardware parameters (Figure 3; Table 4). Median applicability-adjusted `RCI_pct` was **16.67%** (IQR **0.0–25.0%**), with a mean of **17.67%** (SD **15.62%**) and a maximum of **75.0%** (`S109`, Wang et al., 2022). **78/263 studies (29.7%)** scored **`RCI_pct = 0%`**, and only 12 (4.6%) reached $\ge 50\%$.

**The index depends on how one indicator is read.** Display mode is by far the most reported item (144/223), and in most cases the only evidence is that the text calls the experience immersive. Table 4D shows the index with and without it. Without display mode, the median is **0.00%**, the mean **9.82%**, and **172/263 studies (65.4%)** report none of the remaining applicable parameters. Counting as omitted the 11 display-mode decisions marked as doubtful changes little (median 16.67%, mean 16.98%, 86 studies at zero). In v1.0, which had applied a stricter and inconsistent reading, the median was 0.00% and 55.7% of studies scored zero. We consider the version without display mode the better guide to whether a study can be replicated on the same configuration.

Omission exceeded 88% for five of the seven basic indicators (Table 4; Figure 3B):
- **Execution / connection mode (`rep_execution_mode`, applicable to 99 hybrid-HMD studies):** Omitted in **64.65%** (reported in 35/99; 164 `NA`). Observed omission rose as hybrid headsets became more common, although early denominators are small: 1/2 in 2021, **30.0%** in 2022 (3/10), and **42.9%** in 2023 (3/7), then **58.3%** in 2024 (7/12), **68.0%** in 2025 (17/25), and **76.7%** in 2026 (33/43). In about three out of four 2026 hybrid-headset studies, readers cannot determine whether stimuli ran natively on the mobile SoC, over compressed USB Link, or over Wi-Fi streaming.
- **Display mode VR vs. MR (`rep_display_mode_vr_mr`, 223 applicable):** Omitted in **35.43%** (reported in 144/223; 40 `NA`).
- **IPD measurement/adjustment (`rep_ipd_handling`, 256 applicable):** Omitted in **88.28%** (reported in 30/256; 7 `NA`).
- **Optics, eye relief, or software FOV (`rep_optics_eye_relief_fov`, 263 applicable):** Omitted in **92.78%** (reported in 19/263), even though 86/263 studies (32.7%) reported generic participant vision screening (`participant_vision_screened`).
- **Ergonomics, straps, and mounted accessories (`rep_ergonomics_accessories_weight`, 263 applicable):** Omitted in **93.16%** (reported in 18/263).
- **Effective render FPS or reprojection (`rep_render_fps_or_reprojection`, 263 applicable):** Omitted in **93.54%** (reported in 17/263).
- **Configured refresh rate (`rep_refresh_configured`, 112 applicable configurable-Hz HMDs):** Omitted in **93.75%** (reported in 7/112; 151 `NA`).
- **Instrumental MTP latency measurement (`rep_mtp_latency_measured`, advanced variable outside basic denominator):** Omitted in **100.0% (0/263 studies)**.

**Table 4. Technical Reporting Completeness by Indicator, Publication Year, Venue Type, and Definition of the Index ($N = 263$ Unique Studies).**

| Dimension / Indicator | Applicable ($n$) | Reported (`1`) | Omitted (`0`) | `NA` | Reported (%) | Omitted (%) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| **A. Per-Indicator Completeness** | | | | | | |
| Execution / connection mode (hybrid HMDs) | 99 | 35 | 64 | 164 | 35.35% | 64.65% |
| Display mode (opaque VR vs. passthrough/AR) | 223 | 144 | 79 | 40 | 64.57% | 35.43% |
| IPD measurement / adjustment | 256 | 30 | 226 | 7 | 11.72% | 88.28% |
| Optics / eye relief / software FOV | 263 | 19 | 244 | 0 | 7.22% | 92.78% |
| Configured refresh rate (selectable-Hz HMDs) | 112 | 7 | 105 | 151 | 6.25% | 93.75% |
| Ergonomics / head strap / mounted accessories | 263 | 18 | 245 | 0 | 6.84% | 93.16% |
| Effective render FPS or reprojection | 263 | 17 | 246 | 0 | 6.46% | 93.54% |
| *MTP latency instrumentally measured (adv.)* | *263* | *0* | *263* | *0* | *0.00%* | *100.00%* |

| Stratum | Studies ($n$) | Mean `RCI_pct` | SD | Median `RCI_pct` | IQR | `RCI = 0%` (%) | `RCI ≥ 50%` (%) |
| :--- | ---: | ---: | ---: | ---: | :---: | ---: | ---: |
| **B. Temporal Trend (2020–2026)** | | | | | | | |
| 2020 | 10 | 14.50% | 16.74% | 10.00% | 0.0–23.8% | 50.0% | 0.0% |
| 2021 | 25 | 16.97% | 16.51% | 20.00% | 0.0–20.0% | 36.0% | 8.0% |
| 2022 | 37 | 20.99% | 18.19% | 20.00% | 0.0–28.6% | 27.0% | 5.4% |
| 2023 | 31 | 17.47% | 17.05% | 20.00% | 0.0–22.5% | 35.5% | 6.5% |
| 2024 | 40 | 15.14% | 13.75% | 18.34% | 0.0–21.2% | 37.5% | 0.0% |
| 2025 | 47 | 17.57% | 15.55% | 14.29% | 0.0–28.6% | 27.7% | 4.3% |
| 2026 | 73 | 18.20% | 14.39% | 16.67% | 14.3–20.0% | 20.5% | 5.5% |
| **C. Publication Venue Contrast** | | | | | | | |
| Journal articles | 225 | 16.88% | 15.38% | 16.67% | 0.0–20.0% | 31.1% | 4.0% |
| Conference papers | 23 | 21.21% | 15.47% | 20.00% | 14.3–28.6% | 21.7% | 4.3% |
| Preprint repositories (arXiv) | 15 | 24.14% | 18.13% | 20.00% | 17.1–28.6% | 20.0% | 13.3% |
| **D. Definition of the Index** | | | | | | | |
| **All seven indicators (main result)** | 263 | 17.67% | 15.62% | 16.67% | 0.0–25.0% | 29.7% | 4.6% |
| Doubtful display-mode decisions as omitted | 263 | 16.98% | 15.81% | 16.67% | 0.0–20.0% | 32.7% | 4.6% |
| **Without display mode** | 263 | 9.82% | 15.71% | 0.00% | 0.0–16.7% | 65.4% | 5.7% |
| Author-reviewed sample, all seven | 53 | 16.65% | 15.17% | 14.29% | 0.0–25.0% | 30.2% | 5.7% |
| Author-reviewed sample, without display mode | 53 | 9.28% | 14.54% | 0.00% | 0.0–16.7% | 64.2% | 3.8% |

**No Clear Trend, and Venue Contrast:** Reporting completeness showed **no sustained upward trend over the seven years** (Figure 3C; Table 4B): annual means ranged from 14.50% (2020, only 10 studies) to 20.99% (2022) and stood at 18.20% in 2026. Without display mode, the median was 0.00% in every year and the annual mean moved between 7.50% (2020) and 13.87% (2022), ending at 8.49% in 2026. By publication venue (Table 4C), journal articles ($n=225$, heavily weighted toward biomedical and clinical rehabilitation venues via Europe PMC) averaged **16.88%** `RCI_pct` (median 16.67%, 31.1% zero-report), compared with **21.21%** in conference papers ($n=23$, median 20.00%, 21.7% zero-report) and **24.14%** in arXiv preprints ($n=15$, median 20.00%, 20.0% zero-report). The conference and preprint groups are small, and no inferential test was applied.

![Hardware Reporting Completeness Heatmap, Temporal Trend, and Venue Contrast](../results/figures/fig3_rci_heatmap_and_trend.png)

*Figure 3. RQ2 audit of technical reporting completeness across $N=263$ studies: (A) distribution of `RCI_pct`; (B) omission rates by applicable indicator and year (including 100% omission of instrumental MTP latency); and (C) annual `RCI_pct`, with the annual mean without the display-mode indicator, and contrast by venue type.*

**Psychometric Fragmentation and Hardware Specification Anomalies:** Automated validation flagged several recurrent scoring and reporting anomalies (Table 5). Among the six validated scales, `SSQ` dominated (**202 studies**, 509 arm rows), followed by `VRSQ` (35 studies, 71 rows), `FMS` (21 studies, 64 rows), `CSQ-VR` (16 studies, 41 rows), `MISC` (5 studies, 16 rows), and `MSAQ` (4 studies, 7 rows). However, **101 of 202 SSQ studies (50.0%; 260 arm rows)** did not state their scoring formula and reported values that could not be unambiguously mapped to Kennedy's weighted formula (`0–235.62`) vs. raw item sums (`0–48`) or item means (`0–3`), triggering automatic exclusion from RQ3 quantitative synthesis (`SSQ_unspecified_ambiguous`).

Beyond silent ambiguity, the range checks and targeted review identified the following cases:
- **Double-weighted SSQ scores exceeding Kennedy's 235.62 ceiling (2 studies, 3 rows):** `S133` (Soon et al., 2023) reported a total SSQ score of `305.51`, and `S175` (Ibrahem-Altwijri et al., 2026) reported `669.05` and `408.40` (consistent with summing already-weighted subscales and multiplying again by 3.74, yielding a `0–812.62` ceiling).
- **Misweighted SSQ subscale sum (1 study, 2 rows):** `S132` (Alapakkam Govindarajan et al., 2022) explicitly summed the three weighted subscales (`N + O + D`, ceiling `0–651.84`) instead of applying Kennedy's total-score formula `(N_raw + O_raw + D_raw) × 3.74`.
- **Non-standard documented SSQ variants (21 studies, 47 rows):** Including modified 0–179.52 scales, 5-point Likert adaptations, $\log_{10}$-transformed totals, sums of weighted subscales, and pediatric SSQ adaptations.
- **Unextractable plot-only and missing total scores:** **51 studies (142 rows)** presented quantitative outcomes solely in unlabelled figures (`figure_only_unextractable`), and **67 studies (156 rows)** omitted printed total scores (`NO_SCORE`: reporting subscales only, qualitative text summaries, or external supplements). Furthermore, dropout handling was unreported (`NR`) in **407/708 arm rows (57.5%)**, with explicit exclusion of motion-sick dropouts in 67 rows (9.5%) and measurement at termination in 69 rows (9.7%).
- **Refresh values not listed in Dataset A (`REFRESH_NOT_SUPPORTED`; 2 studies, 5 rows):** Re-reading the sources shows two different situations. `S302` (Mortazavi Najafabadi et al., 2025) reports `90 Hz` on an `Oculus Rift S`, whose listed rate is `80 Hz`; this is a likely discrepancy. `S109` (Wang et al., 2022) deliberately ran a `Pimax 8K` at `72 Hz` and explains that 4K signal transmission was unstable above that rate, a well-documented configuration that is simply absent from Dataset A (`80 Hz` native). A third case in v1.0, `S254` (Somma et al., 2026), gives `60 Hz` as the update rate of the game engine on a `Meta Quest 3`, not of the panel; v1.1 records it as a rendering rate.
- **HMD model not identified:** Combining Stage 3B (`24` studies after adjudication; Section 3.1) with fine-reading exclusions (`8` brand-only or unspecified), **32 studies** within the 593-paper full-text stratum did not identify a specific commercial headset model. This provisional count awaits human verification.

**Table 5. Catalog of Psychometric, Outcome-Availability, and Hardware Specification Anomalies.**

| Anomaly Category | Studies ($n$) | Rows / Clusters | Key Audit Evidence |
| :--- | ---: | ---: | :--- |
| `SSQ_unspecified_ambiguous` | 101 | 260 rows | 50.0% of 202 SSQ studies state no scoring formula (auto-excluded from RQ3) |
| `SSQ_double_weighted_gt_235.62` | 2 | 3 rows | Total scores >235.62 ceiling (`S133`: 305.51; `S175`: 669.05, 408.40) |
| `SSQ_subscale_sum_misweighted_0_651.84` | 1 | 2 rows | Explicitly sums weighted subscales `N+O+D` (`S132`) |
| `SSQ_other_documented_nonstandard` | 21 | 47 rows | 5-pt Likert, 0–179.52, $\log_{10}$, pediatric SSQ, double-weighted |
| `figure_only_unextractable` | 51 | 142 rows | Outcomes plotted exclusively in figures without printed numerals |
| `NO_SCORE` (no total score printed) | 67 | 156 rows | Subscales only, qualitative text, or missing PDF table values |
| `REFRESH_NOT_SUPPORTED` | 2 | 5 rows | Value not listed in Dataset A; likely reporting error only in `S302` (see text for `S109`) |
| `REP_ZERO_OUTSIDE_SNIPPET` guardrail | 18 | 23 hits | Hardware keyword hits outside 24 KB excerpt (mostly intro or "FPS" = shooter) |
| Level-3 `kin_cluster_id` flagged | 16 | 7 clusters | `KC01`–`KC07` flagged for cohort overlap (incl. `KC04` HMD naming drift) |
| HMD model not identified (Stage 3B + fine) | 32 | 32 studies | 24 of 46 rule-flagged Stage 3B records upheld on re-reading + 8 in fine reading |

---

### 3.4 RQ3: Stratified Descriptive Outcomes and Head-to-Head Multi-HMD Evidence

Of the 708 extracted arm rows, **134 scored rows** were automatically excluded from RQ3 synthesis due to `SSQ_unspecified_ambiguous` scoring, and additional rows lacked printed totals (`NO_SCORE` / `figure_only_unextractable`), leaving **276 scored arm rows with a classified formula** (109 studies). These span all timings (189 post-exposure, 43 baseline, 26 in-situ, 18 change scores) and include 49 rows with a documented non-standard formula (`other_documented`). Table 6 covers only the homogeneous strata within this set. Table 6 and Figure 4 present strictly stratified descriptive distributions within psychometrically homogeneous `(instrument, scale_formula_enum, score_timing, central_tendency)` cells, weighted by `n_arm_analyzed` without cross-study null-hypothesis testing across non-independent arms.

**Table 6. Stratified Descriptive Cybersickness Scores Within Psychometrically Homogeneous Cells (Rows With a Classified Standard Formula; $n$-Weighted Summary).**

| Instrument & Formula | Timing | Stat | Stratum | Rows ($k$) | Studies ($s$) | Sum $n$ | $n$-Weighted Mean | $n$-Weighted Median | Min – Max |
| :--- | :--- | :---: | :--- | ---: | ---: | ---: | ---: | ---: | :---: |
| **SSQ Kennedy (`0–235.62`)** | `post_absolute` | Mean | **Overall** | **55** | **29** | **1,314** | **23.76** | **20.65** | **1.84 – 105.89** |
| | | | Tethered PC-VR | 32 | 14 | 703 | 23.28 | 20.65 | 2.53 – 51.20 |
| | | | Hybrid (Standalone/PC-VR) | 17 | 11 | 471 | 23.40 | 17.87 | 4.34 – 73.46 |
| | | | Standalone | 6 | 4 | 140 | 27.39 | 20.94 | 1.84 – 105.89 |
| | | | Mitigation = False | 49 | 29 | 1,232 | 23.48 | 20.65 | 1.84 – 105.89 |
| | | | Mitigation = True | 6 | 3 | 82 | 28.05 | 22.02 | 17.89 – 51.20 |
| **SSQ Kennedy (`0–235.62`)** | `post_absolute` | Median | **Overall** | **22** | **11** | **701** | **18.24** | **11.22** | **0.00 – 69.00** |
| | | | Tethered PC-VR | 9 | 5 | 325 | 23.83 | 11.22 | 3.70 – 69.00 |
| | | | Hybrid (Standalone/PC-VR) | 10 | 4 | 296 | 16.46 | 14.96 | 9.35 – 39.27 |
| | | | Standalone | 3 | 2 | 80 | 2.10 | 0.00 | 0.00 – 11.20 |
| **SSQ Raw Sum (`0–48`)** | `post_absolute` | Mean | **Overall** | **17** | **10** | **312** | **8.77** | **4.80** | **1.30 – 20.87** |
| **VRSQ Kim (`0–100`)** | `post_absolute` | Mean | **Overall** | **22** | **13** | **699** | **18.36** | **14.03** | **0.00 – 66.90** |
| | | | Hybrid (Standalone/PC-VR) | 14 | 8 | 356 | 18.82 | 13.29 | 0.00 – 58.06 |
| | | | Standalone | 3 | 2 | 61 | 37.99 | 41.10 | 7.50 – 66.90 |
| | | | Tethered PC-VR | 5 | 3 | 282 | 13.54 | 14.03 | 7.69 – 16.25 |
| **CSQ-VR (`6–42`)** | `post_absolute` | Mean | **Overall** | **19** | **9** | **432** | **12.43** | **12.68** | **6.20 – 19.50** |
| | | | Hybrid (Standalone/PC-VR) | 13 | 8 | 294 | 11.76 | 9.20 | 6.20 – 19.50 |
| | | | Tethered PC-VR | 5 | 2 | 107 | 15.06 | 12.89 | 11.21 – 19.35 |
| | | | Standalone | 1 | 1 | 31 | 9.68 | 9.68 | 9.68 – 9.68 |
| **FMS (`0–20`)** | `in_situ_peak` | Mean | **Overall** | **7** | **3** | **145** | **5.67** | **4.56** | **2.44 – 9.09** |
| **FMS (`0–20`)** | `in_situ_final` | Mean | **Overall** | **7** | **3** | **156** | **7.79** | **8.01** | **3.80 – 9.50** |
| **FMS (`0–20`)** | `post_absolute` | Mean | **Overall** | **10** | **3** | **141** | **1.59** | **1.90** | **0.25 – 4.33** |

Two cautions apply when reading Table 6 and Figure 4. First, **differences between architecture or mitigation strata cannot be attributed to hardware or to mitigation**, because each stratum pools different studies, tasks, and populations. For example, in `SSQ` Kennedy post-exposure means, `mitigation_active = true` arms had a higher $n$-weighted mean (`28.05`, $k=6$, 3 studies) than `mitigation_active = false` arms (`23.48`, $k=49$), but the task mix differs: 5 of the 6 mitigation arms used passive optic flow and the sixth continuous controller locomotion, whereas 18 of the 49 other arms were stationary. Similarly, two of the three arms behind the higher `standalone` mean in `VRSQ` Kim (`37.99`, 2 studies) come from a single study (`S208`). The `SSQ` raw mean also moved from 4.34 in v1.0 to 8.77 because three rows from two newly classified studies (`S123`, `S221`) were added, which shows how unstable these small cells are. Second, **timing strata should not be pooled or compared as if interchangeable**: `FMS (0–20)` $n$-weighted means were **7.79** for `in_situ_final`, **5.67** for `in_situ_peak`, and **1.59** for `post_absolute`, but these three cells contain entirely different studies (3 each), so the contrast cannot be separated from study differences. `SSQ` Kennedy `pre_baseline` means ($k=18$, 9 studies) averaged **8.53** (weighted median **7.79**), which is consistent with Brown et al.'s (2022) critique of the zero-baseline assumption. Because no homogeneous stratum simultaneously met the pre-specified protocol threshold of $\ge 10$ independent studies per comparable architecture group with complete `score_mean` and `score_sd` free of paradigm confounding, no multilevel meta-regression was fitted.

![Stratified Descriptive Outcomes by Homogeneous Psychometric Strata](../results/figures/fig4_outcomes_by_scale.png)

*Figure 4. RQ3 stratified descriptive distributions across scored arm rows with a classified formula (excluding `SSQ_unspecified_ambiguous`), separated strictly by instrument, scoring formula, measurement timing, and central tendency (bubble area proportional to `n_arm_analyzed`).*

**Head-to-Head Multi-HMD Evidence (`results/tables/head_to_head_multi_hmd.csv`):** Only **6 of 263 studies (2.3%)** evaluated more than one commercial HMD within the same paper (Table 7), and **only 2** reported direct quantitative total cybersickness scores under identical within-subjects task conditions:
- **`S102` (Vona et al., 2025; IEEE VRW; within-subjects, $n=31$, `CSQ-VR 6–42`, real-world video passthrough tasks):** Compared three mixed-reality headsets head-to-head. `Apple Vision Pro` (standalone, pancake, micro-OLED) yielded the lowest cybersickness ($M = 9.68$, $\text{SD} = 4.26$), followed by `Meta Quest 3` (hybrid, pancake, LCD, 515 g; $M = 12.68$, $\text{SD} = 7.02$), with `Varjo XR-3` (tethered PC-VR, aspheric, 980 g) showing the highest score ($M = 19.35$, $\text{SD} = 8.60$).
- **`S208` (Javaheri et al., 2025; JMIR XR & Spatial Computing; within-subjects, $n=20$, `VRSQ Kim 0–100`, medical precision tasks):** Contrasted optical see-through AR against video passthrough MR. `Microsoft HoloLens 2` (waveguide optical see-through, 566 g) was associated with significantly lower VRSQ scores ($M = 41.1$, $\text{SD} = 9.32$) than `Apple Vision Pro` (pancake video passthrough; $M = 66.9$, $\text{SD} = 19.8$; $F_{1,19} = 46.7$, $p < .001$, $\eta_G^2 = 0.40$).

Both are within-study contrasts between complete devices that differ in optics, mass, display, and passthrough at once, so neither isolates the contribution of any single specification.

The remaining four multi-HMD studies (`S004`, `S073`, `S156`, `S226`) either reported only qualitative summaries, plotted totals exclusively in unlabelled figures, or compared different devices across separate sub-experiments rather than direct within-subjects HMD contrasts (Table 7).

**Table 7. Complete Catalog of Intra-Paper Multi-HMD Head-to-Head Studies ($n = 6$ of 263 Studies).**

| Study | Year | Design & Task | HMDs Compared (Optics / Mode) | $n$ | Instrument & Formula | Quantitative Total Outcome (`M ± SD`) |
| :---: | :---: | :--- | :--- | ---: | :--- | :--- |
| **`S102`** | 2025 | Within-subjects; MR passthrough real-world tasks | Apple Vision Pro (pancake, MR) vs. Meta Quest 3 (pancake, MR) vs. Varjo XR-3 (aspheric, MR) | 31 | `CSQ-VR` (`6–42`) | AVP: **9.68 ± 4.26**; Quest 3: **12.68 ± 7.02**; Varjo XR-3: **19.35 ± 8.60** |
| **`S208`** | 2025 | Within-subjects; medical precision tasks | HoloLens 2 (waveguide, OST-AR) vs. Apple Vision Pro (pancake, VST-MR) | 20 | `VRSQ` (`Kim 0–100`) | HoloLens 2: **41.1 ± 9.32**; AVP: **66.9 ± 19.8** ($p < .001$) |
| **`S004`** | 2026 | Between-subjects; RA pain VR pilot | Oculus Go (Fresnel) vs. Pico G2 4K (Fresnel) | 21 / 5 | `VRSQ` (other) | Qualitative only (no numeric total printed) |
| **`S073`** | 2022 | Within-subjects (2 sub-exps); VR cockpit mitigation | HTC Vive Cosmos (Fresnel) vs. Oculus Rift S (Fresnel) | 18 / 10 | `SSQ` (other) | Exp 1 figure-only; Exp 2 table without numeric total |
| **`S156`** | 2025 | Within-subjects; neonatal resuscitation sim | HTC Vive Pro (Fresnel) vs. Oculus Go (Fresnel) | 30 | `SSQ` (`1–4 Likert`) | Qualitative only (no numeric total printed) |
| **`S226`** | 2021 | Within-subjects; pediatric neuromotor rehab | Magic Leap 1 (waveguide, OST-AR) vs. Oculus Quest (Fresnel, VR) | 13 | `VRSQ` (`Kim 0–100`) | Qualitative only (1 minimal dizziness, 1 minor headache) |

---

## 4. Discussion

### 4.1 Reporting Gaps That Limit Replication and Synthesis

This scoping review reveals that while commercial XR hardware transitioned rapidly from tethered Fresnel PC-VR to hybrid standalone/PC-VR and video-passthrough mixed-reality devices between 2020 and 2026, hardware reporting in the audited open-access stratum showed no measurable improvement. Four issues emerge from our audit:

First, **most studies report little about hardware configuration.** The typical study documented one of the applicable configuration variables (median `RCI_pct` 16.67%), and that one was usually display mode, often through the word "immersive" alone. Leaving it aside, 65.4% of papers reported none of the others, and a provisional 32 further studies in our full-text pool did not identify a specific headset model. Many of these studies cannot be replicated on the same hardware configuration from the published text alone. The **hybrid execution blind spot** (omission of native standalone vs. USB Link vs. Wi-Fi streaming rising from 30.0% in 2022 to 76.7% in 2026) matters because compressed wireless streaming can add encoding/decoding latency, jitter, and bitrate artifacts that native on-device rendering does not have. The same headset name can therefore describe different display pipelines. Also notable are the **100% omission of instrumental MTP latency** and the **93.54% omission of effective frame rate or reprojection**, given that latency and related display factors are among the technical contributors discussed in the cybersickness literature (Stanney et al., 2020).

Second, **the headsets studied were typically released 5 to 6 years before publication.** In 2026, the median headset used in published open-access studies was already 6.0 years old, with 73.0% of study–HMD pairs relying on devices released $\ge 4$ years earlier and six in ten still using Fresnel lenses. Even after accounting for the 2.0-year median collection-to-publication delay observed in our sensitivity subset, open-access evidence about pancake optics, micro-OLED displays, and high-resolution color passthrough remains sparse (`n = 35` pancake pairs; only `2` Apple Vision Pro studies). Plausible reasons include procurement cycles, legacy SDK dependencies, and clinical trial timelines, none of which we measured.

Third, **psychometric fragmentation limits cross-study synthesis.** Half of the SSQ studies (50.0%, 101/202) did not state their scoring formula—a finding that extends Bimberg et al.'s (2020) earlier warnings into the post-2020 era and adds to other methodological critiques of the SSQ (Bouchard et al., 2021; Brown et al., 2022). Our detection of double-weighted SSQ totals exceeding 235.62 (`S133`, `S175`), misweighted subscale sums (`S132`), and a refresh rate that does not match the listed specification (`S302`) shows that some scoring and specification discrepancies reach publication; with so few cases, our data do not support a prevalence estimate. Moreover, dropout handling was unreported in 57.5% of arm rows (407/708), so readers cannot assess attrition bias: excluding participants who stop early because of nausea would be expected to lower reported scores.

Fourth, **within-subjects hardware comparisons are rare.** Only two studies in the entire 263-paper corpus (`S102` and `S208`) directly contrasted modern XR headsets under identical tasks with printed quantitative total scores. Both reported score differences between devices: in `S102`, `Apple Vision Pro` had the lowest and `Varjo XR-3` the highest `CSQ-VR` mean during video-passthrough tasks; in `S208`, `HoloLens 2` had lower `VRSQ` scores than `Apple Vision Pro` during medical precision tasks. The devices differ in several respects at once and the tasks are specific, so these results neither rank headsets in general nor identify which specification matters.

### 4.2 Practical Recommendations: Minimum Hardware Reporting Checklist for XR Cybersickness Studies

Because `RCI_pct` was lower in journal articles (16.88%, heavily biomedical/clinical) than in conference papers (21.21%) and arXiv preprints (24.14%), reporting standards must be concise, discipline-agnostic, and immediately verifiable by peer reviewers without specialized optical-bench equipment. Derived directly from the failure modes audited in this review, Table 8 proposes a **10-item Minimum Hardware Reporting Checklist for XR Cybersickness Studies** that fits within a single paragraph of any Methods section.

**Table 8. Proposed Minimum Hardware Reporting Checklist for XR Cybersickness Studies (Derived from RQ1–RQ3 Audit).**

| # | Reporting Domain | Required Disclosure in Methods / Results | Primary Failure Mode Addressed |
| :---: | :--- | :--- | :--- |
| 1 | **Exact HMD Model & Firmware/SDK** | Full commercial model name (not brand-only), OS/firmware build, and XR runtime (OpenXR, SteamVR, Oculus SDK). | 32 studies with no identifiable model (provisional); `KC04` intra-cohort naming drift. |
| 2 | **Execution & Connection Pipeline** | Explicitly state native standalone SoC vs. DisplayPort/HDMI PC-VR vs. USB compressed Link vs. Wi-Fi streaming (plus codec/bitrate if streamed). | 64.65% overall omission; **76.7% omission in 2026** hybrid studies. |
| 3 | **Display & Passthrough Modality** | Specify opaque VR, monochrome/color video passthrough (VST-MR), or optical see-through AR (OST-AR). | 35.43% omission, with "immersive" as the only evidence in most of the rest; OST and VST devices are not interchangeable conditions (`S208`). |
| 4 | **Configured Refresh Rate (Hz)** | Report the exact configured panel refresh rate (verified against supported device modes) rather than quoting maximum marketing Hz. | 93.75% omission; engine vs. panel rate ambiguity (`S254`) and spec mismatch (`S302`). |
| 5 | **Effective Frame Rate & Reprojection** | Report logged mean/minimum/1%-low FPS during sessions and whether ASW/AppSW/reprojection was active or triggered. | 93.54% omission; unmeasured frame drops are a potential confounder. |
| 6 | **IPD Measurement & Adjustment** | State whether participant IPD was measured (method/range) and matched to headset mechanical/stepped/motorized setting. | 88.28% omission; IPD mismatch is a potential confounder of oculomotor symptoms. |
| 7 | **Optics, Eye Relief & Software FOV** | Report facial interface/glasses spacer setting, prescription inserts, and any software FOV clamping/vignetting (distinct from visual acuity screening). | 92.78% omission; rendered vs. optical FOV discrepancy (Sauer et al., 2022). |
| 8 | **Ergonomics & Mounted Mass** | Specify stock vs. aftermarket head strap/counterweight and any HMD-mounted sensors (EEG, fNIRS, external trackers). | 93.16% omission; head-worn mass is a potential confounder of discomfort. |
| 9 | **Exact Scale Formula & Timing** | Cite primary instrument and print the exact scoring equation + theoretical range (e.g., Kennedy `0–235.62` vs. raw `0–48`), plus timing (`pre`, `in-situ`, `post`, `delta`). | 50.0% SSQ formula omission; double-weighted >235.62 errors (`S133`, `S175`). |
| 10 | **Numerical Outcomes & Dropout Handling** | Print exact central tendency + dispersion (`Mean ± SD` and/or `Median [IQR]`) in text/tables (not plots only) and report $n$ dropouts + handling rule (`excluded`, `LOCF`, `at termination`). | 51 plot-only studies; 67 missing total scores; 57.5% `NR` dropout handling. |

---

## 5. Limitations and AI-Assisted Research Disclosure

### 5.1 Declared Limitations

The following limitations, which extend those anticipated in `PROTOCOL.md` v1.1 (Section 8), bound the interpretation of our findings:
1. **Open-Access and Publisher Selection Bias:** Restricting full-text retrieval to WAF-free structured open access (Europe PMC JATS XML + arXiv direct PDF) excluded 1,155 paywall/Bronze OA papers—disproportionately IEEE (36.10%), Springer Nature (15.58%), ACM (9.35%), and Elsevier (7.71%)—and 1,272 heterogeneous external OA records. Because computer-science/HCI venues exhibited higher mean `RCI_pct` (21.21% conference, 24.14% arXiv) than biomedical/clinical journals (16.88%), our corpus likely over-represents clinical/applied VR studies relative to closed IEEE VR/ISMAR proceedings. Full publisher-level counts are transparently reported in Table 1 and Figure 1.
2. **Residual Content and Task Confounding (RQ3):** Across heterogeneous studies, HMD selection covaries strongly with experimental paradigm, locomotion, and participant population. All RQ3 distributions are strictly descriptive and must not be interpreted as causal hardware comparisons.
3. **Documented Reporting $\neq$ Laboratory Practice (RQ2):** `RCI_pct` audits what authors explicitly documented in the published manuscript, not unrecorded laboratory procedures (e.g., experimenters may have adjusted IPD verbally without noting it in the Methods text). However, undocumented procedures remain non-reproducible to external readers.
4. **English-Language Restriction:** Restricting queries and inclusion to English excludes regional XR cybersickness literature published in Korean, Japanese, Mandarin, German, or Spanish.
5. **Nominal Device Metrology vs. Individual Anthropometry:** Dataset A catalogs nominal manufacturer specifications and, for 25/55 devices, rendered FOV measurements; it contains no optical-bench FOV; effective visible FOV and comfort still vary substantially with individual interpupillary distance, brow geometry, and eye relief (Sauer et al., 2022).
6. **Temporal Censoring of 2025–2026:** Recent publications reflect both indexing lag and ongoing publication cycles, partially mitigated by including arXiv preprints alongside peer-reviewed records. The search date (25 December 2026) precedes the end of the last publication year.
7. **Limited Human Verification:** One person, who is the author, reviewed AI answers in 53 of the 263 studies, seeing the answer and AI-selected passages, and at high speed (Section 2.6). That can miss errors that a blind reading would catch, and AI-selected passages can hide evidence elsewhere in the text. In the sample, 28 of 53 studies needed at least one correction, so errors should be expected in the other 210, where only display mode and SSQ formula were re-read, by AI alone. The 100 sampled exclusions and the kin clusters have not been reviewed by a person. In one item (`S033`, display mode) the author disagreed with the written rule; the rule was kept.
8. **The Index Is Sensitive to a Reading Rule:** `RCI_pct` moves from a median of 16.67% to 0.00% depending on whether display mode is included, and v1.0 and v1.1 differ mainly because the rule for "immersive" was written down only in v1.1. The rule was clarified after seeing the data. Comparisons with other reviews should use the version without display mode.
9. **Overlapping Cohorts:** Kin clusters are flagged but not removed. Excluding the four duplicate papers in `KC01`–`KC04` ($N = 259$) gives a mean `RCI_pct` of about 17.6% and a zero-report share of 29.3–29.7%, depending on which paper of each pair is kept. Possible overlap in `KC05`–`KC07` is unresolved.
10. **Device-Name Mapping:** Unversioned names (e.g., "Oculus Rift") were mapped to one commercial model, which may misassign some studies. This includes 10 of the 22 studies counted under Oculus Rift CV1.
11. **Identifier Status in Dataset B:** `doi_verified` is `false` throughout because extraction ran offline. The cross-model audit resolved 248 DOIs through Crossref and 1 (`S177`) through doi.org, and matched the 15 arXiv-only records; the column was left unchanged.
12. **Documentary Checks in v1.1:** Besides the two re-read fields, v1.1 removed `S106` (published in 2018), reclassified the 60 Hz reported by `S254` as a rendering rate, and copied the printed total scores of `S324` and `S325`, which v1.0 had recorded as missing. Of these scores, the author reviewed one value per study.

### 5.2 AI-Assisted Research Disclosure and Validation Status

Large language models (LLMs) were used throughout this project. Agents run in the Antigravity environment (Gemini family) carried out the structured extraction, the review of anomalies and kin clusters, the execution of the analysis, and the first draft of this manuscript. Claude models contributed to the pipeline code, the extraction prompt and schema, and the initial version of Dataset A, and Claude Opus 5.6 performed the cross-model audit of v1.0. For v1.1, Claude models prepared the review page, selected the passages shown to the author, re-read the corpus outside the sample, wrote the corrections script, and edited the text. The author answered every item of the review personally, using text search and no AI. Dataset B records extraction-batch labels (`extraction_model`) rather than exact model versions, so model version and sampling settings cannot be reconstructed from the data. The author directed the work and is responsible for its content.

Extraction operated over deterministically generated 24 KB full-text excerpts (`scripts/03_prepare_batches.py`) governed by an immutable prompt (`prompts/extract_study_v1.md`, SHA-256 `32c0004e8e2ab75cb709ff96040f837d1811a3847d3d67c83fb2b5cf7dcf8185`) and closed JSON Schema (`prompts/extraction_schema.json`). All bibliographic retrieval (`01_fetch_corpus.py`), full-text downloading and deterministic screening (`02_fetch_fulltext_and_screen.py`), `NA` applicability assignment, `RCI_pct` computation, verbatim quote-substring verification, psychometric bounds enforcement (`04_validate_extraction.py`), kin-cluster candidate detection (`04b_detect_kin_clusters.py`), and statistical aggregation/plotting (`05_analyze_and_plot.py`) were executed by deterministic, open-source Python scripts, so no reported statistic was calculated by an LLM. The extraction rules prohibited estimating data points from figures or completing values from model memory.

**Validation status.** The data have 100% automated validation, a targeted agent review of critical anomalies and kin clusters, a cross-model audit of v1.0 (`audit/opus_final_audit.md`), and a review of 509 AI answers in 53 studies by the author (Section 2.6). **They have not had an independent human audit.** Outside those 53 studies, the data should be treated as LLM-extracted and machine-validated. The column `human_audit_status` in Dataset B marks which studies were reviewed.

---

## 6. Data and Code Availability

All curated datasets, validation reports, analysis scripts, extraction prompts, JSON schemas, and publication-grade figures (PNG and vector SVG) are openly available at:
- **GitHub Repository:** https://github.com/DanoTom/vr-ar-hmd-cybersickness-audit (Datasets B–C and manuscript: `CC BY 4.0`; Dataset A `hmd_specs_2020_2026.csv` and `hmd_specs_provenance.csv`: `CC BY-SA 4.0`; source code: `MIT`). Terms and third-party exceptions are detailed in `LICENSE` and `DATA_LICENSE.md`.
- **Permanent Archival Deposit:** https://doi.org/10.5281/zenodo.25668764 (Zenodo, all versions; v1.0 is https://doi.org/10.5281/zenodo.25668765).
- **Companion Web Page:** https://vr.ar/research/hmd-cybersickness-matrix

Copyrighted full-text XML/PDF source files and intermediate batch excerpts are excluded from public redistribution via `.gitignore` in compliance with publisher and repository licensing; exact API retrieval parameters and candidate identifiers (`data/raw/candidates_dedup.csv`) are archived so that the corpus can be re-retrieved. The analysis (`scripts/05_analyze_and_plot.py`) reproduces every table and figure from the published CSV files. The LLM extraction step is not deterministic, and re-running the validation and kin-cluster scripts requires the unpublished batch files.

---

## 7. Declarations

**Funding:** This research received no specific grant from any funding agency in the public, commercial, or not-for-profit sectors.

**Competing Interests:** The author (Daniel Tommasi) is the founder of VR.AR (https://vr.ar), an independent bilingual XR information website. This study received no sponsorship, hardware, or input from any HMD manufacturer or commercial entity. VR.AR publishes headset buying guides and earns commissions on some purchases made through affiliate links on that site. The pages about this study carry no affiliate links.

---

## References

### Methodological, Psychometric, and Optical Metrology References

- Bimberg, P., Weissker, T., & Kulik, A. (2020). On the usage of the Simulator Sickness Questionnaire for virtual reality research. In *2020 IEEE Conference on Virtual Reality and 3D User Interfaces Abstracts and Workshops (VRW)* (pp. 464–467). IEEE. https://doi.org/10.1109/VRW50115.2020.00098
- Bouchard, S., Robillard, G., & Renaud, P. (2007). Revising the factor structure of the Simulator Sickness Questionnaire. *Annual Review of CyberTherapy and Telemedicine*, 5, 128–137.
- Bouchard, S., Berthiaume, M., Robillard, G., Forget, H., Daudelin-Peltier, C., Renaud, P., Blais, C., & Fiset, D. (2021). Arguing in favor of revising the Simulator Sickness Questionnaire factor structure when assessing side effects induced by immersions in virtual reality. *Frontiers in Psychiatry*, 12, 739742. https://doi.org/10.3389/fpsyt.2021.739742
- Brown, P., Spronck, P., & Powell, W. (2022). The simulator sickness questionnaire, and the erroneous zero baseline assumption. *Frontiers in Virtual Reality*, 3, 945800. https://doi.org/10.3389/frvir.2022.945800
- Caserman, P., Garcia-Agundez, A., Gámez Zerban, A., & Göbel, S. (2021). Cybersickness in current-generation virtual reality head-mounted displays: Systematic review and outlook. *Virtual Reality*, 25(4), 1153–1170. https://doi.org/10.1007/s10055-021-00513-6
- Gwet, K. L. (2008). Computing inter-rater reliability and its variance in the presence of high agreement. *British Journal of Mathematical and Statistical Psychology*, 61(1), 29–48. https://doi.org/10.1348/000711006X126600
- Kennedy, R. S., Lane, N. E., Berbaum, K. S., & Lilienthal, M. G. (1993). Simulator Sickness Questionnaire: An enhanced method for quantifying simulator sickness. *The International Journal of Aviation Psychology*, 3(3), 203–220. https://doi.org/10.1207/s15327108ijap0303_3
- Keshavarz, B., & Hecht, H. (2011). Validating an efficient method to quantify motion sickness. *Human Factors*, 53(4), 415–426. https://doi.org/10.1177/0018720811403736
- Kim, H. K., Park, J., Choi, Y., & Choe, M. (2018). Virtual reality sickness questionnaire (VRSQ): Motion sickness measurement index in a virtual reality environment. *Applied Ergonomics*, 69, 66–73. https://doi.org/10.1016/j.apergo.2017.12.016
- Kourtesis, P., Amir, R., Linnell, J., Argelaguet, F., & MacPherson, S. E. (2023). Cybersickness in Virtual Reality Questionnaire (CSQ-VR): A validation and comparison against SSQ and VRSQ. *Virtual Worlds*, 2(1), 16–35. https://doi.org/10.3390/virtualworlds2010002
- Saredakis, D., Szpak, A., Birckhead, B., Keage, H. A. D., Rizzo, A., & Loetscher, T. (2020). Factors associated with virtual reality sickness in head-mounted displays: A systematic review and meta-analysis. *Frontiers in Human Neuroscience*, 14, 96. https://doi.org/10.3389/fnhum.2020.00096
- Sauer, Y., Sipatchin, A., Wahl, S., & García García, M. (2022). Assessment of consumer VR-headsets' objective and subjective field of view (FoV) and its feasibility for visual field testing. *Virtual Reality*, 26(3), 1089–1101. https://doi.org/10.1007/s10055-021-00619-x
- Shrout, P. E., & Fleiss, J. L. (1979). Intraclass correlations: Uses in assessing rater reliability. *Psychological Bulletin*, 86(2), 420–428. https://doi.org/10.1037/0033-2909.86.2.420
- Stanney, K., Lawson, B. D., Rokers, B., Dennison, M., Fidopiastis, C., Stoffregen, T., Weech, S., & Fulvio, J. M. (2020). Identifying causes of and solutions for cybersickness in immersive technology: Reformulation of a research and development agenda. *International Journal of Human–Computer Interaction*, 36(19), 1783–1803. https://doi.org/10.1080/10447318.2020.1828535
- Tricco, A. C., Lillie, E., Zarin, W., O'Brien, K. K., Colquhoun, H., Levac, D., Moher, D., Peters, M. D. J., Horsley, T., Weeks, L., Hempel, S., Akl, E. A., Chang, C., McGowan, J., Stewart, L., Hartling, L., Aldcroft, A., Wilson, M. G., Garritty, C., ... Straus, S. E. (2018). PRISMA Extension for Scoping Reviews (PRISMA-ScR): Checklist and explanation. *Annals of Internal Medicine*, 169(7), 467–473. https://doi.org/10.7326/M18-0850

### Cited Corpus Studies (Exemplars, Head-to-Head Evaluations, Anomalies, and Kin Clusters)

Other `S###` identifiers mentioned in the text resolve to DOIs in `data/studies_audit.csv`.

- `[S004]` Temmink, S. J. M., Bakker, M. A., Gerritsen, D., Hegeman, M. C., de Vries, L., ten Klooster, P. M., Bode, C., & Vonkeman, H. E. (2026). Patient experiences and preliminary effects of virtual reality based pain treatment in rheumatoid arthritis patients with persistent pain despite low disease activity: A mixed method pilot study. *Musculoskeletal Care*. https://doi.org/10.1002/msc.70251
- `[S048]` Bonnard, T., Morello, A., Doat, E., Cazalets, J.-R., Guehl, D., & Guillaud, É. (2026). Resilience of otolithic reflex to gravitational changes. *npj Microgravity*. https://doi.org/10.1038/s41526-026-00599-9
- `[S073]` Chen, H., Shi, R., Monteiro, D., Baghaei, N., & Liang, H.-N. (2022). VRCockpit: Mitigating simulator sickness in VR games using multiple egocentric 2D view frames. *IEEE Conference on Games (CoG)*. https://doi.org/10.1109/cog51982.2022.9893678
- `[S102]` Vona, F., Schorlemmer, J., Stern, M., Ashrafi, N., Vergari, M., Kojić, T., & Voigt-Antons, J.-N. (2025). Comparing pass-through quality of mixed reality devices: A user experience study during real-world tasks. *IEEE Conference on Virtual Reality and 3D User Interfaces Abstracts and Workshops (VRW)*. https://doi.org/10.1109/vrw66409.2025.00362
- `[S104]` Bonnard, T., Doat, E., Cazalets, J.-R., Guehl, D., & Guillaud, E. (2026). Visual and vestibular reweighting after cyber- and space-sickness. *Experimental Physiology*. https://doi.org/10.1113/ep092966
- `[S109]` Wang, J., Shi, R., Xiao, Z., Qin, X., & Liang, H.-N. (2022). Effect of render resolution on gameplay experience, performance, and simulator sickness in virtual reality games. *Proceedings of the ACM on Computer Graphics and Interactive Techniques*. https://doi.org/10.1145/3522610
- `[S132]` Alapakkam Govindarajan, M. A., Archambault, P. S., & Laplante-El Haili, Y. (2022). Comparing the usability of a virtual reality manual wheelchair simulator in two display conditions. *Journal of Rehabilitation and Assistive Technologies Engineering*. https://doi.org/10.1177/20556683211067174
- `[S133]` Soon, B., Lee, N., Lau, J., Tan, N., & Cai, C. (2023). Potential of the omnidirectional walking platform with virtual reality as a rehabilitation tool. *Journal of Rehabilitation and Assistive Technologies Engineering*. https://doi.org/10.1177/20556683231161574
- `[S156]` Aydin, M. Y., Curran, V. R., White, S., Peña-Castillo, L., & Meruvia-Pastor, O. (2025). A comparative study of the use of extended reality simulation in neonatal resuscitation training. *Advances in Simulation*. https://doi.org/10.1186/s41077-025-00344-4
- `[S160]` Aslam, J., Paris-Alemany, A., Romero Morales, C., & Díaz-Meco Conde, R. (2026). Psychological and emotional benefits of virtual reality-based exercise for postpartum women with lumbopelvic pain: A randomized controlled trial. *PLOS Global Public Health*. https://doi.org/10.1371/journal.pgph.0006354
- `[S168]` Josupeit, J. (2024). In rod we trust–The evaluation of a virtual rod and frame test as a cybersickness screening instrument. *PLOS ONE*. https://doi.org/10.1371/journal.pone.0313313
- `[S175]` Ibrahem-Altwijri, A., Albiol-Pérez, S., Cortés-Vega, M.-D., García-Muñoz, C., Ramírez de Arellano, R. S., Gil-Gómez, J.-A., Lozano-Quilis, J.-A., & Casuso-Holgado, M. J. (2026). Design and validation of an immersive virtual rehabilitation system for individuals with vestibular disorders: A feasibility study. *PLOS ONE*. https://doi.org/10.1371/journal.pone.0354872
- `[S204]` Sütöri, S., Eliasson, E. T., Mura, F., Ortiz, V., Catrambone, V., Hadlaczky, G., Todorov, I., Alfeo, A. L., Cardi, V., Cimino, M. G. C. A., Mioni, G., Alcañíz, M., Valenza, G., Carli, V., & Gentili, C. (2025). Acceptability, usability, and insights into cybersickness levels of a novel virtual reality environment for the evaluation of depressive symptoms: Exploratory observational study. *JMIR Formative Research*. https://doi.org/10.2196/68132
- `[S208]` Javaheri, H., Fortes Rey, V., Lukowicz, P., Stavrou, G. A., Karolus, J., & Ghamarnejad, O. (2025). Assessing the feasibility of using Apple Vision Pro while performing medical precision tasks: Controlled user study. *JMIR XR and Spatial Computing*. https://doi.org/10.2196/73574
- `[S213]` Eliasson, E. T., Sütöri, S., Mura, F., Ortiz, V., Catrambone, V., Hadlaczky, G., Todorov, I., Alfeo, A. L., Cardi, V., Cimino, M. G. C. A., Mioni, G., Alcañíz, M., Valenza, G., Carli, V., & Gentili, C. (2026). Curiosity in a novel virtual reality scenario and its association with symptoms of depression: Observational pilot investigation. *JMIR Formative Research*. https://doi.org/10.2196/80120
- `[S226]` Ammann-Reiffer, C., Keller, U., Kläy, A., Meier, L., & van Hedel, H. J. A. (2021). Do youths with neuromotor disorder and their therapists prefer a mixed or virtual reality head-mounted display? *Journal of Rehabilitation Medicine – Clinical Communications*. https://doi.org/10.2340/20030711-1000072
- `[S254]` Somma, D., Mannini, A., Pedrini, C., Cecchi, F., & Falotico, E. (2026). NeglectARm3D: A robotic and virtual reality platform for the three-dimensional assessment of unilateral spatial neglect. *Frontiers in Robotics and AI*. https://doi.org/10.3389/frobt.2026.1944332
- `[S302]` Mortazavi Najafabadi, S., Najafi Ashtiani, M., Zagrodny, B., & Grzelczyk, D. (2025). Examining the impact of visual perturbation caused by virtual reality on postural stability. *Journal of Human Kinetics*. https://doi.org/10.5114/jhk/197097
- `[S303]` Josupeit, J., & Greim, L. (2026). Data from in Rod We Trust – the evaluation of a virtual rod and frame test as a cybersickness screening instrument. *Journal of Open Psychology Data*. https://doi.org/10.5334/jopd.161
- `[S306]` Aslam, J., Paris-Alemany, A., Díaz-Meco Conde, R., & Romero Morales, C. (2026). The impact of virtual reality exercise programs on postpartum pelvic pain and disability among women with lumbopelvic pain. *PeerJ*. https://doi.org/10.7717/peerj.21202
