# Open XR Cybersickness Matrix (2020–2026) — Executive Brief (ES / EN)

> **Companion Web Page:** https://vr.ar/research/hmd-cybersickness-matrix (ES: https://vr.ar/investigacion/mareo-visores-vr)  
> **Full Manuscript:** `manuscript/paper.md`  
> **Open Repository:** https://github.com/DanoTom/vr-ar-hmd-cybersickness-audit  
> **Author / Initiative:** Daniel Tommasi · VR.AR Open XR Research Initiative  
> **Validation status (v1.0):** 100% automated validation + cross-model audit (`audit/opus_final_audit.md`). **No human audit yet**; the frozen 20% sample is open for independent raters (v1.1).  

---

## 🇪🇸 Versión en Español — Resumen Ejecutivo Técnico

### ¿Por qué hicimos esta auditoría?

Las revisiones científicas de referencia sobre *cybersickness* (mareo en realidad virtual) se construyeron sobre visores cableados de primera generación (2013–2019: Oculus Rift CV1 y HTC Vive con lentes Fresnel y refresco fijo). Entre **2020 y 2026**, la oferta de hardware XR cambió mucho: llegaron los visores híbridos *standalone*/PC-VR (`Meta Quest 2`, `Meta Quest 3`, `Pico 4`), las ópticas *pancake*, los modos configurables de 72 a 120 Hz y el *passthrough* a color para realidad mixta (`Apple Vision Pro`, `Varjo XR-4`).

Evaluamos sistemáticamente bajo estándar **PRISMA-ScR** el 100% del estrato abierto y programáticamente auditable (Europe PMC JATS XML + arXiv PDF directo, sin *scraping* ni evasión de *paywalls*; búsqueda del 25/12/2026) a partir de **3,021 artículos únicos** (2020–2026). Tras el cribado determinista, la extracción asistida por LLM y la validación automática (`EXIT=0`, cero rechazos), compilamos **264 estudios empíricos** (**710 filas brazo × instrumento × momento**; **10,223 participantes analizados** sumando los 226 estudios que reportan $N$, o 9,987 sin las cohortes duplicadas confirmadas). Los estudios usan **42 modelos comerciales de HMD**, vinculados a un catálogo de especificaciones de 55.

**Estado de validación:** esta versión no tuvo auditoría humana. La muestra aleatoria del 20% (53 estudios, `seed=42`) y el script de concordancia se publican abiertos para que evaluadores independientes la auditen (v1.1).

---

### Cinco Hallazgos Clave

1. **Poco reporte técnico (`RCI_pct` medio = 10.73%, mediana = 0.00%):**
   - El **55.7% de los estudios (147/264)** obtuvo **0%** en el Índice de Completitud de Reporte Ajustado por Aplicabilidad (`RCI_pct`): nombraron el visor, pero no documentaron un solo parámetro técnico reproducible (ni modo de ejecución, ni frecuencia configurada, ni FPS efectivos, ni ajuste de IPD, ni óptica/*eye relief*, ni correa/accesorios).
   - No hubo tendencia de mejora entre 2020 y 2026 (mediana `0.00%` en todos los años). El **100% de los estudios (264/264)** omitió la medición instrumental de latencia *motion-to-photon* (MTP), y el **93.94%** omitió reportar los FPS efectivos o si se activó reproyección (`ASW`/`AppSW`).
   - Además, **32 estudios adicionales** del estrato de texto completo (24 en el cribado + 8 en lectura fina) no identificaron el modelo comercial de visor. Es un conteo provisorio, pendiente de verificación humana.

2. **El "punto ciego híbrido" creció junto con el uso de visores híbridos:**
   - Los visores híbridos (*standalone*/PC-VR) pasaron de representar el **0.0%** en 2020 al **58.1%** de los pares estudio–visor en 2026 (mientras el PC-VR cableado cayó del **90.0%** al **28.4%**).
   - Sin embargo, la omisión del modo de ejecución/conexión (nativo en el visor vs. USB Link comprimido vs. streaming Wi-Fi) **pasó del 30.0% en 2022 (3/10) al 76.7% en 2026 (33/43)**. En unos 3 de cada 4 papers de 2026 con visores híbridos no se puede saber si el experimento corrió de forma nativa o por streaming inalámbrico.

