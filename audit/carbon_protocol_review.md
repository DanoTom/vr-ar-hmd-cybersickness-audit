# Revisión por Pares Adversarial (Pre-Recolección): Auditoría Metodológica de `protocol.md` (v0.1)

- **Manuscrito / Protocolo evaluado:** *Auditoría de Reporte de Hardware y Matriz Abierta de Evidencia sobre Cybersickness en HMDs Comerciales (2020–2026)* (`protocol.md`, v0.1, 25-dic-2026; referenciado como `PROTOCOL.md`).
- **Perfil de revisión:** Revisor Par Hostil — *IEEE Transactions on Visualization and Computer Graphics (TVCG)* / *Frontiers in Virtual Reality* (Métodos Cuantitativos, Metrología de HMDs, Psicometría de VIMS/Cybersickness y Síntesis de Evidencia PRISMA-ScR).
- **Veredicto editorial sobre el protocolo actual:** **REJECT & RESUBMIT PROTOCOL (Bloqueo estricto de Etapa 3 — No iniciar recolección de datos).**
- **Resumen ejecutivo del dictamen:** La motivación científica del estudio es genuinamente valiosa y ataca un vacío real (el rezago y la opacidad de reporte de hardware en estudios de *cybersickness* durante la transición 2020–2026 hacia visores *standalone*, ópticas *pancake* y realidad mixta por *passthrough*). Sin embargo, **en su estado actual (v0.1), el diseño metodológico contiene nueve fallas bloqueantes** que, de ejecutarse tal cual sobre las APIs y el esquema CSV propuesto, producirían un dataset contaminado por sesgos circulares de búsqueda, colisiones relacionales, puntajes psicométricos matemáticamente inconmensurables, pseudorreplicación estadística y reglas de validación agéntica que rechazarían estudios válidos o aprobarían falsos positivos sin control de falsos negativos. Todas estas fallas son corregibles **antes** de recolectar un solo registro.

---

## Matriz de Trazabilidad de la Auditoría (Sección 10 + Hallazgos Críticos Adicionales)

| Eje Evaluado | Origen | Nivel de Severidad | Ubicación en este Informe |
| :--- | :--- | :--- | :--- |
| **1. Sesgo en la consulta booleana** (sinónimos, escalas, marcas, campos API, idioma) | Sección 10.1 | **Bloqueante** | `FB-01`, `FB-02`, `MR-01`, `RL-04` |
| **2. Validez y equidad del `reporting_score_0_5`** (ítems `NA`, compuestos `OR`, omisión de modo híbrido/MR) | Sección 10.2 | **Bloqueante** | `FB-03`, `MR-03`, `RL-03` |
| **3. Trampas psicométricas en SSQ / VRSQ / FMS** (5 variantes SSQ, $\Delta$ pre-post, FMS peak/mean, *dropouts*, colisión de columnas) | Sección 10.3 | **Bloqueante** | `FB-04`, `MR-02`, `MR-04` |
| **4. Múltiples brazos/condiciones por estudio** (doble conteo en RQ1/RQ2 vs. pseudorreplicación en RQ3) | Sección 10.4 | **Bloqueante** | `FB-05`, `MR-02`, `MR-05` |
| **5. Especificaciones oficiales vs. mediciones reales** (3 definiciones de FOV, PPD pico/geométrico, peso chasis/completo, firmware) | Sección 10.5 | **Bloqueante** | `FB-06`, `MR-02` (Dataset A), `RL-05` |
| **6. Factibilidad de volumen y comportamiento real de OpenAlex / PMC / arXiv** (Bronze OA/WAF, muestreo >150, sesgo disciplinar) | Sección 10.6 | **Bloqueante** | `FB-01`, `FB-07`, `MR-01`, `RL-01` |
| **Extra A. Falacia operativa de `evidence_quote` (300 chars)**, ceguera ante Tablas/Figuras y orfandad de `rep_*` | Detectado en Sec. 5.2 / 6 | **Bloqueante** | `FB-08`, `MR-02`, `MR-06` |
| **Extra B. Deficiencia psicométrica de la auditoría humana** (0% de excluidos auditados, *% agreement* sin $\kappa$/ICC, sin umbral *Stop/Go*) | Detectado en Sec. 6 | **Bloqueante** | `FB-09`, `MR-06` |
| **Extra C. Falsa atribución `peer_reviewed` en OpenAlex/PMC** y deduplicación ciega a extensiones Conferencia→Revista / misma cohorte | Detectado en Sec. 3.2 / 5.2 | **Bloqueante / Mayor** | `FB-09`, `MR-01`, `MR-06` |
| **Extra D. Sesgo algebraico por truncamiento derecho (*right-censoring*) en el rezago de hardware** y demora editorial vs. fecha experimental | Detectado en Sec. 7 (RQ1) | **Mayor** | `MR-05`, `RL-06` |
| **Extra E. Confusores experimentales omitidos en RQ3** (flujo óptico pasivo/video 360°, brazos de mitigación vs. inducción, edad/sexo) | Detectado en Sec. 5.2 / 7 | **Mayor** | `MR-02`, `RL-02` |
| **Extra F. Gobernanza reproducible** (pre-registro inmutable OSF, congelamiento de *prompts*/JSON Schema y discrepancia `PROTOCOL.md` vs `protocol.md`) | Detectado en Repo / Sec. 6 | **Mayor / Operativo** | `MR-06` |

---

## 1. Fallas bloqueantes (Qué invalida el estudio si no se corrige antes de recolectar)

### FB-01 [Sección 10.1 + 10.6] — Indefinición del campo de búsqueda API (`Title/Abstract` vs. `Full-Text`), omisión de `"simulator sickness"` y contradicción idiomática
- **Dónde ocurre:** Sección 3.2 (`protocol.md`, líneas 36–46).
- **Por qué invalida el estudio:**
  1. **Asimetría fatal entre motores de búsqueda:** El protocolo define una única cadena booleana de tres bloques `AND` (Fenómeno $\land$ Instrumento $\land$ Hardware), pero **no especifica sobre qué campos bibliográficos se ejecuta en cada API**:
     - La API de **arXiv** solo indexa metadatos (`ti:`, `abs:`, `au:`, `co:`), jamás el PDF completo.
     - En **OpenAlex**, `title_and_abstract.search` busca únicamente en título y resumen, mientras que `search=` / `fulltext.search` busca también en el cuerpo completo y referencias indexadas vía GROBID.
     - En **Europe PMC**, una consulta sin calificador de campo busca por defecto en **todo el XML JATS, incluyendo la lista de referencias bibliográficas**.
     - **Consecuencia:** Si se ejecuta en `title/abstract`, exigir simultáneamente el nombre de la escala (`SSQ`/`VRSQ`/`FMS`) **y** el término/marca del HMD dentro de un resumen de 150–250 palabras provoca una **tasa masiva de falsos negativos** (la mayoría de los estudios empíricos de HCI/VR mencionan el cuestionario específico y el modelo de visor recién en *Methods / Apparatus*). Inversamente, si se ejecuta en `fulltext` en Europe PMC y OpenAlex pero en `abstract` en arXiv, las fuentes quedan metodológicamente desbalanceadas y el `fulltext` recupera miles de falsos positivos donde `"Simulator Sickness Questionnaire"` aparece solo porque se cita a Kennedy et al. (1993) en la bibliografía.
  2. **Omisión del término troncal `"simulator sickness"` en la Cláusula 1:** Decenas de estudios empíricos en *IEEE VR*, *ISMAR*, *TVCG* y *CHI* (especialmente en simulación vehicular/aérea con HMD, locomoción y teleoperación) denominan al fenómeno **`"simulator sickness"`** y aplican el `SSQ`, sin escribir jamás las cadenas exactas `"cybersickness"`, `"VR sickness"`, `"virtual reality sickness"` ni `"visually induced motion sickness"`. Bajo la consulta actual, **todos esos estudios quedan sistemáticamente excluidos**, además de quienes escriben `"cyber sickness"` o `"cyber-sickness"` separado (en OpenAlex y Europe PMC el *stemming* no fusiona dos tokens separados con el token compuesto `"cybersickness"`), o `"motion sickness"` en estudios de *Mixed Reality / Passthrough*.
  3. **Contradicción con los criterios de idioma:** La línea 37 declara *"Idiomas de inclusión: Inglés y español"*, pero la consulta booleana no contiene un solo término en español (`"cibermareo"`, `"mareo por realidad virtual"`, `"visor de realidad virtual"`). Declarar inclusión bilingüe con una estrategia de recuperación monolingüe viola el ítem 8 de PRISMA-ScR.

