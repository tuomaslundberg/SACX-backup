#!/bin/bash
# Convert _exploded.jsonl → TSV for SACX explain pipeline.
# 24 jobs: 21 segmented + 3 fulltext source_data files.
# Reads param-grid-kws-antti.txt (no fold axis needed for conversion).
#
# NOTE: a CPU-exhausted project can have MaxSubmit=0 on the CPU (small/standard) partitions.
# Run this directly on the login node instead of sbatch:
#
#   module use /appl/local/csc/modulefiles && module load pytorch/2.7
#   export PYTHONUSERBASE=$WORK/pythonuserbase
#   for i in $(seq 0 23); do
#       SLURM_ARRAY_TASK_ID=$i bash sl-convert-antti.bash > slurm-logs/convert_local_${i}.out 2> slurm-logs/convert_local_${i}.err &
#   done
#   wait
#
# Account + paths come from ~/lumi-env.sh (SBATCH_ACCOUNT); no per-script edit on migration.

#SBATCH --job-name=sacx-convert-antti
#SBATCH --partition=small
#SBATCH --cpus-per-task=1
#SBATCH --mem=4G
#SBATCH --time=00:30:00
#SBATCH --output=slurm-logs/convert_%A_%a.out
#SBATCH --error=slurm-logs/convert_%A_%a.err
#SBATCH --array=0-23
source ~/lumi-env.sh

set -euo pipefail

WORKDIR=$WORK/projects/sacx-antti
SEG_BASE=$WORK/data/hplt-samples/v3/segmentation

read -r seg_type position lang _ \
    < <(sed -n "$((SLURM_ARRAY_TASK_ID + 1))p" ${WORKDIR}/param-grid-kws-antti.txt)

# source_data files live directly under SEG_BASE/source_data/ with no position subdir
if [ "$seg_type" = "source_data" ]; then
    INPUT="${SEG_BASE}/${seg_type}/${lang}_Latn_sample_exploded.jsonl"
else
    INPUT="${SEG_BASE}/${seg_type}/${position}/${lang}_Latn_sample_exploded.jsonl"
fi
OUTPUT="${WORKDIR}/data/${seg_type}/${position}/${lang}.csv"
mkdir -p "$(dirname "${OUTPUT}")"

echo "Task ${SLURM_ARRAY_TASK_ID}: ${seg_type}/${position}/${lang}"
echo "  Input:  ${INPUT}"
echo "  Output: ${OUTPUT}"

module purge
module use /appl/local/csc/modulefiles
module load pytorch/2.7

export PYTHONUSERBASE=$WORK/pythonuserbase

python3 "${WORKDIR}/prepare_data.py" \
    --input "${INPUT}" \
    --output "${OUTPUT}"
