#!/usr/bin/env python
"""
Visual QC overlay: hippocampus (L=red, R=blue) + amygdala (L=orange, R=cyan)
segmentation labels overlaid on the conformed T1, coronal slices through the
medial temporal lobe. Mandatory check because incomplete hippocampal inversion
(IHI) degrades automated hippocampal segmentation.

Usage: make_hippo_qc.py <conformed_t1.mgz> <seg.mgz> <out.png>
"""
import sys, os
import numpy as np
import nibabel as nib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap

T1 = sys.argv[1] if len(sys.argv) > 1 else "fastsurfer_out/brandon/mri/orig.mgz"
SEG = sys.argv[2] if len(sys.argv) > 2 else "fastsurfer_out/brandon/mri/aparc.DKTatlas+aseg.deep.mgz"
OUT = sys.argv[3] if len(sys.argv) > 3 else "figures/hippocampus_QC_overlay.png"
os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)

LABELS = {17:(1,0.1,0.1), 53:(0.2,0.4,1.0), 18:(1,0.6,0.1), 54:(0.1,0.8,0.8)}  # L/R hippo, L/R amyg

t1 = nib.as_closest_canonical(nib.load(T1))
sg = nib.as_closest_canonical(nib.load(SEG))
t1d = t1.get_fdata(); sgd = np.asanyarray(sg.dataobj).astype(np.int32)
zoom = t1.header.get_zooms()[:3]

# find coronal slices (axis1, P->A in RAS) that contain hippocampus
hipp_mask = np.isin(sgd, [17,53])
ys = np.where(hipp_mask.any(axis=(0,2)))[0]
if len(ys)==0:
    print("NO HIPPOCAMPUS LABELS FOUND — segmentation QC FAIL"); sys.exit(2)
y0,y1 = ys.min(), ys.max()
idxs = np.linspace(y0, y1, 8).astype(int)
vmax = np.percentile(t1d, 99.5)
asp = zoom[2]/zoom[0]

fig, axes = plt.subplots(2,4, figsize=(16,8))
for ax,yi in zip(axes.ravel(), idxs):
    bg = np.rot90(t1d[:,yi,:])
    ax.imshow(bg, cmap="gray", vmin=0, vmax=vmax, aspect=asp)
    seg_sl = np.rot90(sgd[:,yi,:])
    overlay = np.zeros((*seg_sl.shape,4))
    for lab,(r,g,b) in LABELS.items():
        m = seg_sl==lab
        overlay[m] = (r,g,b,0.55)
    ax.imshow(overlay, aspect=asp)
    ax.set_title(f"coronal y={yi}", fontsize=10); ax.axis("off")
    ax.text(0.03,0.95,"L",color="yellow",fontsize=13,fontweight="bold",transform=ax.transAxes,va="top")
    ax.text(0.92,0.95,"R",color="yellow",fontsize=13,fontweight="bold",transform=ax.transAxes,va="top")
fig.suptitle("Hippocampus QC overlay — L hippo=red, R hippo=blue, amygdala=orange/cyan (L=patient left)",fontsize=12)
fig.tight_layout(rect=[0,0,1,0.96])
fig.savefig(OUT, dpi=130, bbox_inches="tight"); plt.close(fig)

# also report the L/R hippocampus slice-extent & centroid for QC commentary
for lab,nm in [(17,"L-Hippocampus"),(53,"R-Hippocampus")]:
    m=sgd==lab
    if m.any():
        ys2=np.where(m.any(axis=(0,2)))[0]
        cen=np.array(np.where(m)).mean(axis=1)
        print(f"{nm}: voxels={int(m.sum())} A-extent(slices)={ys2.min()}-{ys2.max()} centroid(vox)={cen.round(1).tolist()}")
print("wrote", OUT)
