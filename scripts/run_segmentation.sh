#!/usr/bin/env bash
# Full structural segmentation via FastSurfer (deep-learning, FreeSurfer-free seg_only mode).
# Robust to post-contrast + anisotropic clinical T1. Logs everything.
set -uo pipefail
ROOT=/home/bbelna/Git/My-Brain-Project
cd "$ROOT"
mkdir -p logs fastsurfer_out
LOG="$ROOT/logs/fastsurfer.log"
exec > >(tee -a "$LOG") 2>&1
echo "===== SEG RUN START $(date) ====="

T1="$ROOT/nifti/12_SAG_T1_3D_fSPGR_+C.nii.gz"

# 1. dedicated venv
if [ ! -x "$ROOT/venv_fs/bin/python" ]; then
  echo "[setup] creating venv_fs"
  python3 -m venv "$ROOT/venv_fs"
  "$ROOT/venv_fs/bin/python" /tmp/get-pip.py --quiet 2>/dev/null || "$ROOT/venv_fs/bin/python" -m ensurepip 2>/dev/null
  "$ROOT/venv_fs/bin/python" -m pip install --quiet --upgrade pip
fi
PY="$ROOT/venv_fs/bin/python"

# 2. CPU torch (no CUDA) + FastSurfer deps
echo "[setup] installing torch (CPU) + deps"
$PY -m pip install --quiet torch torchvision --index-url https://download.pytorch.org/whl/cpu
$PY -m pip install --quiet numpy nibabel scipy scikit-image pandas h5py yacs simpleitk pyyaml requests lapy==1.0.1 numba

# 3. clone FastSurfer
if [ ! -d "$ROOT/FastSurfer" ]; then
  echo "[setup] cloning FastSurfer"
  git clone --depth 1 https://github.com/Deep-MI/FastSurfer.git "$ROOT/FastSurfer"
fi

# 4. run seg-only (no FreeSurfer needed). 24 threads, CPU.
echo "[run] launching FastSurfer seg_only $(date)"
export FASTSURFER_HOME="$ROOT/FastSurfer"
export PYTHONUNBUFFERED=1
cd "$ROOT/FastSurfer"
# Use python entrypoint directly to avoid FreeSurfer sourcing in the bash wrapper.
$PY -m FastSurferCNN.run_prediction \
    --t1 "$T1" \
    --sid brandon --sd "$ROOT/fastsurfer_out" \
    --asegdkt_segfile "$ROOT/fastsurfer_out/brandon/mri/aparc.DKTatlas+aseg.deep.mgz" \
    --conformed_name "$ROOT/fastsurfer_out/brandon/mri/orig.mgz" \
    --device cpu --threads 24 --batch_size 1 \
  && echo "[run] segmentation DONE $(date)" \
  || echo "[run] segmentation FAILED rc=$? $(date)"

echo "===== SEG RUN END $(date) ====="
echo "DONE_SENTINEL"
