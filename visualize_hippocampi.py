#!/usr/bin/env python3
"""
Tight, labeled coronal views of the medial temporal lobes for IHI assessment.
Crops to the inferior-central region (where the hippocampi sit) and labels
patient LEFT vs RIGHT. Coronal T2 is the key sequence.
"""
import os
import numpy as np
import nibabel as nib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

os.makedirs("figures", exist_ok=True)

def load_ras(p):
    img = nib.as_closest_canonical(nib.load(p))
    return img.get_fdata(), img.header.get_zooms()[:3]

def mtl_montage(path, out, slc_lo=0.35, slc_hi=0.70, n=8,
                z_keep=(0.05, 0.62), x_keep=(0.22, 0.78), title=""):
    """Coronal slices cropped to inferior-central MTL region.
    RAS: axis0=x (L->R), axis1=y (P->A, coronal index), axis2=z (I->S)."""
    data, zoom = load_ras(path)
    ny = data.shape[1]
    idxs = np.linspace(int(ny*slc_lo), int(ny*slc_hi), n).astype(int)
    asp = zoom[2]/zoom[0]
    cols = 4; rows = int(np.ceil(n/cols))
    fig, axes = plt.subplots(rows, cols, figsize=(cols*3.4, rows*3.4))
    vmax = np.percentile(data, 99.5)
    nx, nz = data.shape[0], data.shape[2]
    x0,x1 = int(nx*x_keep[0]), int(nx*x_keep[1])
    z0,z1 = int(nz*z_keep[0]), int(nz*z_keep[1])
    for ax, yi in zip(axes.ravel(), idxs):
        sl = data[:, yi, :]            # (x, z)
        sl = np.rot90(sl)              # (z up, x) ; row0=top=high z
        # after rot90, rows are z reversed (top=high z=superior). inferior=bottom rows.
        # crop: keep bottom region (inferior) -> rows from (1-z_keep[1]) to (1-z_keep[0])
        H, W = sl.shape
        r0 = int(H*(1-z_keep[1])); r1 = int(H*(1-z_keep[0]))
        c0 = int(W*x_keep[0]); c1 = int(W*x_keep[1])
        crop = sl[r0:r1, c0:c1]
        ax.imshow(crop, cmap="gray", vmin=0, vmax=vmax, aspect=asp, origin="upper")
        ax.set_title(f"coronal y={yi}", fontsize=9); ax.axis("off")
        # L/R labels (RAS: x small = patient LEFT? No: RAS x increases to Right.
        # image columns = x ascending L->R, so left columns = patient LEFT)
        ax.text(0.03,0.95,"L", color="yellow", fontsize=13, fontweight="bold",
                transform=ax.transAxes, va="top")
        ax.text(0.92,0.95,"R", color="yellow", fontsize=13, fontweight="bold",
                transform=ax.transAxes, va="top")
    for ax in axes.ravel()[len(idxs):]:
        ax.axis("off")
    fig.suptitle(title, fontsize=12)
    fig.tight_layout(rect=[0,0,1,0.96])
    fig.savefig(out, dpi=145, bbox_inches="tight"); plt.close(fig)
    print("wrote", out, "| vol shape", data.shape, "zoom", tuple(round(float(z),3) for z in zoom))

if __name__ == "__main__":
    mtl_montage("nifti/9_COR_FSE_T2.nii.gz", "figures/MTL_coronalT2.png",
                slc_lo=0.30, slc_hi=0.75, n=8,
                title="Coronal T2 FSE — medial temporal lobes (L = patient left)")
    mtl_montage("nifti/12_SAG_T1_3D_fSPGR_+C.nii.gz", "figures/MTL_coronalT1.png",
                slc_lo=0.34, slc_hi=0.60, n=8,
                title="3D T1 fSPGR coronal reformat — medial temporal lobes (L = patient left)")
    print("DONE")