### FB-02 [Sección 10.1] — Sesgo circular de marcas (*Brand Seeding Bias*) en la Cláusula 3 y acoplamiento indebido de escalas que excluye la psicometría moderna (2023–2026)
- **Dónde ocurre:** Sección 3.2 (líneas 43–45) y Sección 4 (línea 57).
- **Por qué invalida el estudio:**
  1. **Confirmación circular en RQ1 (*Brand Seeding Bias*):** RQ1 pregunta *"¿Qué modelos y arquitecturas de HMDs comerciales concentran los estudios empíricos...?"*. Sin embargo, la Cláusula 3 inyecta a mano siete nombres propios (`"Quest"`, `"Pico"`, `"Vive"`, `"Vision Pro"`, `"Valve Index"`, `"Varjo"`, `"PSVR"`) y **omite competidores directos críticos del período 2020–2026**:
     - `"Oculus"` / `"Rift"` / `"Rift S"` / `"Oculus Go"` (un artículo de 2020–2023 que diga *"participants wore an Oculus Rift S"* sin usar el término genérico `"VR headset"` ni `"HMD"` **queda excluido**, subestimando artificialmente la proporción de hardware heredado *tethered*/Fresnel en RQ1).
     - `"Reverb"` / `"Windows Mixed Reality"` / `"WMR"` / `"Odyssey"` (el **HP Reverb G2** de 2020 fue uno de los visores PCVR más utilizados en investigación académica entre 2021 y 2025).
     - `"Pimax"` (5K/8K/Crystal), `"Bigscreen Beyond"`, `"DPVR"`, `"XTAL"`.
     - `"PlayStation VR2"` / `"PS VR2"` (con espacio, que no coincide con el token único `"PSVR"`).
     - Visores ópticos y de MR: `"HoloLens"`, `"Magic Leap"`, `"mixed reality headset"`, `"augmented reality headset"`, `"XR headset"`.
     Sembrar marcas selectivas en la query de búsqueda para luego medir frecuencias de mercado de esas mismas marcas en RQ1 invalida cualquier inferencia descriptiva sobre cuotas de hardware.
  2. **Exclusión paradójica de estudios psicométricamente rigurosos (Cláusula 2):** Al exigir `SSQ`, `VRSQ` o `FMS` como condición de entrada a **todo el corpus** (incluyendo RQ1 y RQ2), el protocolo excluye estudios empíricos 2020–2026 que abandonaron el SSQ precisamente por sus deficiencias psicométricas en VR (Bimberg et al., 2020; Sevinc & Berkman, 2020) y utilizaron el **`CSQ-VR`** (*Cybersickness in Virtual Reality Questionnaire*, Kourtesis et al., 2019, 2023), la escala **`MISC`** (*Motion Illness Symptoms Classification / Misery Scale*, Bos et al., 2005; Reuten et al., 2021; estándar europeo 0–10), el **`MSAQ`** (Gianaros et al., 2001) o el **`CSQ`** de Stone (2017).

### FB-03 [Sección 10.2] — Invalidez de constructo del `reporting_score_0_5`: castigo de parámetros No Aplicables (`NA`), ítems compuestos contaminados y omisión de la arquitectura de conexión híbrida
- **Dónde ocurre:** Sección 2 (RQ2, línea 21) y Sección 5.2 (`Dataset B`, líneas 110–115).
- **Por qué invalida el estudio:**
  1. **Confusión entre `No Reportado (false = 0)` y `No Aplicable al Hardware (NA)`:**
     - En un visor de frecuencia única fija (ej. `Oculus Rift S` a 80 Hz fijos, `Quest 1` a 72 Hz, `HTC Vive` original a 90 Hz), no existe "frecuencia configurada" distinta de la nativa; marcar `rep_refresh_actual = false` porque el autor solo citó los Hz nativos del visor castiga al autor por una restricción física del dispositivo.
     - En visores con IPD fijo por hardware (`Oculus Rift S`, `Oculus Go`) o ajuste motorizado automático por *eye-tracking* (`Apple Vision Pro`, `Varjo Aero`), `rep_ipd_adjustment` no tiene el mismo significado operativo que en un visor mecánico manual (`Quest 2`/`3`).
     - Sumar 5 booleanos crudos sin denominador ajustado por aplicabilidad genera un **sesgo diferencial por modelo y por año** en RQ2 (los visores configurables modernos acumulan distinta probabilidad basal de puntuación que los visores fijos de 2019–2020).
  2. **Contaminación de `rep_fov_or_optics` por un `OR` triple mal formulado:** La regla *"¿Reporta FOV efectivo, inserto óptico/uso de anteojos o distancia ocular (eye relief)?"* agrupa óptica del dispositivo con agudeza visual corregida de la muestra. En psicología experimental y HCI, ~80–90% de los artículos incluyen la frase estándar de participantes *"all participants had normal or corrected-to-normal vision (via glasses or contact lenses)"*. Con la definición actual, esa frase trivial otorga `rep_fov_or_optics = true` **aunque el paper jamás mencione FOV, lentes ni *eye relief***, destruyendo la validez de contenido del ítem.
  3. **Solapamiento y asimetría extrema en `rep_latency_or_fps`:** Mezcla una medición instrumental compleja de laboratorio (*motion-to-photon latency* / *passthrough latency*, que requiere fotodiodo de alta velocidad) con telemetría básica de software (*frame rate* efectivo). Además, si un paper declara *"the simulation ran steadily at 90 fps"*, el protocolo no define si eso puntúa simultáneamente en `rep_refresh_actual` y `rep_latency_or_fps` (doble conteo de un mismo dato) o en uno solo.
  4. **Omisión del parámetro técnico más crítico en visores modernos (2020–2026) e inconsistencia interna con RQ2:**
     - Los visores dominantes del período (`Meta Quest 2`, `Quest 3`, `Quest Pro`, `Pico 4`) son `hybrid_standalone_pcvr`. Correrlos en **modo nativo *standalone*** vs. **PCVR por USB comprimido (Link)** vs. **PCVR por Wi-Fi (Air Link / Virtual Desktop)** altera radicalmente la latencia *motion-to-photon* (+35–60 ms), los artefactos de compresión y la reproyección (`ASW`/`AppSW`). ¡Ni `Dataset B` ni `reporting_score_0_5` registran cómo se ejecutó un visor híbrido!
     - Asimismo, la redacción de **RQ2** (línea 21) promete explícitamente auditar qué porcentaje omite el *"modo de visualización VR vs. MR/passthrough"*, pero dicho indicador **fue omitido de los 5 booleanos** que componen `reporting_score_0_5` (líneas 110–115).

