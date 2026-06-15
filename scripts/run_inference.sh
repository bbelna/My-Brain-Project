#!/usr/bin/env bash
# FastSurfer ASEGDKT inference ONLY (checkpoints already present). CPU.
set -uo pipefail
ROOT=/home/bbelna/Git/My-Brain-Project
PY="$ROOT/venv_fs/bin/python"
T1="$ROOT/nifti/12_SAG_T1_3D_fSPGR_+C.nii.gz"
SD="$ROOT/fastsurfer_out"
SEG="$SD/brandon/mri/aparc.DKTatlas+aseg.deep.mgz"
CONF="$SD/brandon/mri/orig.mgz"
mkdir -p "$SD/brandon/mri"
cd "$ROOT/FastSurfer"
export PYTHONPATH="$ROOT/FastSurfer"
export PYTHONUNBUFFERED=1 OMP_NUM_THREADS=24 OPENBLAS_NUM_THREADS=24

echo "===== INFERENCE START $(date) ====="
$PY -m FastSurferCNN.run_prediction \
    --t1 "$T1" --sid brandon --sd "$SD" \
    --aseg_name "$SEG" --conformed_name "$CONF" \
    --device cpu --threads 24 --batch_size 1 --vox_size min
rc=$?
echo "run_prediction rc=$rc"
[ -f "$SEG" ] && { echo "SEG_OK $SEG"; ls -la "$SEG" "$CONF"; } || echo "SEG_MISSING rc=$rc"
echo "===== INFERENCE END $(date) ====="
echo "INFER_DONE_SENTINEL"
