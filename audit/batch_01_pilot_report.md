# Informe de Piloto de Extracción — Etapa 3D (`batch_01.json`)

**Fecha:** 2026-12-26  
**Alcance:** Enriquecimiento determinista de los 17 lotes (`332` estudios) + piloto de extracción manual rigurosa y validación automática sobre `data/batches/batch_01.json` (`S001`–`S020`, 20 estudios).  
**Prompt congelado:** `prompts/extract_study_v1.md` (`prompt_hash`: `32c0004e8e2ab75cb709ff96040f837d1811a3847d3d67c83fb2b5cf7dcf8185`).  
**Salidas generadas:**
- Script de enriquecimiento: `scripts/03b_enrich_batches.py`
- Extracción piloto: `data/extracted/batch_01_extracted.json`
- Reporte de validación: `audit/batch_01_validation_report.json`
- Tablas piloto compiladas: `data/extracted/studies_audit.csv` y `data/extracted/study_arms_outcomes.csv`

---

## 1. Enriquecimiento determinista de metadatos (Paso 1)

`scripts/03b_enrich_batches.py` cruzó los 17 archivos `data/batches/batch_01.json`–`batch_17.json` (`332` estudios) contra `data/raw/candidates_dedup.csv` usando `candidate_id` (derivado del prefijo de `source_file`, ej. `C1592_PMC11182690.xml -> C1592`):

| Campo completado | Origen en catálogo | Completados | `NR` restantes |
| :--- | :--- | ---: | ---: |
| `source_db` | `primary_source_db` | 332 / 332 | **0** |
| `venue_type` | `venue_type` | 332 / 332 | **0** |
| `fulltext_url` | `best_fulltext_url` | 332 / 332 | **0** |

- **Distribución `source_db`:** `openalex`: 310 · `europe_pmc`: 19 · `arxiv`: 3.
- **Distribución `venue_type`:** `journal`: 271 · `conference`: 34 · `preprint_repo`: 27.

---

## 2. Elegibilidad tras lectura fina de `batch_01.json` (20 estudios)

| Categoría tras lectura fina | Cantidad | % | Estudios (`study_id`) |
| :--- | ---: | ---: | :--- |
| **Elegibles y compilados limpiamente** | **13** | 65% | `S001`, `S002`, `S006`, `S007`, `S010`, `S011`, `S012`, `S013`, `S015`, `S016`, `S018`, `S019`, `S020` |
| **Elegibles pero rechazados solo por HMD ausente en Dataset A** | **2** | 10% | `S004` (`PICO G2 4K`), `S014` (`PICO G3`) |
| **Elegibles en texto completo pero bloqueados por recorte a 10 KB** | **2** | 10% | `S003` (`Meta Quest 2` truncado), `S009` (`Meta Quest Pro`/`3` + `CSQ-VR` truncados) |
| **Excluidos genuinos tras lectura fina** | **3** | 15% | `S005` (HMDs sin estratificar y VRSQ binarizada), `S008` (protocolo/WIP sin datos empíricos), `S017` (cuestionario ad-hoc `Q1–Q8`) |
| **Total `batch_01`** | **20** | **100%** | `S001`–`S020` |

> **Lectura clave:** Sobre los 20 candidatos de `batch_01`, **17/20 (85%)** son estudios empíricos genuinamente elegibles en su texto completo y **3/20 (15%)** son exclusiones metodológicas legítimas. Sin embargo, solo **13/17 (76.5%)** de los elegibles lograron compilar sin bloqueos con el pipeline congelado actual debido a **2 brechas operativas concretas**: el recorte a 10 KB (`S003`, `S009`) y dos visores comerciales faltantes en Dataset A (`S004`, `S014`).

### Detalle estudio por estudio (`S001`–`S020`)