### FB-04 [Sección 10.3] — Inconmensurabilidad psicométrica, ruptura relacional en estudios multi-instrumento y sesgo de supervivencia (*Dropout Bias*) en `Dataset B`
- **Dónde ocurre:** Sección 4 (línea 57), Sección 5.2 (líneas 106–109) y Sección 7 (línea 136).
- **Por qué invalida el estudio:**
  1. **Ruptura de primera forma normal (1NF) cuando `instrument` es `SSQ+FMS` o `VRSQ+FMS`:** La columna `instrument` (línea 106) incluye los valores compuestos `SSQ+FMS` y `VRSQ+FMS`, pero la tabla posee **un único par de columnas `score_mean` y `score_sd`**. Es físicamente imposible almacenar ambos instrumentos en una sola fila sin descartar uno, y duplicar la fila con el mismo `study_id`/`hmd_id` corrompe los conteos de brazos y participantes.
  2. **Mezcla de puntajes post-exposición absolutos con puntajes diferenciales $\Delta(\text{Post} - \text{Pre})$:** Siguiendo a Bimberg et al. (2020) y Brown et al. (2022, *"The simulator sickness questionnaire, and the erroneous zero baseline assumption"*, *Frontiers in Virtual Reality*), numerosos estudios rigurosos de 2021–2026 rechazan el supuesto de línea base cero (en población sana el $\text{SSQ}_{\text{pre}}$ basal suele promediar 8–20 puntos ponderados) y **solo reportan $\Delta\text{SSQ} = \text{SSQ}_{\text{post}} - \text{SSQ}_{\text{pre}}$**. Mezclar $\Delta\text{SSQ}$ con $\text{SSQ}_{\text{post}}$ absoluto en `score_mean` invalida todos los *boxplots*, medianas y comparaciones de RQ3 (haciendo parecer artificialmente más inocuos a los visores evaluados mediante $\Delta\text{SSQ}$).
  3. **Cinco fórmulas incompatibles de SSQ y cuatro de FMS ocultas tras un `string` libre (`score_scale_detail`):**
     - **En SSQ:** La literatura VR confunde rutinariamente: (a) **Total Score ponderado de Kennedy et al. (1993)**, $TS = (\Sigma N_{\text{raw}} + \Sigma O_{\text{raw}} + \Sigma D_{\text{raw}}) \times 3.74 \in [0, 235.62]$; (b) **suma errónea de las 3 subescalas ya ponderadas** ($N_w + O_w + D_w \in [0, 651.84]$, casi $2.77\times$ mayor); (c) **promedio de las 3 subescalas ponderadas** ($\in [0, 217.28]$); (d) **suma cruda de los 16 ítems sin pesos** estilo Bouchard et al. (2007) ($\in [0, 48]$); (e) **escala Likert codificada `1–4` en lugar de `0–3`** (que desplaza el cero real a 16 crudo o ~78.5 ponderado); y (f) **media por ítem (`0–3`)**. Dejar `score_scale_detail` como `string` libre para extracción agéntica impide filtrar y validar rangos matemáticamente.
     - **En VRSQ (Kim et al., 2018):** Coexisten el promedio oficial normalizado $(O_{/12}\times 100 + D_{/15}\times 100)/2 \in [0, 100]$, la suma directa normalizada $(\Sigma_{9}/27)\times 100$, la suma cruda `0–27` y la media `0–3`.
     - **En FMS (Keshavarz & Hecht, 2011):** Al ser una escala verbal administrada minuto a minuto *durante* la inmersión (y no solo post-exposición como asume erróneamente la línea 57), los estudios reportan **`FMS Peak` (máximo intra-sesión)**, **`FMS Mean` (promedio temporal, mucho menor que el pico)** o **`FMS Final`**, además de variantes **FMS-20 (`0–20`)** vs. **FMS-10 (`0–10`)**.
  4. **Colisión de Media/SD con Mediana/IQR en las mismas columnas (`score_mean`, `score_sd`):** Dado que el SSQ exhibe fuerte asimetría positiva e inflación de ceros, la mediana de una muestra es sistemáticamente muy inferior a su media aritmética. Alojar medias y medianas en la misma columna numérica `score_mean` contamina cualquier agregación si un filtro falla.
  5. **Ceguera ante el sesgo de abandono (*Survivorship / Dropout Bias*):** Cuando una condición/HMD induce *cybersickness* agudo, los participantes más afectados abandonan prematuramente por protocolo ético. Si el estudio calcula `SSQ_post` solo sobre quienes completaron la exposición, la condición más emética puede exhibir un `score_mean` falsamente benigno. `Dataset B` no registra `n_dropouts`, `dropout_rate` ni el tratamiento estadístico de los abandonos.

### FB-05 [Sección 10.4] — Colapso jerárquico en un CSV plano (doble conteo en RQ1/RQ2) y pseudorreplicación estadística inválida en Kruskal-Wallis / Mann-Whitney (RQ3)
- **Dónde ocurre:** Sección 5.2 (líneas 94, 100, 102) y Sección 7 (línea 136).
- **Por qué invalida el estudio:**
  1. **Indefinición de la unidad de fila para estudios multi-condición con un mismo HMD:** La línea 102 prevé sufijos `S001_a`, `S001_b` *"si usa múltiples HMDs"*, pero **la mayoría de los experimentos de VR usan un solo HMD a través de múltiples brazos experimentales** (ej. 3 modos de locomoción $\times$ 2 frecuencias de refresco = 6 brazos). Si se colapsan en 1 fila, se destruye la variación de locomoción/modo necesaria para RQ3 (cayendo todo en `mixed`). Si se expanden a 6 filas en una única tabla `studies_extracted.csv`:
     - En **RQ1 y RQ2**, contar filas sobre-pondera $6\times$ a un estudio factorial respecto de un estudio de 1 condición.
     - La columna `n_participants` (definida como *"total de participantes analizados en la muestra"*, línea 100) repetida en múltiples filas multiplica ficticiamente el tamaño muestral humano acumulado, y no distingue diseños *between-subjects* ($n_{\text{arm}} = N/k$) de diseños *within-subjects* (los mismos $N$ individuos medidos repetidamente en todos los brazos).
  2. **Violación flagrante de supuestos en Kruskal-Wallis / Mann-Whitney (Línea 136):** El protocolo propone ejecutar tests de Kruskal-Wallis y Mann-Whitney comparando grupos con $n \ge 10$ *"brazos de estudio"*. **Esto constituye pseudorreplicación estadística directa y es causal inmediata de rechazo en *IEEE TVCG*:**
     - Las pruebas de rangos de Mann-Whitney y Kruskal-Wallis exigen **independencia estricta entre observaciones** dentro y entre grupos. Múltiples brazos extraídos de un mismo artículo comparten estímulo, tarea, laboratorio y —en diseños *within-subjects* que comparan dos HMDs o VR vs. MR— **exactamente los mismos sujetos humanos en ambos grupos comparados**.
     - Además, tratar la media de cada brazo como un punto no ponderado asigna **idéntico peso estadístico a un piloto de $n = 5$ sujetos que a un experimento de $n = 160$ sujetos**, ignorando por completo la varianza intra-brazo (`score_sd`).

### FB-06 [Sección 10.5] — Contaminación metrológica en `Dataset A` (`hmd_specs_2020_2026.csv`) por sobrecarga de columnas continuas
- **Dónde ocurre:** Sección 5.1 (`protocol.md`, líneas 78–86).
- **Por qué invalida el estudio:**
  1. **Tres magnitudes físicas incompatibles mezcladas en `fov_h_deg`:** El binario `fov_source_type` (`manufacturer_claimed` vs. `independent_measured`) es metrológicamente insuficiente y peligroso porque:
     - **Mezcla valores inconmensurables en una misma columna numérica (`fov_h_deg`):** Un script o usuario secundario que cruce `fov_h_deg` con puntajes de mareo mezclará el `"110°"` publicitario de un visor (a menudo diagonal o a *eye relief* 0 mm imposible) con el `"104°"` de *frustum* renderizado de otro visor.
     - **Dentro de `independent_measured` coexisten dos mediciones físicamente distintas:** (i) el **FOV geométrico renderizado por el driver OpenVR/OpenXR** (base de datos `risa2000/hmdq`, sucesora moderna de `HMD-FOV`), que representa el límite superior matemático renderizado en los paneles y distingue **FOV monocular** de **FOV binocular total** y **solapamiento estéreo (*stereo overlap*)**; y (ii) el **FOV óptico visible psicofísico o de banco óptico** (ej. *ROV Test FOV* / goniometría), que cae entre 8° y 20° según el espesor de la almohadilla facial (*eye relief*) y la morfología craneofacial. Además, falta por completo el **FOV vertical (`fov_v_deg`)** y el **`stereo_overlap_deg`** (la reducción del solapamiento binocular para inflar el FOV horizontal genera rivalidad binocular asociada a fatiga oculomotora).
  2. **Mezcla de PPD pico central con PPD promedio geométrico en `ppd_value`:** La línea 81 admite guardar *"pico o promedio, aclarado en notas"* en la misma columna `float` (y ni siquiera existe una columna `notes` en el esquema de `Dataset A`). En lentes con perfil de distorsión no lineal, el PPD pico central (~25 PPD en Quest 3) supera en un 25–35% al PPD promedio geométrico horizontal ($\text{res}_x / \text{FOV}_h \approx 18.8\text{ PPD}$). Mezclarlos en una variable continua introduce error sistemático severo.
  3. **Inconsistencia de frontera física en `weight_g_stock` y especificaciones mutables por firmware:** Algunos fabricantes declaran el peso **solo del chasis frontal sin correa ni interfaz facial** (ej. HTC Vive Pro 2, Bigscreen Beyond) o **excluyen la batería externa cableada obligatoria** (Apple Vision Pro: ~600–650 g en cabeza + ~353 g de batería), mientras otros reportan el peso completo listo para usar. Asimismo, parámetros como `max_refresh_hz` cambiaron por actualización de firmware años después del lanzamiento (ej. `Meta Quest 2` debutó en oct-2020 limitado a 72/90 Hz y recién habilitó 120 Hz en v28 en abr-2021).

