# Protocolo de Investigación: Auditoría de Reporte de Hardware y Matriz Abierta de Evidencia sobre Cybersickness en HMDs Comerciales (2020–2026)

**Versión:** 1.1 (Enmienda operativa post-piloto Etapa 3A — congelado pre-extracción)  
**Fecha:** 25 de diciembre de 2026  
**Autor:** Daniel Tommasi (VR.AR Open XR Research Initiative)  
**Repositorio:** https://github.com/DanoTom/vr-ar-hmd-cybersickness-audit  
**Estándar metodológico:** PRISMA-ScR (*Preferred Reporting Items for Systematic Reviews and Meta-Analyses Extension for Scoping Reviews*)  
**Licencias previstas:** CC BY 4.0 (datasets y manuscrito) · MIT (scripts de recolección, verificación y análisis)

## 1. Justificación y Vacío Científico

Las revisiones sistemáticas de referencia sobre *cybersickness* en visores de realidad virtual (*Head-Mounted Displays*, HMDs) cubrieron principalmente hardware de generación anterior (2013–2019, como Oculus Rift y HTC Vive), previo a la masificación de los visores *standalone*, las ópticas *pancake*, las frecuencias de refresco configurables (72–120 Hz) y el *passthrough* a color para realidad mixta.

Revisiones más recientes señalan que persiste la falta de consenso empírico por control insuficiente de variables confusoras técnicas y ergonómicas (peso, distribución de masa, óptica, modo de conexión y latencia), mientras que las bases abiertas de parámetros ópticos de HMDs (como `HMD-FOV`) dejaron de actualizarse hace varios años.

No existe actualmente una matriz abierta, normalizada, verificable y legible por máquina que vincule los estudios empíricos de *cybersickness* publicados entre 2020 y 2026 con una tabla metrológicamente consistente de especificaciones de HMDs modernos, ni una auditoría sistemática ajustada por aplicabilidad sobre qué tan completo es el reporte técnico de hardware en la literatura reciente.

## 2. Preguntas de Investigación