3. **Visores lanzados 5 a 6 años antes de la publicación, con pocas ópticas *pancake*:**
   - La mediana de antigüedad del visor al momento de publicarse el estudio fue de **5.0 años** (IQR 3.0–6.0), subiendo a **6.0 años en 2026** (solo el **1.4%** usó hardware $\le 2$ años; el **73.0%** usó hardware $\ge 4$ años). En el subconjunto con año de recolección declarado (41 pares), la antigüedad mediana era de 3.0 años al recolectar los datos y de 5.0 al publicar (demora mediana: 2.0 años).
   - Los seis modelos más usados (`Meta Quest 2` 18.9%, `HTC Vive` 11.4%, `HTC Vive Pro Eye` 10.6%, `HTC Vive Pro` 8.7%, `Oculus Rift CV1` 8.3% y `Meta Quest 3` 8.3%) concentraron el **64.6%** de todos los pares estudio–HMD (271 pares sobre 42 modelos).
   - Las ópticas **Fresnel** siguen dominando (**59.8%**, 162/271 pares), frente a solo **12.9% (35/271)** con lentes **pancake** (recién presentes desde 2024; 29.7% en 2026).

4. **Fragmentación psicométrica y discrepancias de puntaje:**
   - El **59.6% de los estudios con SSQ (121/203; 296 filas)** no especificó qué fórmula de puntuación aplicó (`SSQ_unspecified_ambiguous`), impidiendo comparar puntajes sin mezclar escalas incompatibles.
   - La validación automática detectó **2 estudios** con puntajes SSQ doblemente ponderados por encima del techo teórico de Kennedy de `235.62` (`305.51`, `408.40` y `669.05`), **1 estudio** que sumó las subescalas ponderadas (`0–651.84`) en lugar de aplicar la fórmula del total, y **1 estudio** con una frecuencia de refresco que no coincide con la especificación del visor (`90 Hz` en Oculus Rift S). El manejo de abandonos no se reportó en el **57.6%** de las filas (409/710).

5. **La evidencia comparativa directa (*head-to-head*) es mínima:**
   - Dentro de estratos con la misma fórmula, las medias descriptivas ponderadas por $n$ post-exposición fueron: `SSQ` Kennedy (`0–235.62`): **23.00** ($k=49$ brazos); `SSQ` suma cruda (`0–48`): **4.34** ($k=14$); `VRSQ` Kim (`0–100`): **18.36** ($k=22$); `CSQ-VR` (`6–42`): **12.43** ($k=19$). Estas cifras son estrictamente descriptivas (la tarea, la locomoción y la población confunden cualquier comparación entre estudios distintos).
   - Solo **6 de 264 estudios (2.3%)** compararon más de un HMD comercial dentro del mismo trabajo, y solo **2** imprimieron puntajes totales cuantitativos comparables intra-sujeto:
     - **Vona et al. (2025, `S102`, `CSQ-VR 6–42`, $n=31$, tareas en *passthrough* MR):** `Apple Vision Pro` (**9.68 ± 4.26**) < `Meta Quest 3` (**12.68 ± 7.02**) < `Varjo XR-3` (**19.35 ± 8.60**).
     - **Javaheri et al. (2025, `S208`, `VRSQ 0–100`, $n=20$, tareas médicas de precisión):** `HoloLens 2` óptico (*waveguide*, **41.1 ± 9.32**) < `Apple Vision Pro` (*video passthrough*, **66.9 ± 19.8**, $p < .001$).
     - Los visores difieren en varios aspectos a la vez y las tareas son específicas: estos resultados no permiten ordenar visores en general ni atribuir la diferencia a una especificación.

### Barrera de Acceso Abierto por Editorial

El mapa PRISMA completo documentó **1,155 artículos no recuperados** por *paywall* (1,055) o Bronze OA con riesgo WAF (100), concentrados en **IEEE (36.1%, 417)**, **Springer Nature (15.6%, 180)**, **ACM (9.4%, 108)** y **Elsevier (7.7%, 89)**. Los artículos de revista promediaron un `RCI_pct` de **10.00%** ($n=225$), frente a **14.05%** en conferencias ($n=23$) y **16.21%** en *preprints* de arXiv ($n=16$).

### Checklist Mínimo de Reporte de Hardware (10 Puntos para Autores y Revisores)