### FB-07 [Sección 10.6] — Circularidad lógica del muestreo estratificado (>150 estudios) y brecha real entre `is_oa` y acceso programático legal al texto completo
- **Dónde ocurre:** Sección 3.1 (líneas 28–33) y Sección 4 (líneas 55, 60).
- **Por qué invalida el estudio:**
  1. **Imposibilidad lógica y daño inferencial del muestreo >150 estudios (Línea 60):** El protocolo plantea que si hay >150 estudios elegibles *"tras el screening de título y abstract"*, se podrá aplicar un *"muestreo estratificado reproducible por año y arquitectura"*.
     - **Paradoja operativa:** **La arquitectura del HMD (y su modo real en visores híbridos) rara vez figura en el título o abstract**; para conocer el estrato "arquitectura" de los estudios elegibles habría que descargar y leer primero el 100% de los textos completos.
     - **Violación de PRISMA-ScR y sesgo en RQ1:** Un *Scoping Review* bajo PRISMA-ScR (Tricco et al., 2018) mapea exhaustivamente el universo que cumple los criterios de elegibilidad. Si se muestrea por cuotas estratificadas de arquitectura, se altera la distribución marginal empírica que RQ1 busca estimar (a menos que toda tabla posterior use estimadores ponderados por probabilidad inversa de selección), destruyendo además la promesa central del título (*"Matriz Abierta de Evidencia"*). Con extracción asistida por agentes, pasar de 150 a 250–350 artículos tiene costo computacional marginal e implica apenas 20–40 artículos adicionales en la auditoría humana del 20%.
  2. **Falsa equivalencia entre `is_oa = true` en OpenAlex y texto completo descargable vía API:**
     - En OpenAlex, una fracción sustancial de registros marcados como `is_oa: true` corresponde a **Bronze OA** (artículos legibles en navegador en sitios de IEEE, ACM, Elsevier, Springer o Taylor & Francis sin licencia abierta CC y **protegidos por WAF/Cloudflare anti-bot** que devuelven HTTP 403 ante descargas automatizadas) o metadatos con enlaces de repositorio caídos (*link rot*).
     - Adicionalmente, la API de OpenAlex aplica presupuesto diario por créditos (donde búsquedas `--search` cuestan $10\times$ más que `--filter`, y descargas directas de `content.openalex.org` exigen `OPENALEX_API_KEY` con costo unitario por PDF).
     - Si el protocolo no separa en PRISMA 2020 la casilla **`Reports not retrieved`** (OA nominal pero inaccesible legal/programáticamente sin *scraping* ni evasión de WAF, lo cual está correctamente prohibido), las cuentas PRISMA colapsarán en producción.

### FB-08 [Hallazgo Crítico Adicional] — Falacia operativa de `evidence_quote` (300 caracteres), ceguera ante Tablas/Figuras y ausencia de respaldo textual para `rep_*`
- **Dónde ocurre:** Sección 5.2 (línea 116) y Sección 6, Regla 2 (línea 126).
- **Por qué invalida el estudio:**
  1. **Imposibilidad física de la cita única $\le 300$ caracteres:** La Regla 2 exige que `evidence_quote` contenga *"el fragmento literal del texto donde figuran el visor y el puntaje numérico"* en máximo 300 caracteres, rechazando por script cualquier fila sin ese respaldo. En la estructura IMRaD estándar, **el modelo de HMD se reporta en *Methods / Apparatus* y los puntajes de SSQ/VRSQ/FMS se reportan varias páginas más adelante en *Results* o dentro de una Tabla**. Casi ningún artículo real contiene ambos datos en el mismo párrafo de 300 caracteres: o el script rechazará >85% de los estudios válidos, o forzará al LLM a fabricar citas truncadas/concatenadas que no existen como subcadena literal en el documento.
  2. **Extracción desde Tablas y Gráficos no regulada:** Gran parte de los estudios de HCI/VR reporta medias y desvíos estándar **únicamente en tablas** (cuya serialización desde PDF de doble columna suele desalinear filas/columnas) o **únicamente en gráficos de barras/cajas sin valores numéricos impresos**. Si un LLM multimodal estima `score_mean` "a ojo" leyendo píxeles de un boxplot PDF, introduce errores groseros e inverificables que violan el espíritu de la Regla 1.
  3. **Orfandad probatoria de RQ2:** La Regla 2 pide cita para el visor y el puntaje, pero **no exige cita literal para ninguno de los indicadores `rep_* = true`**. Si un LLM alucina `rep_ipd_adjustment = true` o `rep_strap_weight = true`, no existe evidencia trazable en el CSV para auditar RQ2 automáticamente.