| `study_id` | DOI / arXiv | Estado validador | HMD(s) (`hmd_id`) | Instrumentos (filas) | `rci_pct` | Notas / Alertas |
| :--- | :--- | :--- | :--- | :--- | ---: | :--- |
| `S001` | `10.1002/anr3.12305` | **compiled** | Pico Neo-3 Pro (`pico_neo_3`) | SSQ (2) | 0.0% | `SSQ_AMBIGUOUS` (2); 2 brazos VR (`VR-F2F` n=10, `VR-Remote` n=11), Q1/Q3 -> IQR por script |
| `S002` | `10.1002/ase.70087` | **compiled** | Meta Quest 3 (`meta_quest_3`) | SSQ (1) | 14.29% | `NO_SCORE`, `SSQ_AMBIGUOUS`; solo 4 categorías `/3` y conteos cualitativos; `rep_display_mode_vr_mr=1` |
| `S003` | `10.1002/ase.70145` | *excluded (10 KB)* | *(fulltext: Meta Quest 2)* | *(fulltext: SSQ)* | — | **Truncamiento 10 KB:** `Meta Quest 2` quedó fuera del snippet; SSQ solo categórico (`<10` en 89%, máx. 23) + Fig. S2 |
| `S004` | `10.1002/msc.70251` | **rejected** | Oculus Go (`oculus_go`), PICO G2 4K (`NR`) | VRSQ (2) | — | **`HMD_NOT_IN_DATASET_A`** (`PICO G2 4K`); `NO_SCORE` (datos en Apéndice S3); VRSQ adaptado de **10 ítems** |
| `S005` | `10.1007/978-3-030-89394-1_9` | *excluded (método)* | Oculus Rift + HTC Vive *(sin separar)* | VRSQ *(binarizada)* | — | Mezcla 2 HMDs sin asignar por juego/brazo; solo etiqueta binaria ML (`7/15` en juego de carreras) |
| `S006` | `10.1007/978-3-030-90739-6_1` | **compiled** | Oculus Rift S (`oculus_rift_s`) | SSQ (1) | 0.0% | 0 warnings; 3 abandonos por mareo excluidos; declara reutilizar datos de `[2,32]` (**alerta `kin_cluster`**) |
| `S007` | `10.1007/978-3-031-42286-7_31` | **compiled** | HTC Vive Pro Eye (`htc_vive_pro_eye`) | SSQ (3) | 0.0% | `NO_SCORE` (3), `SSQ_AMBIGUOUS` (3); solo imprime 3 subescalas SSQ (sin total); `N` truncado del snippet |
| `S008` | `10.1007/978-3-031-94940-1_17` | *excluded (método)* | Oculus Quest 2 | VRSQ/SSQ *(esperados)* | — | Trabajo en curso (*"Expected Results"* únicamente); sin puntajes empíricos |
| `S009` | `10.1007/978-3-031-97769-5_3` | *excluded (10 KB)* | *(fulltext: Quest Pro / Quest 3)* | *(fulltext: CSQ-VR)* | — | **Truncamiento 10 KB:** UEQ-S/NASA-TLX/IPQ/SAM consumieron el presupuesto; eliminó HMDs y resultados `CSQ-VR` |
| `S010` | `10.1007/s00221-021-06303-5` | **compiled** | Vive Cosmos (`htc_vive_cosmos`) | SSQ (6), FMS (3) | 20.0% | 0 warnings; patrón oro (3 brazos, pre/post SSQ Kennedy + FMS pico, `rep_ipd_handling=1`) |
| `S011` | `10.1007/s00221-022-06454-z` | **compiled** | HTC Vive Cosmos (`htc_vive_cosmos`) | SSQ (4), FMS (2) | 20.0% | `SSQ_AMBIGUOUS` (4); `rep_ipd_handling=1`; orden invertido de columnas Tabla 1 vs. Tabla 2 verificado |
| `S012` | `10.1007/s00221-023-06760-0` | **compiled** | HTC Vive (`htc_vive`) | SSQ (12) | 0.0% | `SSQ_AMBIGUOUS` (12), `REP_ZERO_OUTSIDE_SNIPPET` (1 mención FOV en intro, benigna); 6 brazos × pre/post |
| `S013` | `10.1007/s00221-025-07020-z` | **compiled** | HTC Vive (`htc_vive`) | MISC (1), MSAQ (1) | 0.0% | 0 warnings; brazo VR separado del brazo auto real; MSAQ solo en Fig. 5 (`figure_only_unextractable`) |
| `S014` | `10.1007/s00520-026-11166-z` | **rejected** | PICO G3 (`NR`) | SSQ (1) | — | **`HMD_NOT_IN_DATASET_A`** (`PICO G3`); `SSQ_AMBIGUOUS`; mediana 1 (IQR 1–4) sobre 161 sesiones |
| `S015` | `10.1007/s10055-021-00507-4` | **compiled** | Oculus Rift CV1 (`oculus_rift_cv1`) | SSQ (1) | 0.0% | `SSQ_AMBIGUOUS`, **`REP_ZERO_OUTSIDE_SNIPPET` real** (`75 FPS` y `seated` truncados del snippet); SSQ solo Fig. 7 |
| `S016` | `10.1007/s10055-022-00636-4` | **compiled** | Oculus Rift (`oculus_rift_cv1`) | VRSQ (2), MSAQ (2), FMS (1) | 0.0% | 0 warnings; **VRSQ reportado como media por ítem 0–3** (`0.22`, `0.52`); FMS solo en Fig. 4 |
| `S017` | `10.1007/s10055-022-00687-7` | *excluded (método)* | HTC Vive | *Ninguna válida* | — | Solo cuestionario propio `Q1–Q8` (0–1); SSQ citado únicamente en antecedentes |
| `S018` | `10.1007/s10055-022-00688-6` | **compiled** | Vive VR headset (`htc_vive`) | SSQ (1) | 0.0% | `SSQ_AMBIGUOUS`; mediana `14.96` corresponde **solo al subgrupo sintomático SS(+)** (`n=10/28`); post-hoc de Chao 2022 |
| `S019` | `10.1007/s10055-022-00721-8` | **compiled** | Meta Quest (Oculus Quest) (`oculus_quest`) | SSQ (3) | 0.0% | 0 warnings; Tabla 3 completa con pre, post y delta Kennedy ponderado (`n=14`) |
| `S020` | `10.1007/s10055-022-00732-5` | **compiled** | Oculus Rift CV1 (`oculus_rift_cv1`) | FMS (3) | 25.0% | 0 warnings; `rep_ipd_handling=1` (IPD fijo en 62 mm); 3 niveles de lag con media impresa (`1.09`, `2.14`, `4.33`) |

