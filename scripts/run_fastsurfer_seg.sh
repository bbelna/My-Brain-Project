#!/usr/bin/env bash
# FastSurfer ASEGDKT segmentation (seg-only, CPU). No FreeSurfer install needed.
# Plain stdout (captured by the background task); no process-substitution logging.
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
export PYTHONUNBUFFERED=1
export OMP_NUM_THREADS=24

echo "===== FASTSURFER ASEGDKT START $(date) ====="
echo "[1/2] downloading VINN (ASEGDKT) checkpoints..."
$PY -m FastSurferCNN.download_checkpoints --vinn 2>&1 | tail -15
echo "[1/2] checkpoint dir:"; du -sh "$ROOT/FastSurfer/checkpoints" 2>/dev/null

echo "[2/2] running ASEGDKT prediction (cpu, 24 threads)..."
$PY -m FastSurferCNN.run_prediction \
    --t1 "$T1" \
    --sid brandon --sd "$SD" \
    --aseg_name "$SEG" \
    --conformed_name "$CONF" \
    --device cpu --threads 24 --batch_size 1 --vox_size min
rc=$?
echo "run_prediction rc=$rc"
if [ -f "$SEG" ]; then
  echo "SEG_OK: $SEG"
  ls -la "$SEG" "$CONF"
else
  echo "SEG_MISSING after run (rc=$rc)"
fi
echo "===== FASTSURFER ASEGDKT END $(date) ====="
echo "FS_SEG_DONE_SENTINEL"
