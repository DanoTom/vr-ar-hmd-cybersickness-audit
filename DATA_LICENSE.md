# Data and Manuscript Licenses

The MIT License in [`LICENSE`](LICENSE) covers the source code (`scripts/`, `tests/`). Data and text are licensed separately, as follows.

| Files | License |
| :--- | :--- |
| `data/hmd_specs_2020_2026.csv`, `data/hmd_specs_provenance.csv` (Dataset A) | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| `data/studies_audit.csv` (Dataset B), `data/study_arms_outcomes.csv` (Dataset C) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| `manuscript/paper.md`, `manuscript/vr_ar_executive_brief.md` | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| `results/` (derived tables and figures) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |

Full legal texts: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/legalcode) · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/legalcode)

## Why Dataset A is ShareAlike

Rendered field-of-view and stereo-overlap values in Dataset A come from the [HMD Geometry Database (`hmdgdb`)](https://risa2000.github.io/hmdgdb/) by risa2000, which is licensed under CC BY-SA 4.0. The values were transcribed into this project's schema and combined with manufacturer and secondary-source specifications. `data/hmd_specs_provenance.csv` gives the source URL for each cell (`source_type = hmdq`). Adaptations of Dataset A must be shared under the same or a compatible license.

`PROTOCOL.md` anticipated CC BY 4.0 for all datasets. This file supersedes that statement for Dataset A.

## Attribution

Cite the work as shown in [`README.md`](README.md#citation), link to the license, and state whether you made changes.

## Third-party material

These licenses cover only the author's original contribution. Bibliographic metadata, abstracts (`data/raw/candidates_dedup.csv`, `audit/excluded_sample_for_human_check.csv`), and the short verbatim quotes kept as evidence in Datasets B and C and in `data/extracted/` remain the property of their respective rights holders. Full-text articles are not redistributed. Product names and trademarks belong to their owners and are used for identification only.
