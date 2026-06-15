#!/usr/bin/env python
"""How does this brain compare to a normal (control) brain?
Forest plot of z-scores + a plain-language table (percentile, % vs average)."""
import json, math, os
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

mv = json.load(open("results/measured_volumes.json"))
norms = json.load(open("results/norms.json"))
vol = mv["volumes_mm3"]
def cdf(z): return 0.5*(1+math.erf(z/math.sqrt(2)))

ORDER = [
 ("Left-Hippocampus","Hippocampus L",False),("Right-Hippocampus","Hippocampus R",False),
 ("Left-Amygdala","Amygdala L",True),("Right-Amygdala","Amygdala R",False),
 ("Left-Caudate","Caudate L",False),("Right-Caudate","Caudate R",False),
 ("Left-Putamen","Putamen L",False),("Right-Putamen","Putamen R",False),
 ("Left-Pallidum","Pallidum L",True),("Right-Pallidum","Pallidum R",True),
 ("Left-Accumbens-area","Accumbens L",False),("Right-Accumbens-area","Accumbens R",False),
 ("Left-Thalamus","Thalamus L",True),("Right-Thalamus","Thalamus R",True),
]
rows=[]
for key,label,artifact in ORDER:
    if key not in vol or key not in norms: continue
    obs=vol[key]; mean=norms[key]["mean"]; sd=norms[key].get("sd")
    if not sd: continue
    z=(obs-mean)/sd; pct=cdf(z)*100; pdiff=(obs-mean)/mean*100
    rows.append((label,obs,mean,z,pct,pdiff,artifact))

# ---- forest plot ----
fig,ax=plt.subplots(figsize=(10,7))
ys=np.arange(len(rows))[::-1]
for y,(label,obs,mean,z,pct,pdiff,art) in zip(ys,rows):
    if art: color="#9e9e9e"           # artifact = gray
    elif abs(z)>=2: color="#d62728"
    elif abs(z)>=1: color="#ff7f0e"
    else: color="#2ca02c"
    ax.barh(y,z,color=color,height=0.6,edgecolor="black",linewidth=0.5,
            hatch=("///" if art else None))
    ax.text(z+(0.08 if z>=0 else -0.08),y,f"{z:+.1f}σ ({pct:.0f}%ile)",
            va="center",ha="left" if z>=0 else "right",fontsize=8)
ax.axvspan(-1,1,color="#2ca02c",alpha=0.07)
ax.axvline(0,color="k",lw=1); ax.axvline(2,color="r",ls=":",lw=1); ax.axvline(-2,color="r",ls=":",lw=1)
ax.set_yticks(ys); ax.set_yticklabels([r[0] for r in rows],fontsize=9)
ax.set_xlim(-3.5,3.5); ax.set_xlabel("Standard deviations from the average 20-year-old male (z-score)")
ax.set_title("How your brain compares to a normal control\n"
             "green band = typical range (±1σ) · dotted red = ±2σ · gray hatched = measurement artifact (ignore)",fontsize=11)
fig.tight_layout(); fig.savefig("figures/comparison_zscores.png",dpi=140); plt.close(fig)
print("wrote figures/comparison_zscores.png")

# ---- plain table ----
print("\n| Structure | You (mm³) | Avg control (mm³) | Δ vs avg | Percentile | Read |")
print("|---|---|---|---|---|---|")
for label,obs,mean,z,pct,pdiff,art in rows:
    read = "⚙️ artifact — ignore" if art else (
        "bigger-side normal" if 0<=z<1 else "smaller-side normal" if -1<z<0 else
        f"{'larger' if z>0 else 'smaller'} than typical")
    print(f"| {label} | {obs:.0f} | {mean:.0f} | {pdiff:+.0f}% | {pct:.0f}th | {read} |")

# global
g=mv["global"]
print("\n**Global (you vs typical young-adult male):**")
print(f"- Total gray matter: {g['gm_cm3']:.0f} cm³ (typical ~700–780 cm³, gadolinium-inflated here)")
print(f"- Total cerebral white matter: {g['wm_cm3']:.0f} cm³ (typical ~480–560 cm³; still rising at 20)")
print(f"- Lateral ventricles: {g['vent_cm3']:.1f} cm³ (typical ~7–20 cm³; yours is low-normal = youthful)")
print(f"- Brain-tissue volume: {g['brainseg_cm3']:.0f} cm³")
