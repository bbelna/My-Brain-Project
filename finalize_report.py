#!/usr/bin/env python3
"""
Finalize the report once FastSurfer segmentation exists.
- Compute regional volumes from the aseg/DKT label volume.
- Compare subcortical structures to Potvin normative model (z, percentile).
- Compute hippocampal asymmetry.
- Build markdown tables + executive summary, inject into REPORT.md.
Run with the main venv (has nibabel/numpy).
"""
import os, json, math, re, sys
import numpy as np
import nibabel as nib

SEG = "fastsurfer_out/brandon/mri/aparc.DKTatlas+aseg.deep.mgz"
NORMS = "results/norms.json"
REPORT = "REPORT.md"

ASEG = {
    2:"Left-Cerebral-White-Matter",41:"Right-Cerebral-White-Matter",
    3:"Left-Cerebral-Cortex",42:"Right-Cerebral-Cortex",
    4:"Left-Lateral-Ventricle",43:"Right-Lateral-Ventricle",
    5:"Left-Inf-Lat-Vent",44:"Right-Inf-Lat-Vent",
    7:"Left-Cerebellum-WM",46:"Right-Cerebellum-WM",
    8:"Left-Cerebellum-Cortex",47:"Right-Cerebellum-Cortex",
    10:"Left-Thalamus",49:"Right-Thalamus",
    11:"Left-Caudate",50:"Right-Caudate",
    12:"Left-Putamen",51:"Right-Putamen",
    13:"Left-Pallidum",52:"Right-Pallidum",
    14:"3rd-Ventricle",15:"4th-Ventricle",16:"Brain-Stem",
    17:"Left-Hippocampus",53:"Right-Hippocampus",
    18:"Left-Amygdala",54:"Right-Amygdala",24:"CSF",
    26:"Left-Accumbens-area",58:"Right-Accumbens-area",
    28:"Left-VentralDC",60:"Right-VentralDC",
    31:"Left-choroid-plexus",63:"Right-choroid-plexus",
}
PAIRS=[("Hippocampus",17,53),("Amygdala",18,54),("Caudate",11,50),
       ("Putamen",12,51),("Pallidum",13,52),("Thalamus",10,49),
       ("Accumbens-area",26,58),("Lateral-Ventricle",4,43)]

def norm_cdf(z): return 0.5*(1+math.erf(z/math.sqrt(2)))

