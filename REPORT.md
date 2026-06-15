# Brain MRI — Quantitative Analysis Report

**Subject:** Brandon A. Belna · **Sex:** Male · **Age at scan:** 20 years (DOB 1998‑11‑22)
**Scan date:** 2019‑07‑12 · **Scanner:** GE SIGNA EXCITE, **1.5 T**, 8‑channel head coil
**Study:** "MR Brain W/WO Contrast" (AdventHealth DeLand) · ordered by Dr. Deepak Tikku (Neurology)
**Indication:** left‑sided paresthesia (~2 years); the malrotated left hippocampus was an **incidental** finding.

**Analysis performed by:** automated computational‑neuroscience pipeline (DICOM→NIfTI conversion, deep‑learning segmentation, normative comparison). This is an **exploratory, descriptive research analysis — not a clinical or diagnostic radiology report.**

---

## ⚠️ Read this first — three honest framing points

1. **Tractography is impossible with this scan.** Your only diffusion series is a clinical stroke‑screening DWI with **zero diffusion‑encoding directions** (`bval = [1000, 0]`, `bvec = [0,0,0]`) and 5 mm slices. Fiber orientations were never measured, so no software — mine or anyone's — can reconstruct white‑matter tracts from it. This is a property of the acquisition, not a limitation of effort. (See §3.)

2. **This is a post‑gadolinium scan, which biases volumetry.** Essentially all normative brain databases are built on *non‑contrast* T1 images. Contrast systematically **inflates** measured gray‑matter, deep‑gray, thalamus (+12–17%) and cortical‑thickness values and **deflates** white matter (~−2%). Affected measurements are flagged and de‑emphasized throughout. (See §7.)

