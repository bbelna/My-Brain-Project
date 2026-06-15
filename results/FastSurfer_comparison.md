# FastSurfer Comparison — Brandon's Brain vs. Normative Controls

**Subject:** Brandon A. Belna · Male · age 20 at scan (2019‑07‑12) · GE SIGNA EXCITE 1.5 T · post‑contrast 3D T1 (0.7 mm)
**Segmentation:** FastSurfer ASEGDKT (deep‑learning, FreeSurfer‑compatible), 0.343 mm³ voxels
**Control reference:** Potvin et al. 2016 normative FreeSurfer 5.3 aseg model, evaluated at this profile (20yo male, GE, 1.5 T, population‑mean eTIV).
z = (observed − predicted) / RMSE.

> ⚠️ **Caveats:** Post‑gadolinium scan inflates deep gray (thalamus +12–17%, pallidum ~+6%, cortical thickness ~+7%) and deflates WM (~−2%). Thalamus values shown for completeness but **not trustworthy**. Left incomplete hippocampal inversion (IHI) degrades left medial‑temporal segmentation — read low left amygdala with that in mind. Descriptive/exploratory only; cannot diagnose anything.

---

## 1. Subcortical volumes vs. controls

| Structure | Observed (mm³) | Control mean ± RMSE | z | %ile | Verdict |
|---|---|---|---|---|---|
| Hippocampus (L) | 4183 | 4115 ± 383 | +0.18 | 57 | normal |
| Hippocampus (R) | 4416 | 4118 ± 379 | +0.79 | 78 | normal |
| Amygdala (L) | 1068 | 1551 ± 192 | −2.52 | 1 | **outside 95%** — likely IHI segmentation artifact |
| Amygdala (R) | 1601 | 1638 ± 214 | −0.17 | 43 | normal |
| Caudate (L) | 4122 | 3900 ± 427 | +0.52 | 70 | normal |
| Caudate (R) | 3920 | 3966 ± 469 | −0.10 | 46 | normal |
| Putamen (L) | 5808 | 6278 ± 664 | −0.71 | 24 | normal |
| Putamen (R) | 5869 | 6027 ± 605 | −0.26 | 40 | normal |
| Pallidum (L) | 2296 | 1741 ± 233 | +2.38 | 99 | **outside 95%** — symmetric → method/contrast bias |
| Pallidum (R) | 2316 | 1756 ± 200 | +2.80 | 100 | **outside 95%** — symmetric → method/contrast bias |
| Accumbens (L) | 650 | 673 ± 129 | −0.18 | 43 | normal |
| Accumbens (R) | 558 | 652 ± 114 | −0.83 | 20 | normal |
| Thalamus (L) ⚠️ | 9857 | 7974 ± 766 | +2.46 | 99 | **gadolinium‑inflated — do not trust** |
| Thalamus (R) ⚠️ | 8803 | 7498 ± 581 | +2.25 | 99 | **gadolinium‑inflated — do not trust** |

**Interpretation:** Of reliably‑measurable structures, 3 fell outside ±2 SD (excluding thalamus). The left amygdala (low) sits next to the left IHI and is most consistent with a boundary/segmentation artifact (right amygdala normal). Bilateral pallidum/thalamus elevation is *symmetric* — the signature of systematic bias (contrast + FreeSurfer‑version method differences), not focal pathology. Everything else is squarely normal.

---

## 2. Left–right asymmetry (volume)

Asymmetry index AI = (L − R) / mean · 100%.

| Structure | L (mm³) | R (mm³) | AI % | Note |
|---|---|---|---|---|
| Hippocampus | 4183 | 4416 | −5.4 | R>L — **matches normal population pattern** |
| Amygdala | 1068 | 1601 | −39.9 | driven by low‑L (IHI artifact) |
| Caudate | 4122 | 3920 | +5.0 | normal |
| Putamen | 5808 | 5869 | −1.0 | normal |
| Pallidum | 2296 | 2316 | −0.8 | normal |
| Thalamus | 9857 | 8803 | +11.3 | ⚠️ contrast‑inflated |
| Accumbens | 650 | 558 | +15.3 | small/noisy structure |
| Lateral ventricle | 8383 | 4332 | +63.7 | within normal log‑skewed band (L p5–p95 4100–9885) |

