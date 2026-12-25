# Etapa 3A — Informe Piloto de Volumen, Deduplicación y Disponibilidad OA

- **Fecha de ejecución:** 2026-12-25 21:15 UTC
- **Protocolo de referencia:** `protocol.md` v1.0 (Secciones 3.1, 3.2 y 3.3)
- **Script reproducible:** `scripts/01_fetch_corpus.py` (Python stdlib, sin descargas de PDF ni extracción LLM)
- **Catálogo deduplicado:** `data/raw/candidates_dedup.csv` (**3,021** registros únicos)

> **Nota técnica sobre OpenAlex API:** La taxonomía actual de OpenAlex rechaza `type:proceedings-article` con HTTP 400 e indica usar el tipo canónico `type:conference-paper` para actas de conferencias indexadas desde Crossref. El filtro aplicado fue `type:article|conference-paper|preprint`.

---

## 1. Volumen Recuperado por Fuente y Deduplicación (Niveles 1 y 2)

| Fuente API | Campo de Búsqueda | Registros Reportados | Registros Descargados | Archivo Crudo |
| :--- | :--- | ---: | ---: | :--- |
| **OpenAlex API** | `title_and_abstract.search` | 2,974 | 2,974 | `data/raw/openalex_raw.jsonl` |
| **Europe PMC API** | `TITLE_ABS` (+ `OPEN_ACCESS:y AND HAS_FT:y`) | 466 | 466 | `data/raw/europe_pmc_raw.jsonl` |
| **arXiv API** | `ti:` / `abs:` (6 categorías CS/EESS) | 122 | 122 | `data/raw/arxiv_raw.jsonl` |
| **Total crudo combinado** | — | — | **3,562** | — |
| **Duplicados eliminados (Nivel 1 + Nivel 2)** | DOI / arXiv ID / PMCID / Título+Autores | — | **-541** | — |
| **Catálogo único deduplicado (`candidates_dedup.csv`)** | — | — | **3,021** | `data/raw/candidates_dedup.csv` |

### Detalle de fusiones por regla de deduplicación

| Regla de Deduplicación | Fusiones |
| :--- | ---: |
| `level1_arxiv_id` | 83 |
| `level1_doi` | 433 |
| `level1_pmcid` | 3 |
| `level2_exact_title_authors` | 14 |
| `level2_fuzzy_title_authors` | 8 |

### Solapamiento entre fuentes tras deduplicación

| Combinación de Fuentes (`sources_found`) | Candidatos Únicos | % del Corpus |
| :--- | ---: | ---: |
| `openalex` | 2,434 | 80.6% |
| `europe_pmc|openalex` | 409 | 13.5% |
| `arxiv|openalex` | 111 | 3.7% |
| `europe_pmc` | 56 | 1.9% |
| `arxiv` | 11 | 0.4% |

---

## 2. Desglose por Año (2020–2026) y Revisión por Pares (`peer_reviewed`)

| Año | `peer_reviewed = true` | `peer_reviewed = false` | Total Año | % del Total |
| :---: | ---: | ---: | ---: | ---: |
| **2020** | 225 | 8 | **233** | 7.7% |
| **2021** | 270 | 9 | **279** | 9.2% |
| **2022** | 283 | 6 | **289** | 9.6% |
| **2023** | 314 | 16 | **330** | 10.9% |
| **2024** | 462 | 31 | **493** | 16.3% |
| **2025** | 565 | 60 | **625** | 20.7% |
| **2026** | 671 | 101 | **772** | 25.6% |
| **Total** | **2,790** (92.4%) | **231** (7.6%) | **3,021** | **100.0%** |

### Distribución por tipo de venue (`venue_type`)

| `venue_type` | Candidatos Únicos | % |
| :--- | ---: | ---: |
| `journal` | 1,867 | 61.8% |
| `conference` | 923 | 30.6% |
| `preprint_repo` | 231 | 7.6% |

---

## 3. Disponibilidad Real de Texto Completo Abierto

### 3.1 Conteos totales por canal (no excluyentes — un paper puede existir en más de un canal)

| Canal de Acceso Abierto | Candidatos con Acceso | % del Corpus Deduplicado |
| :--- | ---: | ---: |
| **Europe PMC XML JATS confirmado** (`has_epmc_jats_xml = true`) | **465** | 15.4% |
| **arXiv PDF directo** (`has_arxiv_pdf = true`, incluye preprints enlazados a papers publicados) | **129** | 4.3% |
| **Con PMCID detectado** (Europe PMC u OpenAlex `ids.pmcid`) | 499 | 16.5% |
| **Gold / Diamond / Hybrid OA con URL directa a PDF en OpenAlex** | 1,141 | 37.8% |
| **Green OA con enlace a repositorio abierto** (excluyendo EPMC JATS) | 652 | 21.6% |

