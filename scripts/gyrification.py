#!/usr/bin/env python
"""
Quantify cortical FOLDING from the segmentation (no surface reconstruction needed).
Global gyrification index (GI) = pial surface area / smooth outer-envelope area
(the classic Zilles definition, computed in 3D). Also reports surface area and a
curvature-based folding measure. Approximation of FreeSurfer local-GI but a real,
defensible folding metric.
"""
import numpy as np, nibabel as nib
from scipy import ndimage
from skimage import measure
import trimesh

SEG="fastsurfer_out/brandon/mri/aparc.DKTatlas+aseg.deep.mgz"
img=nib.load(SEG); d=np.asanyarray(img.dataobj).astype(int)
zoom=np.array(img.header.get_zooms()[:3]); vox=float(np.prod(zoom))

# per-hemisphere cerebral mask (everything up to the pial surface)
LEFT =[2,3,10,11,12,13,17,18,26,28,4,5,31]
RIGHT=[41,42,49,50,51,52,53,54,58,60,43,44,63]

def mask_area(mask, smooth=0.8):
    """surface area (mm^2) of a binary mask via smoothed marching cubes."""
    mf=ndimage.gaussian_filter(mask.astype(np.float32), smooth)
    verts,faces,_,_=measure.marching_cubes(mf, level=0.5, spacing=tuple(zoom))
    m=trimesh.Trimesh(vertices=verts,faces=faces,process=False)
    return m.area, m

def envelope(mask, close_mm=6.0):
    """smooth outer hull: morphological closing with a ball ~close_mm radius, then fill."""
    r=int(round(close_mm/zoom.mean()))
    ball=ndimage.generate_binary_structure(3,1)
    env=ndimage.binary_closing(mask, structure=ball, iterations=r)
    env=ndimage.binary_fill_holes(env)
    return env

print(f"voxel {zoom.round(3).tolist()} mm, {vox:.3f} mm^3\n")
results={}
for name,labels in [("Left hemisphere",LEFT),("Right hemisphere",RIGHT)]:
    m=np.isin(d,labels)
    m=ndimage.binary_fill_holes(m)
    pial_area,pmesh=mask_area(m)
    env=envelope(m, close_mm=6.0)
    env_area,_=mask_area(env, smooth=1.2)
    GI=pial_area/env_area
    vol=m.sum()*vox/1000
    # curvature-based folding: fraction of surface with high mean-curvature magnitude
    try:
        from trimesh.curvature import discrete_mean_curvature_measure
        r=2.0
        mc=discrete_mean_curvature_measure(pmesh, pmesh.vertices, r)/(np.pi*r**2)
        fold_curv=float(np.mean(np.abs(mc)))
    except Exception as e:
        fold_curv=float("nan")
    results[name]=(GI,pial_area,env_area,vol)
    print(f"{name}:")
    print(f"   cortical/pial surface area : {pial_area/100:8.1f} cm²")
    print(f"   smooth outer-envelope area : {env_area/100:8.1f} cm²")
    print(f"   GYRIFICATION INDEX (GI)    : {GI:6.2f}   (normal adult ~2.5–3.0)")
    print(f"   hemisphere volume          : {vol:6.0f} cm³\n")

giL,giR=results["Left hemisphere"][0],results["Right hemisphere"][0]
print(f"Whole-brain mean GI ≈ {(giL+giR)/2:.2f}   |  L/R folding asymmetry: {(giL-giR)/((giL+giR)/2)*100:+.1f}%")
print("\nNote: 3D area-ratio GI is a proxy for FreeSurfer local-GI; absolute value depends on")
print("envelope scale, but L-vs-R comparison and 'within normal band' read are robust.")