### FB-09 [Hallazgo Crítico Adicional] — Diseño inválido de la auditoría humana (ceguera a falsos negativos, métrica sin corrección por azar, sin umbral *Stop/Go*) y contaminación de `peer_reviewed`
- **Dónde ocurre:** Sección 3.1 (línea 32), Sección 5.2 (líneas 99, 119) y Sección 6, Regla 5 (línea 129).
- **Por qué invalida el estudio:**
  1. **Cero auditoría sobre los registros excluidos en el *screening*:** Revisar manualmente solo el 20% *"del corpus final"* evalúa precisión sobre los incluidos, pero **deja en 0% la evaluación de falsos negativos del agente durante el cribado de títulos/abstracts y texto completo**. En cualquier revista con estándar PRISMA-ScR, un cribado automatizado por un solo LLM sin validación humana de una muestra aleatoria de excluidos (reportando sensibilidad/*recall*) carece de validez de selección.
  2. **Uso de "porcentaje de concordancia exacta" sin corrección por azar y mezcla de muestreo:** Para variables desbalanceadas (ej. `rep_latency_or_fps`, donde >90% será `false`), el acuerdo porcentual bruto supera el 90% incluso bajo clasificación trivial ($\kappa = 0$). Además, mezclar el *"20% aleatorio"* con el *"100% de valores extremos"* contamina el estimador insesgado de calidad del corpus no auditado, y **no existe ninguna regla de decisión (*Stop/Go threshold*)** que obligue a re-extraer o auditar el 100% si el modelo falla por debajo de un umbral predefinido (ej. $\kappa < 0.80$).
  3. **Atribución errónea de `peer_reviewed = true`:** El protocolo asume que `arxiv` $\rightarrow$ `peer_reviewed = false` y `openalex` / `pmc` $\rightarrow$ `peer_reviewed = true`. **Esto es empíricamente falso:** OpenAlex indexa masivamente *preprints* de Research Square, SSRN, TechRxiv, PsyArXiv, medRxiv, OSF y Zenodo, así como tesis de grado/posgrado (`type: preprint` / `dissertation`), y Europe PMC indexa preprints (`SRC:PPR`). Sin filtrado explícito de tipo documental y verificación de venue editorial, decenas de manuscritos no revisados por pares contaminarán el estrato *peer-reviewed*.

---

## 2. Mejoras metodológicas recomendadas (Con cambios concretos de columnas, filtros o reglas)

### MR-01 — Rediseño de la estrategia de búsqueda en dos etapas y filtros exactos por API (Resuelve `FB-01`, `FB-02`, `FB-07`, `FB-09`)

1. **Separar la Recuperación de Alta Sensibilidad (Etapa 1) de la Verificación en Texto Completo (Etapa 2):**
   - No exigir en `Title/Abstract` que coexistan simultáneamente las tres cláusulas con marcas específicas. En **búsqueda por metadatos/abstract** (especialmente arXiv y OpenAlex `title_and_abstract.search`), buscar **(Fenómeno ampliado) $\land$ (Contexto VR/MR/AR/HMD genérico)**, y complementar con una segunda pasada `fulltext.search` / Europe PMC restringida a secciones de métodos (o filtrada en Etapa 2) para verificar instrumento y modelo comercial exacto en el texto completo.
2. **Corregir los tres bloques léxicos (eliminando el *Brand Seeding Bias*):**
   - **Bloque Fenómeno (ampliado):**
     ```text
     ("cybersickness" OR "cyber sickness" OR "cyber-sickness" OR "VR sickness"
      OR "virtual reality sickness" OR "AR sickness" OR "MR sickness" OR "XR sickness"
      OR "simulator sickness" OR "visually induced motion sickness" OR "VIMS"
      OR ("motion sickness" AND ("virtual reality" OR "mixed reality" OR "augmented reality" OR "passthrough" OR "head-mounted")))
     ```
   - **Bloque Hardware (estrictamente neutral por categoría tecnológica; reservar diccionario exhaustivo de >40 modelos comerciales para el parser de texto completo en Etapa 2, no para sesgar la API en Etapa 1):**
     ```text
     ("head-mounted display" OR "head mounted display" OR "HMD" OR "HMDs"
      OR "VR headset" OR "AR headset" OR "MR headset" OR "XR headset"
      OR "virtual reality" OR "mixed reality" OR "passthrough" OR "smart glasses")
     ```
   - **Desacople recomendado de Instrumentos entre RQ1/RQ2 y RQ3 (o ampliación explícita):**
     - Incluir en la extracción **`CSQ-VR`** (*Cybersickness in Virtual Reality Questionnaire*), **`MISC`** (*Misery Scale* / *Motion Illness Symptoms Classification*) y **`MSAQ`** además de **`SSQ`**, **`VRSQ`** y **`FMS`**. Todos ellos alimentan sin sesgo la auditoría de hardware (**RQ1** y **RQ2**), mientras que **RQ3** analiza cada escala en su propio panel separado sin mezclarlas.
3. **Decisión limpia sobre el idioma:**
   - Restringir formalmente la elegibilidad a **artículos en inglés** (`language:en` en OpenAlex / `LANG:"eng"` en Europe PMC) y declarar la exclusión de otros idiomas como limitación estándar PRISMA-ScR, **o bien** ejecutar una consulta espejo completa en español y auditar su cobertura separadamente. No mantener inclusión nominal del español con query exclusivamente en inglés.
4. **Filtros deterministas obligatorios por API y eliminación del muestreo >150:**
   - **OpenAlex:** filtrar `from_publication_date:2020-01-01,to_publication_date:2026-12-31,is_paratext:false,is_retracted:false,type:article|proceedings-article|preprint` y clasificar `peer_reviewed` inspeccionando `type` / `type_crossref` + `primary_location.source.type` (`journal` o `conference` con revisión por pares $\neq$ `repository` / `posted-content`), **nunca** asumiendo `openalex == peer_reviewed`.
   - **Europe PMC:** incluir `FIRST_PDATE:[2020-01-01 TO 2026-12-31] AND OPEN_ACCESS:y AND HAS_FT:y NOT SRC:PAT`, etiquetando `SRC:PPR` como `peer_reviewed = false`.
   - **arXiv:** ampliar categorías a `cat:cs.HC OR cat:cs.GR OR cat:cs.CV OR cat:cs.MM OR cat:cs.RO OR cat:eess.IV` con filtro `submittedDate:[202001010000 TO 202612312359]`.
   - **Cobertura 100% sin submuestreo:** Eliminar de la Sección 4 la cláusula de muestreo estratificado si $N > 150$. Cubrir el **100% de los estudios elegibles con texto completo OA recuperable** y registrar en PRISMA 2020 la categoría exacta `Reports not retrieved (Bronze OA behind WAF / broken link / no full-text XML-PDF)`.

---

### MR-02 — Normalización relacional del esquema en tres tablas y tipado estricto (Resuelve `FB-04`, `FB-05`, `FB-06`, `FB-08`, `Extra E`)

Reemplazar el diseño actual de 2 tablas planas por **3 tablas relacionales normalizadas** en `data/`:
1. **`data/hmd_specs_2020_2026.csv`** (Nivel Dispositivo — `1 fila = 1 modelo de HMD comercial`).
2. **`data/studies_audit.csv`** (Nivel Estudio — `1 fila = 1 estudio empírico único`; **unidad de análisis exclusiva para PRISMA y RQ2**, evitando todo doble conteo).
3. **`data/study_arms_outcomes.csv`** (Nivel Brazo $\times$ Instrumento — `1 fila = 1 condición/brazo experimental × 1 instrumento reportado`; **unidad de análisis para RQ3**, y agregada por `(study_id, hmd_id)` único para **RQ1**).

#### A. Cambios concretos de columnas en `data/hmd_specs_2020_2026.csv`

| Acción | Columna Nueva / Modificada | Tipo / Enum | Regla Metodológica Estricta |
| :--- | :--- | :--- | :--- |
| **Reemplazar** `fov_h_deg` + `fov_source_type` | `fov_claimed_deg` + `fov_claimed_axis` | `float/NR` + enum (`horizontal` · `diagonal` · `unspecified` · `NR`) | Separa la cifra publicitaria del fabricante y explicita si declaró diagonal u horizontal. |
| **Agregar** | `fov_h_rendered_hmdq_deg`, `fov_v_rendered_hmdq_deg`, `stereo_overlap_deg` | `float/NR` | Valores geométricos objetivos del *frustum* OpenVR/OpenXR (`risa2000/hmdq` o equivalente documentado). Nunca mezclar con marketing. |
| **Agregar** | `fov_h_optical_measured_deg` | `float/NR` | Solo para mediciones goniométricas/banco óptico publicadas en literatura revisada por pares (con `eye_relief_mm` en notas). |
| **Reemplazar** `ppd_value` | `ppd_peak_claimed` y `ppd_geom_h_calc` | `float/NR` | `ppd_peak_claimed`: pico central oficial; `ppd_geom_h_calc`: calculado por script como `res_w_px / fov_h_rendered_hmdq_deg` cuando exista. |
| **Reemplazar** `max_refresh_hz` | `refresh_rates_supported_hz` + `is_refresh_configurable` | `string` (ej. `"72|80|90|120"`) + `bool` | Permite determinar automáticamente si `rep_refresh_actual` es aplicable (`true`) o fijo (`NA`). |
| **Reemplazar** `weight_g_stock` | `weight_g_visor_only`, `weight_g_full_headworn`, `weight_g_external_pack` | `int/NR` | Separa peso de chasis sin correa, peso total sobre la cabeza con correa estándar y paquete externo cableado (ej. batería Vision Pro). |
| **Agregar** | `ipd_range_mm` | `string/NR` | Rango físico soportado (ej. `"58-68"`, `"fixed_63"`). |
| **Agregar** | `spec_notes` y `secondary_source_url` | `string`, `url/NR` | Trazabilidad separada para fuente oficial del fabricante (`source_url`) y fuente metrológica independiente (`secondary_source_url`) + cambios de firmware. |

#### B. Esquema concreto de `data/studies_audit.csv` (Nivel Estudio — `PK: study_id`)

Conserva metadatos bibliográficos verificados (`study_id`, `doi`, `arxiv_id`, `doi_verified`, `source_db`, `publication_year`, `data_collection_year` [`int/NR`], `venue_type` [`journal` · `conference` · `preprint_repo`], `peer_reviewed` [`bool`], `kin_cluster_id` [para agrupar estudios de un mismo proyecto sin solapamiento de sujetos], `n_total_enrolled`, `n_total_analyzed`, `n_total_dropouts`, `mean_age`, `female_pct`, `design_type` [`between_subjects` · `within_subjects` · `mixed_factorial` · `single_arm`], `experimental_intent` [`provocation_induction` · `mitigation_intervention` · `application_evaluation`]), más los indicadores de completitud de reporte técnico auditados a nivel estudio (ver `MR-03`) y `quote_reporting_evidence` (JSON/texto estructurado por ítem), `fulltext_url`, `fulltext_format` (`jats_xml` · `pdf` · `html`), `extraction_model`, `prompt_hash` y `human_audit_status`.

#### C. Esquema concreto de `data/study_arms_outcomes.csv` (Nivel Brazo $\times$ Instrumento — `PK: (study_id, arm_id, instrument, score_timing)`)

| Columna | Tipo / Enum | Regla Metodológica Estricta |
| :--- | :--- | :--- |
| `study_id` | `string` (`FK`) | Referencia a `studies_audit.csv` (`S001`, ...). |
| `arm_id` | `string` | Identificador del brazo/condición experimental (`A1`, `A2`, ...). |
| `cohort_group_id` | `string` | Identifica qué brazos comparten exactamente los mismos participantes humanos (en diseños *within-subjects*, `A1` y `A2` llevan el mismo `cohort_group_id = C1`). |
| `n_arm_analyzed` | `int` | Tamaño muestral efectivo **de ese brazo específico** (nunca copiar `n_total` del paper si es *between-subjects*). |
| `n_arm_dropouts` | `int/NR` | Abandonos por mareo en ese brazo + `dropout_handling` (`excluded` · `imputed_locf` · `measured_at_termination` · `none_zero` · `NR`). |
| `hmd_model_reported` / `hmd_id` | `string` / `string` (`FK`) | Modelo literal y clave foránea a `hmd_specs_2020_2026.csv`. |
| `execution_connection_mode` | enum | `native_standalone` · `pcvr_wired_native_dp` · `pcvr_usb_compressed_link` · `pcvr_wireless_streaming` · `console_tethered` · `ar_standalone` · `NR`. |
| `refresh_hz_configured` | `float/NR` | Frecuencia efectivamente configurada en ese brazo (`NR` si no se declara). |
| `mode_vr_mr` | enum | `vr_opaque` · `mr_video_passthrough` · `ar_optical_seethrough` · `NR` (prohibir `mixed` si se puede desglosar por brazo). |
| `locomotion_type` | enum | `stationary_no_vection` · `passive_optic_flow_coaster_360` · `teleport` · `continuous_controller` · `seated_vehicle_active` · `physical_walking` · `redirected_walking` · `mixed` · `NR`. |
| `posture` / `mitigation_active` | enum / `bool` | Postura física (`seated` · `standing` · `walking` · `supine` · `NR`) y si ese brazo aplica una técnica activa de mitigación (ej. *FOV vignetting*, *rest frame*). |
| `exposure_min` | `float/NR` | Duración planificada/efectiva de exposición del brazo en minutos. |
| `instrument` | enum | Un solo instrumento por fila: `SSQ` · `VRSQ` · `FMS` · `CSQ_VR` · `MISC` · `MSAQ`. |
| `scale_formula_enum` | enum cerrado | `SSQ_kennedy_weighted_0_235.62` · `SSQ_raw_sum_0_48` · `SSQ_item_mean_0_3` · `SSQ_subscale_sum_misweighted_0_651.84` · `SSQ_subscale_mean_0_217.28` · `SSQ_likert_1_4_variant` · `SSQ_unspecified_ambiguous` · `VRSQ_kim_0_100` · `VRSQ_raw_0_27` · `FMS_0_20` · `FMS_0_10` · `CSQ_VR_6_42` · `MISC_0_10` · `other_documented`. |
| `score_timing` | enum cerrado | `post_absolute` · `delta_post_minus_pre` · `in_situ_peak` · `in_situ_mean` · `in_situ_final` · `pre_baseline`. |
| `score_mean`, `score_sd` | `float/NR` | **Exclusivamente** media aritmética y desvío estándar (convertir `SE` a `SD = SE * sqrt(n_arm_analyzed)` por script dejando registro en `sd_converted_from_se = bool`, nunca a mano). |
| `score_median`, `score_iqr` | `float/NR` | **Exclusivamente** mediana y rango intercuartílico (`Q3 - Q1`, o `q1`/`q3` separados). Jamás mezclar con `score_mean`. |
| `score_source_location` | enum + `string` | `prose` · `table` (`Table 2`) · `supplement_csv` (prohibir extracción visual aproximada desde figuras sin etiquetas numéricas impresas; marcar `figure_only_unextractable`). |
| `quote_hardware` | `string` ($\le 400$ chars) | Subcadena literal exacta del artículo donde se declara el HMD de ese brazo. |
| `quote_outcome` | `string` ($\le 400$ chars) | Subcadena literal exacta (o fila serializada de tabla XML/texto) donde figura el puntaje extraído. |

---

### MR-03 — Reemplazo de `reporting_score_0_5` por un Índice de Completitud Ajustado por Aplicabilidad (`RCI_pct`) con lógica ternaria (Resuelve `FB-03`)

Reemplazar los 5 booleanos crudos por **7 indicadores ternarios atómicos** (`1 = reported`, `0 = not_reported`, `NA = not_applicable_by_hardware`), donde los estados `NA` se determinan **determinísticamente por script cruzando contra `Dataset A`**:

1. `rep_execution_mode` (`1` / `0` / `NA`): ¿Declara modo de ejecución/conexión (`standalone` nativo vs. Link USB vs. Wi-Fi streaming)? (`NA` si el visor es exclusivamente `tethered_pcvr`, `tethered_console` o puramente `standalone` sin modo PCVR).
2. `rep_display_mode_vr_mr` (`1` / `0` / `NA`): ¿Declara explícitamente si operó en entorno virtual opaco vs. *passthrough* / AR? (`NA` si `passthrough_type == none`). Cumple la promesa hoy rota de RQ2 (línea 21).
3. `rep_refresh_configured` (`1` / `0` / `NA`): ¿Declara la frecuencia de refresco configurada en el experimento? (`NA` si en `Dataset A` `is_refresh_configurable == false`, aunque puede registrarse aparte si citó los Hz fijos).
4. `rep_render_fps_or_reprojection` (`1` / `0`): ¿Reporta *frame rate* efectivo verificado en ejecución, caída de frames o estado de reproyección/interpolación (`ASW`/`AppSW`/`Motion Smoothing`)? *(Aplicable al 100% de los estudios)*.
5. `rep_ipd_handling` (`1` / `0` / `NA`): ¿Reporta medición/ajuste mecánico o por software del IPD de los participantes? (`NA` solo si `ipd_mechanism == fixed` sin ajuste de software, salvo que declare exclusión por rango IPD).
6. `rep_optics_eye_relief_fov` (`1` / `0`): ¿Reporta configuración óptica del HMD (FOV de software/renderizado, ajuste de *eye relief*/espaciador facial o insertos graduados acoplados al visor)? *(Regla explícita: la frase genérica "visión normal o corregida a normal" de los sujetos **NO** activa este indicador; eso va en `participant_vision_screened`)*.
7. `rep_ergonomics_accessories_weight` (`1` / `0`): ¿Reporta tipo de correa (estándar vs. rígida/halo/contrapeso) o masa/accesorios adicionales montados sobre el HMD (sensores EEG, *eye-tracker* add-on, cables/baterías en cabeza)?

