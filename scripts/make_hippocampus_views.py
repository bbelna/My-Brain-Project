#!/usr/bin/env python
"""Coronal hippocampal montages with explicit patient L/R labeling (neurological convention).
Image LEFT column = patient LEFT (the malrotated side)."""
import sys, os
import nibabel as nib
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT = "figures"
os.makedirs(OUT, exist_ok=True)

def load_canon(f):
    return nib.as_closest_canonical(nib.load(f))

def norm8(a, lo=1, hi=99):
    a = a.astype(np.float32)
    p1, p99 = np.percentile(a, lo), np.percentile(a, hi)
    a = np.clip((a - p1) / (p99 - p1 + 1e-6), 0, 1)
    return (a * 255).astype(np.uint8)

def coronal_slice_img(data, a_idx):
    """Return a 2D uint8 image (superior up, patient-left on image-left)."""
    cor = data[:, a_idx, :]           # (R, S)
    disp = np.flipud(cor.T)           # rows=S (sup top), cols=R (low R=patient left at col0)
    return disp

def montage(vol_path, out_name, n=16, crop=None, title=""):
    img = load_canon(vol_path)
    data = img.get_fdata()
    data8 = norm8(data)
    nA = data.shape[1]
    # center band of coronal slices
    lo, hi = int(nA*0.30), int(nA*0.72)
    idxs = np.linspace(lo, hi, n).astype(int)
    tiles = []
    for a in idxs:
        d = coronal_slice_img(data8, a)
        if crop:  # crop to medial temporal region: (rowfrac0,rowfrac1,colfrac0,colfrac1)
            H, W = d.shape
            r0,r1,c0,c1 = crop
            d = d[int(H*r0):int(H*r1), int(W*c0):int(W*c1)]
        tiles.append((a, d))
    # build grid
    th, tw = tiles[0][1].shape
    cols = 4
    rows = int(np.ceil(len(tiles)/cols))
    pad = 4
    canvas = Image.new("L", (cols*(tw+pad)+pad, rows*(th+pad)+pad), 0)
    drw = ImageDraw.Draw(canvas)
    for i,(a,d) in enumerate(tiles):
        r,c = divmod(i, cols)
        im = Image.fromarray(d)
        x = pad + c*(tw+pad); y = pad + r*(th+pad)
        canvas.paste(im, (x,y))
        drw.text((x+3,y+3), f"slice {a}", fill=255)
        # L/R markers
        drw.text((x+3, y+th-14), "L", fill=255)
        drw.text((x+tw-12, y+th-14), "R", fill=255)
    canvas = canvas.convert("RGB")
    p = os.path.join(OUT, out_name)
    canvas.save(p)
    print(f"saved {p}  ({len(tiles)} slices, tile {tw}x{th})")
    return p

if __name__ == "__main__":
    # 1) full-brain coronal montage from high-res reformat
    montage("nifti/1201_Reformatted.nii.gz", "coronal_SPGR_montage.png", n=16)
    # 2) clinical coronal T2 montage
    montage("nifti/9_COR_FSE_T2.nii.gz", "coronal_T2_montage.png", n=16)
    # 3) hippocampus-zoom from high-res reformat (crop to inferior-medial: lower 60%, central 60%)
    montage("nifti/1201_Reformatted.nii.gz", "hippocampus_zoom_SPGR.png", n=12,
            crop=(0.45, 0.95, 0.20, 0.80))
    montage("nifti/9_COR_FSE_T2.nii.gz", "hippocampus_zoom_T2.png", n=12,
            crop=(0.45, 0.95, 0.20, 0.80))