- **`RCI_pct` preliminar (13 estudios compilados):** media **6.10%**, mediana **0.0%**, rango **0.0%–25.0%** (solo 4/13 estudios reportan al menos 1 indicador aplicable: `S002` `14.29%`, `S010` `20.0%`, `S011` `20.0%`, `S020` `25.0%`).

---

## 3. Resultado de la validación automática (`scripts/04_validate_extraction.py`)

Comando ejecutado:
```bash
python3 scripts/04_validate_extraction.py \
  --extractions data/extracted \
  --out data/extracted \
  --report audit/batch_01_validation_report.json
```

Salida exacta:
```text
Compilados: 13 estudios, 49 filas de brazo · rechazados: 2 · en cuarentena: 0 filas · pendientes: 317
  error:HMD_NOT_IN_DATASET_A: 2
  warning:NO_SCORE: 6
  warning:REP_ZERO_OUTSIDE_SNIPPET: 3
  warning:SSQ_AMBIGUOUS: 25
EXIT=1
```

### Auditoría de integridad del esquema y barreras anti-alucinación
- **Errores de JSON Schema (`SCHEMA` y `ROW_SCHEMA`):** **0** (100% conforme a `prompts/extraction_schema.json`).
- **Errores de citas literales (`QUOTE_NOT_FOUND`, `MODEL_NOT_IN_QUOTE`):** **0**.
- **Errores de verificación numérica (`SCORE_NOT_IN_QUOTE`, `SCORE_FROM_FIGURE`, `SD_AND_SE`, `Q3_BELOW_Q1`):** **0**.
- **Errores de consistencia `rep_*` vs. brazos (`REP_WITHOUT_QUOTE`, `QUOTE_WITHOUT_REP`, `ARM_VS_REP`):** **0**.
- **Cuarentena matemática MR-04 (`MR04_OUT_OF_BOUNDS`):** **0 filas**.
- **Únicos 2 rechazos (`EXIT=1`):** `error:HMD_NOT_IN_DATASET_A` en `S004` (`PICO G2 4K -> NR`) y `S014` (`PICO G3 -> NR`).

---

## 4. Alertas críticas detectadas antes de escalar a los 16 lotes restantes

