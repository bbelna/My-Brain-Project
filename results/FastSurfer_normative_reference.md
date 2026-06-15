# FastSurfer — Normative Reference & Caveats

**Source:** `results/norms.json`
**Model:** Potvin et al. 2016 (NeuroImage / HBM) — normative FreeSurfer 5.3 aseg model.
**Profile evaluated:** 20‑year‑old **male**, GE scanner, 1.5 T, at population‑mean eTIV = 1,521,907 mm³.

Single‑case z = (observed − predicted) / RMSE, where **RMSE = the model residual standard error** is used as the SD. FastSurfer is treated as near‑interchangeable with FreeSurfer 5.3 for this comparison — do **not** compare ANTs/SynthSeg absolute volumes against these norms.

## Normative predictions (raw, at population‑mean eTIV)

| Structure | Mean (mm³) | SD / RMSE | Notes |
|---|---|---|---|
| Left‑Hippocampus | 4115 | 383 | — |
| Right‑Hippocampus | 4118 | 379 | — |
| Left‑Amygdala | 1551 | 192 | — |
| Right‑Amygdala | 1638 | 214 | — |
| Left‑Caudate | 3900 | 427 | — |
| Right‑Caudate | 3966 | 469 | — |
| Left‑Putamen | 6278 | 664 | model L>R |
| Right‑Putamen | 6027 | 605 | — |
| Left‑Pallidum | 1741 | 233 | model L<R; do not lean on pallidum asymmetry |
| Right‑Pallidum | 1756 | 200 | — |
| Left‑Thalamus | 7974 | 766 | ⚠️ WITHHOLD — gadolinium inflates left thalamus ~+17.4% |
| Right‑Thalamus | 7498 | 581 | ⚠️ WITHHOLD — gadolinium inflates right thalamus ~+12.5% |
| Left‑Accumbens‑area | 673 | 129 | least reliable aseg structure |
| Right‑Accumbens‑area | 652 | 114 | least reliable aseg structure |
| Left‑Lateral‑Ventricle | 6366 | — | log‑skewed; use p5–p95 band **[4100, 9885]**, not ±SD |
| Right‑Lateral‑Ventricle | 4912 | — | log‑skewed; use p5–p95 band **[3150, 7650]**, not ±SD |

## Caveats (carried from the normative model)

1. **Post‑gadolinium contrast** inflates thalamus (+12–17%), deep gray (~+6%) and cortical thickness (~+7%); deflates WM (~−2%). Thalamus and absolute thickness are withheld / caveated accordingly.
2. Norms are at **population‑mean eTIV**. If the subject's eTIV deviates strongly, predictions should be eTIV‑adjusted before reading z‑scores.
3. **Left incomplete hippocampal inversion (IHI)** degrades left medial‑temporal segmentation — visual QC of the left hippocampus is mandatory before reading any low value as atrophy.
4. **Descriptive / exploratory only.** These comparisons cannot diagnose any condition (e.g. ASD, ADHD).

*Observed values and computed z‑scores/percentiles against this reference are tabulated in `FastSurfer_comparison.md`.*
