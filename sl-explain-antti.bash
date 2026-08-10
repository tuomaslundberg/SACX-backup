#!/bin/bash
# SACX explain job — Antti's segmentation data.
# Array: one job per chunk (see make_chunks.py for chunk generation).
# Reads param-grid-antti.txt; columns: fold_path seg_type position lang sacx_lang chunk_id

#SBATCH --job-name=sacx-explain-antti
#SBATCH --partition=small-g
#SBATCH --gpus-per-node=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=120G
#SBATCH --time=72:00:00
#SBATCH --output=slurm-logs/explain_%A_%a.out
#SBATCH --error=slurm-logs/explain_%A_%a.err
#SBATCH --array=0-145
source ~/lumi-env.sh

# If invoked directly (not via sbatch), re-submit via sbatch
if [ -z "$SLURM_JOB_ID" ]; then
    sbatch "$0" "$@"
    exit
fi

set -euo pipefail

WORKDIR=$WORK/projects/sacx-antti
cd "$WORKDIR"

# ── Classification scheme ────────────────────────────────────────────────────
# Full 25-class multilabel set. Order must match model id2label exactly.
LABELS='["MT","LY","SP","ID","NA","HI","IN","OP","IP","it","ne","sr","nb","re","en","ra","dtp","fi","lt","rv","ob","rs","av","ds","ed"]'
# ─────────────────────────────────────────────────────────────────────────────

# Read params from grid (1-indexed: task 0 → line 1)
read -r fold_path seg_type position lang sacx_lang chunk_id \
    < <(sed -n "$((SLURM_ARRAY_TASK_ID + 1))p" param-grid-antti.txt)

CSV_PATH="${WORKDIR}/data/${seg_type}/${position}/${lang}_c${chunk_id}.csv"
SAVE_FILE="${WORKDIR}/explanations/antti-seg/${seg_type}/${position}/${sacx_lang}/exp_c${chunk_id}"

echo "Task ${SLURM_ARRAY_TASK_ID}: fold=${fold_path##*/} seg=${seg_type}/${position} lang=${sacx_lang} chunk=${chunk_id}"

module purge
module use /appl/local/csc/modulefiles
module load pytorch/2.7

export PYTHONUSERBASE=$WORK/pythonuserbase
export HF_HOME=$WORK/hf-cache
export PYTORCH_HIP_ALLOC_CONF=expandable_segments:True

python3 explain-only.py \
    --model_name="BAAI/bge-m3-retromae" \
    --save_model="${fold_path}" \
    --data_type=csv \
    --data_name="${CSV_PATH}" \
    --language="[\"${sacx_lang}\"]" \
    --labels="${LABELS}" \
    --split=0.001 \
    --batch_size=1 \
    --int_batch_size=1 \
    --n_steps=10 \
    --save_file="${SAVE_FILE}"
