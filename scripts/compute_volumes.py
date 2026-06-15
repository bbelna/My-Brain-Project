#!/usr/bin/env python
"""Generic regional volumetry from a FreeSurfer-style label volume.
Works on FastSurfer aseg+DKT, SynthSeg seg, antspynet DKT (all use FreeSurfer label IDs).
Computes per-region mm^3, L/R pairs, asymmetry index, and global summaries.

Usage: compute_volumes.py <label_nii_or_mgz> <method_name> [out_csv]
"""
import sys, os, json
import numpy as np
import nibabel as nib

# Core FreeSurfer aseg labels (subcortical + global) — sufficient for headline structures.
ASEG = {
    2:  "Left-Cerebral-White-Matter", 41: "Right-Cerebral-White-Matter",
    3:  "Left-Cerebral-Cortex",       42: "Right-Cerebral-Cortex",
    4:  "Left-Lateral-Ventricle",     43: "Right-Lateral-Ventricle",
    5:  "Left-Inf-Lat-Vent",          44: "Right-Inf-Lat-Vent",
    7:  "Left-Cerebellum-WM",         46: "Right-Cerebellum-WM",
    8:  "Left-Cerebellum-Cortex",     47: "Right-Cerebellum-Cortex",
    10: "Left-Thalamus",              49: "Right-Thalamus",
    11: "Left-Caudate",               50: "Right-Caudate",
    12: "Left-Putamen",               51: "Right-Putamen",
    13: "Left-Pallidum",              52: "Right-Pallidum",
    14: "3rd-Ventricle",              15: "4th-Ventricle",
    16: "Brain-Stem",
    17: "Left-Hippocampus",           53: "Right-Hippocampus",
    18: "Left-Amygdala",              54: "Right-Amygdala",
    24: "CSF",
    26: "Left-Accumbens-area",        58: "Right-Accumbens-area",
    28: "Left-VentralDC",             60: "Right-VentralDC",
    31: "Left-choroid-plexus",        63: "Right-choroid-plexus",
}

# L/R pairs for asymmetry analysis
PAIRS = [
    ("Hippocampus", 17, 53), ("Amygdala", 18, 54), ("Caudate", 11, 50),
    ("Putamen", 12, 51), ("Pallidum", 13, 52), ("Thalamus", 10, 49),
    ("Accumbens", 26, 58), ("Lateral-Ventricle", 4, 43),
    ("Cerebral-White-Matter", 2, 41), ("Cerebral-Cortex", 3, 42),
    ("VentralDC", 28, 60),
]

def load_lut(path):
    lut = {}
    if path and os.path.exists(path):
        for line in open(path):
            line = line.strip()
            if not line or line.startswith("#"): continue
            parts = line.split()
            if len(parts) >= 2 and parts[0].isdigit():
                lut[int(parts[0])] = parts[1]
    return lut

def main():
    seg_path = sys.argv[1]
    method = sys.argv[2] if len(sys.argv) > 2 else "method"
    out_csv = sys.argv[3] if len(sys.argv) > 3 else f"results/volumes_{method}.csv"
    lut_path = None
    for c in ["FastSurfer/FastSurferCNN/config/FreeSurferColorLUT.txt",
              "FastSurfer/recon_surf/FreeSurferColorLUT.txt",
              "tools/SynthSeg/data/labels_classes_priors/FreeSurferColorLUT.txt"]:
        if os.path.exists(c): lut_path = c; break
    lut = load_lut(lut_path)
    names = {**ASEG, **lut}  # external LUT adds cortical DKT names

    img = nib.load(seg_path)
    data = np.asanyarray(img.dataobj)
    vox_mm3 = abs(np.linalg.det(img.affine[:3, :3]))
    labels, counts = np.unique(data.astype(np.int64), return_counts=True)

    vol = {}
    for lab, cnt in zip(labels, counts):
        if lab == 0: continue
        vol[int(lab)] = float(cnt) * vox_mm3

    os.makedirs(os.path.dirname(out_csv) or ".", exist_ok=True)
    rows = []
    with open(out_csv, "w") as fh:
        fh.write("label_id,name,volume_mm3\n")
        for lab in sorted(vol):
            nm = names.get(lab, f"label_{lab}")
            fh.write(f"{lab},{nm},{vol[lab]:.1f}\n")
            rows.append((lab, nm, vol[lab]))

    # derived metrics
    def gv(lab): return vol.get(lab, 0.0)
    derived = {}
    # total brain segmentation volume (exclude CSF/ventricles) ~ BrainSegNotVent proxy
    brain_tissue_labels = [2,41,3,42,7,46,8,47,10,49,11,50,12,51,13,52,16,17,53,18,54,
                           26,58,28,60]
    derived["BrainSegVolNotVent_proxy_mm3"] = sum(gv(l) for l in brain_tissue_labels)
    derived["TotalGray_proxy_mm3"] = sum(gv(l) for l in [3,42,8,47,10,49,11,50,12,51,13,52,17,53,18,54,26,58])
    derived["TotalWhite_proxy_mm3"] = sum(gv(l) for l in [2,41,7,46])
    derived["Ventricles_mm3"] = sum(gv(l) for l in [4,43,5,44,14,15])
    derived["vox_mm3"] = vox_mm3
    derived["method"] = method

    asym = {}
    for nm, lL, lR in PAIRS:
        L, R = gv(lL), gv(lR)
        if L > 0 or R > 0:
            ai = (L - R) / (0.5*(L+R)) * 100 if (L+R) > 0 else 0.0
            asym[nm] = {"left_mm3": round(L,1), "right_mm3": round(R,1),
                        "asymmetry_pct_(L-R)/mean": round(ai,2)}

    summary = {"method": method, "seg_path": seg_path, "out_csv": out_csv,
               "derived": derived, "asymmetry": asym}
    out_json = out_csv.replace(".csv", ".json")
    json.dump(summary, open(out_json, "w"), indent=2)

    print(f"[{method}] wrote {out_csv} ({len(rows)} labels) + {out_json}; vox={vox_mm3:.4f} mm^3, LUT={lut_path}")
    print(f"  Hippocampus  L={asym.get('Hippocampus',{}).get('left_mm3')}  R={asym.get('Hippocampus',{}).get('right_mm3')}  asym%={asym.get('Hippocampus',{}).get('asymmetry_pct_(L-R)/mean')}")
    print(f"  Amygdala     L={asym.get('Amygdala',{}).get('left_mm3')}  R={asym.get('Amygdala',{}).get('right_mm3')}")
    print(f"  BrainSegNotVent_proxy={derived['BrainSegVolNotVent_proxy_mm3']/1000:.1f} mL")

if __name__ == "__main__":
    main()