**Fórmula programática del índice (`scripts/03_analyze_and_plot.py`):**
$$\text{RCI}_{\text{pct}} = 100 \times \frac{\sum_{k=1}^{7} \mathbb{I}(\text{rep}_k = 1)}{\sum_{k=1}^{7} \mathbb{I}(\text{rep}_k \in \{0, 1\})}$$
Además, registrar como variable binaria avanzada separada (fuera del denominador básico para no sesgar estudios clínicos) `rep_mtp_latency_measured` (`bool`: medición instrumental de latencia *motion-to-photon* o de *passthrough*).

---

### MR-04 — Validaciones automáticas anti-corrupción psicométrica (Resuelve `FB-04`)

Incorporar en el validador determinista (`scripts/02_validate_schema.py`) reglas duras de rechazo/alerta antes de cualquier análisis de RQ3:
1. **Chequeo de cotas matemáticas por variante:**
   - Si `scale_formula_enum == SSQ_kennedy_weighted_0_235.62` $\implies 0 \le \text{score\_mean} \le 235.62$ (si `score_timing == post_absolute`) o $-235.62 \le \text{score\_mean} \le 235.62$ (si `delta_post_minus_pre`). Valores $> 235.62$ disparan reclasificación obligatoria a `SSQ_subscale_sum_misweighted_0_651.84`.
   - Si `scale_formula_enum == SSQ_raw_sum_0_48` $\implies 0 \le \text{score\_mean} \le 48.0$.
   - Si `scale_formula_enum == VRSQ_kim_0_100` $\implies 0 \le \text{score\_mean} \le 100.0$.
   - Si `scale_formula_enum == FMS_0_20` $\implies 0 \le \text{score\_mean} \le 20.0$; si `FMS_0_10` $\implies 0 \le \text{score\_mean} \le 10.0$.
