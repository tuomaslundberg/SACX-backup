#!/bin/bash
# n_steps comparison: tasks 0/1/2 → n_steps 10/20/50, same 90-doc English test CSV.
# Outputs to explanations/nsteps-compare/n{10,20,50}/

#SBATCH --job-name=sacx-nsteps-cmp
#SBATCH --partition=small-g
#SBATCH --gpus-per-node=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=60G
#SBATCH --time=01:00:00
#SBATCH --output=slurm-logs/nsteps_%A_%a.out
#SBATCH --error=slurm-logs/nsteps_%A_%a.err
#SBATCH --array=0-2
source ~/lumi-env.sh

if [ -z "$SLURM_JOB_ID" ]; then
    sbatch "$0" "$@"
    exit
fi

set -euo pipefail

WORKDIR=$WORK/projects/sacx-antti
cd "$WORKDIR"

N_STEPS_VALS=(10 20 50)
N_STEPS=${N_STEPS_VALS[$SLURM_ARRAY_TASK_ID]}

LABELS='["MT","LY","SP","ID","NA","HI","IN","OP","IP","it","ne","sr","nb","re","en","ra","dtp","fi","lt","rv","ob","rs","av","ds","ed"]'
CSV_PATH="${WORKDIR}/data/test/halves/beginning/eng.csv"
SAVE_FILE="${WORKDIR}/explanations/nsteps-compare/n${N_STEPS}/exp"

echo "n_steps=${N_STEPS}"

module purge
module use /appl/local/csc/modulefiles
module load pytorch/2.7

export PYTHONUSERBASE=$WORK/pythonuserbase
export HF_HOME=$WORK/hf-cache
export PYTORCH_HIP_ALLOC_CONF=expandable_segments:True

python3 explain-only.py \
    --model_name="BAAI/bge-m3-retromae" \
    --save_model="$WORK/models/bge-m3-retromae_2048" \
    --data_type=csv \
    --data_name="${CSV_PATH}" \
    --language='["en"]' \
    --labels="${LABELS}" \
    --split=0.1 \
    --batch_size=1 \
    --int_batch_size=1 \
    --n_steps="${N_STEPS}" \
    --save_file="${SAVE_FILE}"