### 3.2 Cascada jerárquica mutuamente excluyente (`oa_access_tier`, suma = 100%)

| Nivel Jerárquico (`oa_access_tier`) | `peer_reviewed = true` | `peer_reviewed = false` | Total | % del Corpus |
| :--- | ---: | ---: | ---: | ---: |
| 1. Europe PMC XML JATS estructurado (prioridad máxima) | 465 | 0 | **465** | 15.4% |
| 2. arXiv PDF directo (no cubierto en EPMC JATS) | 84 | 45 | **129** | 4.3% |
| 3. Gold / Diamond / Hybrid OA con enlace directo a PDF | 728 | 5 | **733** | 24.3% |
| 4. Green OA en repositorio abierto con enlace directo | 238 | 138 | **376** | 12.4% |
| 5. OA nominal (Gold/Hybrid/Green) sin URL directa a PDF (solo landing/DOI) | 152 | 11 | **163** | 5.4% |
| 6. Bronze OA (sin licencia abierta — alto riesgo de WAF/403) | 100 | 0 | **100** | 3.3% |
| 7. Paywall / Closed Access (sin copia OA recuperable) | 1,023 | 32 | **1,055** | 34.9% |
| **Subtotal recuperable programáticamente con enlace directo (Niveles 1–4)** | — | — | **1,703** | **56.4%** |
| **Subtotal Paywall + Bronze OA con riesgo WAF (Niveles 6–7)** | — | — | **1,155** | **38.2%** |

### 3.3 Desglose de estatus OA nativo de OpenAlex (`oa_status_openalex`)

| `oa_status_openalex` | Candidatos | % |
| :--- | ---: | ---: |
| `closed` | 1,059 | 35.1% |
| `gold` | 741 | 24.5% |
| `green` | 457 | 15.1% |
| `hybrid` | 381 | 12.6% |
| `diamond` | 204 | 6.8% |
| `bronze` | 112 | 3.7% |
| `not_in_openalex` | 67 | 2.2% |

### 3.4 Principales editoriales en Paywall / Bronze OA (anticipo de PRISMA `Reports not retrieved`)

| Editorial (`publisher`) | Paywall / Bronze OA | % de No Recuperables |
| :--- | ---: | ---: |
| IEEE | 417 | 36.1% |
| Springer Nature | 180 | 15.6% |
| ACM | 108 | 9.4% |
| Elsevier | 89 | 7.7% |
| Unknown / Other | 83 | 7.2% |
| Taylor & Francis | 60 | 5.2% |
| SAGE | 24 | 2.1% |
| Wiley | 15 | 1.3% |
| Mary Ann Liebert, Inc. | 10 | 0.9% |
| SPIE | 9 | 0.8% |
| Lippincott Williams & Wilkins | 8 | 0.7% |
| JMIR | 8 | 0.7% |

---

## 4. Muestra Aleatoria de 15 Títulos y Abstracts (`seed=42`) para Inspección de Precisión/Ruido

### 1. [C2620] Floor-vibration VR: Mitigating Cybersickness Using Whole-body Tactile Stimuli in Highly Realistic Vehicle Driving Experiences
- **Año:** 2021 · **Peer-reviewed:** `true` (`journal`) · **Fuentes:** `openalex` · **Acceso:** `gold_hybrid_oa_direct` (`oa_status=hybrid`)
- **Venue / Editorial:** IEEE Transactions on Visualization and Computer Graphics (IEEE) · DOI: `10.1109/tvcg.2021.3067773`
- **Abstract:** This work addresses cybersickness, a major barrier to successful long-exposure immersive virtual reality (VR) experiences since user discomfort frequently leads to prematurely ending such experiences. Starting from sensory conflict theory, we posit that if a vibrating floor delivers vestibular stimuli that minimally match the vibration characteristics of a scenario, the size of the conflict between the visual and vestibular senses will be reduced and, thus, the incidence and/or severity of cybersickness will also be reduced. We integrated a custom-built, computer-controlled vibrating floor in our VR system. To evaluate the system, we implemented a realistic off-road vehicle driving simulator in which participants rode multiple laps as passengers on an off-road course. We programmed the floor to generate vertical vibrations similar to those experienced in real off-road vehicle travel. The scenario and driving conditions were designed to be cybersickness-inducing for users in both the Vibration and No-vibration conditions. We collected subjective and objective data for variables previously shown to be related to levels of cybersickness or presence. These included presence and simulator sickness questionnaires (SSQ), self-rated discomfort levels, and the physiological signals of heart rate, galvanic skin response (GSR), and pupil size. Comparing data between participants in the Vibration group (N=11) to the No-Vibration group (N=11), we found that Delta-SSQ Oculomotor response and the GSR physiological signal, both known to be positively correlated with cybersickness, were significantly lower (with large effect sizes) for the Vibration group. Other variables differed between groups in the same direction, but with trivial or small effect sizes. The results indicate that the floor vibration significantly reduced some measures of cybersickness.

