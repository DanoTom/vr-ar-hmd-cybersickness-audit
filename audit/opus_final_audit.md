# Auditoría cruzada final de v1.0 (Claude Opus 5.6)

**Fecha:** 26/12/2026 · **Base auditada:** `origin/main` @ `859e8bd` · **Rama:** `audit/opus-final`

**Alcance e independencia.** Es una auditoría hecha por un LLM, no por una persona, y no reemplaza la auditoría humana del 20%. Es independiente de la extracción y del borrador del manuscrito (otra familia de modelos). No lo es del pipeline: modelos Claude escribieron parte de los scripts de validación, el prompt, el esquema y la primera versión de Dataset A.

## Dictamen

**Apto para depositar en Zenodo/OSF como v1.0 (datos y preprint), con las condiciones de la sección (c).** Las cifras del manuscrito coinciden con los datos. Los problemas graves eran de interpretación: afirmaciones que los datos no sostenían, ya corregidas. No es apto para presentarse como "auditado por humanos".

## (a) Inconsistencias encontradas y corregidas

**Cifras**

| # | Decía | Verificado | Corrección |
| ---: | :--- | :--- | :--- |
| 1 | 46 estudios "omitieron por completo" el modelo de HMD (54 en total) | El 46 salía de una regla automática sin revisar. Al releerlos: 24 no identifican el modelo, 9 nombran un equipo fuera del diccionario, 7 no usan HMD, 3 usan datos secundarios, 1 es protocolo y 2 no son claros | **24 + 8 = 32**, marcado como provisorio. Detalle en `no_commercial_hmd_llm_adjudication.csv` |
| 2 | 3 estudios con refrescos "físicamente imposibles" | Solo `S302` es un error probable. `S109` usó 72 Hz a propósito y lo explica; en `S254`, 60 Hz es la tasa del motor gráfico | Reescrito caso por caso |
| 3 | PC-VR cableado cayó "monotónicamente" | Sube de 58.1% (2023) a 65.0% (2024) | Corregido |
| 4 | "255 filas limpias con fórmula verificada" | Son 255 filas con fórmula clasificada; incluyen líneas de base, cambios y 39 filas con fórmula no estándar | Descripción corregida |
| 5 | 10,223 participantes | Suma correcta, pero cuenta dos veces cohortes emparentadas | Se agrega **9,987** sin duplicados confirmados |
| 6 | `stage3b_downloaded: 594` en `summary_metrics.json` | 593 | Bug corregido en el script 05 y JSON regenerado |
| 7 | El momento de medición "altera drásticamente" el FMS | Cada media sale de 3 estudios distintos, sin superposición | Afirmación retirada |
| 8 | El script 06 daba "GO (PASS)" con la planilla humana vacía | Las celdas sin completar se ignoraban | Ahora responde "INCOMPLETO", sin veredicto, y hay tests que lo cubren |

**Validación y transparencia**

- Se eliminó `[PENDING_HUMAN_AUDIT_METRICS]`. Methods §2.6 y §5.2 dicen que la auditoría humana **no se hizo** y que eso es un desvío del protocolo, que la exigía antes de la síntesis.
- "Pre-registrado" pasó a "versionado en GitHub, sin registro externo". Se quitó "supervisión humana estricta", que no tenía respaldo en los datos.
- "Cinco barreras" pasó a cuatro: la quinta era la auditoría humana.
- Los kin clusters son asignaciones revisadas por agentes y fijadas en el código, no detección puramente automática.
- Dataset A no tiene ningún FOV óptico medido (0/55) y tiene FOV renderizado en 25/55. Ahora se declara.
- La página de vr.ar daba 404: figura como planificada. Se declara el vínculo del autor con VR.AR (§7).

**Lenguaje.** Se quitaron comparaciones causales o de ranking entre visores en RQ3 y en la discusión ("outperformed", "drives", "directly trigger"), y generalizaciones como "crisis" o "peer review routinely fails". No quedó tono promocional sobre VR.AR.

**Confirmado sin cambios:** 42 modelos distintos (no 32) en 271 pares; flujo PRISMA; las siete tasas de omisión de `RCI_pct`; 7 kin clusters con 16 estudios; 6 estudios head-to-head, con los valores de `S102` y `S208` iguales a la fuente.

## (b) Integridad de los 3 CSV

| Control | Resultado |
| :--- | :--- |
| Filas y claves | A: 55 · B: 264 · C: 710. Claves primarias únicas y claves foráneas completas |
| `rci_pct` y `NA` por aplicabilidad | 0 discrepancias al recalcular |
| Identificadores | 264/264 resuelven: 248 DOI en Crossref, 1 en doi.org (`S177`) y 15 arXiv |
| Citas literales contra 264 textos re-descargados | Hardware 710/710 · resultados 710/710 (703 continuas, 5 por segmentos, 2 cotejadas a mano) · reporte 163/163 |
| Reproducción | El script 05 regeneró las 11 tablas y el JSON originales idénticos; pasan 114 controles del texto corregido contra los datos y 12/12 tests |

**Límite:** esto prueba que las citas existen y que las cuentas cierran. No prueba que cada pasaje se haya interpretado bien.

**Los tres CSV no se modificaron.** Quedan pendientes estos puntos:

- **`S106` está fuera de la ventana 2020–2026:** entró por un registro arXiv de 2025, pero su DOI es de 2018. Sin él, N = 263 y el `RCI_pct` medio pasa de 10.73% a 10.77%. Declarado en Limitaciones.
- **`S254`:** `rep_refresh_configured = 1` es dudoso, porque 60 Hz no es el refresco del panel.
- **`doi_verified` es `false` en las 264 filas**, aunque los identificadores resuelven.
- **Oculus Rift CV1:** 10 de sus 22 estudios dicen solo "Oculus Rift".
- **`data/extracted/*.csv` eran copias parciales viejas** (140 estudios, 401 filas). Se eliminaron: todas sus filas ya estaban en los CSV de `data/`, que son los únicos válidos.

## (c) Condiciones para publicar

**Antes de emitir el DOI**
1. ✅ `S106`: por decisión del autor queda en v1.0, declarado en Limitaciones.
2. ✅ Licencias (`LICENSE`, `DATA_LICENSE.md`) y `README.md` agregados.
3. ✅ Copias parciales de `data/extracted/` eliminadas; quedan los JSON de extracción, que usa el script 05.
4. ✅ Declaraciones de financiamiento y conflicto de interés agregadas (§7 del manuscrito).
5. ✅ Dirección de contacto personal quitada de los scripts 01 y 02 y de `data/raw/fetch_manifest.json`; ahora se usa la variable `RESEARCH_CONTACT_EMAIL`. Sigue en el historial de git.
6. Reemplazar `[ZENODO_DOI_PENDING]` cuando se emita el DOI.

**Para v1.1 o antes de enviar a una revista**
1. Auditoría humana de los 53 estudios y de las 100 exclusiones, con el script 06.
2. Verificación humana de los 46 registros reclasificados y de los 7 kin clusters.
