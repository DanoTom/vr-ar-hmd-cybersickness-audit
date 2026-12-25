# Etapa 3C: preparación de la extracción

Fecha: 2026-12-25. Estado: **infraestructura y Dataset A listos; auditoría de los 58 y lotes reales pendientes por falta de datos en el repositorio.**

| Pedido | Estado | Resultado |
|---|---|---|
| Auditoría de los 58 `no_commercial_hmd` | **No corrida** | Script listo y probado con textos sintéticos. No hay conteos ni alias corregidos. |
| Dataset A | Hecho | **42 modelos**, 29 columnas. Sin cruzar con el corpus. |
| Lotes de extracción | **0 generados** | Script listo y probado con textos sintéticos. |
| `04_validate_extraction.py` sobre fixture | Hecho | Corre sin errores. 10 de 10 tests pasan (`python3 tests/test_pipeline.py`). |

## Qué falta en el repositorio

GitHub solo tiene `README.md` y `protocol.md` **v1.0**. Faltan `PROTOCOL.md` v1.1, `audit/stage3b_screening_report.md`, `data/screening_log.csv`, `data/fulltext/` y `scripts/02_fetch_fulltext_and_screen.py`.

Consecuencias:

- No existe `audit/stage3b_hmd_audit.md`: se escribe cuando haya resultados reales.
- Schema y columnas coinciden con las tablas 5.1, 5.2 y 5.3 de la **v1.0**. Falta comprobarlos contra la v1.1.
- `MR-04` no aparece en la v1.0. Se interpretó como las cotas por fórmula de §6.2, punto 3.
- Los 42 modelos cubren todos los pedidos por nombre, pero no se contrastaron con los HMD detectados en el corpus ni con el Top 15.

**No subir `data/fulltext/` a este repositorio sin revisar licencias:** es público, y muchos textos pueden no ser redistribuibles. Lo mismo vale para `data/batches/`, que contiene fragmentos de hasta 10 KB por paper. Los scripts corren sin red, así que alcanza con ejecutarlos en la máquina que tiene los textos. El protocolo, el log, el reporte y el script 02 sí se pueden subir.

Donde estén los archivos, correr en este orden:

```bash
python3 scripts/04_validate_extraction.py --check-protocol PROTOCOL.md
```
```bash
python3 scripts/audit_no_commercial_hmd.py
```
```bash
python3 scripts/03_prepare_batches.py --expect 332
```

Si la auditoría encuentra falsos negativos, hay que corregir el diccionario y repetir el cribado local **antes** de generar los lotes; el total dejará de ser 332.

## Dataset A: cobertura de los campos metrológicos

| Campo | Con valor | `NR` |
|---|---|---|
| `fov_h_rendered_hmdq_deg` | 24 | 18 |
| `fov_h_optical_measured_deg` | 0 | 42 |
| `weight_g_visor_only` | 1 (Steam Frame) | 41 |

Cada valor tiene fuente y cita en `data/hmd_specs_provenance.csv`. El CSV se regenera con `scripts/build_hmd_specs.py`, que rechaza fuentes no admitidas en estos tres campos. Los datos secundarios (VRcompare) solo aparecen en otros campos.

- **FOV renderizado:** viene de mediciones hmdq publicadas en hmdgdb. No se trasladaron valores entre modelos parecidos (Quest 3S, Vive Pro Eye y Omnicept quedan en `NR`). Dos registros con etiqueta ambigua, "HTC Vive Elite" y "HTC Vive XR Streaming", no se asignaron.
- **FOV óptico:** la única fuente candidata encontrada (DOI 10.1007/s10055-021-00619-x) no se pudo descargar.
- **Peso del visor:** los fabricantes informan "sin correa" sin aclarar si incluye la interfaz facial. Esos pesos están en `spec_notes`.

## Decisiones que conviene tomar antes de extraer

1. **`ppd_geom_h_calc`:** la fórmula divide píxeles por ojo entre el FOV binocular total y por eso subestima. En Quest 3 da 19.11; con el FOV por ojo da 21.96. Se aplicó la fórmula del protocolo.
2. **`weight_g_visor_only`:** con la definición actual queda casi vacío. Se puede aflojar la definición o agregar una columna "sin correa".
3. **Licencia:** hmdgdb es CC BY-SA 4.0 y el protocolo prevé CC BY 4.0 para los datasets. Hay que resolver la compatibilidad antes de publicar.
4. **`NR` en campos cerrados:** se usó también en enums y enteros donde la v1.0 no lo contempla. Si una especificación es `NR`, el indicador se considera aplicable en el RCI.
5. **Estudios con varios HMD:** un indicador es `NA` solo si no aplica a ninguno de los visores del estudio.
6. **Numeración:** la v1.0 reserva `02_validate_corpus.py` y `03_analyze_and_plot.py`, que chocan con los nombres nuevos.

## Límites conocidos

- El recorte a 10 KB puede ocultar un dato que sí está en el paper. Cada lote guarda cuántas menciones quedaron afuera y el validador avisa cuando un `rep_*` es 0 pero hay menciones fuera del recorte.
- Las filas fuera de cota quedan en el reporte y no entran en `data/study_arms_outcomes.csv`. El estudio sigue contando para el RCI.
- La muestra aleatoria del 20 % para revisión humana no se asigna aquí: depende del corpus ya extraído.
- Por revisar a mano: `is_refresh_configurable` de Apple Vision Pro y Pico 4 Ultra; el peso de HP Reverb G2 (550 g en la ficha de HP, 498 g en VRcompare).