2. **Prohibición estricta de mezcla en RQ3:** `scripts/03_analyze_and_plot.py` solo puede graficar juntos registros que coincidan simultáneamente en `(instrument, scale_formula_enum, score_timing)` y cuya medida central sea del mismo tipo (`score_mean` separado de `score_median`). Estudios clasificados como `SSQ_unspecified_ambiguous` (cuando el artículo solo dice *"SSQ score = 18.4"* sin citar fórmula ni permitir deducir inequívocamente si es Kennedy `0–235.62` o suma cruda `0–48`) **deben aislarse en una categoría `ambiguous_excluded_from_pooling`** y contabilizarse como hallazgo adicional de mala práctica de reporte en RQ2.

---

### MR-05 — Corrección del plan estadístico de RQ1 y RQ3: fin de la pseudorreplicación y ajuste por truncamiento derecho (Resuelve `FB-05`, `Extra D`)

1. **Unidades de análisis desacopladas por pregunta:**
   - **RQ1 ( Cuotas de hardware):** Unidad primaria = par único `(study_id, hmd_id)` (un estudio con 4 condiciones de locomoción en `Meta Quest 3` cuenta como **1 estudio con Quest 3**, complementado secundariamente por el total de participantes únicos expuestos a ese visor `sum(n_unique_per_hmd)`).
   - **RQ2 (Completitud de reporte):** Unidad exclusiva = `study_id` en `studies_audit.csv` ($1\text{ paper} = 1\text{ observación}$).
   - **RQ3 (Distribución de puntajes):** Unidad descriptiva = brazo homogéneo en `study_arms_outcomes.csv`, pero:
     - **Eliminar los tests de Mann-Whitney y Kruskal-Wallis sobre brazos agrupados sin estructura jerárquica.**
     - Presentar visualizaciones descriptivas estratificadas (*raincloud plots* / *forest plots* ordenados donde el área de cada punto sea proporcional a `n_arm_analyzed`, distinguiendo `mitigation_active == false` de `true` y `passive_optic_flow` de locomoción activa).
     - Si se desea contraste inferencial exploratorio cuando haya $\ge 10$ **estudios independientes** por grupo, emplear **meta-regresión multinivel de efectos aleatorios** (ej. `rma.mv` / modelo lineal mixto ponderado por varianza inversa $w_i = n_i / SD_i^2$ con intercepto aleatorio por `study_id` y `cohort_group_id`, o *cluster-robust wild bootstrap*), y aislar en una sub-tabla específica de alto valor los **estudios intra-papel *head-to-head* multi-HMD** (estudios que compararon $\ge 2$ visores bajo exactamente el mismo estímulo y protocolo).
2. **Corrección del truncamiento derecho (*Right-Censoring*) en el cálculo de rezago de hardware (RQ1):**
   - El rezago bruto $\text{Lag} = \text{publication\_year} - \text{release\_year}$ está matemáticamente truncado por arriba en visores recientes (un visor lanzado en 2024 no puede tener $\text{Lag} > 2$ en un corpus que cierra en 2026, mientras uno de 2019 puede tener $\text{Lag} = 7$).
   - **Regla correctiva:** (a) Analizar la edad del hardware **condicionada al año de publicación** $t \in [2020, 2026]$ (ej. *"en los estudios publicados en 2025, ¿cuál fue la mediana de antigüedad del visor utilizado y qué % usó hardware con $\le 2$ años desde su lanzamiento vs. $\ge 4$ años?"*), y (b) comparar `peer_reviewed == true` vs. `false` controlando por `data_collection_year` cuando esté reportado para no confundir demora editorial con obsolescencia de laboratorio.

---

### MR-06 — Gobernanza agéntica determinista, deduplicación de cohortes y validación humana con criterio *Stop/Go* (Resuelve `FB-08`, `FB-09`, `Extra C`, `Extra F`)

1. **Deduplicación en tres niveles (incluyendo *Kin Studies* Conferencia $\rightarrow$ Revista):**
   - Nivel 1: `DOI` normalizado y enlace `arXiv ID` $\leftrightarrow$ `DOI` vía OpenAlex/Crossref (`locations` / `alternate_ids`), **sin exigir mismo año** (un preprint de arXiv 2023 suele publicarse con DOI de revista en 2024 o 2025).
   - Nivel 2: Similitud de título + intersección de autores ($\ge 2$ autores en común o mismo primer/último autor).
   - Nivel 3 (*Cohort Overlap Check*): Agrupar en `kin_cluster_id` pares de artículos del mismo grupo de investigación (mismo último autor/afiliación + mismo HMD + tamaño muestral $N$ idéntico o anidado) para inspección humana obligatoria al 100%, evitando contar dos veces una extensión *IEEE VR* $\rightarrow$ *IEEE TVCG* o dos análisis (ej. EEG + cuestionarios) sobre la misma sesión experimental.
2. **Auditoría humana en dos fases con métricas corregidas por azar y regla *Stop/Go*:**
   - **Fase Screening:** Auditar manualmente una muestra aleatoria estratificada de **al menos 100 registros excluidos** en Título/Abstract y **el 30% (mínimo 30) de los excluidos en Texto Completo**. Umbral *Stop/Go*: sensibilidad (*recall*) del agente $\ge 95\%$; si se detecta $>5\%$ de falsos negativos elegibles entre los excluidos de texto completo, revisar manualmente el 100% de los descartes de esa etapa.
   - **Fase Extracción:** Separar estrictamente el **20% aleatorio puro** (para estimar sin sesgo la calidad del corpus) de la **verificación dirigida del 100% de *outliers*, `SSQ_unspecified_ambiguous` y clusters `kin_cluster_id`**. Reportar **$\kappa$ de Cohen y AC1 de Gwet** (robusto ante prevalencias extremas en `rep_*`) para variables categóricas/ternarias, e **ICC(2,1) + tasa de coincidencia exacta a $\pm 0.01$** para variables numéricas. Umbral *Stop/Go*: si cualquier columna presenta $\kappa \text{ o AC1} < 0.80$ o exactitud numérica $< 95\%$ en el 20% aleatorio, **esa columna debe auditarse manualmente en el 100% del corpus** antes de generar tablas o gráficos.
3. **Pre-registro congelado e higiene de repositorio:**
   - Unificar el nombre del archivo en raíz (`protocol.md` en disco vs. `PROTOCOL.md` citado en documentación; en Linux/CI es *case-sensitive*).
   - Versionar en el repositorio el archivo exacto de `prompts/` y el `JSON Schema` de extracción con `temperature = 0` y `seed` fijo, y registrar la versión congelada `v1.0` del protocolo en **OSF Registries** (o *tag* inmutable archivado en Zenodo con timestamp previo a la corrida de `scripts/01_fetch_corpus.py`).

---

## 3. Riesgos que pueden quedar como limitaciones declaradas

Una vez corregidas las fallas bloqueantes de las Secciones 1 y 2, subsisten seis amenazas estructurales que **no invalidan el estudio** —porque son inherentes a un diseño observacional reproducible basado en literatura *open-access*—, pero que un revisor de *IEEE TVCG* o *Frontiers in Virtual Reality* exigirá ver declaradas con precisión técnica (e idealmente dimensionadas cuantitativamente):