- **RQ1 (Distribución y rezago de hardware):** ¿Qué modelos y arquitecturas de HMDs comerciales concentran los estudios empíricos *open-access* de *cybersickness* publicados entre 2020 y 2026 (unidad primaria: par único estudio–HMD), y cuál es la antigüedad del hardware condicionada a cada año de publicación?
- **RQ2 (Auditoría de completitud de reporte documental):** ¿Cuál es el Índice de Completitud de Reporte Técnico Ajustado por Aplicabilidad (`RCI_pct`, unidad exclusiva: estudio único) respecto a los parámetros críticos de reproducibilidad (modo de ejecución/conexión, modo VR/MR, frecuencia configurada, *frame rate*/reproyección, IPD, óptica/*eye relief* y ergonomía/accesorios)?
- **RQ3 (Síntesis descriptiva de puntajes y factores):** Dentro de subgrupos psicométricamente homogéneos (misma escala, misma fórmula de puntuación y mismo momento de medición), ¿cómo se distribuyen los puntajes reportados según arquitectura de visor, óptica y locomoción, y qué muestran los estudios intra-papel *head-to-head* multi-HMD? *(Síntesis estrictamente descriptiva; no se realizan inferencias causales entre estudios heterogéneos).*

## 3. Estrategia de Búsqueda y Fuentes de Datos

Toda la recolección se ejecuta mediante APIs académicas abiertas y documentadas, sin *scraping* ni evasión de barreras técnicas (WAF/Cloudflare).

### 3.1 Fuentes primarias y filtros deterministas por API

1. **OpenAlex API:** Filtro `from_publication_date:2020-01-01,to_publication_date:2026-12-31,language:en,is_paratext:false,is_retracted:false,type:article|conference-paper|preprint` *(enmienda técnica v1.1: `conference-paper` reemplaza a `proceedings-article`; ver Sección 10)*. La columna `peer_reviewed` se asigna inspeccionando `type` / `raw_type` y `primary_location.source.type` (`journal` o `conference` con revisión por pares $\neq$ `repository` / `posted-content`), nunca asumiendo que todo registro de OpenAlex sea *peer-reviewed*.
2. **Europe PMC API (incluye PMC):** Filtro `FIRST_PDATE:[2020-01-01 TO 2026-12-31] AND LANG:"eng" AND OPEN_ACCESS:y AND HAS_FT:y NOT SRC:PAT`. Los registros con `SRC:PPR` se etiquetan explícitamente como `peer_reviewed = false`. Prioriza texto completo estructurado en XML JATS.
3. **arXiv API:** Categorías `cat:cs.HC OR cat:cs.GR OR cat:cs.CV OR cat:cs.MM OR cat:cs.RO OR cat:eess.IV` con `submittedDate:[202001010000 TO 202612312359]`, etiquetados siempre como `peer_reviewed = false`.

### 3.2 Recuperación en dos etapas (sin *Brand Seeding Bias*)

Para evitar falsos negativos por exigir marcas o escalas en el *abstract* y eliminar el sesgo circular de marcas en RQ1:

- **Etapa de Recuperación por API (Alta Sensibilidad, estrictamente sobre Título y Abstract para simetría entre OpenAlex, Europe PMC y arXiv):**
  - **Bloque 1 (Fenómeno ampliado):**
    ```text
    ("cybersickness" OR "cyber sickness" OR "cyber-sickness" OR "VR sickness"
     OR "virtual reality sickness" OR "AR sickness" OR "MR sickness" OR "XR sickness"
     OR "simulator sickness" OR "visually induced motion sickness" OR "VIMS"
     OR ("motion sickness" AND ("virtual reality" OR "mixed reality" OR "augmented reality" OR "passthrough" OR "head-mounted")))
    ```
  - **Bloque 2 (Hardware neutral por categoría — sin nombres de marcas en la query):**
    ```text
    ("head-mounted display" OR "head mounted display" OR "HMD" OR "HMDs"
     OR "VR headset" OR "AR headset" OR "MR headset" OR "XR headset"
     OR "virtual reality" OR "mixed reality" OR "passthrough" OR "smart glasses")
    ```
- **Etapa de Verificación sobre Texto Completo:** El diccionario exhaustivo de modelos comerciales (>40 HMDs) y la presencia de escalas cuantitativas (`SSQ`, `VRSQ`, `FMS`, `CSQ-VR`, `MISC`, `MSAQ`) se verifican sobre el texto completo descargado, nunca sesgando la recuperación inicial.
- **Idioma del corpus:** Restringido formalmente a **inglés** para garantizar coherencia entre consulta e inclusión (la exclusión de literatura no anglófona se declara como limitación PRISMA-ScR). La capa de divulgación web en `vr.ar` se publicará en formato bilingüe (español e inglés).

### 3.3 Deduplicación en tres niveles

1. **Nivel 1 (Identificadores):** DOI normalizado en minúsculas y vínculo `arXiv ID` $\leftrightarrow$ `DOI` vía OpenAlex/Crossref (`alternate_ids` / `locations`), sin exigir coincidencia de año (conservando siempre la versión *peer-reviewed* más reciente).
2. **Nivel 2 (Metadatos):** Similitud de título normalizado + intersección de autores ($\ge 2$ autores en común o mismo primer/último autor).
3. **Nivel 3 (*Kin Studies / Cohort Overlap*):** Agrupación en `kin_cluster_id` de estudios del mismo grupo (mismo último autor/afiliación + mismo HMD + tamaño muestral $N$ idéntico o anidado) para inspección humana obligatoria al 100%, evitando doble conteo de extensiones Conferencia $\rightarrow$ Revista o análisis secundarios sobre la misma cohorte.

## 4. Criterios de Elegibilidad (PRISMA-ScR)

| Dimensión | Criterio de Inclusión | Criterio de Exclusión |
| :--- | :--- | :--- |
| **Tipo de estudio** | Estudio empírico original con participantes humanos ($N \ge 5$). | Revisiones, meta-análisis, editoriales, protocolos sin datos o artículos puramente teóricos. |
| **Acceso al texto** | Texto completo *open-access* legalmente descargable vía API/repositorio abierto (JATS XML, PDF o HTML público sin evasión de WAF). *(Acotado operativamente en v1.1 a Europe PMC JATS XML + arXiv PDF directo; ver Sección 10).* | Artículos bajo *paywall* o *Bronze OA* detrás de WAF/enlaces rotos (se registran explícitamente en la casilla PRISMA `Reports not retrieved`, desglosados por editorial y año). |
| **Hardware** | Uso de al menos un HMD comercial identificable (modelo específico nombrado). | Sistemas CAVE, pantallas 2D/3D de escritorio, *cardboard*/smartphones genéricos o prototipos DIY sin especificaciones comerciales. |
| **Instrumento cuantitativo** | Reporte cuantitativo de al menos una escala validada: `SSQ`, `VRSQ`, `FMS`, `CSQ-VR`, `MISC` o `MSAQ`. | Menciones puramente cualitativas de mareo, o modelos de ML entrenados solo sobre datasets externos sin nueva recolección. |
| **Ventana e idioma** | Publicados entre `2020-01-01` y `2026-12-31`, en inglés. | Anteriores a 2020 o en otros idiomas. |

**Política de cobertura (sin submuestreo circular):** No se aplicará muestreo estratificado por arquitectura antes de leer textos completos. Primero se ejecutó un **piloto de conteo por API (Etapa 3A)** para conocer el volumen exacto recuperable (`audit/stage3a_volume_report.md`). Con base en dichos resultados y conforme a esta política, la **Enmienda v1.1 (Sección 10)** formaliza la cobertura exhaustiva del 100% del estrato de texto completo programáticamente estructurado y sin riesgo WAF (**Europe PMC JATS XML + arXiv PDF directo**, $N = 594$ candidatos).

## 5. Esquema Relacional Normalizado (Tres Tablas Abiertas)

El repositorio almacena tres tablas en primera forma normal (`data/`), desacoplando dispositivo, estudio y brazo experimental:

### 5.1 Dataset A: `data/hmd_specs_2020_2026.csv` (`1 fila = 1 modelo de HMD`)

| Columna | Tipo / Enum | Regla Metodológica |
| :--- | :--- | :--- |
| `hmd_id` | string (PK) | Identificador normalizado (ej. `meta_quest_3`, `hp_reverb_g2`, `htc_vive_pro_eye`). |
| `manufacturer` | string | Fabricante oficial. |
| `model_name` | string | Nombre comercial completo. |
| `release_year` | int | Año de lanzamiento comercial. |
| `architecture` | enum | `standalone` · `tethered_pcvr` · `tethered_console` · `hybrid_standalone_pcvr`. |
| `lens_type` | enum | `fresnel` · `pancake` · `aspheric` · `waveguide` · `other` · `NR`. |
| `display_type` | enum | `lcd` · `oled` · `micro_oled` · `miniled_lcd` · `other`. |
| `res_w_px`, `res_h_px` | int | Resolución nativa horizontal y vertical por ojo en píxeles. |
| `refresh_rates_supported_hz` | string | Lista separada por `|` de frecuencias soportadas (ej. `72|80|90|120`). |
| `is_refresh_configurable` | bool | `true` si admite más de una frecuencia seleccionable; `false` si es fija (define `NA` en RQ2). |
| `fov_claimed_deg` | float/NR | FOV declarado por el fabricante (nunca mezclado con mediciones independientes). |
| `fov_claimed_axis` | enum | `horizontal` · `diagonal` · `unspecified` · `NR`. |
| `fov_h_rendered_hmdq_deg` | float/NR | FOV horizontal binocular renderizado OpenVR/OpenXR (`risa2000/hmdq` o equivalente). |
| `fov_v_rendered_hmdq_deg` | float/NR | FOV vertical renderizado OpenVR/OpenXR. |
| `stereo_overlap_deg` | float/NR | Solapamiento binocular estéreo en grados (`hmdq`). |
| `fov_h_optical_measured_deg` | float/NR | FOV óptico visible medido en banco óptico/literatura revisada por pares. |
| `ppd_peak_claimed` | float/NR | PPD pico central declarado oficialmente. |
| `ppd_geom_h_calc` | float/NR | PPD geométrico horizontal calculado por script (`res_w_px / fov_h_rendered_hmdq_deg`). |
| `weight_g_visor_only` | int/NR | Peso solo del chasis frontal (sin correa ni interfaz facial). |
| `weight_g_full_headworn` | int/NR | Peso completo sobre la cabeza con correa de fábrica. |
| `weight_g_external_pack` | int/NR | Peso de batería/unidad externa cableada obligatoria (`0` si no aplica). |
| `ipd_mechanism` | enum | `continuous_mechanical` · `stepped_mechanical` · `automatic_motorized` · `software_only` · `fixed`. |
| `ipd_range_mm` | string/NR | Rango físico soportado (ej. `58-68`, `fixed_63`). |
| `passthrough_type` | enum | `none` · `grayscale` · `color_rgb` · `optical_see_through`. |
| `source_url` | url | URL oficial del fabricante verificada. |
| `secondary_source_url` | url/NR | URL metrológica independiente (`hmdq`, paper óptico). |
| `spec_notes` | string | Notas sobre cambios de firmware (ej. activación posterior de 120 Hz) o *eye relief*. |
| `verified_date` | date | Fecha ISO (`YYYY-MM-DD`) de verificación. |

### 5.2 Dataset B: `data/studies_audit.csv` (`1 fila = 1 estudio empírico único` — Unidad exclusiva de PRISMA y RQ2)

| Columna | Tipo / Enum | Regla Metodológica |
| :--- | :--- | :--- |
| `study_id` | string (PK) | Identificador secuencial (`S001`, `S002`, ...). |
| `doi`, `arxiv_id` | string/NR | DOI normalizado y/o arXiv ID. |
| `doi_verified` | bool | Validado por script determinista contra Crossref/OpenAlex. |
| `source_db` | enum | `openalex` · `europe_pmc` · `arxiv`. |
| `publication_year` | int | Año de publicación (2020–2026). |
| `data_collection_year` | int/NR | Año real de recolección de datos si el paper lo declara. |
| `venue_type` | enum | `journal` · `conference` · `preprint_repo`. |
| `peer_reviewed` | bool | Verificado por tipo documental y venue (no inferido por fuente). |
| `kin_cluster_id` | string/NR | Agrupa estudios del mismo grupo/cohorte para control de solapamiento. |
| `n_total_enrolled`, `n_total_analyzed`, `n_total_dropouts` | int/NR | Participantes reclutados, analizados y abandonos totales del estudio. |
| `mean_age`, `female_pct` | float/NR | Demografía resumida de la muestra si se reporta. |
| `design_type` | enum | `single_arm` · `between_subjects` · `within_subjects` · `mixed_factorial`. |
| `experimental_intent` | enum | `provocation_induction` · `mitigation_intervention` · `application_evaluation`. |
| `participant_vision_screened` | bool | Si declara "visión normal o corregida a normal" (separado de óptica del visor). |
| `rep_execution_mode` | enum (`1`/`0`/`NA`) | Declara ejecución nativa *standalone* vs. Link USB vs. Wi-Fi (`NA` si el visor no es híbrido). |
| `rep_display_mode_vr_mr` | enum (`1`/`0`/`NA`) | Declara entorno opaco VR vs. *passthrough*/AR (`NA` si `passthrough_type == none`). |
| `rep_refresh_configured` | enum (`1`/`0`/`NA`) | Declara frecuencia configurada en el experimento (`NA` si `is_refresh_configurable == false`). |
| `rep_render_fps_or_reprojection` | enum (`1`/`0`) | Reporta FPS efectivos verificados, caídas de cuadros o reproyección (`ASW`/`AppSW`). |
| `rep_ipd_handling` | enum (`1`/`0`/`NA`) | Reporta medición/ajuste de IPD por participante (`NA` solo si `ipd_mechanism == fixed`). |
| `rep_optics_eye_relief_fov` | enum (`1`/`0`) | Reporta FOV de software, espaciador/*eye relief* o insertos graduados en el HMD (no cuenta agudeza visual genérica). |
| `rep_ergonomics_accessories_weight` | enum (`1`/`0`) | Reporta tipo de correa o accesorios/sensores montados sobre el visor. |
| `rep_mtp_latency_measured` | bool | Variable avanzada separada (fuera del denominador básico): medición instrumental de latencia. |
| `rci_pct` | float | Índice de Completitud Ajustado (`0–100%`), calculado exclusivamente por script (ver Sección 6). |
| `quote_reporting_evidence` | json_string | Objeto JSON con citas textuales breves que respaldan cada `rep_* == 1`. |
| `fulltext_url`, `fulltext_format` | url / enum | Enlace directo y formato (`jats_xml` · `pdf` · `html`). |
| `extraction_model`, `prompt_hash` | string | Modelo utilizado y hash SHA-256 del prompt congelado. |
| `human_audit_sample` | enum | `random_20pct` · `targeted_outlier` · `kin_check` · `not_sampled`. |
| `human_audit_status` | enum | `audited_match` · `audited_corrected` · `not_sampled`. *(Desde la versión 1.1 de los datos: `author_review_match` · `author_review_corrected` · `not_sampled`; ver Sección 11.)* |

### 5.3 Dataset C: `data/study_arms_outcomes.csv` (`1 fila = 1 brazo × 1 instrumento × 1 timing` — Unidad de RQ3)

| Columna | Tipo / Enum | Regla Metodológica |
| :--- | :--- | :--- |
| `study_id` | string (FK) | Referencia a `studies_audit.csv`. |
| `arm_id` | string | Identificador del brazo/condición (`A1`, `A2`, ...). |
| `cohort_group_id` | string | Identifica qué brazos comparten los mismos participantes humanos (en *within-subjects*, mismo `C1`). |
| `n_arm_analyzed`, `n_arm_dropouts` | int/NR | Participantes analizados y abandonos por mareo en ese brazo específico. |
| `dropout_handling` | enum | `excluded` · `imputed_locf` · `measured_at_termination` · `none_zero` · `NR`. |
| `hmd_model_reported`, `hmd_id` | string / FK | Nombre literal en el paper y clave foránea a `hmd_specs_2020_2026.csv`. |
| `execution_connection_mode` | enum | `native_standalone` · `pcvr_wired_native_dp` · `pcvr_usb_compressed_link` · `pcvr_wireless_streaming` · `console_tethered` · `ar_standalone` · `NR`. |
| `refresh_hz_configured` | float/NR | Frecuencia configurada en Hz en ese brazo (`NR` si no se declara). |
| `mode_vr_mr` | enum | `vr_opaque` · `mr_video_passthrough` · `ar_optical_seethrough` · `NR`. |
| `locomotion_type` | enum | `stationary_no_vection` · `passive_optic_flow_coaster_360` · `teleport` · `continuous_controller` · `seated_vehicle_active` · `physical_walking` · `redirected_walking` · `mixed` · `NR`. |
| `posture` | enum | `seated` · `standing` · `walking` · `supine` · `NR`. |
| `mitigation_active` | bool | `true` si el brazo evalúa una técnica activa de mitigación (ej. *FOV vignetting*, *rest frame*). |
| `exposure_min` | float/NR | Duración de exposición del brazo en minutos. |
| `instrument` | enum | Un solo instrumento por fila: `SSQ` · `VRSQ` · `FMS` · `CSQ_VR` · `MISC` · `MSAQ`. |
| `scale_formula_enum` | enum cerrado | `SSQ_kennedy_weighted_0_235.62` · `SSQ_raw_sum_0_48` · `SSQ_item_mean_0_3` · `SSQ_subscale_sum_misweighted_0_651.84` · `SSQ_subscale_mean_0_217.28` · `SSQ_likert_1_4_variant` · `SSQ_unspecified_ambiguous` · `VRSQ_kim_0_100` · `VRSQ_raw_0_27` · `FMS_0_20` · `FMS_0_10` · `CSQ_VR_6_42` · `MISC_0_10` · `MSAQ_other` · `other_documented`. |
| `score_timing` | enum cerrado | `post_absolute` · `delta_post_minus_pre` · `in_situ_peak` · `in_situ_mean` · `in_situ_final` · `pre_baseline`. |
| `score_mean`, `score_sd`, `sd_converted_from_se` | float/NR + bool | Exclusivamente media aritmética y SD (si se convierte `SE` a `SD = SE * sqrt(n_arm_analyzed)` por script, marcar `true`). |
| `score_median`, `score_iqr` | float/NR | Exclusivamente mediana e IQR (`Q3 - Q1`). Jamás mezclar en `score_mean`. |
| `score_source_location` | enum | `prose` · `table` · `supplement_csv` · `figure_only_unextractable` (prohibido estimar números a ojo desde gráficos sin etiquetas impresas). |
| `quote_hardware` | string ($\le 400$ chars) | Subcadena literal del texto donde se declara el visor del brazo. |
| `quote_outcome` | string ($\le 400$ chars) | Subcadena literal (o fila serializada de tabla) donde figura el puntaje extraído. |

## 6. Índice `RCI_pct`, Reglas Anti-Alucinación y Control de Calidad

### 6.1 Índice de Completitud de Reporte Ajustado por Aplicabilidad (`RCI_pct`)

Los estados `NA` de los 7 indicadores `rep_*` se asignan determinísticamente por script cruzando `studies_audit.csv` con `hmd_specs_2020_2026.csv`. El índice se calcula exclusivamente por código como:

$$\text{RCI}_{\text{pct}} = 100 \times \frac{\sum_{k=1}^{7} \mathbb{I}(\text{rep}_k = 1)}{\sum_{k=1}^{7} \mathbb{I}(\text{rep}_k \in \{0, 1\})}$$

### 6.2 Cinco barreras anti-alucinación

1. **Prohibición de completado paramétrico:** Ningún agente puede inferir valores faltantes desde memoria previa. Todo parámetro no declarado explícitamente se registra como `NR` o `0`.
2. **Evidencia textual desacoplada:** Cada brazo exige `quote_hardware` y `quote_outcome` por separado ($\le 400$ caracteres cada uno), y cada indicador `rep_* == 1` en `studies_audit.csv` exige cita en `quote_reporting_evidence`.
3. **Validación determinista de DOIs y cotas psicométricas (`scripts/02_validate_corpus.py`):**
   - Cruza cada DOI contra Crossref/OpenAlex (HTTP 200 + verificación de título y año).
   - Valida cotas matemáticas cerradas por variante (ej. `SSQ_kennedy_weighted_0_235.62` en `[0, 235.62]` para `post_absolute`; valores `> 235.62` disparan alerta de suma errónea de subescalas `0–651.84`; `VRSQ_kim_0_100` en `[0, 100]`; `FMS_0_20` en `[0, 20]`).
   - Los registros `SSQ_unspecified_ambiguous` se excluyen automáticamente del análisis cuantitativo de RQ3 y se contabilizan como hallazgo de opacidad metodológica en RQ2.
4. **Reproducibilidad de prompts y cálculos:** Prompts y JSON Schema versionados en `prompts/` con `temperature = 0` y hash registrado en cada fila; todas las cifras y gráficos generados vía `scripts/03_analyze_and_plot.py`.
5. **Auditoría humana en dos fases con criterio *Stop/Go*:**
   - **Screening:** Revisión manual de una muestra aleatoria de al menos **100 excluidos en Título/Abstract** y **30% (mínimo 30) de excluidos en Texto Completo**. Umbral *Stop/Go*: sensibilidad (*recall*) $\ge 95\%$; por debajo de ese umbral, se revisa manualmente el 100% de los descartes de esa etapa.
   - **Extracción:** Muestra aleatoria pura del **20% de los estudios incluidos** (separada de la verificación dirigida del 100% de *outliers*, casos `SSQ_unspecified_ambiguous` y clusters `kin_cluster_id`). Se reportarán **$\kappa$ de Cohen y AC1 de Gwet** para variables categóricas/ternarias e **ICC(2,1) + exactitud a $\pm 0.01$** para variables numéricas. Umbral *Stop/Go*: si cualquier columna registra $\kappa \text{ o AC1} < 0.80$ o exactitud numérica $< 95\%$, esa columna se audita manualmente en el 100% del corpus.

## 7. Plan de Análisis Estadístico y Visualización

- **Diagrama PRISMA-ScR:** Trazabilidad completa desde APIs hasta estudios incluidos, cuantificando explícitamente `Reports not retrieved` (paywall / Bronze OA con WAF) desglosados por editorial y año.
- **RQ1 (Hardware y rezago sin sesgo de truncamiento):** Unidad primaria = par único `(study_id, hmd_id)`. Se reporta la distribución anual de arquitecturas y la **antigüedad del HMD condicionada al año de publicación** $t \in [2020, 2026]$ (mediana de años desde lanzamiento y % con hardware $\le 2$ años vs. $\ge 4$ años), estratificando `peer_reviewed == true` vs. `false` y controlando por `data_collection_year` cuando exista.
- **RQ2 (Auditoría de reporte):** Distribución de `RCI_pct` a nivel estudio (`studies_audit.csv`), mapa de calor de omisiones por parámetro, tendencia 2020–2026 y comparación descriptiva entre `journal` y `conference`.
- **RQ3 (Distribución de puntajes sin pseudorreplicación):** Se descartan tests de Mann-Whitney/Kruskal-Wallis sobre brazos no independientes. Se presentan paneles estrictamente separados por `(instrument, scale_formula_enum, score_timing)` y tipo de medida central (`score_mean` separado de `score_median`), usando gráficos de distribución ponderados por `n_arm_analyzed` y estratificados por `mitigation_active` y `locomotion_type`. Se incluirá una **sub-tabla dedicada a estudios intra-papel *head-to-head* multi-HMD**. Solo si existen $\ge 10$ estudios independientes por grupo con `score_mean` y `score_sd`, se evaluará una meta-regresión multinivel de efectos aleatorios con intercepto aleatorio por `study_id` y `cohort_group_id`.

## 8. Limitaciones Declaradas y Transparencia

1. **Sesgo de acceso abierto y editorial:** Cuantificado explícitamente en PRISMA mediante el desglose de `Reports not retrieved` por editorial (`IEEE`, `ACM`, `Elsevier`, `Springer`).
2. **Confusión residual por contenido y tarea:** Las diferencias de puntaje entre visores en el corpus general son descriptivas y no implican causalidad óptica.
3. **Reporte documental $\neq$ práctica de laboratorio:** `RCI_pct` mide reproducibilidad publicada, no lo que ocurrió fuera del texto.
4. **Sesgo idiomático:** El corpus primario en inglés excluye literatura regional no anglófona (coreano, japonés, mandarín, español).
5. **Acoplamiento antropométrico individual:** `Dataset A` describe propiedades nominales/geométricas de referencia, no el ajuste craneofacial individual.
6. **Censura temporal del bienio 2025–2026:** Se analiza mediante contraste entre revistas *peer-reviewed* y *preprints* de arXiv.
7. **Divulgación de IA:** El manuscrito incluirá una sección *AI-Assisted Research Disclosure* con modelos, prompts, validaciones deterministas y métricas de concordancia humana.

## 9. Publicación en Dos Capas

- **Capa académica:** Repositorio completo en GitHub (`vr-ar-hmd-cybersickness-audit`) archivado en **Zenodo** (DOI permanente, CC BY 4.0 / MIT).
- **Capa web de divulgación:** Página técnica bilingüe (ES/EN) en `vr.ar/research/hmd-cybersickness-matrix` con resumen ejecutivo, visualizaciones interactivas, descarga directa de los 3 CSV y bloque de citación académica (APA + BibTeX con el DOI de Zenodo y la URL del recurso).

## 10. Enmienda v1.1 (Post-piloto Etapa 3A)

Concluido el piloto de volumen de la Etapa 3A (`scripts/01_fetch_corpus.py`, resultados en `audit/stage3a_volume_report.md` y catálogo deduplicado `data/raw/candidates_dedup.csv`) y **antes** de descargar textos completos o ejecutar cualquier extracción, se registran dos enmiendas trazables:

1. **Ajuste técnico de taxonomía en OpenAlex API:** La versión `v1.0` especificaba `type:article|proceedings-article|preprint`. Al consultar la API de OpenAlex, `proceedings-article` devuelve **HTTP 400** porque OpenAlex mapea esa etiqueta de Crossref al tipo canónico **`conference-paper`**. El filtro determinista se actualiza formalmente a `type:article|conference-paper|preprint` (2,974 registros recuperados, incluidos 956 `conference-paper`). En modo *keyless*, la paginación determinista utiliza `page=1..N` (válida hasta 10,000 trabajos) y cambia automáticamente a `cursor=*` cuando se provee `OPENALEX_API_KEY`.
2. **Criterio operativo de texto completo reproducible (sin riesgo WAF):** La búsqueda combinada recuperó **3,562 registros crudos** (OpenAlex: 2,974; Europe PMC: 466; arXiv: 122), que tras la deduplicación Niveles 1 y 2 conforman **3,021 candidatos únicos**. Conforme a la política de cobertura de la Sección 4 y sin aplicar submuestreo por arquitectura ni marca de HMD, la descarga de texto completo y el cribado de la Etapa 3B se acotan al **100% exhaustivo de los candidatos con texto completo programáticamente auditable y sin riesgo de bloqueos WAF/Cloudflare**:
   - **Europe PMC JATS XML estructurado (`epmc_jats_xml`):** **465** candidatos.
   - **arXiv PDF directo (`arxiv_direct_pdf`, no cubiertos en Europe PMC):** **129** candidatos (84 publicaciones *peer-reviewed* con versión verde en arXiv + 45 *preprints*).
   - **Total en alcance de Etapa 3B:** **594 candidatos** (100% del estrato estructurado y abierto).
   - **Trazabilidad PRISMA-ScR intacta:** Los **3,021** candidatos deduplicados se preservan íntegramente en `data/raw/candidates_dedup.csv` para documentar en el diagrama PRISMA-ScR todos los registros no incluidos en el estrato de texto completo auditable (`1,109` Gold/Diamond/Hybrid/Green OA alojados en sitios editoriales heterogéneos fuera de EPMC/arXiv, `163` OA nominal sin URL directa a PDF, `100` Bronze OA con riesgo WAF y `1,055` bajo *paywall*, desglosados por editorial y año).

## 11. Reglas aclaradas y desvíos en la versión 1.1 de los datos (30/12/2026)

Esta sección se agregó **después** de ver los datos. Las secciones 1 a 10 quedan como estaban.

**Reglas aclaradas.** El prompt dejaba dos decisiones abiertas y la versión 1.0 las había resuelto de las dos formas:

1. **`rep_display_mode_vr_mr`.** Es `1` si el texto llama inmersivo u opaco al entorno, sistema o experiencia que se usó en el experimento, o dice que los participantes estuvieron inmersos en él, o declara *passthrough*, AR o MR. No alcanza con "VR headset", con hablar de la VR inmersiva en general o en otros estudios, ni con un puntaje de inmersión de un cuestionario. Como es una vara baja, todo resultado de `RCI_pct` se informa también sin este indicador.
2. **`SSQ_kennedy_weighted_0_235.62`.** Corresponde si el texto da los pesos, el factor 3.74 o el máximo de 235.62, o dice que el puntaje se calculó según Kennedy o su procedimiento. No alcanza con citar a Kennedy como origen del cuestionario.
3. **`n_total_analyzed`.** Es el número final impreso. No se calcula restando. Si los cuestionarios tienen distinto *n*, se deja el total del estudio.

**Desvíos de la Sección 6.2, punto 5.**

- No hubo lectura humana independiente ni a ciegas. Una persona, que es el autor, revisó 509 respuestas de la IA en los 53 estudios de la muestra aleatoria, con la respuesta y los párrafos elegidos por la IA a la vista. No se informan $\kappa$, AC1 ni exactitud, y no se aplica el criterio *Stop/Go*. Método y tiempos: `audit/human_review_v1_1.md`.
- Los casos `SSQ_unspecified_ambiguous` y el modo de visualización fuera de la muestra los volvió a leer una IA, sin revisión de una persona.
- La muestra de 100 excluidos y los clusters `kin_cluster_id` siguen sin revisión humana.

**Exclusión posterior.** `S106` se retira porque se publicó en 2018 (DOI 10.1145/3242671.3242704).
