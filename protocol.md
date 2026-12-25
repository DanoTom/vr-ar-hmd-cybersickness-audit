# Protocolo de Investigación: Auditoría de Reporte de Hardware y Matriz Abierta de Evidencia sobre Cybersickness en HMDs Comerciales (2020–2026)

**Versión:** 0.1 (Borrador pre-auditoría metodológica)  
**Fecha:** 25 de diciembre de 2026  
**Autor:** Daniel Tommasi (VR.AR Open XR Research Initiative)  
**Repositorio:** https://github.com/DanoTom/vr-ar-hmd-cybersickness-audit  
**Estándar metodológico:** PRISMA-ScR (*Preferred Reporting Items for Systematic Reviews and Meta-Analyses Extension for Scoping Reviews*)  
**Licencias previstas:** CC BY 4.0 (datasets y manuscrito) · MIT (scripts de recolección, verificación y análisis)

## 1. Justificación y Vacío Científico

Las revisiones sistemáticas de referencia sobre *cybersickness* en visores de realidad virtual (*Head-Mounted Displays*, HMDs) cubrieron principalmente hardware de generación anterior (2013–2019, como Oculus Rift y HTC Vive), previo a la masificación de los visores *standalone*, las lentes *pancake*, las altas frecuencias de refresco configurables (90–120 Hz) y el *passthrough* a color para realidad mixta.

En paralelo, revisiones recientes señalan que persiste la falta de consenso empírico debido al control insuficiente de variables confusoras técnicas y ergonómicas (peso, distribución de masa, presión facial, óptica y latencia), mientras que las bases abiertas de parámetros ópticos de HMDs (como `HMD-FOV`) dejaron de actualizarse hace varios años.

No existe actualmente un dataset abierto, verificable y legible por máquina que cruce los puntajes empíricos de *cybersickness* publicados entre 2020 y 2026 con una tabla estandarizada de especificaciones ópticas y ergonómicas de los visores modernos, ni una auditoría sistemática de qué tan completo es el reporte de parámetros de hardware en la literatura reciente.

## 2. Preguntas de Investigación