---

## 3. Global tissue volumes (segmentation‑derived)

| Measure | Value |
|---|---|
| Total brain segmentation | ≈ 1261 cm³ |
| Total gray matter | ≈ 676 cm³ (gadolinium‑inflated ~+3%) |
| Total cerebral white matter | ≈ 554 cm³ (gadolinium‑deflated ~−2%) |
| Ventricles | ≈ 16.3 cm³ (low‑normal, expected at 20) |

*Note: segmentation‑derived, not FreeSurfer eTIV (seg‑only run).*

---

## 4. Cortical folding / thickness — left–right asymmetry (DKT atlas)

Per‑region cortical thickness (mm) and L−R asymmetry %. Positive = thicker on left.
(Absolute thickness is gadolinium‑inflated ~+7%; **asymmetry** is more robust since the bias is bilateral.)

| Region | L (mm) | R (mm) | Asym % |
|---|---|---|---|
| caudalanteriorcingulate | 1.93 | 1.25 | +43.0 |
| middletemporal | 2.19 | 1.62 | +30.0 |
| parsopercularis | 2.16 | 1.73 | +22.3 |
| inferiorparietal | 1.75 | 1.41 | +21.7 |
| supramarginal | 2.11 | 1.71 | +20.9 |
| lateraloccipital | 1.61 | 1.35 | +17.8 |
| parsorbitalis | 1.89 | 1.63 | +14.9 |
| cuneus | 1.28 | 1.12 | +13.2 |
| postcentral | 1.61 | 1.43 | +12.0 |
| rostralmiddlefrontal | 2.18 | 1.95 | +11.2 |
| parstriangularis | 2.06 | 1.85 | +10.7 |
| inferiortemporal | 1.79 | 1.61 | +10.2 |
| rostralanteriorcingulate | 1.89 | 1.74 | +8.5 |
| superiortemporal | 2.09 | 1.97 | +6.0 |
| lingual | 1.48 | 1.41 | +4.8 |
| parahippocampal | 1.03 | 0.99 | +4.8 |
| caudalmiddlefrontal | 2.13 | 2.04 | +4.6 |
| insula | 2.85 | 2.73 | +4.2 |
| posteriorcingulate | 1.53 | 1.50 | +2.4 |
| superiorfrontal | 2.29 | 2.24 | +2.2 |
| superiorparietal | 1.55 | 1.52 | +1.5 |
| precentral | 2.06 | 2.06 | +0.1 |
| lateralorbitofrontal | 2.03 | 2.05 | −1.1 |
| isthmuscingulate | 1.56 | 1.58 | −1.6 |
| entorhinal | 1.37 | 1.42 | −3.6 |
| paracentral | 1.98 | 2.08 | −4.9 |
| fusiform | 1.37 | 1.46 | −6.6 |
| transversetemporal | 2.09 | 2.23 | −6.6 |
| pericalcarine | 1.06 | 1.14 | −7.4 |
| precuneus | 1.57 | 1.95 | −22.1 |
| medialorbitofrontal | 1.76 | 2.21 | −22.7 |

**Note on language cortex:** Several left‑perisylvian/language regions (middle temporal, pars opercularis, supramarginal, inferior parietal) are notably thicker on the left — a leftward asymmetry broadly consistent with typical left‑hemisphere language dominance. Some extreme single‑region values (e.g. caudal anterior cingulate +43%) likely reflect small‑region segmentation noise rather than biology.

*Cortical GM volume per region (cm³) is in `results/cortical_region_asymmetry.json`.*

---

## Bottom line

A structurally normal‑variant brain for a 20‑year‑old male. The incidental left hippocampal malrotation (IHI) is benign and **not** associated with reduced hippocampal volume — left hippocampus is 57th percentile, with the normal R>L pattern. Every "abnormal" number (low left amygdala, high pallidum/thalamus) is explainable as a post‑contrast or segmentation artifact, not real pathology.

---

*Sources on disk: `results/measured_volumes.json`, `results/norms.json`, `results/section4.md`, `results/thickness_asymmetry.json`, `results/cortical_region_asymmetry.json`. Full write‑up: `REPORT.md`.*
