#!/bin/bash
# SACX keyword aggregation — Antti's segmentation data.
# Run AFTER all explain jobs complete.
# Array: 24 jobs: 21 segmented + 3 fulltext source_data.
# Reads param-grid-kws-antti.txt; columns: seg_type position lang sacx_lang

#SBATCH --job-name=sacx-kws-antti
#SBATCH --partition=small-g
#SBATCH --cpus-per-task=4
#SBATCH --mem=60G
#SBATCH --time=06:00:00
#SBATCH --output=slurm-logs/kws_%A_%a.out
#SBATCH --error=slurm-logs/kws_%A_%a.err
#SBATCH --array=0-23
source ~/lumi-env.sh

# If invoked directly (not via sbatch), re-submit via sbatch
if [ -z "$SLURM_JOB_ID" ]; then
    sbatch "$0" "$@"
    exit
fi

set -euo pipefail

WORKDIR=$WORK/projects/sacx-antti
cd "$WORKDIR"

# Read params from grid (1-indexed: task 0 → line 1)
read -r seg_type position _ sacx_lang \
    < <(sed -n "$((SLURM_ARRAY_TASK_ID + 1))p" param-grid-kws-antti.txt)

# Glob covering all shards for this (seg_type, position, lang)
TSV_GLOB="${WORKDIR}/explanations/antti-seg/${seg_type}/${position}/${sacx_lang}/exp_*_${sacx_lang}_shard*.tsv"
SAVE_FILE="${WORKDIR}/keywords/antti-seg/${seg_type}/${position}/style-all/threshold-04/${sacx_lang}/${sacx_lang}_"

echo "Task ${SLURM_ARRAY_TASK_ID}: seg=${seg_type}/${position} lang=${sacx_lang}"

module purge
module use /appl/local/csc/modulefiles
module load pytorch/2.7

export PYTHONUSERBASE=$WORK/pythonuserbase
export HF_HOME=$WORK/hf-cache

python3 kws.py \
    --data="${TSV_GLOB}" \
    --save_file="${SAVE_FILE}" \
    --style=all \
    --prediction_th=0.4
