#!/usr/bin/env python
"""Per-region cortical VOLUME asymmetry (DKT atlas) — individual lateralization profile.
AI = (L - R) / mean * 100  (+ = left larger). Needs the full DKT parcellation.
"""
import numpy as np, nibabel as nib, sys, json

PARC="fastsurfer_out/brandon/mri/aparc.DKTatlas+aseg.full.mgz"
LUT="FastSurfer/FastSurferCNN/config/FreeSurferColorLUT.txt"

lut={}
for line in open(LUT):
    p=line.split()
    if len(p)>=2 and p[0].isdigit(): lut[int(p[0])]=p[1]

img=nib.load(PARC); d=np.asanyarray(img.dataobj).astype(int)
vox=abs(np.linalg.det(img.affine[:3,:3]))/1000.0  # cm^3

# DKT cortical region numbers (lh=1000+n, rh=2000+n)
nums=sorted({l-1000 for l in np.unique(d) if 1000<=l<2000} & {l-2000 for l in np.unique(d) if 2000<=l<3000})
# lobe grouping by region name
LOBE={
 "frontal":["superiorfrontal","rostralmiddlefrontal","caudalmiddlefrontal","parsopercularis",
   "parstriangularis","parsorbitalis","lateralorbitofrontal","medialorbitofrontal","precentral","paracentral"],
 "parietal":["superiorparietal","inferiorparietal","supramarginal","postcentral","precuneus"],
 "temporal":["superiortemporal","middletemporal","inferiortemporal","fusiform","transversetemporal",
   "entorhinal","parahippocampal"],
 "occipital":["lateraloccipital","lingual","cuneus","pericalcarine"],
 "cingulate":["rostralanteriorcingulate","caudalanteriorcingulate","posteriorcingulate","isthmuscingulate"],
 "insula":["insula"],
}
def lobe_of(nm):
    for lo,regs in LOBE.items():
        if any(r in nm for r in regs): return lo
    return "other"

rows=[]
for n in nums:
    L=(d==1000+n).sum()*vox; R=(d==2000+n).sum()*vox
    if L+R<0.1: continue
    nm=lut.get(1000+n,f"region{n}").replace("ctx-lh-","")
    ai=(L-R)/((L+R)/2)*100
    rows.append((nm,lobe_of(nm),L,R,ai))

print(f"{'region':28} {'lobe':9} {'L(cm³)':>7} {'R(cm³)':>7} {'asym%':>7}")
print("-"*64)
for nm,lo,L,R,ai in sorted(rows,key=lambda x:-abs(x[4])):
    print(f"{nm:28} {lo:9} {L:7.2f} {R:7.2f} {ai:+7.1f}")

# lobe totals
print("\n=== LOBE TOTALS (L vs R) ===")
for lo in list(LOBE)+["other"]:
    L=sum(r[2] for r in rows if r[1]==lo); R=sum(r[3] for r in rows if r[1]==lo)
    if L+R>0:
        print(f"  {lo:10} L {L:6.1f} / R {R:6.1f}  asym {(L-R)/((L+R)/2)*100:+5.1f}%")
tL=sum(r[2] for r in rows); tR=sum(r[3] for r in rows)
print(f"  {'TOTAL ctx':10} L {tL:6.1f} / R {tR:6.1f}  asym {(tL-tR)/((tL+tR)/2)*100:+5.1f}%")
json.dump([{"region":r[0],"lobe":r[1],"L_cm3":round(r[2],2),"R_cm3":round(r[3],2),"asym_pct":round(r[4],1)} for r in rows],
          open("results/cortical_region_asymmetry.json","w"),indent=2)
print("\nsaved results/cortical_region_asymmetry.json")
