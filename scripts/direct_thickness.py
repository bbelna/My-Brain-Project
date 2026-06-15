#!/usr/bin/env python
"""Validated DiReCT (Kelly-Kapowski) cortical thickness from FastSurfer segmentation,
then per-DKT-region mean thickness + left/right thickness asymmetry.
Run with segenv python (has antspyx). No FreeSurfer / no license needed."""
import numpy as np, nibabel as nib, json, ants

ORIG="fastsurfer_out/brandon/mri/orig.mgz"
PARC="fastsurfer_out/brandon/mri/aparc.DKTatlas+aseg.full.mgz"
LUT="FastSurfer/FastSurferCNN/config/FreeSurferColorLUT.txt"

lut={}
for line in open(LUT):
    p=line.split()
    if len(p)>=2 and p[0].isdigit(): lut[int(p[0])]=p[1]

pimg=nib.load(PARC); parc=np.asanyarray(pimg.dataobj).astype(int)
gm = (parc>=1000)&(parc<3000)                       # cortical ribbon
wm = np.isin(parc,[2,41,251,252,253,254,255,7,46])  # cerebral+cerebellar WM + corpus callosum
# 3-class segmentation for kelly_kapowski: 2=GM, 3=WM, 1=other(within head)
kk = np.zeros(parc.shape,dtype="float32")
kk[gm]=2; kk[wm]=3
kk[(kk==0)&(parc>0)]=1

orig=ants.image_read(ORIG)
def to_ants(arr):
    im=ants.from_numpy(arr.astype("float32")); im=ants.copy_image_info(orig,im); return im
seg_a=to_ants(kk)
g_a=ants.smooth_image(to_ants(gm.astype("float32")),1.0)
w_a=ants.smooth_image(to_ants(wm.astype("float32")),1.0)

print("running DiReCT (kelly_kapowski)...")
thk=ants.kelly_kapowski(s=seg_a,g=g_a,w=w_a,its=45,r=0.025,m=1.5)
thk_np=thk.numpy()
ants.image_write(thk,"results/cortical_thickness.nii.gz")

# per-region mean thickness (over GM voxels with thickness>0)
nums=sorted({l-1000 for l in np.unique(parc) if 1000<=l<2000} & {l-2000 for l in np.unique(parc) if 2000<=l<3000})
rows=[]
for n in nums:
    Lm=parc==1000+n; Rm=parc==2000+n
    Lt=thk_np[Lm&(thk_np>0)]; Rt=thk_np[Rm&(thk_np>0)]
    if len(Lt)<20 or len(Rt)<20: continue
    L=float(Lt.mean()); R=float(Rt.mean())
    nm=lut.get(1000+n,f"region{n}").replace("ctx-lh-","")
    rows.append((nm,L,R,(L-R)/((L+R)/2)*100))

allt=thk_np[(gm)&(thk_np>0)]
print(f"\nMean cortical thickness (whole): {allt.mean():.2f} mm  (typical ~2.4-2.6 mm; +~7% gadolinium bias)")
print(f"\n{'region':26} {'L(mm)':>6} {'R(mm)':>6} {'asym%':>7}")
print("-"*50)
for nm,L,R,ai in sorted(rows,key=lambda x:-abs(x[3])):
    print(f"{nm:26} {L:6.2f} {R:6.2f} {ai:+7.1f}")
json.dump([{"region":r[0],"L_mm":round(r[1],2),"R_mm":round(r[2],2),"asym_pct":round(r[3],1)} for r in rows],
          open("results/thickness_asymmetry.json","w"),indent=2)
print("\nsaved results/thickness_asymmetry.json + results/cortical_thickness.nii.gz")
