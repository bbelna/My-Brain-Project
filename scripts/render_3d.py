#!/usr/bin/env python
"""Headless 3D render of subcortical structures (hippocampi colored) + translucent brain.
Outputs figures/brain_3d_*.png from multiple viewpoints. Uses matplotlib (Agg)."""
import os, glob
import numpy as np
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

MESH="meshes"
os.makedirs("figures", exist_ok=True)

COLORS={
 "L_Hippocampus":(0.90,0.12,0.12,1.0),"R_Hippocampus":(0.15,0.35,0.95,1.0),
 "L_Amygdala":(0.95,0.55,0.10,1.0),"R_Amygdala":(0.10,0.75,0.75,1.0),
 "L_Thalamus":(0.6,0.4,0.8,0.9),"R_Thalamus":(0.6,0.4,0.8,0.9),
 "Caudate":(0.3,0.8,0.3,0.85),"Putamen":(0.85,0.85,0.3,0.85),
 "Pallidum":(0.8,0.45,0.65,0.9),"Ventricles":(0.4,0.7,1.0,0.5),
 "Brainstem":(0.7,0.7,0.7,0.9),
}

def load(name):
    p=os.path.join(MESH,f"{name}.stl")
    return trimesh.load(p) if os.path.exists(p) else None

def decimate(m, target):
    if m is None: return None
    if len(m.faces)>target:
        try: m=m.simplify_quadric_decimation(target)
        except Exception:
            pass
    return m

# translucent brain, heavily decimated
brain=load("Brain")
if brain is not None: brain=decimate(brain,4000)

structs={n:load(n) for n in COLORS}
structs={n:m for n,m in structs.items() if m is not None}

def add_mesh(ax,m,color,alpha):
    tris=m.vertices[m.faces]
    pc=Poly3DCollection(tris,alpha=alpha,linewidths=0)
    pc.set_facecolor(color[:3]); pc.set_edgecolor(None)
    ax.add_collection3d(pc)

views=[("LR_view",10,-90),("top_view",80,-90),("oblique",20,-55)]
for vname,elev,azim in views:
    fig=plt.figure(figsize=(9,9)); ax=fig.add_subplot(111,projection="3d")
    if brain is not None: add_mesh(ax,brain,(0.8,0.78,0.75,1),0.08)
    for n,m in structs.items():
        c=COLORS[n]; add_mesh(ax,m,c,c[3])
    # set equal aspect from brain bounds
    ref=brain if brain is not None else list(structs.values())[0]
    b=ref.bounds; ctr=b.mean(axis=0); rng=(b[1]-b[0]).max()/2
    ax.set_xlim(ctr[0]-rng,ctr[0]+rng); ax.set_ylim(ctr[1]-rng,ctr[1]+rng); ax.set_zlim(ctr[2]-rng,ctr[2]+rng)
    ax.view_init(elev=elev,azim=azim); ax.set_axis_off()
    ax.set_title("Deep brain structures (L hippocampus=red, R=blue)  ·  "+vname,fontsize=11)
    out=f"figures/brain_3d_{vname}.png"
    fig.savefig(out,dpi=120,bbox_inches="tight"); plt.close(fig); print("wrote",out)
print("DONE")
