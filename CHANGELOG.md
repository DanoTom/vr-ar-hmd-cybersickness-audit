# Changelog

## 1.1 (30 December 2026)

DOI: [10.5281/zenodo.25801468](https://doi.org/10.5281/zenodo.25801468).

**Data**
- Removed `S106`: it was published in 2018, outside the 2020–2026 window. The corpus goes from 264 to 263 studies and from 710 to 708 rows.
- The author reviewed 509 AI answers in the 53 studies of the random sample. This led to 36 corrected values in 28 studies (`audit/human_review_v1_1.md`).
- Wrote down two rules that v1.0 had applied inconsistently, "immersive" as display mode and when an SSQ score counts as Kennedy-weighted, and had an AI re-read the other 210 studies with them. Display mode changed in 87 more studies and the SSQ formula in 16 more. No person reviewed these.
- `S254`: the reported 60 Hz is a rendering rate, not the refresh rate of the panel.
- `S324` and `S325`: copied the total scores printed in their tables.
- Lens type for eight headsets that were `NR`, with sources.
- Every changed cell is in `audit/v1_1_corrections.csv` and can be re-applied with `scripts/07_apply_v1_1_corrections.py`. The raw extractions in `data/extracted/` are unchanged.

**Results that change**

| | v1.0 | v1.1 |
| :--- | ---: | ---: |
| `RCI_pct`, median | 0% | 16.67% |
| `RCI_pct`, mean | 10.73% | 17.67% |
| Studies with `RCI_pct = 0` | 147 of 264 (55.7%) | 78 of 263 (29.7%) |
| Same, without the display-mode indicator | 174 of 264 (65.9%) | 172 of 263 (65.4%) |
| Display mode omitted | 83.48% | 35.43% |
| SSQ studies without a stated formula | 121 of 203 (59.6%) | 101 of 202 (50.0%) |
| Fresnel share of study–HMD pairs | 59.8% | 81.1% |
| SSQ Kennedy, weighted post-exposure mean | 23.00 | 23.76 |
| SSQ raw sum, weighted post-exposure mean | 4.34 | 8.77 |

**Analysis and text**
- New table `rq2_rci_sensitivity.csv`: the index with and without display mode, with doubtful cases counted as omitted, and in the reviewed sample alone.
- The column `pct_of_264_studies` is now `pct_of_studies`.
- Figure 1 no longer overflows its boxes. Figure 3 shows the index without display mode.
- The competing-interests statement now mentions the affiliate commissions of vr.ar.

## 1.0 (26 December 2026)

First public version. DOI: [10.5281/zenodo.25668765](https://doi.org/10.5281/zenodo.25668765).
