#!/bin/bash
# Smoke test for SACX explain — 2 jobs on dev-g (tasks 0-1: halves/beginning/eng + fin).
# Uses 100-doc test CSVs so each job completes quickly.
#
# Prep test CSVs first (login node, run once):
#   module use /appl/local/csc/modulefiles && module load pytorch/2.7
#   export PYTHONUSERBASE=$WORK/pythonuserbase
#   SEG=$WORK/data/hplt-samples/v3/segmentation
#   WORK=$WORK/projects/sacx-antti
#   mkdir -p ${WORK}/data/test/halves/beginning
#   for lang in eng fin; do
#     python3 ${WORK}/prepare_data.py \
#       --input  ${SEG}/halves/beginning/${lang}_Latn_sample_exploded.jsonl \
#       --output ${WORK}/data/test/halves/beginning/${lang}.csv \
#       --limit 100
#   done
#
# Then submit:
#   sbatch sl-explain-antti-test.bash
#
# Check outputs under explanations/test/halves/beginning/{en,fi}/

#SBATCH --job-name=sacx-explain-test
#SBATCH --partition=dev-g
#SBATCH --gpus-per-node=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=40G
#SBATCH --time=01:00:00
#SBATCH --output=slurm-logs/explain_test_%A_%a.out
#SBATCH --error=slurm-logs/explain_test_%A_%a.err
#SBATCH --array=0-1
source ~/lumi-env.sh

# If invoked directly (not via sbatch), re-submit via sbatch
if [ -z "$SLURM_JOB_ID" ]; then
    sbatch "$0" "$@"
    exit
fi

set -euo pipefail

WORKDIR=$WORK/projects/sacx-antti
cd "$WORKDIR"

LABELS='["MT","LY","SP","ID","NA","HI","IN","OP","IP","it","ne","sr","nb","re","en","ra","dtp","fi","lt","rv","ob","rs","av","ds","ed"]'

read -r fold_path seg_type position lang sacx_lang \
    < <(sed -n "$((SLURM_ARRAY_TASK_ID + 1))p" param-grid-antti.txt)

CSV_PATH="${WORKDIR}/data/test/${seg_type}/${position}/${lang}.csv"
SAVE_FILE="${WORKDIR}/explanations/test/${seg_type}/${position}/${sacx_lang}/exp"

echo "Test task ${SLURM_ARRAY_TASK_ID}: fold=${fold_path##*/} seg=${seg_type}/${position} lang=${sacx_lang}"
echo "  CSV:  ${CSV_PATH}"
echo "  Save: ${SAVE_FILE}"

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
    --split=0.1 \
    --batch_size=1 \
    --int_batch_size=1 \
    --n_steps=10 \
    --save_file="${SAVE_FILE}"
