# Etapa 3B — Informe de Descarga de Texto Completo y Pre-Screening Determinista

- **Fecha de ejecución:** 2026-12-25 22:05 UTC
- **Protocolo vigente:** `PROTOCOL.md` v1.1 (Enmienda v1.1 — 100% Europe PMC JATS XML + arXiv PDF directo)
- **Script reproducible:** `scripts/02_fetch_fulltext_and_screen.py` (Python puro + `pypdf`/`pdfplumber`, sin extracción LLM)
- **Log completo de cribado:** `data/screening_log.csv` (**594** candidatos evaluados)
- **Muestra aleatoria de excluidos para auditoría humana (`seed=42`):** `audit/excluded_sample_for_human_check.csv` (**100** registros)

---

## 1. Descarga y Parseo de Texto Completo (Exitosas vs. Fallidas)

| Estrato OA | Total en Alcance | Descargas Exitosas | Descargas Fallidas | Stub / Error de Parseo | Textos Completos Válidos |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **Europe PMC JATS XML** | 465 | 464 (99.8%) | 1 | 0 | **464** (99.8%) |
| **arXiv PDF directo** | 129 | 129 (100.0%) | 0 | 0 | **129** (100.0%) |
| **Total Etapa 3B** | **594** | **593** (99.8%) | **1** | **0** | **593** (99.8%) |

### Detalle de fallos de descarga o parseo

- `C1463` (epmc_jats_xml, PMC11324333): `failed_500` / `download_failed` — Characterizing the Effects of Adding Virtual and Augmented Reality in Robot-Assisted Train

---

## 2. Embudo Determinista de Pre-Screening (N = 594)

El cribado aplica tres filtros conservadores secuenciales sobre el texto completo **excluyendo la bibliografía (`<ref-list>` / `References`)** para evitar falsos positivos por citas a Kennedy (1993) o a visores en trabajos relacionados:

| Etapa del Embudo | Europe PMC XML | arXiv PDF | Total | % de 594 |
| :--- | ---: | ---: | ---: | ---: |
| **0. Candidatos en alcance (Enmienda v1.1)** | 465 | 129 | **594** | 100.0% |
| − Descartados: fallo de descarga (`download_failed`) | -1 | -0 | -1 | 0.2% |
| − Descartados: texto vacío / stub (`parse_failed_or_stub`) | -0 | -0 | -0 | 0.0% |
| − Descartados (a): revisión / encuesta / meta-análisis / protocolo inequívoco | -62 | -3 | -65 | 10.9% |
| − Descartados (b): sin escala psicométrica válida en cuerpo/tablas | -107 | -31 | -138 | 23.2% |
| − Descartados (c): sin HMD comercial identificable en cuerpo/tablas | -47 | -11 | -58 | 9.8% |
| **TOTAL FINAL QUE PASA A EXTRACCIÓN (`pass_to_extraction`)** | **248** | **84** | **332** | **55.9%** |

> **Control de contaminación bibliográfica:** `12` descartados por falta de escala sí citaban alguna escala **únicamente** en su lista de referencias, y `7` descartados por falta de HMD solo mencionaban un visor en referencias. Separar `<ref-list>` / `References` evitó arrastrar ese ruido a extracción.

### Distribución temporal y por revisión por pares de los candidatos que pasan a extracción

| Año | Candidatos `pass_to_extraction` | % |
| :---: | ---: | ---: |
| **2020** | 17 | 5.1% |
| **2021** | 36 | 10.8% |
| **2022** | 39 | 11.7% |
| **2023** | 41 | 12.3% |
| **2024** | 44 | 13.3% |
| **2025** | 64 | 19.3% |
| **2026** | 91 | 27.4% |

- **Estatus `peer_reviewed` en `pass_to_extraction`:** `true` = **305** (91.9%) · `false` = **27** (8.1%).
- **Candidatos potenciales *head-to-head* / multi-HMD (≥ 2 modelos comerciales detectados en texto):** **94** estudios.
- **Paquetes compactos generados (`data/snippets/*.json`):** **332** archivos · tamaño promedio = **27.6 KB** · total = **8.93 MB** (`208` paquetes incluyen tablas estructuradas serializadas).

