#!/usr/bin/env python
"""Generate 3D surface meshes from a FreeSurfer-style segmentation.
Outputs per-structure STL + a combined colored GLB (viewable in 3D Slicer, Blender,
MeshLab, or any web GLB viewer). Marching cubes on label masks, in world (RAS) coords.

Usage: make_meshes.py <seg_nii_or_mgz> <out_dir> [t1_for_brain_surface]
"""
import sys, os
import numpy as np
import nibabel as nib
from skimage import measure
from scipy import ndimage
import trimesh

# structures to surface, with display colors (RGBA 0-255)
STRUCTS = {
    "L_Hippocampus": ([17],  (230, 60, 60, 255)),
    "R_Hippocampus": ([53],  (60, 120, 230, 255)),
    "L_Amygdala":    ([18],  (240, 150, 40, 255)),
    "R_Amygdala":    ([54],  (40, 200, 200, 255)),
    "L_Thalamus":    ([10],  (150, 100, 200, 255)),
    "R_Thalamus":    ([49],  (150, 100, 200, 255)),
    "Caudate":       ([11, 50], (120, 220, 120, 255)),
    "Putamen":       ([12, 51], (220, 220, 90, 255)),
    "Pallidum":      ([13, 52], (200, 120, 160, 255)),
    "Ventricles":    ([4, 43, 14, 15, 5, 44], (80, 160, 255, 160)),
    "Brainstem":     ([16], (180, 180, 180, 255)),
}

def smooth_mask(mask, iters=1):
    m = ndimage.binary_closing(mask, iterations=iters)
    m = ndimage.binary_opening(m, iterations=1)
    return ndimage.gaussian_filter(m.astype(np.float32), 0.6)

def mask_to_mesh(mask_f, affine, level=0.5):
    if mask_f.max() < level:
        return None
    verts, faces, normals, _ = measure.marching_cubes(mask_f, level=level)
    # voxel -> world (RAS) coordinates
    verts_h = np.c_[verts, np.ones(len(verts))]
    verts_w = (affine @ verts_h.T).T[:, :3]
    return trimesh.Trimesh(vertices=verts_w, faces=faces, process=True)

def main():
    seg_path = sys.argv[1]
    out_dir = sys.argv[2] if len(sys.argv) > 2 else "meshes"
    os.makedirs(out_dir, exist_ok=True)
    img = nib.load(seg_path)
    data = np.asanyarray(img.dataobj).astype(np.int32)
    aff = img.affine

    scene = trimesh.Scene()
    made = []
    for name, (labels, color) in STRUCTS.items():
        mask = np.isin(data, labels)
        if mask.sum() < 30:
            print(f"  skip {name}: {int(mask.sum())} voxels")
            continue
        mf = smooth_mask(mask)
        mesh = mask_to_mesh(mf, aff)
        if mesh is None or len(mesh.vertices) == 0:
            print(f"  skip {name}: no surface")
            continue
        mesh.visual.face_colors = color
        stl = os.path.join(out_dir, f"{name}.stl")
        mesh.export(stl)
        scene.add_geometry(mesh, geom_name=name)
        made.append((name, len(mesh.vertices), len(mesh.faces), stl))
        print(f"  {name}: {len(mesh.vertices)} verts -> {stl}")

    # whole-brain pial-ish surface: union of all non-zero, non-CSF labels
    brain = (data > 0) & (~np.isin(data, [4,43,14,15,5,44,24]))
    if brain.sum() > 1000:
        bf = ndimage.gaussian_filter(ndimage.binary_closing(brain, iterations=2).astype(np.float32), 1.0)
        bmesh = mask_to_mesh(bf, aff)
        if bmesh is not None:
            bmesh.visual.face_colors = (200, 190, 180, 110)
            bmesh.export(os.path.join(out_dir, "Brain.stl"))
            scene.add_geometry(bmesh, geom_name="Brain")
            print(f"  Brain: {len(bmesh.vertices)} verts")

    glb = os.path.join(out_dir, "brain_model.glb")
    scene.export(glb)
    print(f"\nwrote combined model -> {glb}  ({len(made)} structures)")
    print("View: drag brain_model.glb into any GLB viewer, or load the .stl files in 3D Slicer.")

if __name__ == "__main__":
    main()