### 4.1 Recorte a 10 KB del snippet (`scripts/03_prepare_batches.py`) — Impacto en 5/20 estudios (25%)
Una inspección diagnóstica de solo lectura sobre los textos completos de los casos límite reveló 5 impactos directos del presupuesto de 10 KB:
1. **Bloqueo total de extracción (2/20 = 10%):**
   - `S003` (`C0026_PMC12748052.xml`): el texto completo declara `"Meta Quest 2 (Meta; Cambridge, MA, USA)"`, pero quedó truncado fuera del snippet de 9,575 bytes.
   - `S009` (`C0913_2509.07740.pdf`): tablas/resultados extensos de `UEQ-S`, `NASA-TLX`, `IPQ` y `SAM` agotaron los 9,144 bytes, dejando fuera tanto los visores (`Meta Quest Pro` / `Meta Quest 3`) como la subsección de resultados `CSQ-VR`.
2. **Pérdida real de hardware/reporting capturada por `REP_ZERO_OUTSIDE_SNIPPET` (1/20 = 5%):**
   - `S015` (`C2272_PMC8132277.xml`): el validador disparó `warning:REP_ZERO_OUTSIDE_SNIPPET` (`rep_render_fps_or_reprojection: 4 menciones fuera del extracto`). La verificación de solo lectura confirmó que el recorte eliminó el primer párrafo de la subsección `Oculus rift group`, que sí declaraba postura sentada y renderizado efectivo: *"The subjects were sitting in the same chair model as the PC group... The headset was connected to a laptop able of sustaining a high 75 FPS HMD’s native frame rate."* (Nota adicional: declarar `75 FPS` en un Oculus Rift CV1 —cuyo panel nativo es de 90 Hz— constituye un hallazgo de auditoría en sí mismo).
   - En contraste, `REP_ZERO_OUTSIDE_SNIPPET` en `S012` (`rep_optics_eye_relief_fov: 1 mención`) resultó ser una cita bibliográfica benigna en la introducción (*Fernandes & Feiner 2016*).
3. **Pérdida parcial de metadatos/metodología (2/20 = 10%):**
   - `S007`: tamaño muestral `N` y demografía truncados fuera del snippet PDF.
   - `S011`: el párrafo de Métodos con la definición del rango `0–20` de `FMS` quedó fuera del snippet (aunque los valores en Tabla 2 y el instrumento `FMS` son consistentes con `FMS_0_20`).

**Recomendación pre-escala:** En `03_prepare_batches.py`, aumentar el presupuesto de snippet (p. ej. a 20–24 KB), garantizar la retención prioritaria de todo párrafo que mencione un HMD comercial o una escala objetivo (`SSQ`/`VRSQ`/`FMS`/`CSQ-VR`/`MISC`/`MSAQ`) antes de incluir tablas de otros instrumentos (`NASA-TLX`, `UEQ-S`, `IPQ`, `SAM`, `IMI`, `GEQ`, `Mini-CEX`) y recortar secciones `## [OTHER]` (introducción/discusión).

### 4.2 Brecha en Dataset A (`hmd_specs_2020_2026.csv`) y contradicción con `04_validate_extraction.py`
- `prompts/extract_study_v1.md` (línea 60) y `prompts/extraction_schema.json` (línea 349) instruyen devolver `hmd_id: "NR"` cuando el modelo comercial no existe en `hmd_specs_2020_2026.csv`.
- Sin embargo, `scripts/04_validate_extraction.py` (líneas 116–118) rechaza todo el estudio con `error:HMD_NOT_IN_DATASET_A` cuando `hmd_id == "NR"`.
- En solo 20 estudios aparecieron **2 modelos comerciales reales ausentes** en Dataset A: **`PICO G2 4K`** (`S004`) y **`PICO G3`** (`S014`).

**Recomendación pre-escala:** (1) Auditar la lista de modelos frecuentes en los 332 textos completos y ampliar `data/hmd_specs_2020_2026.csv` con modelos comerciales reales presentes en el corpus (como `pico_g2_4k` y `pico_g3`); y (2) decidir si `hmd_id == "NR"` debe seguir siendo error bloqueante (forzando incorporación previa al Dataset A — recomendable para mantener integridad referencial en RQ1/RQ2) o si se permite con advertencia.