Propuesta para resolverlo en un solo párrafo de la sección *Métodos*:
1. Modelo exacto de HMD, firmware/OS y runtime XR (`OpenXR`/`SteamVR`).
2. Modo de ejecución/conexión (nativo *standalone*, DisplayPort, USB Link comprimido o streaming Wi-Fi + bitrate).
3. Modalidad visual (VR opaco, *video passthrough* MR u *optical see-through* AR).
4. Frecuencia de refresco configurada (verificada contra modos soportados por el visor).
5. FPS efectivos registrados y estado de reproyección (`ASW`/`AppSW`).
6. Medición y ajuste de IPD por participante.
7. Espaciador/*eye relief*, insertos graduados y FOV de software (separado del cribado de agudeza visual).
8. Correa de fábrica vs. accesorios/sensores montados sobre el visor (EEG, fNIRS, contrapesos).
9. Ecuación exacta y rango teórico de la escala de mareo + momento de medición (`pre`, `in-situ`, `post`, `delta`).
10. Valores numéricos exactos (`Media ± DE` o `Mediana [IQR]`) en texto/tablas (no solo gráficos) + manejo explícito de abandonos por mareo.

---

## 🇬🇧 English Version — Technical Executive Brief

### Why This Audit Matters

Reference systematic reviews on virtual reality (VR) cybersickness synthesized first-generation tethered PC-VR headsets from 2013–2019 (Oculus Rift CV1, HTC Vive—Fresnel lenses, fixed refresh rates). Between **2020 and 2026**, commercial extended reality (XR) hardware shifted toward hybrid standalone/PC-VR devices (`Meta Quest 2`, `Meta Quest 3`, `Pico 4`), pancake optics, selectable 72–120 Hz refresh modes, and color video-passthrough mixed reality (`Apple Vision Pro`, `Varjo XR-4`).

Following **PRISMA-ScR**, we exhaustively audited 100% of the programmatically auditable, WAF-free open-access full-text stratum (Europe PMC JATS XML + arXiv direct PDFs) drawn from **3,021 unique English records** (2020–2026; searched 25 December 2026). After deterministic screening, LLM-assisted extraction, and automated validation (`EXIT=0`, zero rejections), we compiled **264 empirical studies** (**710 arm × instrument × timing rows**; **10,223 analyzed participants** summed across the 226 studies reporting $N$, or 9,987 without confirmed duplicate cohorts). The studies use **42 commercial HMD models**, linked to a 55-device specification catalog that separates claimed from rendered field of view.

**Validation status:** this version has not had a human audit. The random 20% sample (53 studies, `seed=42`) and the agreement script are published openly for independent raters (v1.1).

---

### Five Headline Findings

1. **Sparse Hardware Reporting (`RCI_pct` mean = 10.73%, median = 0.00%):**
   - **55.7% of audited studies (147/264)** scored **`0%`** on the Applicability-Adjusted Technical Reporting Completeness Index (`RCI_pct`), naming the headset without reporting a single reproducible runtime, optical, or ergonomic configuration detail.
   - Reporting showed **no upward trend from 2020 to 2026** (median `0.00%` every year). Instrumental motion-to-photon (MTP) latency was omitted in **100.0% (264/264)**, and effective render FPS or reprojection (`ASW`/`AppSW`) in **93.94%**.
   - A further **32 studies** in the full-text stratum (24 in screening + 8 in fine reading) did not identify a commercial HMD model. This count is provisional, pending human verification.

2. **A Growing "Hybrid Execution Blind Spot":**
   - Hybrid standalone/PC-VR headsets rose from **0.0%** of study–HMD pairs in 2020 to **58.1%** in 2026, while tethered PC-VR dropped from **90.0%** to **28.4%**.
   - Yet failure to report execution/connection mode (native on-device SoC vs. compressed USB Link vs. wireless Wi-Fi streaming) **went from 30.0% in 2022 (3/10) to 76.7% in 2026 (33/43)**, so in about three out of four 2026 hybrid-HMD studies readers cannot tell which display pipeline was used.

3. **Headsets Released 5 to 6 Years Before Publication, With Few Pancake Optics:**
   - Publication-conditioned median HMD age was **5.0 years** (IQR 3.0–6.0), rising to **6.0 years in 2026** (only **1.4%** $\le 2$ years old; **73.0%** $\ge 4$ years old). Among 41 pairs declaring `data_collection_year`, median age was 3.0 years at data collection vs. 5.0 years at publication (2.0-year publication lag).
   - Six headsets (`Meta Quest 2` 18.9%, `HTC Vive` 11.4%, `HTC Vive Pro Eye` 10.6%, `HTC Vive Pro` 8.7%, `Oculus Rift CV1` 8.3%, `Meta Quest 3` 8.3%) accounted for **64.6%** of all 271 study–HMD pairs (across 42 models).
   - **Fresnel optics** still dominated (**59.8%**, 162/271 pairs), whereas **pancake optics** accounted for only **12.9% (35/271)** (first appearing in 2024; reaching 29.7% in 2026).

4. **Psychometric Fragmentation and Scoring Discrepancies:**
   - **59.6% of SSQ studies (121/203; 296 arm rows)** omitted their scoring formula (`SSQ_unspecified_ambiguous`) and were excluded from the quantitative summaries.
   - Automated range checks flagged **2 studies** with double-weighted SSQ scores above Kennedy's `235.62` ceiling (`305.51`, `408.40`, `669.05`), **1 study** summing weighted subscales (`0–651.84`) instead of applying the total-score formula, and **1 study** with a refresh rate that does not match the headset specification (`90 Hz` on Rift S). Dropout handling was unreported in **57.6%** of rows (409/710).

5. **Head-to-Head Multi-HMD Evidence Is Minimal:**
   - Within strata sharing the same formula, $n$-weighted post-exposure descriptive means were: `SSQ` Kennedy (`0–235.62`): **23.00** ($k=49$ arms); `SSQ` raw sum (`0–48`): **4.34** ($k=14$); `VRSQ` Kim (`0–100`): **18.36** ($k=22$); `CSQ-VR` (`6–42`): **12.43** ($k=19$). Cross-study comparisons remain strictly descriptive because task, locomotion, and population differ between studies.
   - Only **6 of 264 studies (2.3%)** tested multiple HMDs within one paper, and only **2** printed direct within-subjects total scores:
     - **Vona et al. (2025, `S102`, `CSQ-VR 6–42`, $n=31$, real-world MR passthrough):** `Apple Vision Pro` (**9.68 ± 4.26**) < `Meta Quest 3` (**12.68 ± 7.02**) < `Varjo XR-3` (**19.35 ± 8.60**).
     - **Javaheri et al. (2025, `S208`, `VRSQ 0–100`, $n=20$, medical precision tasks):** `HoloLens 2` (optical see-through waveguide, **41.1 ± 9.32**) < `Apple Vision Pro` (video passthrough, **66.9 ± 19.8**, $p < .001$).
     - The devices differ in several respects at once and the tasks are specific, so these results neither rank headsets in general nor isolate the effect of any one specification.

### Publisher Paywall Map & Venue Gap

Full PRISMA tracking logged **1,155 paywall/Bronze OA unretrievable papers** led by **IEEE (36.1%, 417)**, **Springer Nature (15.6%, 180)**, **ACM (9.4%, 108)**, and **Elsevier (7.7%, 89)**. Journal papers averaged **10.00%** `RCI_pct` ($n=225$) vs. **14.05%** in conferences ($n=23$) and **16.21%** in arXiv preprints ($n=16$).

---

## Open Datasets, Licenses & Citation / Descarga de Datos y Citación

| File / Archivo | Scope / Alcance | License / Licencia |
| :--- | :--- | :--- |
| `data/hmd_specs_2020_2026.csv` | 55 commercial HMDs (claimed vs. rendered FOV; rendered values for 25/55, optical-bench FOV `NR`) | **CC BY-SA 4.0** |
| `data/studies_audit.csv` | 264 unique studies (PRISMA, `RCI_pct`, `kin_cluster_id`, verbatim evidence) | **CC BY 4.0** |
| `data/study_arms_outcomes.csv` | 710 arm × instrument × timing rows (separated formulas, timings, `M±SD` vs `Med[IQR]`) | **CC BY 4.0** |
| `results/tables/head_to_head_multi_hmd.csv` | All 6 intra-paper multi-HMD studies | **CC BY 4.0** |
| `scripts/*.py` | API fetch, screening, validation, analysis & plotting pipeline | **MIT** |

### Citation (APA 7th / BibTeX)

> Tommasi, D. (2026). *Hardware Reporting Opacity, Optical Lag, and Psychometric Fragmentation in Open-Access Head-Mounted Display Cybersickness Research (2020–2026): A PRISMA-ScR Scoping Review and Open Evidence Matrix*. VR.AR Open XR Research Initiative. https://github.com/DanoTom/vr-ar-hmd-cybersickness-audit (Zenodo Archive: https://doi.org/10.5281/zenodo.25668765)

```bibtex
@misc{tommasi2026hmd_cybersickness_matrix,
  author       = {Tommasi, Daniel},
  title        = {Hardware Reporting Opacity, Optical Lag, and Psychometric Fragmentation in Open-Access Head-Mounted Display Cybersickness Research (2020--2026): A PRISMA-ScR Scoping Review and Open Evidence Matrix},
  year         = {2026},
  publisher    = {VR.AR Open XR Research Initiative / Zenodo},
  doi          = {10.5281/zenodo.25668765},
  url          = {https://github.com/DanoTom/vr-ar-hmd-cybersickness-audit},
  note         = {Version 1.0}
}
```