### 2. [C0457] Perceptual Gravity Weighting Is Associated with Cybersickness Susceptibility During Virtual Reality
- **Año:** 2026 · **Peer-reviewed:** `true` (`journal`) · **Fuentes:** `openalex` · **Acceso:** `green_repo_oa_direct` (`oa_status=hybrid`)
- **Venue / Editorial:** Journal of Neurophysiology (American Physiological Society) · DOI: `10.1152/jn.90043.2026`
- **Abstract:** Cybersickness in virtual reality (VR) arises from sensory conflict, yet susceptibility varies considerably across individuals. Previous analyses demonstrated an association between vestibulomotor responses and cybersickness susceptibility. Here, we examined whether perceptual cue weighting during upright judgments is associated with cybersickness susceptibility and vestibulomotor responses during postural control. Thirty-eight healthy adults (21 females, 17 males) underwent up to 20 min of standing VR rollercoaster exposure with continuous stochastic electrical vestibular stimulation (0-25 Hz, ±4.5 mA). The relative contributions of gravity, visual, and body cues to perceptual upright were assessed before and after VR using the Oriented Character Recognition Task (OCHART). Cybersickness was measured using the Fast Motion Sickness Scale (FMS), and participants were classified as non-sick, medium-sick, or high-sick based on peak symptoms and exposure tolerance. Descriptively, baseline gravity weighting was greater in non-sick than high-sick participants (36% vs. 25%). Greater baseline gravity weighting was also associated with lower peak FMS across participants (n = 35; Spearman's ρ = -0.450, Holm-adjusted p = 0.013), with a consistent association observed after adjusting for sex. Perceptual cue weights showed no consistent pattern of change following VR exposure, and exploratory analyses revealed little evidence of associations between changes in perceptual cue weighting and cybersickness severity. Similarly, no clear associations were observed between perceptual cue weighting and vestibulomotor or postural measures. These findings identify baseline gravity weighting during perceptual upright judgments as a potential correlate of cybersickness susceptibility, while suggesting that perceptual and vestibulomotor measures may capture different aspects of task-dependent multisensory processing.

### 3. [C0103] BOLA360: Near-optimal View and Bitrate Adaptation for 360-degree Video Streaming
- **Año:** 2026 · **Peer-reviewed:** `true` (`journal`) · **Fuentes:** `arxiv|openalex` · **Acceso:** `arxiv_direct_pdf` (`oa_status=green`)
- **Venue / Editorial:** ACM Transactions on Multimedia Computing Communications and Applications (ACM) · DOI: `10.1145/3785137`
- **Abstract:** Recent advances in omnidirectional cameras and AR/VR headsets have spurred the adoption of 360 \(^{\circ}\) videos, which are widely believed to be the future of online video streaming. 360 \(^{\circ}\) videos allow users to wear a head-mounted display (HMD) and experience the video as if they are physically present in the scene. Streaming high-quality 360 \(^{\circ}\) videos at scale is an unsolved problem that is more challenging than traditional (2D) video delivery. The data rate required to stream 360 \(^{\circ}\) videos is an order of magnitude more than traditional videos. Further, the penalty for rebuffering events where the video freezes or displays a blank screen is more severe as it may cause cybersickness. We propose an online adaptive bitrate (ABR) algorithm for 360 \(^{\circ}\) videos called BOLA360 that runs inside the client’s video player and orchestrates the download of video tiles from the server to maximize the quality-of-experience (QoE) of the user. BOLA360 conserves bandwidth by downloading only those video tiles that are likely to fall within the field-of-view (FOV) of the user. In addition, BOLA360 continually adapts the bitrate of the downloaded video tiles so as to enable a smooth playback without rebuffering. We prove that BOLA360 is near-optimal with respect to an optimal offline algorithm that maximizes QoE. Further, we evaluate BOLA360 on a wide range of network and user head movement profiles and show that it provides \(6\%\) to \(110\%\) improvements to the QoE of state-of-the-art algorithms. While ABR algorithms for traditional (2D) videos have been well-studied over the last decade, our work is the first ABR algorithm for 360 \(^{\circ}\) videos with both theoretical and empirical guarantees on its performance.

### 4. [C1127] Optimizing locomotion techniques in virtual reality: a comparative analysis of posture, interaction freedom, and methods
- **Año:** 2025 · **Peer-reviewed:** `true` (`journal`) · **Fuentes:** `openalex` · **Acceso:** `closed_paywall` (`oa_status=closed`)
- **Venue / Editorial:** The Visual Computer (Springer Nature) · DOI: `10.1007/s00371-025-04137-8`
- **Abstract:** _[Abstract no disponible en metadatos API]_

### 5. [C1004] Fatigue influences embodiment perception and motor performance in multiple sclerosis subjects: a cross-sectional immersive virtual reality study
- **Año:** 2025 · **Peer-reviewed:** `true` (`journal`) · **Fuentes:** `europe_pmc|openalex` · **Acceso:** `epmc_jats_xml` (`oa_status=gold`)
- **Venue / Editorial:** Journal of NeuroEngineering and Rehabilitation (Springer Nature) · DOI: `10.1186/s12984-025-01788-5`
- **Abstract:** BACKGROUND: Multiple sclerosis (MS) represents a major cause of acquired disability in adults worldwide. Fatigue and upper limb (UL) impairments are common and disabling symptoms in people with MS (pwMS), even in the early stage of the disease. Rehabilitation proved to be effective in ameliorating Fatigue and UL function in pwMS. In particular, virtual reality (VR) represents a promising tool for delivering treatments in a highly engaging way, reproducing real-life gestures in a naturalistic manner. Immersive VR (IVR) tools can boost subjects’ immersion and presence, but very scarce evidence is currently available on IVR effects in this population. AIM: This study aims to test the feasibility of an IVR system for UL training in pwMS, analyzing clinical correlations of embodiment, fatigue, and UL motor performance. METHODS: We conducted a cross-sectional study involving pwMS and age- and sex-matched healthy controls. pwMS under 65 years old reporting uni- or bilateral UL impairment were enrolled; no restrictions were applied regarding sex, MS phenotype, and disease severity (EDSS scores). All subjects underwent a single session of IVR UL training (Oculus Quest 2) using a previously developed and clinically tested IVR system. PwMS were assessed through the Modified Ashworth Scale (MAS), the Nine-Hole-Peg-Test (NHPT), and the Modified Fatigue Impact Scale (MFIS). Moreover, we collected measures of hand peak velocity during task execution and responses to a standardized questionnaire related to embodiment perception, (i.e. subjects’ feeling of being part of the virtual context) in terms of body ownership and motor agency, administered after the training session. RESULTS: 25 pwMS were enrolled (Females: 56%, mean age: 53 ± 7 years) with EDSS scores ranging from 3.5 to 8 and with a mean score at the Modified Fatigue Impact Scale (MFIS) (0–84) of 35 ± 14. None of our subjects reported symptoms of cybersickness or any other adverse effects. All patients reported very high satisfaction rates (median score = 5 on a 5-point Likert scale, interquartile range (IQR) = 4–5); they also experienced strong subjective impression of both body ownership and motor agency (median score on a 9-points rated scale: body ownership = 9 (IQR = 8–9), motor agency = 9 (IQR = 8–9)). The median peak velocity of all patients exhibited a significant correlation with MFIS (ρ= – 0.57, p = 0.036). The MFIS score showed a significant correlation with embodiment and, specifically, a moderate correlation with agency (ρ= - 0.57, p = 0.036). Notably, low and high-fatigued pwMS showed significant differences in hand peak velocity achieved (p = 0.005) and in embodiment perception on the motor agency domain (p = 0.004) and body ownership one (p = 0.024), which means that higher MS-related fatigue seems associated with weaker embodiment perception, particularly affecting the experienced sense of motor interaction. No statistically significant differences in satisfaction, embodiment, and peak velocity rates were found when comparing pwMS and healthy controls. CONCLUSIONS: IVR use in pwMS seems feasible and well-tolerated. Additionally, MS-related fatigue showed a significant role in determining the rate of perceived embodiment, thus conditioning UL kinematics, in pwMS exposed to an IVR session.

### 6. [C0915] Do Users Choose A Biomechanical Model when Virtually Turning in VR? User Preferences for Axes of Head-induced Yaw Rotation in Ego-Centric Viewpoint Control
- **Año:** 2025 · **Peer-reviewed:** `true` (`conference`) · **Fuentes:** `openalex` · **Acceso:** `closed_paywall` (`oa_status=closed`)
- **Venue / Editorial:** IEEE Conference on Virtual Reality and 3D User Interfaces Abstracts and Workshops (VRW) (IEEE) · DOI: `10.1109/vrw66409.2025.00063`
- **Abstract:** This study explores the plausibility of different yaw rotation axes during virtual reality (VR) navigation, focusing on a scrolling method where head movements trigger camera rotations. We investigate whether participants adjust the rotation axis to align with their mental model of movement, and if so, what axis they consider most plausible. Our results indicate that participants primarily selected a rotation axis around the position of the virtual camera, suggesting a strong alignment with the camera’s location. The findings highlight the importance of understanding individual differences in perception of virtual rotation and suggest that future studies could further explore the effects of these axes on user experience, including potential impacts on cybersickness.

### 7. [C0572] Towards immersive communication: A user-centered investigation of life-sized 3D telepresence
- **Año:** 2026 · **Peer-reviewed:** `true` (`journal`) · **Fuentes:** `openalex` · **Acceso:** `gold_hybrid_oa_direct` (`oa_status=gold`)
- **Venue / Editorial:** Computers in Human Behavior Reports (Elsevier) · DOI: `10.1016/j.chbr.2026.101280`
- **Abstract:** This paper envisions a future where people engage as immersive life-sized, three-dimensional representations, with remote interactions feeling as natural and encompassing as physical presence. For this to become ubiquitous, it is imperative to understand the attitudes of potential users and adoption patterns. To this aim, we present the first empirical investigation where real end users experience an immersive telepresence system as a medium for real-time communication, similar to existing digital communication media. To maximize ecological validity when exploring user perceptions, we designed a realistic prototype system that allowed participants to experience a tangible and credible approximation of what future immersive systems could deliver. In our design, participants could perceive their communicating partner as a life-sized 3D photorealistic representation in real time through mixed reality headsets. This allowed perceptions, user experience, and behavioural outcomes to emerge more authentically, instead of relying on hypothetical vignettes. Our mixed-methods analyses showed that participants perceived the immersive call as more realistic, engaging and socially present, given a sense of shared space. Their willingness to adopt it increased markedly, approaching parity with video calls despite the technology's much earlier maturity. Participants identified additional benefit for professional and clinical use, and great potential as a credible alternative to in-person consultations, provided sufficient fidelity and reliability. Concerns about headset comfort, motion sickness and technical stability were raised, but also willingness to upgrade in the future, indicating that current barriers relate to practical implementation rather than user acceptance of the underlying paradigm. The study demonstrates the promise of this innovation and highlights the importance of user-centred design for its ongoing development.

### 8. [C3017] Content Format and Quality of Experience in Virtual Reality
- **Año:** 2020 · **Peer-reviewed:** `false` (`preprint_repo`) · **Fuentes:** `arxiv` · **Acceso:** `arxiv_direct_pdf` (`oa_status=not_in_openalex`)
- **Venue / Editorial:** arXiv (cs.MM) (arXiv) · arXiv: `2008.04511`
- **Abstract:** In this paper, we investigate three forms of virtual reality content production and consumption. Namely, 360 stereoscopic video, the combination of a 3D environment with a video billboard for dynamic elements, and a full 3D rendered scene. On one hand, video based techniques facilitate the acquisition of content, but they can limit the experience of the user since the content is captured from a fixed point of view. On the other hand, 3D content allows for point of view translation, but real-time photorealistic rendering is not trivial and comes at high production and processing costs. We also compare the two extremes with an approach that combines dynamic video elements with a 3D virtual environment. We discuss the advantages and disadvantages of these systems, and present the result of a user study with 24 participants. In the study, we evaluated the quality of experience, including presence, simulation sickness and participants' assessment of content quality, of three versions of a cinematic segment with two actors. We found that, in this context, mixing video and 3D content produced the best experience.

### 9. [C0420] Motion Cues and Field of View in Virtual Truck-Driver-Training Under Crosswinds: Effects on Driving Control, Simulator Sickness, and User Experience
- **Año:** 2026 · **Peer-reviewed:** `true` (`journal`) · **Fuentes:** `openalex` · **Acceso:** `gold_hybrid_oa_direct` (`oa_status=hybrid`)
- **Venue / Editorial:** Transportation Research Record: Journal of the Transportation Research Board (SAGE) · DOI: `10.1177/03611981261481521`
- **Abstract:** Virtual reality (VR)-based training provides a safe and cost-effective solution for truck-driver-training tasks. However, the effectiveness of VR training in replicating real-world driving conditions remains underexplored. This study examines how vestibular motion cues and field of view (FOV) affect driving control, VR sickness, and user experience in truck-driving simulations under crosswind disturbances. Fifty-four participants (35 undergraduates and 19 truck drivers) performed simulated highway driving tasks under Motion (vestibular feedback) and No Motion conditions, using either a head-mounted display (HMD) with a larger vertical FOV or a three-screen setup. Steering control was assessed via wind-steering correlation (the alignment between steering adjustments and wind disturbances), entropy, and reversal rate (corrective steering adjustments), while VR sickness and user experience were evaluated using standardized questionnaires. The absence of vestibular motion cues in the HMD condition led to poorer steering control, reflected in lower wind-steering correlation, higher entropy, and increased corrective adjustments. It also received the lowest ratings for perspicuity and efficiency, particularly among experienced drivers. Simulator sickness symptoms (nausea, oculomotor strain, disorientation) increased in the absence of motion cues in the HMD condition. Overall, motion conditions improved steering performance and were rated higher in efficiency, perspicuity, and novelty. These findings underscore the importance of integrating vestibular motion cues and realistic disturbances in VR truck training to support skill transferability. Optimizing FOV and motion feedback can enhance training fidelity, reduce simulator sickness, and improve driver adaptation. This research informs VR simulator design, improving safety, efficiency, and cost-effectiveness in driver education programs.

### 10. [C2772] Vision Impairment Provides New Insight Into Self-Motion Perception
- **Año:** 2021 · **Peer-reviewed:** `true` (`journal`) · **Fuentes:** `europe_pmc|openalex` · **Acceso:** `epmc_jats_xml` (`oa_status=gold`)
- **Venue / Editorial:** Investigative Ophthalmology & Visual Science (Cadmus Press) · DOI: `10.1167/iovs.62.2.4`
- **Abstract:** Purpose: Leading causes of irreversible blindness such as age-related macular degeneration (AMD) and glaucoma can, respectively, lead to central or peripheral vision loss. The ability of sufferers to process visual motion information can be impacted even during early stages of eye disease. We used head-mounted display virtual reality as a tool to better understand how vision changes caused by eye diseases directly affect the processing of visual information critical for self-motion perception. Methods: Participants with intermediate AMD or early manifest glaucoma with near-normal visual acuities and visual fields were recruited for this study. We examined their experiences of self-motion in depth (linear vection), spatial presence, and cybersickness when viewing radially expanding patterns of optic flow simulating different speeds of self-motion in depth. Viewing was performed with the head stationary (passive condition) or while making lateral-sway head movements (active conditions). Results: Participants with AMD (i.e., central visual field loss) were found to have greater vection strength and spatial presence, compared to participants with normal visual fields. However, participants with glaucoma (i.e., peripheral visual field loss) were found to have lower vection strength and spatial presence, compared to participants with normal visual fields. Both AMD and glaucoma groups reported reduced severity in cybersickness compared to healthy normals. Conclusions: These findings strongly support the view that perceived self-motion is differentially influenced by peripheral versus central vision loss, and that patients with different visual field defects are oppositely biased when processing visual cues to self-motion perception.

### 11. [C2234] A Pilot Study of Virtual Reality (VR) Tai Chi Program on Mental Health among Older Adults during the COVID-19 Pandemic
- **Año:** 2022 · **Peer-reviewed:** `true` (`journal`) · **Fuentes:** `openalex` · **Acceso:** `closed_paywall` (`oa_status=closed`)
- **Venue / Editorial:** American Journal of Health Behavior (PNG Publications) · DOI: `10.5993/ajhb.46.5.8`
- **Abstract:** OBJECTIVES: Tai Chi, an ancient Chinese martial art, has been credited for improving the physical and mental health of community-dwelling older adults. Virtual reality (VR) has developed as a therapeutic technique for improving health and well-being in older adults. Previous research on exercise-based VR interventions in older adults has focused primarily on the physical and cognitive health effects. The extent to which a program integrating the ancient practice of Tai Chi with virtual reality might benefit older individuals' physical and mental health is an unknown entity. In this pilot study, we examined potential advantages of the virtual Tai Chi program in terms of health outcomes, as well as to gather qualitative data on the barriers to VR program participation. METHODS: We conducted semi-structured, in-depth interviews with 5 participants who had participated at least 5 years in traditional Tai Chi. RESULTS: Three key salient themes emerged as beneficial results of VR experiences: (1) mindfulness/ meditation, (2) enjoyment, and (3) physical exercise. Participants also reported 3 main challenges: (1) some difficulties with controllers and functions, (2) cybersickness/pain, and (3) absence of group synergy. CONCLUSIONS: These challenges suggest further avenues of investigation for researchers in refining this approach.

### 12. [C0357] Immersive Virtual Reality for Stroke Rehabilitation: Linking Clinical and Digital Measures of Motor Recovery—A Pilot Study
- **Año:** 2026 · **Peer-reviewed:** `true` (`journal`) · **Fuentes:** `europe_pmc|openalex` · **Acceso:** `epmc_jats_xml` (`oa_status=gold`)
- **Venue / Editorial:** Bioengineering (MDPI) · DOI: `10.3390/bioengineering13010059`
- **Abstract:** BACKGROUND: Immersive virtual reality (VR) has emerged as a promising tool to enhance neuroplasticity, motivation, and engagement during post-stroke motor rehabilitation. However, evidence on its feasibility and data-driven integration into clinical practice remains limited. OBJECTIVE: This pilot study aimed to evaluate the feasibility, usability, and short-term motor outcomes of an immersive VR-assisted rehabilitation program using the Travee-VR system. METHODS: Fourteen adults with post-stroke upper-limb paresis completed a 10-day hybrid rehabilitation program combining conventional therapy with immersive VR sessions. Feasibility and tolerability were assessed through adherence, adverse events, the System Usability Scale (SUS), and the Simulator Sickness Questionnaire (SSQ). Motor outcomes included active and passive range of motion (AROM, PROM) and a derived GAP index (PROM-AROM). Correlations between clinical changes and in-game performance metrics were explored to identify potential digital performance metrics of recovery. RESULTS: All participants completed the program without adverse events. Usability was rated as high (mean SUS = 79 ± 11.3), and cybersickness remained mild (SSQ < 40). Significant improvements were observed in shoulder abduction (+7.3°, p < 0.01) and elbow flexion (+5.8°, p < 0.05), with moderate-to-large effect sizes. Performance gains in the Fire and Fruits games correlated with clinical improvement in shoulder AROM (ρ = 0.45, p = 0.041). Cluster analysis identified distinct responder profiles, reflecting individual variability in neuroplastic adaptation. CONCLUSIONS: The Travee-VR system proved feasible, well tolerated, and associated with measurable short-term improvements in upper-limb function. By linking clinical outcomes with real-time kinematic data, this study supports the role of immersive, feedback-driven VR as a catalyst for data-informed neuroplastic recovery. These results lay the groundwork for adaptive, clinic-to-home rehabilitation models integrating clinical and exploratory digital performance metrics.

### 13. [C2419] Remote AFIS: development and validation of low-cost remote tower concepts for uncontrolled aerodromes
- **Año:** 2022 · **Peer-reviewed:** `true` (`journal`) · **Fuentes:** `openalex` · **Acceso:** `gold_hybrid_oa_direct` (`oa_status=hybrid`)
- **Venue / Editorial:** CEAS Aeronautical Journal (Springer Nature) · DOI: `10.1007/s13272-022-00613-2`
- **Abstract:** Remote tower systems are widely established as a means to provide efficient air traffic control (ATC) from a remote location. However, even these cost-effective systems cause procurement, implementation, and maintenance costs, which make them unaffordable for non-ATC aerodromes with low revenues, often only offering an aerodrome flight information service (AFIS) or UNICOM information service. In this paper, two more inexpensive concepts enabling remote control at these aerodromes are presented. They are based on a simplified camera set-up comprising a pan-tilt-zoom-camera (PTZ-camera) and a simple panoramic camera. A virtual reality-headset (VR-headset) is used to display the video streams and to control the PTZ-camera. The results of a validation study with nine ATC and AFIS officers using live traffic at the Braunschweig-Wolfsburg aerodrome (BWE) are presented. They are discussed with respect to perceived usability, virtual reality induced cybersickness, and operator acceptance. The system’s cost is compared to that of a conventional remote tower set-up. Furthermore, measured objective data in the form of angular head rotation velocities are presented and requirements for the camera set-up are deduced. In conclusion, the developed concept utilizing both the panorama camera and PTZ-camera was found to be sufficiently usable and accepted by the validation participants. In contrast, the concept based only on the PTZ-camera suffered from jerky and delayed camera movements leading to considerable cybersickness and making it barely usable.

### 14. [C1729] Safety of Immersive Virtual Reality for the Management of Parkinson’s Disease
- **Año:** 2024 · **Peer-reviewed:** `true` (`journal`) · **Fuentes:** `europe_pmc|openalex` · **Acceso:** `epmc_jats_xml` (`oa_status=gold`)
- **Venue / Editorial:** Sensors (MDPI) · DOI: `10.3390/s24248188`
- **Abstract:** Virtual reality (VR) has been used in research and clinical practice in the management of Parkinson's disease (PD), potentially enhancing physiotherapy. Adverse events (AEs) associated with VR applications in PD have been poorly explored. We conducted a randomized controlled trial to compare two 12-week interventions using physiotherapy and immersive VR, and analyzed the frequency and type of AEs occurring in 30 people with PD. We reported 144 AEs (8.4% of the sessions), predominantly classified as mild and unrelated to the interventions. Two were serious AEs, one leading to study discontinuation. Notably, discomfort/pain, motor fluctuations, and falls were the most frequently reported, accounting for 63% of the total AEs. Five falls were definitely associated with the 'sense of presence' provided by the fully immersive VR system, which underscores the necessity for careful game selection when designing interventions for PD. Motor fluctuations may have been associated with various factors, which merit further investigation. We also explored the role of SSQ as a measure of cybersickness in PD. In conclusion, it is important to closely monitor and characterize AEs to ensure safety and efficacy in clinical practice as AEs may be more common than previously recognized in VR interventions in PD.

### 15. [C0131] Comparing User Experiences of Teleportation, Slide-Walk, and Walk-in-Place Locomotion Across Two Virtual Reality Games
- **Año:** 2026 · **Peer-reviewed:** `true` (`journal`) · **Fuentes:** `openalex` · **Acceso:** `gold_hybrid_oa_direct` (`oa_status=gold`)
- **Venue / Editorial:** Applied Sciences (MDPI) · DOI: `10.3390/app16178472`
- **Abstract:** Virtual reality (VR) locomotion methods differ substantially in their implications for usability, presence, and comfort. Although previous research has compared a range of locomotion techniques, relatively little attention has been given to whether locomotion experiences generalise across different VR experiences. The present study compared user experiences of three locomotion methods (teleportation, slide-walk, and walk-in-place) across two VR applications (Nature Treks VR, an exploration-focused environment, and Ancient Dungeon VR, an action-oriented game). Sixty-three participants were recruited, with analyses based on the forty-five participants who completed all study conditions. During each 10-min condition (comprising a 2-min familiarisation period followed by an 8-min experiential exposure) participants either stood or walked on a Kat Walk Mini S omnidirectional treadmill (ODT) system. Directly afterwards, they completed measures of usability, presence, and cybersickness. Participants also indicated their preferred method for each game and provided qualitative explanations for their rankings. Teleportation and slide-walk were both rated as being more usable than walk-in-place. Teleportation was also associated with the lowest levels of nausea and oculomotor discomfort. In contrast, walk-in-place as implemented on the Kat Walk Mini S was associated with the highest levels (of nausea and oculomotor discomfort) in both games. While teleportation was strongly preferred for Nature Treks VR, slide-walk was preferred for immersion in Ancient Dungeon VR. These findings suggest that locomotion methods should not be evaluated independently of the VR contexts in which they are used. Although teleportation is an effective general-purpose locomotion method, slide-walking can enhance VR experiences that emphasise continuous interaction and navigation.

---

## 5. Diagnóstico Rápido de Ruido y Factibilidad Operativa (Pre-Etapa 3B)

- **Abstracts ausentes en metadatos API:** `366` / `3,021` (12.1%), de los cuales solo `86` pertenecen a los niveles OA recuperables (Niveles 1–4). Los restantes corresponden principalmente a editoriales cerradas (Elsevier, Springer LNCS, IEEE) cuyos resúmenes OpenAlex indexa internamente para búsqueda pero omite en `abstract_inverted_index` por restricciones de copyright.
- **Revisiones / encuestas / protocolos detectables ya por título:** `170` en el corpus total (`124` dentro de los `1,703` candidatos OA con enlace directo). Estos caerán limpiamente en el *screening* de Título/Abstract.
- **Lectura rápida de la muestra aleatoria (`seed=42`, n=15):** ~9/15 (60%) son estudios empíricos con humanos en HMD que evalúan *cybersickness* (ej. `C2620`, `C0457`, `C3017`, `C0420`, `C2772`, `C0357`, `C2419`, `C1729`, `C0131`, de los cuales 8–9 tienen acceso OA directo en Niveles 1–4). El ruido residual observado corresponde a: (1) algoritmos de *streaming* 360° que mencionan *cybersickness* solo como motivación (`C0103`), (2) estudios que citan el fenómeno solo como trabajo futuro o reporte cualitativo/adverso sin escala (`C0915`, `C2234`, `C1004`, `C0572`) y (3) artículos bajo *paywall* (`C1127`, `C0915`, `C2234`).
- **Opciones de cobertura para Etapa 3B (sin submuestreo circular por arquitectura, según Sección 4 de `protocol.md` v1.0):**
  - **Opción A (Cobertura total OA Niveles 1–4):** Cribado Título/Abstract sobre los **1,703** registros con enlace OA directo. A una tasa estimada de elegibilidad final (HMD comercial nombrado + escala cuantitativa extraíble) del 25–40%, proyecta **~425–680 estudios elegibles** (implica descargar y parsear PDFs/XML de múltiples editoriales y auditar manualmente el 20% = ~85–135 estudios).
  - **Opción B (Enmienda `v1.1` — Texto completo estructurado de máxima fidelidad):** Restringir formalmente mediante enmienda versionada del protocolo a **Europe PMC JATS XML + arXiv PDF directo** (**594** candidatos previos a screening T/A: `465` JATS XML + `129` arXiv PDF, con 0% riesgo de WAF/403 y extracción estructural limpia, proyectando **~180–280 estudios elegibles** y auditoría humana del 20% = ~36–56 estudios).