### 4.3 Alertas psicométricas y de modelado de datos
1. **VRSQ promediado por ítem (0–3) sin enum dedicado (`S016`):** `S016` publica `VRSQ: Total` en escala 0–3 (`0.22 ± 0.39` pre; `0.52 ± 0.50` post). El schema solo contempla `VRSQ_kim_0_100` y `VRSQ_raw_0_27`, forzando `other_documented`. Conviene evaluar agregar `VRSQ_item_mean_0_3` y `VRSQ_unspecified_ambiguous` en una futura v2 si se repite en más lotes.
2. **VRSQ modificado de 10 ítems (`S004`):** declara *"The VRSQ uses 10 items"* (traducción al neerlandés), en vez de los 9 ítems originales de Kim et al. (2018), y envía los datos cuantitativos a un suplemento externo no incluido en el XML principal.
3. **Alta prevalencia de `SSQ_AMBIGUOUS` (25/49 filas compiladas; 7/13 estudios compilados + `S014`):** la mayoría de los artículos cita a Kennedy et al. (1993) al presentar el instrumento sin especificar si el puntaje total publicado usa los pesos oficiales ($\times 3.74$), suma cruda (0–48) o promedio por ítem (0–3). La regla conservadora del protocolo funcionó según lo previsto, dirigiendo estos casos a `human_audit_sample = targeted_outlier`.
4. **Reporte condicionado solo al subgrupo sintomático (`S018`):** la mediana `14.96 (IQR 7.48–14.96)` corresponde únicamente a los `n = 10` participantes `SS(+)` (los otros 18 tuvieron puntaje 0). Sin una etiqueta explícita o nota de análisis en RQ3, ese brazo sobreestimaría el mareo típico de la cohorte completa (`N = 28`).
5. **Solo subescalas (`S007`, `S002`) o solo gráficos (`S013` MSAQ, `S015` SSQ, `S016` FMS):** confirma que `NO_SCORE` y `figure_only_unextractable` son frecuentes en la literatura real y justifican separar RQ2 (auditoría de reporte a nivel estudio) de RQ3 (síntesis de puntajes comparables).
6. **Inversión de columnas entre tablas (`S011`):** Tabla 1 presenta `Neutral | Positive`, mientras Tabla 2 invierte a `Positive | Neutral` (verificado aritméticamente contra la columna `Total`: $(33 \times 67.09 + 35 \times 81.32) / 68 = 74.42$). Recordatorio crítico para prompts LLM automatizados.
7. **Estudios emparentados (`kin_cluster_id`):** `S006` declara explícitamente reutilización del mismo experimento que dos publicaciones previas (`[2,32]`) y `S018` es un análisis post-hoc de `Chao et al. 2022`. Conviene vigilar si esas publicaciones hermanas aparecen en `batch_02`–`batch_17`.
8. **Recolección multi-año (`S014`):** reclutamiento de noviembre 2024 a julio 2025; `data_collection_year` solo admite entero único o `"NR"` (se registró `"NR"` por ausencia de regla de desempate inicio vs. fin).
9. **Detalle menor de limpieza en `04_validate_extraction.py`:** en `S012` y `S015`, cuando el validador convierte un indicador declarado como `1` a `"NA"` por inaplicabilidad del HMD (`htc_vive` no es híbrido; `oculus_rift_cv1` no tiene passthrough), la cita correspondiente permanece en `quote_reporting_evidence`. No afecta el cálculo de `rci_pct`, pero conviene podar esas claves al asignar `"NA"`.

---

## 5. Ejemplos completos de 2 estudios extraídos (inspección visual)

### Ejemplo 1: `S010` — Estudio multi-brazo y multi-instrumento (`SSQ` + `FMS`, `RCI_pct = 20.0%`, 0 alertas)
*Título:* Chewing gum reduces visually induced motion sickness (`10.1007/s00221-021-06303-5`, 2022, `jats_xml`).