def main():
    if not os.path.exists(SEG):
        print("SEG not found:", SEG); sys.exit(1)
    img=nib.load(SEG); data=np.asanyarray(img.dataobj)
    vox=abs(np.linalg.det(img.affine[:3,:3]))
    labs,cnts=np.unique(data.astype(np.int64),return_counts=True)
    vol={int(l):float(c)*vox for l,c in zip(labs,cnts) if l!=0}
    g=lambda l: vol.get(l,0.0)

    # global proxies
    brain_tissue=[2,41,3,42,7,46,8,47,10,49,11,50,12,51,13,52,16,17,53,18,54,26,58,28,60]
    brainseg=sum(g(l) for l in brain_tissue)
    total_gm=sum(g(l) for l in [3,42,8,47,10,49,11,50,12,51,13,52,17,53,18,54,26,58])
    total_wm=sum(g(l) for l in [2,41,7,46])
    vent=sum(g(l) for l in [4,43,5,44,14,15])

    norms=json.load(open(NORMS))
    # subcortical comparison table
    rows=[]
    for nm,name in [("Left-Hippocampus","Hippocampus (L)"),("Right-Hippocampus","Hippocampus (R)"),
                    ("Left-Amygdala","Amygdala (L)"),("Right-Amygdala","Amygdala (R)"),
                    ("Left-Caudate","Caudate (L)"),("Right-Caudate","Caudate (R)"),
                    ("Left-Putamen","Putamen (L)"),("Right-Putamen","Putamen (R)"),
                    ("Left-Pallidum","Pallidum (L)"),("Right-Pallidum","Pallidum (R)"),
                    ("Left-Accumbens-area","Accumbens (L)"),("Right-Accumbens-area","Accumbens (R)"),
                    ("Left-Thalamus","Thalamus (L) ⚠️"),("Right-Thalamus","Thalamus (R) ⚠️")]:
        lab=[k for k,v in ASEG.items() if v==nm][0]
        obs=g(lab); ref=norms.get(nm,{})
        mean=ref.get("mean"); sd=ref.get("sd")
        if mean and sd:
            z=(obs-mean)/sd; pct=norm_cdf(z)*100
            flag="**outside 95% range**" if abs(z)>=2 else (">1 SD" if abs(z)>=1 else "normal")
            withhold=ref.get("WITHHOLD","")
            rows.append((name,obs,mean,sd,z,pct,flag,withhold))
        else:
            rows.append((name,obs,mean,None,None,None,"(skewed/no SD)",""))

    # asymmetry
    asym={}
    for nm,lL,lR in PAIRS:
        L,R=g(lL),g(lR)
        if L+R>0:
            asym[nm]={"L":round(L,1),"R":round(R,1),"AI_pct":round((L-R)/(0.5*(L+R))*100,2)}

    # build markdown table
    tbl=["| Structure | Observed (mm³) | Control mean ± RMSE | z | %ile | Verdict |",
         "|---|---|---|---|---|---|"]
    for name,obs,mean,sd,z,pct,flag,wh in rows:
        if z is None:
            tbl.append(f"| {name} | {obs:.0f} | {mean} | — | — | {flag} |")
        else:
            note=" — *gadolinium-inflated, do not trust*" if wh else ""
            tbl.append(f"| {name} | {obs:.0f} | {mean:.0f} ± {sd:.0f} | {z:+.2f} | {pct:.0f} | {flag}{note} |")
    tbl="\n".join(tbl)

    hip=asym["Hippocampus"]
    hip_txt=(f"**Hippocampus:** Left = {hip['L']:.0f} mm³, Right = {hip['R']:.0f} mm³, "
             f"asymmetry index (L−R)/mean = {hip['AI_pct']:+.1f}%. "
             f"Normal population pattern is mild **right > left** (Hedges g≈0.24); "
             f"{'this matches the normal pattern (R>L)' if hip['AI_pct']<0 else 'this shows L>R (opposite to the typical mild R>L; interpret with the IHI segmentation-QC caveat)'}.")

    glob=(f"**Global (proxy, from segmentation):** brain-tissue segmentation volume ≈ {brainseg/1000:.0f} cm³ "
          f"(total GM ≈ {total_gm/1000:.0f} cm³, total cerebral WM ≈ {total_wm/1000:.0f} cm³, "
          f"ventricles ≈ {vent/1000:.1f} cm³). Note: this is segmentation-derived, not FreeSurfer eTIV "
          f"(seg-only run); WM is gadolinium-deflated (~−2%), GM gadolinium-inflated (~+3%).")

    # summary verdict
    nbad=sum(1 for r in rows if r[4] is not None and abs(r[4])>=2 and not r[7])
    summary=(f"Segmentation completed (FastSurfer ASEGDKT, {vox:.3f} mm³ voxels). "
             f"Of the reliably-measurable subcortical structures, **{nbad}** fell outside the ±2 SD control range "
             f"(thalamus excluded as gadolinium-unreliable). "
             f"Left hippocampus = {hip['L']:.0f} mm³ (control ≈ {norms['Left-Hippocampus']['mean']:.0f} ± {norms['Left-Hippocampus']['sd']:.0f}). "
             f"See §4–§5 for detail and the mandatory left-hippocampus visual-QC note.")

    block=f"""### Segmentation results

{summary}

{tbl}

*Control = Potvin et al. 2016 FreeSurfer normative model at this subject's profile (20yo male, GE, 1.5T). z=(observed−predicted)/RMSE. ⚠️ thalamus shown for completeness but **gadolinium-unreliable** (+12–17% inflation).*

{hip_txt}

{glob}
"""
    # save artifacts
    json.dump({"volumes_mm3":{ASEG.get(k,str(k)):round(v,1) for k,v in vol.items()},
               "asymmetry":asym,"global":{"brainseg_cm3":brainseg/1000,"gm_cm3":total_gm/1000,
               "wm_cm3":total_wm/1000,"vent_cm3":vent/1000},"voxel_mm3":vox},
              open("results/measured_volumes.json","w"),indent=2)
    open("results/section4.md","w").write(block)

    # inject into REPORT.md (replace the §4 placeholder blockquotes)
    rep=open(REPORT).read()
    # replace everything between "## 4." heading content placeholders and "## 5."
    pat=re.compile(r"(## 4\. Regional volumes vs\. matched controls\n).*?(\n---\n\n## 5\.)",re.S)
    if pat.search(rep):
        rep=pat.sub(r"\1\n"+block+r"\n---\n\n## 5.",rep)
        open(REPORT,"w").write(rep)
        print("Injected §4 into REPORT.md")
    else:
        print("WARN: §4 placeholder not matched; section4.md written standalone")
    print("\n"+summary+"\n"); print(tbl); print("\n"+hip_txt)

if __name__=="__main__":
    main()
