### Segmentation results

Segmentation completed (FastSurfer ASEGDKT, 0.343 mm³ voxels). Of the reliably-measurable subcortical structures, **3** fell outside the ±2 SD control range (thalamus excluded as gadolinium-unreliable). Left hippocampus = 4183 mm³ (control ≈ 4115 ± 383). See §4–§5 for detail and the mandatory left-hippocampus visual-QC note.

| Structure | Observed (mm³) | Control mean ± RMSE | z | %ile | Verdict |
|---|---|---|---|---|---|
| Hippocampus (L) | 4183 | 4115 ± 383 | +0.18 | 57 | normal |
| Hippocampus (R) | 4416 | 4118 ± 379 | +0.79 | 78 | normal |
| Amygdala (L) | 1068 | 1551 ± 192 | -2.52 | 1 | **outside 95% range** |
| Amygdala (R) | 1601 | 1638 ± 214 | -0.17 | 43 | normal |
| Caudate (L) | 4122 | 3900 ± 427 | +0.52 | 70 | normal |
| Caudate (R) | 3920 | 3966 ± 469 | -0.10 | 46 | normal |
| Putamen (L) | 5808 | 6278 ± 664 | -0.71 | 24 | normal |
| Putamen (R) | 5869 | 6027 ± 605 | -0.26 | 40 | normal |
| Pallidum (L) | 2296 | 1741 ± 233 | +2.38 | 99 | **outside 95% range** |
| Pallidum (R) | 2316 | 1756 ± 200 | +2.80 | 100 | **outside 95% range** |
| Accumbens (L) | 650 | 673 ± 129 | -0.18 | 43 | normal |
| Accumbens (R) | 558 | 652 ± 114 | -0.83 | 20 | normal |
| Thalamus (L) ⚠️ | 9857 | 7974 ± 766 | +2.46 | 99 | **outside 95% range** — *gadolinium-inflated, do not trust* |
| Thalamus (R) ⚠️ | 8803 | 7498 ± 581 | +2.25 | 99 | **outside 95% range** — *gadolinium-inflated, do not trust* |

*Control = Potvin et al. 2016 FreeSurfer normative model at this subject's profile (20yo male, GE, 1.5T). z=(observed−predicted)/RMSE. ⚠️ thalamus shown for completeness but **gadolinium-unreliable** (+12–17% inflation).*

**Hippocampus:** Left = 4183 mm³, Right = 4416 mm³, asymmetry index (L−R)/mean = -5.4%. Normal population pattern is mild **right > left** (Hedges g≈0.24); this matches the normal pattern (R>L).

**Global (proxy, from segmentation):** brain-tissue segmentation volume ≈ 1261 cm³ (total GM ≈ 676 cm³, total cerebral WM ≈ 554 cm³, ventricles ≈ 16.3 cm³). Note: this is segmentation-derived, not FreeSurfer eTIV (seg-only run); WM is gadolinium-deflated (~−2%), GM gadolinium-inflated (~+3%).