### RL-01 — Sesgo editorial y disciplinar del filtro *Open-Access* (*APC & Green-OA Asymmetry*)
- **Naturaleza del riesgo:** Las actas cerradas de congresos troncales de HCI/VR (*IEEE VR*, *ISMAR*, *ACM CHI*, *VRST*) tienen menor tasa de acceso abierto directo en PMC/OpenAlex que revistas *Gold OA* con APC (*Frontiers in Virtual Reality*, *MDPI Sensors/Applied Sciences*, *JMIR*, *PLOS ONE*), salvo cuando los autores depositan copia verde en arXiv, HAL o repositorios institucionales. Esto puede sobre-representar estudios aplicados/clínicos frente a experimentos de ingeniería óptica o locomoción pura.
- **Cómo blindarlo como limitación aceptable:** No declararlo solo en prosa genérica; **cuantificar en el flujo PRISMA** cuántos registros superaron el *screening* de título/abstract pero fueron excluidos por *paywall* o *Bronze OA no recuperable*, desglosados por editorial (`IEEE`, `ACM`, `Elsevier`, `Springer`) y año. Esa tabla convierte la limitación en evidencia meta-científica valiosa.

### RL-02 — Confusión causal residual por intensidad de flujo óptico y tarea (*Stimulus-Hardware Confounding*)
- **Naturaleza del riesgo:** Aun estratificando por `locomotion_type`, `visual_motion_agency` y `mitigation_active`, la severidad del *cybersickness* está dominada por parámetros finos del contenido virtual (aceleración angular, frecuencia espacial de texturas, perfil de colisión, tarea cognitiva) que no son comparables entre laboratorios independientes. Por ejemplo, si `Meta Quest 2/3` se usa masivamente en estudios clínicos de rehabilitación tranquila y un visor PCVR de nicho se usa en simuladores de combate aéreo, la diferencia bruta de SSQ refleja el dominio de aplicación, no la óptica.
- **Cómo blindarlo como limitación aceptable:** Mantener prohibición absoluta de lenguaje causal entre visores en el corpus general, enfatizar que RQ3 describe *distribuciones observadas en la literatura publicada*, y contrastar esas tendencias con el subconjunto interno de estudios *multi-HMD head-to-head* (donde el estímulo sí estuvo controlado intra-estudio).

### RL-03 — Brecha epistémica entre omisión de reporte y omisión experimental (*Reporting $\neq$ Lab Practice*)
- **Naturaleza del riesgo:** Un valor `0` (*Not Reported*) en `rep_ipd_handling` o `rep_refresh_configured` demuestra que el manuscrito publicado carece de información crítica para su reproducibilidad técnica, pero no prueba que los experimentadores hayan olvidado ajustar el IPD en el laboratorio (a menudo se omite por límites de páginas en formatos cortos de conferencia de 4–8 páginas).
- **Cómo blindarlo como limitación aceptable:** Encuadrar estrictamente RQ2 como **auditoría de reproducibilidad documental publicada** (análoga a auditorías CONSORT/ARRIVE) y controlar descriptivamente `RCI_pct` por tipo de publicación (`journal` vs. `conference` con límite estricto de extensión).

### RL-04 — Sesgo geocultural e idiomático en hardware y psicometría regional
- **Naturaleza del riesgo:** Restringir la búsqueda al inglés (o inglés/español) excluye literatura empírica publicada en coreano, japonés y mandarín en revistas nacionales de ergonomía, optometría y *human factors*. Esto afecta asimétricamente la cuota real de visores con fuerte penetración asiática (`Pico`, `DPVR`, `HTC`) y estudios con `VRSQ` (desarrollado en Corea por Kim et al., 2018, con amplia adopción local en revistas no anglófonas).
- **Cómo blindarlo como limitación aceptable:** Declarar explícitamente que las cuotas de RQ1 representan el **ecosistema científico internacional indexado en inglés** y no la cuota global de investigación regional no anglófona.

### RL-05 — Variabilidad anatómica sujeto-visor no capturable por especificaciones estáticas (`Dataset A`)
- **Naturaleza del riesgo:** Incluso con mediciones independientes de `hmdq` y peso verificado, el FOV óptico efectivo, la claridad fuera de eje (*sweet spot*), las fugas de luz y la presión cigomática/frontal varían significativamente dentro de un mismo modelo según la morfología craneofacial del participante (puente nasal, profundidad orbitaria, distancia interpupilar fuera del rango mecánico 58–68 mm, especialmente en mujeres y adolescentes; Stanney et al., 2020).
- **Cómo blindarlo como limitación aceptable:** Declarar que `Dataset A` parametriza las propiedades nominales/geométricas del sistema óptico-mecánico de referencia, no el acoplamiento antropométrico individual sujeto-dispositivo.

### RL-06 — Censura temporal por latencia del ciclo editorial para HMDs lanzados en 2025–2026 (*Publication Lag Right-Truncation*)
- **Naturaleza del riesgo:** Entre la salida comercial de un HMD, su compra presupuestaria universitaria, la aprobación del comité de ética (IRB), la recolección de datos y la publicación *peer-reviewed* transcurren típicamente 12 a 24 meses. Por ello, los visores comerciales lanzados en 2025–2026 estarán estructuralmente sub-representados en revistas con revisión por pares al corte del `2026-12-31` (apareciendo primero en `arXiv`).
- **Cómo blindarlo como limitación aceptable:** Declarar la censura por latencia editorial del último bienio y utilizar precisamente la estratificación `peer_reviewed == false` (*preprints*) vs. `true` para mostrar la "ola entrante" de adopción de hardware 2025–2026.

---

## Referencias Metodológicas Clave Citadas en esta Auditoría

1. **Kennedy, R. S., Lane, N. E., Berbaum, K. S., & Lilienthal, M. G. (1993).** Simulator Sickness Questionnaire: An enhanced method for quantifying simulator sickness. *The International Journal of Aviation Psychology*, 3(3), 203–220.
2. **Bouchard, S., Robillard, G., & Renaud, P. (2007).** Revising the factor structure of the Simulator Sickness Questionnaire. *Annual Review of CyberTherapy and Telemedicine*, 5, 128–137.
3. **Keshavarz, B., & Hecht, H. (2011).** Validating an efficient method to quantify motion sickness. *Human Factors*, 53(4), 415–426.
4. **Bos, J. E., MacKinnon, S. N., & Patterson, A. (2005).** Motion sickness symptoms in a ship motion simulator: Effects of inside, outside, and no view. *Aviation, Space, and Environmental Medicine*, 76(12), 1111–1118. (Actualizado como MISC en **Reuten, A. J. C., et al., 2021**).
5. **Kim, H. K., Park, J., Choi, Y., & Choe, M. (2018).** Virtual reality sickness questionnaire (VRSQ): Motion sickness measurement index in a virtual reality environment. *Applied Ergonomics*, 69, 66–73.
6. **Tricco, A. C., et al. (2018).** PRISMA Extension for Scoping Reviews (PRISMA-ScR): Checklist and Explanation. *Annals of Internal Medicine*, 169(7), 467–473.
7. **Bimberg, P., Weissker, T., & Kulik, A. (2020).** On the usage of the Simulator Sickness Questionnaire for virtual reality research. *2020 IEEE Conference on Virtual Reality and 3D User Interfaces Abstracts and Workshops (VRW)*, 464–467.
8. **Stanney, K., Fidopiastis, C., & Foster, L. (2020).** Virtual reality is sexist: But it does not have to be. *Frontiers in Robotics and AI*, 7, 4.
9. **Saredakis, D., Szpak, A., Birckhead, B., Keage, H. A., Rizzo, A., & Loetscher, T. (2020).** Factors associated with virtual reality sickness in head-mounted displays: A systematic review and meta-analysis. *Frontiers in Human Neuroscience*, 14, 96.
10. **Brown, P., Spronck, P., & Powell, W. (2022).** The simulator sickness questionnaire, and the erroneous zero baseline assumption. *Frontiers in Virtual Reality*, 3, 945800.
11. **Kourtesis, P., Linnell, J., Amir, R., Argelaguet, F., & MacPherson, S. E. (2023).** Cybersickness in Virtual Reality Questionnaire (CSQ-VR): A validation and comparison against SSQ and VRSQ. *Virtual Worlds*, 2(1), 16–35.