#### Fila compilada en `data/extracted/studies_audit.csv`
| Campo | Valor |
| :--- | :--- |
| `study_id` / `doi` / `source_db` | `S010` · `10.1007/s00221-021-06303-5` · `openalex` |
| `publication_year` / `data_collection_year` / `venue_type` / `peer_reviewed` | `2022` · `NR` · `journal` · `true` |
| `n_total_enrolled` / `n_total_analyzed` / `n_total_dropouts` | `77` · `77` · `NR` |
| `mean_age` / `female_pct` | `34.01` · `NR` *(Tabla 1 solo da conteos `43 f, 34 m`)* |
| `design_type` / `experimental_intent` / `participant_vision_screened` | `between_subjects` · `mitigation_intervention` · `true` |
| `rep_execution_mode` / `rep_display_mode_vr_mr` / `rep_refresh_configured` | `NA` · `0` · `NA` *(asignados por script vía `htc_vive_cosmos`)* |
| `rep_render_fps_or_reprojection` / `rep_ipd_handling` / `rep_optics_eye_relief_fov` / `rep_ergonomics_accessories_weight` | `0` · **`1`** · `0` · `0` |
| `rep_mtp_latency_measured` / **`rci_pct`** | `false` · **`20.0`** *(1 de 5 indicadores aplicables)* |
| `quote_reporting_evidence` | `{"rep_ipd_handling": "Right at the beginning, they were told that they could adjust the IPD using the wheel on the side of the VR-HMD if the image was not sharp."}` |
| `human_audit_sample` / `human_audit_status` | `not_sampled` · `not_sampled` |

#### Filas compiladas en `data/extracted/study_arms_outcomes.csv` (9 filas: 3 brazos × 3 métricas)
| `arm_id` | `cohort` | `n` | `hmd_id` | `locomotion_type` | `mitigation_active` | `exposure_min` | `instrument` | `scale_formula_enum` | `score_timing` | `score_mean` | `score_sd` | `source` |
| :--- | :--- | ---: | :--- | :--- | :--- | ---: | :--- | :--- | :--- | ---: | ---: | :--- |
| `A1` | `C1` | 27 | `htc_vive_cosmos` | `passive_optic_flow_coaster_360` | `false` | 15 | `SSQ` | `SSQ_kennedy_weighted_0_235.62` | `pre_baseline` | 10.80 | 9.86 | `table` |
| `A1` | `C1` | 27 | `htc_vive_cosmos` | `passive_optic_flow_coaster_360` | `false` | 15 | `SSQ` | `SSQ_kennedy_weighted_0_235.62` | `post_absolute` | 31.31 | 27.93 | `table` |
| `A1` | `C1` | 27 | `htc_vive_cosmos` | `passive_optic_flow_coaster_360` | `false` | 15 | `FMS` | `FMS_0_20` | `in_situ_peak` | 4.56 | 3.52 | `table` |
| `A2` | `C2` | 27 | `htc_vive_cosmos` | `passive_optic_flow_coaster_360` | `true` | 15 | `SSQ` | `SSQ_kennedy_weighted_0_235.62` | `pre_baseline` | 12.33 | 10.87 | `table` |
| `A2` | `C2` | 27 | `htc_vive_cosmos` | `passive_optic_flow_coaster_360` | `true` | 15 | `SSQ` | `SSQ_kennedy_weighted_0_235.62` | `post_absolute` | 22.02 | 19.08 | `table` |
| `A2` | `C2` | 27 | `htc_vive_cosmos` | `passive_optic_flow_coaster_360` | `true` | 15 | `FMS` | `FMS_0_20` | `in_situ_peak` | 2.44 | 2.67 | `table` |
| `A3` | `C3` | 23 | `htc_vive_cosmos` | `passive_optic_flow_coaster_360` | `true` | 15 | `SSQ` | `SSQ_kennedy_weighted_0_235.62` | `pre_baseline` | 10.57 | 9.48 | `table` |
| `A3` | `C3` | 23 | `htc_vive_cosmos` | `passive_optic_flow_coaster_360` | `true` | 15 | `SSQ` | `SSQ_kennedy_weighted_0_235.62` | `post_absolute` | 17.89 | 17.28 | `table` |
| `A3` | `C3` | 23 | `htc_vive_cosmos` | `passive_optic_flow_coaster_360` | `true` | 15 | `FMS` | `FMS_0_20` | `in_situ_peak` | 2.57 | 3.30 | `table` |