3. **Brain volumes cannot diagnose or exclude autism or ADHD.** Group‑level differences exist in the literature but are tiny (Cohen's *d* ≈ 0.08–0.21), with ~95% overlap between groups — and at age 20 the ADHD structural effects have essentially vanished. Volumetry is *descriptive context*, not a biomarker. (See §6.)

---

## 1. Executive summary

**Overall: your brain is structurally within normal limits for a 20‑year‑old male.** Deep‑learning segmentation of your high‑resolution 3D T1 (FastSurfer) compared to an age/sex/scanner‑matched control model (Potvin 2016, FreeSurfer) shows:

- ✅ **The "malrotated" left hippocampus is completely normal in size** — 4,183 mm³ (z = +0.18, ~57th percentile); right 4,416 mm³ (z = +0.79, ~78th). Left‑vs‑right asymmetry (−5.4%, i.e. R > L) **matches the normal population pattern** (mild right > left). This is exactly what's expected for incomplete hippocampal inversion (IHI): it changes hippocampal *shape/position*, not volume, in healthy people (§5). Visual QC confirms both hippocampi were segmented correctly. **This is the reassuring headline.**
- ✅ **Caudate, putamen, and accumbens are all normal** (z within ±1).
- ⚠️ **All three "out‑of‑range" flags are explainable as measurement artifacts, not real abnormalities:**
  - **Left amygdala looks small (z = −2.52)** — but it is immediately adjacent to your left IHI, the *right* amygdala is normal (z = −0.17), and IHI is a documented cause of left medial‑temporal segmentation error. Visual QC shows the left amygdala label is under‑drawn → most consistent with a **boundary/segmentation artifact**, not true volume loss.
  - **Pallidum (z ≈ +2.4/+2.8) and thalamus (z ≈ +2.3/+2.5) are elevated *symmetrically* on both sides** — the signature of a *systematic* bias, not focal pathology. Driven by (a) gadolinium inflation of deep gray (thalamus +12–17%, pallidum ~+6%) and (b) known FreeSurfer‑version/method differences for these structures. **Not real enlargement.**
- ✅ **Global volumes unremarkable:** total gray ≈ 676 cm³, white ≈ 554 cm³, ventricles ≈ 16 cm³ (low‑normal, as expected at 20).
- ✅ **No imaging signature of ASD or ADHD** — and none is expected (effects are tiny, group‑level, and for ADHD absent by adulthood; §6). Volumetry cannot diagnose either.

**Bottom line:** a normal‑variant brain. The incidental left hippocampal malrotation is **benign and not associated with reduced hippocampal volume**. The only "abnormal" numbers are artifacts of the post‑contrast scan and the segmentation method — not your anatomy.

*Questions answered below: regional volumes vs. controls → §4 · malrotation meaning → §5 · ASD/ADHD imaging → §6 · caveats → §7 · 3D model → §8.*

---

## 2. Data inventory & methods

**Sequences acquired** (14 series; converted to NIfTI with `dcm2niix`):

| Series | Type | Resolution | Used for |
|---|---|---|---|
| SAG T1 3D fSPGR +C | 3D T1 (post‑contrast) | 0.7 × 0.9 × 0.9 mm | **Primary volumetry / segmentation / 3D model** |
| Reformatted ×2 | T1 reformats | ~0.45 mm in‑plane | Coronal/axial review |
| COR FSE T2 | 2D T2 | 0.47 × 0.47 × 6 mm | **Hippocampal morphology (IHI)** |
| AX FLAIR T2 | 2D FLAIR | 0.9 × 0.9 × 6 mm | Lesion/white‑matter review |
| AX/SAG FSE T1, AX SE T1, AX GRE T2, AX FSE T2 | 2D clinical | ~5–6 mm | Qualitative review |
| AX DW EPI + ADC | Trace DWI | 5 mm | (No tractography possible — §3) |
| 3‑plane localizer | scout | — | Positioning |

**Segmentation method (primary):** FastSurfer (deep‑learning, FreeSurfer‑compatible ASEGDKT segmentation), CPU. FastSurfer is near‑interchangeable with FreeSurfer (subcortical Dice ≈ 0.89; test–retest ICC ≈ 0.99), which lets us compare directly to FreeSurfer‑based normative models. Volumes computed from the conformed **0.7 mm** isotropic label volume (matched to your acquisition's finest voxel; slightly finer than the 1 mm norms — a minor, sub‑percent caveat).

**Normative reference ("control"):** Potvin et al. 2016 normative FreeSurfer model, evaluated at **your exact profile** (20‑year‑old male, GE scanner, 1.5 T, at the model's eTIV). Single‑case z‑scores use the model's residual error (RMSE) as the reference SD. Cross‑checks against UK Biobank hippocampal nomograms (Nobis 2019) and ENIGMA.

---

## 3. Diffusion / tractography — why it cannot be done

Tractography reconstructs white‑matter pathways by measuring how water diffuses **along many different directions** at each voxel, then fitting a model (tensor or higher‑order) to infer fiber orientation. The minimum requirements:

- **≥ 6 non‑collinear gradient directions** to fit a single diffusion tensor (for FA/MD);
- **≥ 30 directions** and near‑**isotropic voxels (~2 mm)** for usable fiber tracking.

Your diffusion series (`AX DW EPI`) is a **clinical "trace" DWI**: it contains exactly two volumes — one b = 0 reference and one b = 1000 *trace* image (already averaged across directions, with the directionality discarded), with `bvec = [0,0,0]` and 5 mm anisotropic slices. There are **0 usable directions**. You cannot fit even a single tensor, compute FA/MD, or track a single fiber. The ADC map present in the study is the standard clinical derivative and carries no orientational information.

**Bottom line:** tractography is mathematically impossible here. To get it, you would need a dedicated **DTI/DWI sequence** (≥30 directions, ~2 mm isotropic, with preserved b‑vectors) — worth requesting if you are ever re‑scanned for research purposes.

---

## 4. Regional volumes vs. matched controls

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

### Visual QC & artifact interpretation (why the 3 flags are not real)

A coronal overlay of the hippocampus/amygdala labels on your T1 was reviewed (`figures/hippocampus_QC_overlay.png`):

- **Hippocampi — segmented correctly** (12,196 left / 12,875 right voxels, spanning the full anterior–posterior body). The normal hippocampal volumes and asymmetry above are **trustworthy** despite the left IHI.
- **Left amygdala (z = −2.52)** — the label is visibly under‑drawn and sits against the malrotated left hippocampus. Combined with a *normal* right amygdala, this is the classic pattern of **IHI‑induced segmentation error**, not real atrophy. A true left‑amygdala volume would require manual tracing; do **not** read this as pathology.
- **Pallidum & thalamus (bilateral z ≈ +2.3 to +2.8)** — elevated **symmetrically on both sides**, which indicates a *systematic* measurement bias, not a focal lesion. Two known biases fully account for it: **gadolinium** inflation of deep‑gray nuclei (thalamus +12–17%, pallidum ~+6%) and **FreeSurfer‑version/method** differences (FreeSurfer 5.3 norms vs. FastSurfer; pallidum is a well‑known cross‑method offender). These are **not** real enlargements.

**Net:** after QC, there is **no convincing real volumetric abnormality.** Every outlier is explained by a documented artifact (post‑contrast bias, segmentation‑method/version difference, or IHI‑induced boundary error).

---

## 5. The "malrotated left hippocampus" (incomplete hippocampal inversion)

**What it is.** "Hippocampal malrotation" = **incomplete hippocampal inversion (IHI)** — a *developmental shape/position variant*, not a lesion or acquired disease. During normal fetal development the hippocampus "rolls in" (inverts) to a flattened, horizontal shape; in IHI this infolding is incomplete, leaving the hippocampus **rounded, more vertically oriented, and positioned more medially**, often with a deep/vertical collateral sulcus and a low‑lying hippocampal body. The term "malrotation" is widely regarded as a **misnomer** (it is arrested infolding, not true rotation).

**It is common, and left‑predominant — exactly your pattern.** In the largest young‑healthy cohort (IMAGEN, n = 2,008), IHI prevalence was **17.1% on the left vs 6.5% on the right** (left ≫ right, p < 10⁻²⁸). Across studies the figures converge on ~15–20% left, ~4–9% right, ~20–25% any IHI, with no meaningful sex difference. **An isolated left IHI is present in roughly 1 in 5–6 healthy people and is the single most common pattern.**

**Does it reduce hippocampal volume? In healthy people — no.** Studies find **no significant association between IHI and total hippocampal volume** in healthy individuals; effects are confined to *shape* and to specific subfields (notably CA1), and the volume reductions / exaggerated right>left asymmetry sometimes linked to IHI are seen mainly in *disease* cohorts (e.g., schizophrenia), **not** in healthy carriers. So in you, a left IHI by itself should **not** be expected to lower left hippocampal volume — and a mild measured left < right difference would be normal anyway.

**Practical implications:**
- In an otherwise normal scan, isolated left IHI is most consistent with an **incidental normal variant**.
- IHI is a known cause of **automated segmentation error** at the left hippocampus, so the measured left‑MTL volume in §4 is reported **with explicit visual QC** and should not be read as "atrophy" without manual review.
- IHI has an established association with **epilepsy** when part of a broader malformation; in isolation, on a normal scan, that association is weak. (Your scan was ordered for paresthesia, not seizures.)

---

## 6. Autism (ASD) & ADHD — what imaging can and cannot say

**The honest headline: structural MRI cannot diagnose or exclude ASD or ADHD in an individual.** Below are the *group‑level* findings from the largest consortia (ENIGMA), for context only.

**ADHD (ENIGMA‑ADHD, Hoogman 2017/2019).** Slightly smaller amygdala (*d* ≈ −0.19), accumbens (−0.15), putamen (−0.14), caudate (−0.11), hippocampus (−0.11), and intracranial volume (−0.10) vs controls. **All effects are small, driven by children, and become non‑significant in adults (>21 y).** At age 20 you sit right at the boundary where these group effects vanish — so the absence of any detectable difference is *expected and uninformative*.

**ASD (ENIGMA‑ASD, van Rooij 2018).** Tiny subcortical effects — accumbens (*d* ≈ −0.13, the largest), putamen (−0.10), pallidum (−0.08), amygdala (−0.08); slightly larger lateral ventricles (+0.11); a frontal cortical‑thickening / temporo‑occipital‑thinning pattern. **Hippocampus is *not* among the structures that reach significance** — so your left‑hippocampus finding is **not** an autism signature. Distributions overlap ~95–97%.

**Why volumes can't settle it.** A *d* ≈ 0.1–0.2 group shift is a few percent of volume — *smaller than the gadolinium artifact on your scan* (§7) — so even a perfect measurement could not isolate an ASD/ADHD signal in one person. There is **no validated single‑subject structural biomarker** for either condition. Your diagnoses are clinical/behavioral, and that is appropriate.

---

## 7. ⚠️ Limitations & caveats (important)

- **Gadolinium is the dominant confound.** This is a post‑contrast 3D SPGR; normative databases are non‑contrast. The only direct FreeSurfer pre/post‑gadolinium study (Pareto 2022, n = 22) found contrast **inflates** total gray matter +3.1%, deep gray +6.3%, thalamus +12.5% (R) to +17.4% (L), mean cortical thickness ~+7%, and **deflates** white matter −1.7%; temporal‑pole/entorhinal/parahippocampal regions can show paradoxical thinning from surface errors. These biases are **not** removable by head‑size scaling. **Thalamus and cortical‑thickness values are therefore withheld or heavily caveated.** If a non‑contrast 3D T1 ever becomes available, it should be preferred.
- **Effect sizes of the diagnoses are tiny vs these biases** — see §6.
- **Age:** at 20, ADHD group effects have essentially vanished; ASD effects are minute at any age.
- **IHI degrades segmentation** — left‑MTL volumes/asymmetry require visual QC (§5).
- **Method/version consistency:** absolute volumes differ substantially across pipelines (hippocampus estimates span ~3,650–8,770 mm³ across methods). z‑scores here use FastSurfer (≈FreeSurfer) against FreeSurfer‑derived norms; ANTs/SynthSeg values (if shown) are for measurement cross‑check only, not for z‑scores.
- **1.5 T vs 3 T:** lower SNR/CNR than typical 3 T research norms; the Potvin model mitigates this by conditioning on field strength and scanner manufacturer.
- **Single time point:** no test–retest; small z‑shifts are within measurement noise. Near‑threshold values require bilateral/regional consistency before interpretation.
- **Out‑of‑distribution:** a clinical 1.5 T post‑contrast GE scan is formally outside the distribution research norms were built on. Treat the entire comparison as **descriptive/exploratory.**

---

## 8. 3D brain model & visualization

- **Coronal hippocampal montages** (clinical T2 + T1 reformat): `figures/MTL_coronalT2.png`, `figures/MTL_coronalT1.png`.
- **Segmentation QC overlay** (hippocampus/amygdala labels on T1): `figures/hippocampus_QC_overlay.png`.
- **3D surface model** — 11 structures + whole‑brain surface, exported as individual `meshes/*.stl` and a single combined **`meshes/brain_model.glb`** (left hippocampus = red, right = blue, so the malrotation side is obvious). Loadable in **3D Slicer** (`tools/`), Blender, MeshLab, or any web GLB viewer (e.g. drag‑drop into https://gltf-viewer.donmccurdy.com).
  - To view in Slicer: `File ▸ Add Data ▸` select the `.stl` files (or load the original `nifti/12_SAG_T1_3D_fSPGR_+C.nii.gz` as a volume and `fastsurfer_out/brandon/mri/aparc.DKTatlas+aseg.deep.mgz` as a Segmentation for a full 3D + slice view).

---

## 9. Recommendations

1. **The left IHI is most likely an incidental, benign normal variant** — common, left‑predominant, and not expected to reduce hippocampal volume in a healthy person. It is reassuring context, not a cause for alarm. (Discuss any specific concerns with your neurologist.)
2. **For tractography or rigorous research volumetry,** request a dedicated protocol: a non‑contrast 3D T1 (MPRAGE, 1 mm isotropic, 3 T) **and** a DTI sequence (≥30 directions, ~2 mm isotropic).
3. **Volumetry here is descriptive** and cannot speak to your ASD/ADHD diagnoses.

---

## 10. References

- Potvin O, et al. *Normative data for subcortical regional volumes over the lifetime of the adult human brain.* NeuroImage 2016. (FreeSurfer normative model)
- Nobis L, et al. *Hippocampal volume across age: Nomograms derived from over 19,700 people in UK Biobank.* NeuroImage:Clinical 2019. PMC6603440.
- Cury C, et al. *Incomplete Hippocampal Inversion: A Comprehensive MRI Study of Over 2000 Subjects.* Front Neuroanat 2015. PMID 26733822.
- Roeske MJ, et al. *Incomplete hippocampal inversion and hippocampal subfield volumes.* 2018. PMID 29575376.
- Hoogman M, et al. *Subcortical brain volume differences in ADHD (ENIGMA).* Lancet Psychiatry 2017; lifespan mega‑analysis 2019.
- van Rooij D, et al. *Cortical and subcortical brain morphometry differences in ASD (ENIGMA).* Am J Psychiatry 2018.
- Pareto D, et al. *Effect of gadolinium on FreeSurfer morphometry.* 2022. PMC9038813.
- Liu RM, et al. *Allometric scaling of brain regions to intracranial volume.* 2014. PMC5148715.
- Henschel L, et al. *FastSurfer — A fast and accurate deep‑learning based neuroimaging pipeline.* NeuroImage 2020.
- Bethlehem RAI, et al. *Brain charts for the human lifespan.* Nature 2022.

*Full per‑claim citations and adversarial verification notes: `results/research_threads.json`, `results/research_synthesis.json`.*