- **RQ1 (Distribución y rezago de hardware):** ¿Qué modelos y arquitecturas de HMDs comerciales concentran los estudios empíricos *open-access* de *cybersickness* publicados entre 2020 y 2026, y cuál es el grado de representación de visores modernos (*standalone*, lentes *pancake*, *passthrough* a color) frente a hardware heredado (*tethered*/Fresnel)?
- **RQ2 (Auditoría de completitud de reporte técnico):** ¿Qué porcentaje de estudios empíricos omite reportar parámetros técnicos y ergonómicos críticos para la reproducibilidad (frecuencia de refresco efectivamente configurada, ajuste de IPD, tipo de correa o peso real con accesorios, óptica/FOV efectivo y modo de visualización VR vs. MR/*passthrough*)?
- **RQ3 (Síntesis descriptiva de puntajes y factores):** Dentro del subconjunto de estudios que reportan métricas cuantitativas comparables (SSQ total, VRSQ total o FMS), ¿cómo se distribuyen los puntajes reportados según arquitectura del visor, tipo de lente, rango de peso y tipo de locomoción? *(Análisis estrictamente descriptivo y exploratorio; no se harán inferencias causales ante la heterogeneidad de estímulos y tareas).*

## 3. Estrategia de Búsqueda y Fuentes de Datos

Para garantizar reproducibilidad total sin *scraping* frágil ni violación de términos de servicio, toda la recolección se realizará mediante APIs académicas abiertas y documentadas.

### 3.1 Fuentes primarias

1. **OpenAlex API** (fuente principal de indexación bibliográfica, metadatos, DOIs y enlaces de acceso abierto).
2. **PubMed Central (PMC) / Europe PMC API** (descarga estructurada de texto completo en formato XML/JATS para artículos *open-access*).
3. **arXiv API** (categorías `cs.HC` y `cs.GR`, etiquetados explícitamente como `peer_reviewed = false` para permitir análisis estratificado con y sin *preprints*).

### 3.2 Ventana temporal y estrategia booleana

- **Ventana temporal:** `2020-01-01` hasta `2026-12-31`.
- **Idiomas de inclusión:** Inglés y español.
- **Estructura de consulta (en inglés, estándar de indexación):**

```text
("cybersickness" OR "VR sickness" OR "virtual reality sickness" OR "visually induced motion sickness")
AND
("SSQ" OR "Simulator Sickness Questionnaire" OR "VRSQ" OR "Virtual Reality Sickness Questionnaire" OR "FMS" OR "Fast Motion Sickness")
AND
("head-mounted display" OR "HMD" OR "VR headset" OR "virtual reality headset" OR "standalone VR" OR "Quest" OR "Pico" OR "Vive" OR "Vision Pro" OR "Valve Index" OR "Varjo" OR "PSVR")
```

- **Deduplicación:** Normalización por DOI en minúsculas (prioritaria) y coincidencia difusa de título normalizado + primer autor + año para detectar duplicados entre arXiv y versiones publicadas en revistas/conferencias (conservando siempre la versión *peer-reviewed* más reciente).

## 4. Criterios de Elegibilidad (PRISMA-ScR)

| Dimensión | Criterio de Inclusión | Criterio de Exclusión |
| :--- | :--- | :--- |
| **Tipo de estudio** | Estudio empírico original con participantes humanos ($N \ge 5$). | Revisiones, meta-análisis, editoriales, protocolos sin resultados o artículos puramente teóricos. |
| **Acceso al texto** | Texto completo *open-access* descargable y verificable (XML/PDF/HTML público). | Artículos bajo *paywall* sin versión *open-access* legal verificable (se contabilizarán en el diagrama PRISMA y se declararán como limitación). |
| **Hardware** | Uso de al menos un HMD comercial identificable (modelo específico nombrado). | Sistemas CAVE, pantallas 2D/3D de escritorio, *cardboard*/smartphones genéricos sin modelo o prototipos DIY sin especificaciones comerciales. |
| **Medición de resultado** | Reporte cuantitativo (media y/o mediana, o distribución extraíble) de SSQ, VRSQ o FMS post-exposición. | Estudios que solo mencionan *cybersickness* cualitativamente, o modelos de ML entrenados únicamente sobre datasets de terceros sin recolección nueva. |
| **Años** | Publicados entre 2020 y 2026 inclusive. | Publicados antes de 2020. |

**Tamaño muestral objetivo (factibilidad):** Si el universo filtrado *open-access* supera los 150 estudios elegibles tras el *screening* de título y abstract, se evaluará en la auditoría de Etapa 2 si conviene cubrir el 100% o aplicar un muestreo estratificado reproducible por año y arquitectura (documentado con semilla fija), priorizando siempre cobertura exhaustiva si el cuerpo elegible cae entre 60 y 120 estudios.

## 5. Esquema de Datos (Dos Datasets Abiertos)

### 5.1 Dataset A: `data/hmd_specs_2020_2026.csv`

Tabla de referencia estandarizada de visores comerciales citados en el corpus más los principales HMDs *standalone* y MR lanzados entre 2020 y 2026.

| Columna | Tipo | Descripción / Regla |
| :--- | :--- | :--- |
| `hmd_id` | string | Identificador único normalizado (ej. `meta_quest_3`, `htc_vive_pro_eye`). |
| `manufacturer` | string | Fabricante oficial. |
| `model_name` | string | Nombre comercial completo. |
| `release_year` | int | Año de lanzamiento comercial. |
| `architecture` | enum | `standalone` · `tethered_pcvr` · `tethered_console` · `hybrid_standalone_pcvr`. |
| `lens_type` | enum | `fresnel` · `pancake` · `aspheric` · `waveguide` · `other` · `NR`. |
| `display_type` | enum | `lcd` · `oled` · `micro_oled` · `miniled_lcd` · `other`. |
| `res_per_eye_px` | string | Resolución nativa por ojo (`ancho x alto`, ej. `2064x2208`). |
| `max_refresh_hz` | int | Frecuencia de refresco máxima soportada en Hz. |
| `fov_h_deg` | float/NR | Campo de visión horizontal (en grados) con indicación de fuente. |
| `fov_source_type` | enum | `manufacturer_claimed` · `independent_measured` · `NR`. |
| `ppd_value` | float/NR | Píxeles por grado (pico o promedio, aclarado en notas). |
| `weight_g_stock` | int/NR | Peso oficial de fábrica en gramos (con correa estándar). |
| `ipd_mechanism` | enum | `continuous_mechanical` · `stepped_mechanical` · `automatic_motorized` · `software_only` · `fixed`. |
| `passthrough_type` | enum | `none` · `grayscale` · `color_rgb` · `optical_see_through`. |
| `source_url` | url | URL oficial del fabricante o medición publicada verificada. |
| `verified_date` | date | Fecha ISO (`YYYY-MM-DD`) de verificación del dato. |

### 5.2 Dataset B: `data/studies_extracted.csv`

Matriz de estudios empíricos extraídos y auditados.

| Columna | Tipo | Descripción / Regla |
| :--- | :--- | :--- |
| `study_id` | string | Identificador interno secuencial (`S001`, `S002`, ...). |
| `doi` | string | DOI normalizado (o identificador arXiv si es *preprint* sin DOI). |
| `doi_verified` | bool | Resultado de validación automática contra Crossref/OpenAlex (`true`/`false`). |
| `source_db` | enum | `openalex` · `pmc` · `arxiv`. |
| `year` | int | Año de publicación (2020–2026). |
| `peer_reviewed` | bool | `true` (revista/conferencia con revisión por pares) · `false` (*preprint*). |
| `n_participants` | int | Número total de participantes analizados en la muestra. |
| `hmd_model_reported` | string | Nombre literal del visor tal como figura en el artículo. |
| `hmd_id` | string | Clave foránea a `hmd_specs_2020_2026.csv` (si usa múltiples HMDs, una fila por brazo/visor con sufijo `S001_a`, `S001_b`). |
| `exposure_min` | float/NR | Duración de la exposición VR en minutos (si varía, consignar media o rango en notas). |
| `locomotion_type` | enum | `stationary` · `teleport` · `continuous_smooth` · `seated_vehicle` · `physical_walking` · `mixed` · `NR`. |
| `mode_vr_mr` | enum | `vr_opaque` · `mr_passthrough` · `ar_optical` · `mixed` · `NR`. |
| `instrument` | enum | `SSQ` · `VRSQ` · `FMS` · `SSQ+FMS` · `VRSQ+FMS`. |
| `score_scale_detail` | string | Aclaración crítica (ej. `SSQ_total_weighted`, `SSQ_raw_sum`, `VRSQ_total_0_100`, `FMS_0_20_peak`). |
| `score_mean` | float/NR | Media post-exposición reportada (o mediana si es la única medida central, aclarado en `score_scale_detail`). |
| `score_sd` | float/NR | Desvío estándar (o IQR si se reporta mediana). |
| `rep_refresh_actual` | bool | ¿Reporta explícitamente la frecuencia de refresco configurada durante el experimento (no solo la especificación máxima del catálogo)? |
| `rep_ipd_adjustment` | bool | ¿Reporta si se midió o ajustó el IPD para cada participante? |
| `rep_strap_weight` | bool | ¿Reporta tipo de correa, contrapeso, accesorios montados (ej. sensores EEG/eye-tracker) o peso efectivo? |
| `rep_fov_or_optics` | bool | ¿Reporta FOV efectivo, inserto óptico/uso de anteojos o distancia ocular (*eye relief*)? |
| `rep_latency_or_fps` | bool | ¿Reporta latencia *motion-to-photon*, latencia de *passthrough* o *frame rate* efectivo verificado? |
| `reporting_score_0_5` | int | Suma automática (calculada por script, nunca a mano) de los 5 indicadores booleanos anteriores (`0` a `5`). |
| `evidence_quote` | string | Cita textual breve (máx. 300 caracteres) extraída del texto completo que respalda el HMD y los puntajes. |
| `fulltext_url` | url | Enlace directo verificable al texto completo *open-access*. |
| `extraction_model` | string | Identificador exacto del modelo/agente utilizado para la extracción. |
| `human_audit_status` | enum | `audited_match` · `audited_corrected` · `not_sampled`. |

## 6. Protocolo Agéntico Anti-Alucinación y Control de Calidad

Para blindar el trabajo contra errores propios de flujos asistidos por LLMs, se aplicarán cinco reglas no negociables:

1. **Prohibición de completado paramétrico:** Ningún agente puede rellenar valores faltantes desde su conocimiento previo. Si un estudio no declara explícitamente un dato (por ejemplo, si menciona "Meta Quest 2" pero no indica a qué frecuencia corrió el experimento), el campo `rep_refresh_actual` es `false` y el dato de valor se marca `NR` (*Not Reported*).
2. **Evidencia textual obligatoria (`evidence_quote`):** Toda fila extraída debe incluir el fragmento literal del texto donde figuran el visor y el puntaje numérico. Filas sin respaldo textual son rechazadas automáticamente por script.
3. **Verificación determinista de DOIs (`scripts/02_verify_dois.py`):** Un script independiente consulta las APIs de Crossref/OpenAlex para validar que cada DOI exista (HTTP 200) y que el título y año coincidan con el registro extraído.
4. **Cálculos 100% programáticos:** `reporting_score_0_5`, conteos PRISMA, tablas resumen y gráficos se generan exclusivamente desde Python (`scripts/03_analyze_and_plot.py`) leyendo los CSV finales. Ningún número del manuscrito se calcula mentalmente ni se copia manualmente sin trazabilidad.
5. **Auditoría humana muestral con métrica de concordancia:** El autor revisará manualmente al menos el **20% aleatorio** del corpus final (más el 100% de los valores atípicos o extremos) contra los PDF/XML originales, reportando el porcentaje de concordancia exacta y las correcciones aplicadas en el manuscrito y en el repositorio.

## 7. Plan de Análisis y Visualización

- **Flujo PRISMA-ScR:** Conteo transparente desde registros recuperados por API → deduplicados → *screening* título/abstract → elegibilidad texto completo → incluidos finales (con tabla de motivos de exclusión).
- **Análisis de RQ1:** Frecuencia de HMDs por año (2020–2026), participación de arquitecturas (`standalone` vs. `tethered`) y tiempo de rezago entre año de lanzamiento del visor y año de publicación del estudio.
- **Análisis de RQ2:** Distribución del `reporting_score_0_5`, mapa de calor de omisiones por parámetro técnico y evolución temporal del reporte (¿mejoró entre 2020 y 2026?).
- **Análisis de RQ3:** Diagramas de caja (*boxplots*) y medianas/IQR de puntajes estandarizados por instrumento (separando estrictamente SSQ ponderado de Kennedy, VRSQ 0–100 y FMS 0–20, sin mezclar escalas incompatibles). Solo se ejecutarán pruebas no paramétricas exploratorias (Kruskal-Wallis / Mann-Whitney) en comparaciones donde cada grupo tenga $n \ge 10$ brazos de estudio, reportando explícitamente el carácter exploratorio y no causal.

## 8. Limitaciones Anticipadas y Declaración de Transparencia

- **Sesgo de acceso abierto:** Al restringir el corpus a artículos *open-access* verificables, quedan excluidos estudios bajo *paywall* (por ejemplo, parte de IEEE Xplore o ACM DL sin versión verde/dorada). Esta decisión prioriza reproducibilidad auditable y se documentará explícitamente en el flujo PRISMA y en la sección de limitaciones.
- **Heterogeneidad experimental:** Los puntajes de *cybersickness* dependen fuertemente del contenido, la locomoción, la duración y el perfil de los participantes; por ello, las comparaciones entre visores son descriptivas y no establecen superioridad clínica causal de un hardware sobre otro.
- **Uso de IA y agentes:** Se incluirá una sección dedicada (*AI-Assisted Research Disclosure*) detallando qué tareas realizaron los agentes, qué modelos se usaron, qué validaciones deterministas corrieron y cuál fue la tasa de error detectada en la auditoría humana.

## 9. Publicación y Atribución (Estrategia en Dos Capas)

- **Capa científica:** Repositorio completo en GitHub (`vr-ar-hmd-cybersickness-audit`) archivado mediante integración oficial en **Zenodo** para emitir un **DOI** permanente.
- **Capa web de divulgación:** Página técnica bilingüe en `vr.ar/research/hmd-cybersickness-matrix` con el resumen ejecutivo, visualizaciones interactivas, descarga directa de los CSV y bloque de citación académica (APA + BibTeX con el DOI de Zenodo y la URL del recurso).

## 10. Checklist de Auditoría Metodológica (Para Revisión Adversarial Pre-Recolección)

Antes de ejecutar la Etapa 3 (recolección agéntica), someter este protocolo a revisión crítica verificando:

1. **Sesgo en la consulta booleana:** ¿Faltan sinónimos clave de *cybersickness*, escalas frecuentes (ej. CSQ-VR, MSAQ, MISC) o nombres de visores relevantes que sesguen la muestra?
2. **Validez del `reporting_score_0_5`:** ¿Los 5 ítems elegidos miden realmente reproducibilidad técnica o alguno es injusto/irrelevante según el tipo de visor (ej. `rep_latency_or_fps` o *passthrough* en estudios puramente VR)?
3. **Homogeneidad de métricas (SSQ/VRSQ/FMS):** ¿Hay trampas comunes de reporte (ej. autores que reportan SSQ sin pesos de Kennedy, o solo diferencias pre-post vs. post absoluto) que deban quedar codificadas desde el principio en el esquema CSV?
4. **Manejo de múltiples brazos/condiciones por paper:** ¿Cómo evitar el doble conteo de un mismo estudio con 4 condiciones experimentales en la auditoría de hardware (RQ1/RQ2) vs. el análisis de puntajes (RQ3)?
5. **Distinción entre especificaciones oficiales y mediciones independientes:** ¿Es suficiente `fov_source_type` para no mezclar FOV declarado por marketing con FOV medido ópticamente?
6. **Factibilidad del volumen en OpenAlex/PMC:** ¿La consulta actual devolverá un volumen manejable (60–150 estudios elegibles) o requiere ajustar filtros antes de correr los lotes de extracción?