- `quote_hardware` literal verificada: `"As VR-HMD, we used the Vive Cosmos (HTC, Taoyuan), which offers a resolution of 1440 × 1700 pixels per eye with a 90 Hz refresh-rate, a diagonal field of view of 110° (HTC, n.d.), and a mechanism for adjusting the interpupillary distance (IPD)."`
- `quote_outcome` literal (FMS): `"Peak FMS |  | 4.56 (3.52) | 2.44 (2.67) | 2.57 (3.30) | 3.22 (3.29)"`

---

### Ejemplo 2: `S019` — Estudio `pre`/`post`/`delta` en HMD híbrido (`oculus_quest`, `RCI_pct = 0.0%`, 0 alertas)
*Título:* A social VR-based collaborative exergame for rehabilitation: codesign, development and user study (`10.1007/s10055-022-00721-8`, 2022, `jats_xml`).

#### Fila compilada en `data/extracted/studies_audit.csv`
| Campo | Valor |
| :--- | :--- |
| `study_id` / `doi` / `source_db` | `S019` · `10.1007/s10055-022-00721-8` · `openalex` |
| `publication_year` / `data_collection_year` / `venue_type` / `peer_reviewed` | `2022` · `NR` · `journal` · `true` |
| `n_total_enrolled` / `n_total_analyzed` / `n_total_dropouts` | `14` · `14` · `NR` |
| `mean_age` / `female_pct` | `77.57` · `NR` *(solo conteos `female = 7, male = 7`)* |
| `design_type` / `experimental_intent` / `participant_vision_screened` | `mixed_factorial` · `application_evaluation` · `false` |
| `rep_execution_mode` / `rep_display_mode_vr_mr` / `rep_refresh_configured` | `0` · `0` · `NA` *(`oculus_quest` es híbrido, con passthrough gris y 72 Hz fijos)* |
| `rep_render_fps_or_reprojection` / `rep_ipd_handling` / `rep_optics_eye_relief_fov` / `rep_ergonomics_accessories_weight` | `0` · `0` · `0` · `0` *(50 fps es actualización del script de tracking de manos, no render del visor)* |
| `rep_mtp_latency_measured` / **`rci_pct`** | `false` · **`0.0`** *(0 de 6 indicadores aplicables)* |
| `quote_reporting_evidence` | `{}` |
| `human_audit_sample` / `human_audit_status` | `not_sampled` · `not_sampled` |

#### Filas compiladas en `data/extracted/study_arms_outcomes.csv` (3 filas: `pre_baseline`, `post_absolute`, `delta_post_minus_pre`)
| `arm_id` | `cohort` | `n` | `hmd_model_reported` | `hmd_id` | `instrument` | `scale_formula_enum` | `score_timing` | `score_mean` | `score_sd` | `sd_converted_from_se` | `score_source_location` |
| :--- | :--- | ---: | :--- | :--- | :--- | :--- | :--- | ---: | ---: | :--- | :--- |
| `A1` | `C1` | 14 | `Meta Quest (formerly Oculus Quest)` | `oculus_quest` | `SSQ` | `SSQ_kennedy_weighted_0_235.62` | `pre_baseline` | 9.08 | 11.19 | `false` | `table` |
| `A1` | `C1` | 14 | `Meta Quest (formerly Oculus Quest)` | `oculus_quest` | `SSQ` | `SSQ_kennedy_weighted_0_235.62` | `post_absolute` | 14.43 | 11.29 | `false` | `table` |
| `A1` | `C1` | 14 | `Meta Quest (formerly Oculus Quest)` | `oculus_quest` | `SSQ` | `SSQ_kennedy_weighted_0_235.62` | `delta_post_minus_pre` | 5.34 | 6.74 | `false` | `table` |

- `quote_hardware` literal verificada: `"Currently, the game supports a VR headset named Meta Quest (formerly Oculus Quest) (Oculus 2021)."`
- `quote_outcome` literal verificada: `"TS | 9.08 ± 11.19 | 14.43 ± 11.29 | 5.34 ± 6.74"`

---

## 6. Actualización post-corrección pre-escala (Dataset A 54 modelos · 24 KB · poda de citas `NA`)

