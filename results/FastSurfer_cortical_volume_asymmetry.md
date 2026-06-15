# FastSurfer Cortical GM Volume — Left–Right Asymmetry (DKT atlas)

**Subject:** Brandon A. Belna · Male · age 20 at scan · post‑contrast 3D T1
**Pipeline:** FastSurfer ASEGDKT (DKT cortical parcellation)
**Source:** `results/cortical_region_asymmetry.json`

Per‑region cortical **gray‑matter volume** (cm³) and L−R asymmetry. Asymmetry index AI = (L − R) / mean · 100%; positive = larger on left.

> ⚠️ Absolute GM volume is gadolinium‑inflated (~+3%); **asymmetry** is more robust because the bias is bilateral. Small regions (e.g. cingulate sub‑parcels) carry high segmentation noise — read extreme single‑region values with caution. This complements the cortical **thickness** asymmetry in `FastSurfer_comparison.md` §4.

## Sorted by asymmetry (most leftward first)

| Region | Lobe | L (cm³) | R (cm³) | AI % |
|---|---|---|---|---|
| caudalanteriorcingulate | cingulate | 3.24 | 1.75 | +59.8 |
| rostralanteriorcingulate | cingulate | 3.47 | 1.98 | +54.6 |
| supramarginal | parietal | 12.50 | 9.47 | +27.6 |
| cuneus | occipital | 4.39 | 3.65 | +18.3 |
| lateraloccipital | occipital | 13.52 | 11.34 | +17.5 |
| middletemporal | temporal | 14.85 | 12.50 | +17.2 |
| caudalmiddlefrontal | frontal | 9.31 | 7.87 | +16.8 |
| parsopercularis | frontal | 4.48 | 3.88 | +14.4 |
| superiortemporal | temporal | 16.82 | 14.71 | +13.4 |
| transversetemporal | temporal | 1.35 | 1.19 | +12.0 |
| postcentral | parietal | 13.44 | 12.02 | +11.2 |
| rostralmiddlefrontal | frontal | 14.47 | 12.99 | +10.8 |
| parsorbitalis | frontal | 2.11 | 1.92 | +9.4 |
| medialorbitofrontal | frontal | 4.15 | 3.87 | +7.0 |
| isthmuscingulate | cingulate | 2.51 | 2.34 | +6.9 |
| posteriorcingulate | cingulate | 2.91 | 2.73 | +6.3 |
| insula | insula | 6.05 | 5.76 | +4.9 |
| precentral | frontal | 15.37 | 14.71 | +4.3 |
| parstriangularis | frontal | 4.71 | 4.52 | +4.1 |
| entorhinal | temporal | 0.94 | 0.96 | −1.8 |
| inferiorparietal | parietal | 14.06 | 14.32 | −1.8 |
| lateralorbitofrontal | frontal | 8.32 | 8.54 | −2.6 |
| fusiform | temporal | 6.49 | 6.70 | −3.2 |
| inferiortemporal | temporal | 9.06 | 9.59 | −5.7 |
| lingual | occipital | 7.30 | 7.94 | −8.5 |
| superiorfrontal | frontal | 30.13 | 33.29 | −10.0 |
| parahippocampal | temporal | 1.73 | 1.94 | −11.3 |
| paracentral | frontal | 3.96 | 4.45 | −11.7 |
| superiorparietal | parietal | 11.23 | 13.00 | −14.6 |
| precuneus | parietal | 9.10 | 10.63 | −15.5 |
| pericalcarine | occipital | 1.62 | 2.48 | −42.1 |

**Note:** Several left perisylvian / language regions (middle temporal, superior temporal, supramarginal, pars opercularis, transverse temporal) show leftward GM‑volume asymmetry — consistent with the thickness pattern and with typical left‑hemisphere language dominance. The extreme cingulate (+55–60%) and pericalcarine (−42%) values are dominated by small‑region segmentation noise rather than biology.
