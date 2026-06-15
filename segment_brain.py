#!/usr/bin/env python3
"""
Comprehensive structural segmentation + volumetry using ANTsPyNet.
Input : nifti/12_SAG_T1_3D_fSPGR_+C.nii.gz  (3D T1, post-contrast)
Outputs: seg/*.nii.gz label maps  +  seg/volumes_*.csv  +  seg/SEG_SUMMARY.json
Runs on CPU. Each stage is wrapped so a failure in one doesn't kill the rest.
"""
import os, json, time, traceback
import numpy as np
import ants
import antspynet

T1_PATH = "nifti/12_SAG_T1_3D_fSPGR_+C.nii.gz"
OUT = "seg"
os.makedirs(OUT, exist_ok=True)
log = lambda m: print(f"[{time.strftime('%H:%M:%S')}] {m}", flush=True)

summary = {"input": T1_PATH, "stages": {}}

def vox_vol_mm3(img):
    s = ants.get_spacing(img)
    return float(np.prod(s))

def label_volumes(seg_img, label_names=None):
    """Return {label:int -> volume mm3} for a label image."""
    arr = seg_img.numpy()
    vv = vox_vol_mm3(seg_img)
    labs, counts = np.unique(arr.astype(np.int32), return_counts=True)
    out = {}
    for l, c in zip(labs, counts):
        if l == 0:
            continue
        name = label_names.get(int(l), str(int(l))) if label_names else str(int(l))
        out[name] = round(float(c) * vv, 1)
    return out

# ---------------------------------------------------------------- load + N4
log("Loading T1 and running N4 bias-field correction...")
t1 = ants.image_read(T1_PATH)
summary["t1_shape"] = list(t1.shape)
summary["t1_spacing_mm"] = [round(float(x), 4) for x in ants.get_spacing(t1)]
summary["voxel_volume_mm3"] = round(vox_vol_mm3(t1), 5)
t1n4 = ants.n4_bias_field_correction(t1)
ants.image_write(t1n4, f"{OUT}/t1_n4.nii.gz")

# ---------------------------------------------------------------- brain extraction / ICV
try:
    log("Brain extraction (for ICV / brain volume)...")
    prob = antspynet.brain_extraction(t1n4, modality="t1", verbose=True)
    mask = ants.threshold_image(prob, 0.5, 1.5, 1, 0)
    ants.image_write(mask, f"{OUT}/brain_mask.nii.gz")
    brain_vol = float(mask.sum()) * vox_vol_mm3(mask)
    summary["stages"]["brain_extraction"] = {
        "brain_volume_mm3": round(brain_vol, 1),
        "brain_volume_cm3": round(brain_vol/1000, 1),
    }
    log(f"  brain volume = {brain_vol/1000:.1f} cm^3")
except Exception:
    summary["stages"]["brain_extraction"] = {"error": traceback.format_exc()[-500:]}
    log("  brain_extraction FAILED"); print(traceback.format_exc())

# ---------------------------------------------------------------- eTIV via MNI affine scaling
try:
    log("Estimating intracranial volume via MNI affine (eTIV-equivalent)...")
    mni = ants.image_read(antspynet.get_antsxnet_data("mni152"))
    reg = ants.registration(fixed=mni, moving=t1n4, type_of_transform="Affine")
    import scipy.io as sio  # ants writes .mat affine
    tx = ants.read_transform(reg["fwdtransforms"][0])
    M = np.array(tx.parameters[:9]).reshape(3, 3)
    det = abs(np.linalg.det(M))
    # FreeSurfer-style eTIV constant; det maps subject->MNI so eTIV ~ const/det
    etiv = 1948106.0 / det if det > 0 else None
    summary["stages"]["etiv"] = {"affine_det": round(det, 5),
                                 "eTIV_mm3": round(etiv, 1) if etiv else None,
                                 "eTIV_cm3": round(etiv/1000, 1) if etiv else None}
    log(f"  eTIV ~= {etiv/1000:.1f} cm^3" if etiv else "  eTIV n/a")
except Exception:
    summary["stages"]["etiv"] = {"error": traceback.format_exc()[-500:]}
    log("  eTIV FAILED"); print(traceback.format_exc())

# ---------------------------------------------------------------- deep_atropos tissue seg
try:
    log("deep_atropos tissue segmentation (CSF/GM/WM/deepGM/brainstem/cerebellum)...")
    da = antspynet.deep_atropos(t1n4, verbose=True)
    seg = da["segmentation_image"]
    ants.image_write(seg, f"{OUT}/deep_atropos_seg.nii.gz")
    atropos_names = {1:"CSF",2:"gray_matter",3:"white_matter",4:"deep_gray_matter",
                     5:"brain_stem",6:"cerebellum"}
    vols = label_volumes(seg, atropos_names)
    summary["stages"]["deep_atropos"] = {"volumes_mm3": vols}
    log(f"  tissue volumes: {vols}")
    with open(f"{OUT}/volumes_tissue.csv","w") as f:
        f.write("structure,volume_mm3\n")
        for k,v in vols.items(): f.write(f"{k},{v}\n")
except Exception:
    summary["stages"]["deep_atropos"] = {"error": traceback.format_exc()[-500:]}
    log("  deep_atropos FAILED"); print(traceback.format_exc())

# ---------------------------------------------------------------- DKT cortical+subcortical parcellation
try:
    log("DKT Desikan-Killiany-Tourville parcellation (cortical + subcortical)...")
    dkt = antspynet.desikan_killiany_tourville_labeling(t1n4, verbose=True)
    dkt_img = dkt if isinstance(dkt, ants.core.ants_image.ANTsImage) else dkt["segmentation_image"]
    ants.image_write(dkt_img, f"{OUT}/dkt_parcellation.nii.gz")
    vols = label_volumes(dkt_img, antspynet.__dict__.get("dkt_label_names", None))
    summary["stages"]["dkt"] = {"n_labels": len(vols), "volumes_mm3": vols}
    with open(f"{OUT}/volumes_dkt.csv","w") as f:
        f.write("label,volume_mm3\n")
        for k,v in vols.items(): f.write(f"{k},{v}\n")
    log(f"  DKT labels: {len(vols)}")
except Exception:
    summary["stages"]["dkt"] = {"error": traceback.format_exc()[-500:]}
    log("  DKT FAILED"); print(traceback.format_exc())

# ---------------------------------------------------------------- deep_flash MTL / hippocampal subfields
try:
    log("deep_flash medial-temporal-lobe / hippocampal subfield segmentation...")
    df = antspynet.deep_flash(t1n4, verbose=True)
    df_img = df["segmentation_image"] if isinstance(df, dict) else df
    ants.image_write(df_img, f"{OUT}/deep_flash_mtl.nii.gz")
    vols = label_volumes(df_img)
    summary["stages"]["deep_flash"] = {"volumes_mm3": vols}
    with open(f"{OUT}/volumes_deepflash.csv","w") as f:
        f.write("label,volume_mm3\n")
        for k,v in vols.items(): f.write(f"{k},{v}\n")
    log(f"  deep_flash labels: {len(vols)}")
except Exception:
    summary["stages"]["deep_flash"] = {"error": traceback.format_exc()[-500:]}
    log("  deep_flash FAILED"); print(traceback.format_exc())

with open(f"{OUT}/SEG_SUMMARY.json","w") as f:
    json.dump(summary, f, indent=2)
log("DONE. Summary written to seg/SEG_SUMMARY.json")