Tras implementar las 4 correcciones pre-escala:
1. **Dataset A ampliado (`42 → 54` modelos)** en `data/hmd_specs_provenance.csv` y `data/hmd_specs_2020_2026.csv` (+12 visores comerciales auditados en los 332 textos completos: `epson_moverio_bt200`, `htc_vive_flow`, `htc_vive_focus_plus`, `lenovo_mirage_solo`, `oculus_rift_dk2`, `pico_g2`, `pico_g2_4k`, `pico_g3`, `pico_neo_1`, `pimax_8k`, `samsung_odyssey`, `sensics_zsight`; manteniendo `HMD_NOT_IN_DATASET_A` como error bloqueante y dejando fuera `Samsung Gear VR` por ser carcasa dependiente de smartphone según `PROTOCOL.md`).
2. **Lotes regenerados a 24 KB con priorización de 8 niveles** (`scripts/03_prepare_batches.py` + `scripts/03b_enrich_batches.py`): `332/332` estudios en `17` lotes, `0` sin texto, mediana `22,984 B`, máximo `23,797 B`, `0` metadatos `NR`.
3. **Poda automática de citas `NA`** en `scripts/04_validate_extraction.py` (verificada en `S004`, `S012` y `S015`, más test unitario en `tests/test_pipeline.py`).
4. **Re-extracción de los 5 afectados (`S003`, `S004`, `S009`, `S014`, `S015`)** + ajuste de 1 fila en `S016` (`A1/FMS/in_situ_final`) cuya frase previa de Fig. 4 fue reemplazada en el nuevo extracto de 24 KB por la **Tabla 3** completa (`FMS: minute 10* = 8.01 ± 7.15`, pasando de `figure_only_unextractable` a `table`).

### Resultado final de validación (`scripts/04_validate_extraction.py`)
```text
Compilados: 17 estudios, 54 filas de brazo · rechazados: 0 · en cuarentena: 0 filas · pendientes: 315
  warning:NO_SCORE: 7
  warning:REP_ZERO_OUTSIDE_SNIPPET: 3
  warning:SSQ_AMBIGUOUS: 25
EXIT=0
```

- **Recuperación efectiva:** **17/17 (100%)** de los estudios empíricos elegibles de `batch_01` compilados con **0 rechazados**, **0 en cuarentena** y solo **3 exclusiones metodológicas genuinas** (`S005`, `S008`, `S017`).
- **Resumen de los 5 reparados:**
  - `S003`: recuperado (`meta_quest_2`, `N = 140`, `SSQ_raw_sum_0_48`, `exposure_min = 6`, `stationary_no_vection`, `rci_pct = 0.0%`).
  - `S004`: compilado (`oculus_go` + `pico_g2_4k`, `A1 n_arm_dropouts = 2 / measured_at_termination`, cita `rep_execution_mode` podada al convertirse en `NA`, `rci_pct = 0.0%`).
  - `S009`: recuperado (`meta_quest_pro`, brazo VR-VT Etteln `n = 16`, `CSQ_VR_6_42`, `M = 15.50`, `SD = 7.82`, `locomotion_type = mixed`, `rci_pct = 0.0%`, 0 alertas; AR-VT solo usó smartphones).
  - `S014`: compilado (`pico_g3`, `SSQ` mediana `1`, IQR `1–4` sobre 161 sesiones, `rci_pct = 0.0%`).
  - `S015`: enriquecido y depurado (`data_collection_year = 2018`, `posture = seated`, `rep_render_fps_or_reprojection = 1` con cita literal `"75 FPS HMD’s native frame rate"`, cita `rep_display_mode_vr_mr` podada por `NA`, **`rci_pct` sube de `0.0%` a `25.0%`** y desaparece su `REP_ZERO_OUTSIDE_SNIPPET` real).
- **`RCI_pct` actualizado (`N = 17` compilados):** media **6.13%**, mediana **0.00%**, rango **0.00%–25.00%** (5/17 reportan ≥1 indicador aplicable: `S002` `14.29%`, `S010` `20.0%`, `S011` `20.0%`, `S015` `25.0%`, `S020` `25.0%`).
- Los 3 `warning:REP_ZERO_OUTSIDE_SNIPPET` restantes (`S015`: 1 mención de FOV en Conclusión; `S016`: 2 de framerate y 6 de FOV en Introducción/Implicaciones) fueron auditados y corresponden únicamente a bibliografía/contexto general, sin pérdida de reporte experimental.