---

## 3. Top 15 HMDs Comerciales Detectados en Pre-Screening

*(Nota: un estudio puede mencionar más de un HMD comercial —por ejemplo en comparaciones head-to-head o antecedentes—; la confirmación del visor efectivamente utilizado en el experimento se realizará en la Etapa 4 con `quote_hardware`.)*

| # | `hmd_id` (Diccionario Canónico) | En `pass_to_extraction` (n) | % de Passing | En Todos los Textos Parseados (n) |
| :---: | :--- | ---: | ---: | ---: |
| 1 | `htc_vive` | **74** | 22.3% | 109 |
| 2 | `meta_quest_2` | **68** | 20.5% | 108 |
| 3 | `oculus_rift_cv1` | **50** | 15.1% | 80 |
| 4 | `htc_vive_pro_eye` | **39** | 11.7% | 46 |
| 5 | `meta_quest_3` | **33** | 9.9% | 44 |
| 6 | `htc_vive_pro` | **33** | 9.9% | 46 |
| 7 | `oculus_quest_1` | **31** | 9.3% | 53 |
| 8 | `oculus_rift_s` | **14** | 4.2% | 23 |
| 9 | `samsung_gear_vr` | **13** | 3.9% | 29 |
| 10 | `meta_quest_pro` | **12** | 3.6% | 16 |
| 11 | `htc_vive_pro_2` | **11** | 3.3% | 11 |
| 12 | `oculus_go` | **9** | 2.7% | 21 |
| 13 | `pico_neo_3` | **8** | 2.4% | 11 |
| 14 | `apple_vision_pro` | **7** | 2.1% | 10 |
| 15 | `microsoft_hololens_1` | **6** | 1.8% | 14 |

---

## 4. Distribución de Escalas Psicométricas Detectadas (`pass_to_extraction`)

### 4.1 Frecuencia por instrumento (no excluyente)

| Escala | Estudios `pass_to_extraction` | % de Passing |
| :--- | ---: | ---: |
| **SSQ** | 269 | 81.0% |
| **VRSQ** | 62 | 18.7% |
| **FMS** | 45 | 13.6% |
| **CSQ-VR** | 36 | 10.8% |
| **MISC** | 8 | 2.4% |
| **MSAQ** | 8 | 2.4% |

### 4.2 Combinaciones de escalas detectadas por estudio

| Combinación de Escalas | Estudios | % |
| :--- | ---: | ---: |
| `SSQ` | 200 | 60.2% |
| `VRSQ` | 27 | 8.1% |
| `FMS+SSQ` | 25 | 7.5% |
| `CSQ-VR` | 19 | 5.7% |
| `SSQ+VRSQ` | 19 | 5.7% |
| `FMS` | 7 | 2.1% |
| `CSQ-VR+SSQ+VRSQ` | 6 | 1.8% |
| `CSQ-VR+SSQ` | 5 | 1.5% |
| `MSAQ` | 4 | 1.2% |
| `FMS+SSQ+VRSQ` | 3 | 0.9% |
| `CSQ-VR+FMS+SSQ+VRSQ` | 2 | 0.6% |
| `FMS+MISC+SSQ` | 2 | 0.6% |
| `FMS+VRSQ` | 2 | 0.6% |
| `CSQ-VR+MISC+SSQ` | 1 | 0.3% |
| `CSQ-VR+VRSQ` | 1 | 0.3% |

---

## 5. Auditoría Humana de Sensibilidad (Muestra de Excluidos)

- Se exportó una muestra aleatoria reproducible (`seed=42`) de **100** registros excluidos a `audit/excluded_sample_for_human_check.csv` (incluye motivo de exclusión, escalas/HMDs detectados en cuerpo vs. solo referencias, título, abstract y ruta local al XML/PDF descargado).
- Conforme a la Sección 6.2 (Barrera 5) de `PROTOCOL.md` v1.1, la auditoría manual de esta muestra verificará que la sensibilidad (*recall*) del pre-screening determinista sea ≥ 95% antes de congelar los descartes finales en PRISMA-ScR.
