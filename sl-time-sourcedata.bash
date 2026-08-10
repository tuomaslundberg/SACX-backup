#!/bin/bash
# Timing test for source_data/fulltext/eng — 90 docs, measures sec/doc.
#
# Prep the 100-doc test CSV first (login node, run once):
#   cd $WORK/projects/sacx-antti
#   python3 -c "
#   import csv, os
#   csv.field_size_limit(10**7)
#   os.makedirs('data/test/source_data/fulltext', exist_ok=True)
#   with open('data/source_data/fulltext/eng.csv', newline='') as f, \
#        open('data/test/source_data/fulltext/eng.csv', 'w', newline='') as g:
#       r = csv.reader(f, delimiter='\t'); w = csv.writer(g, delimiter='\t')
#       for i, row in enumerate(r):
#           if i >= 100: break
#           w.writerow(row)
#   "
#
# Then submit:
#   sbatch sl-time-sourcedata.bash
#
# Check timing in slurm-logs/time_sourcedata_*.out — look for
# "Elapsed:" or per-doc timing lines, divide total by ~90 docs.

#SBATCH --job-name=sacx-time-sourcedata
#SBATCH --partition=small-g
#SBATCH --gpus-per-node=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=120G
#SBATCH --time=01:00:00
#SBATCH --output=slurm-logs/time_sourcedata_%j.out
#SBATCH --error=slurm-logs/time_sourcedata_%j.err
source ~/lumi-env.sh

set -euo pipefail

WORKDIR=$WORK/projects/sacx-antti
cd "$WORKDIR"

LABELS='["MT","LY","SP","ID","NA","HI","IN","OP","IP","it","ne","sr","nb","re","en","ra","dtp","fi","lt","rv","ob","rs","av","ds","ed"]'

module purge
module use /appl/local/csc/modulefiles
module load pytorch/2.7

export PYTHONUSERBASE=$WORK/pythonuserbase
export HF_HOME=$WORK/hf-cache
export PYTORCH_HIP_ALLOC_CONF=expandable_segments:True

echo "START: $(date)"
START=$SECONDS

python3 explain-only.py \
    --model_name="BAAI/bge-m3-retromae" \
    --save_model="$WORK/models/bge-m3-retromae_2048" \
    --data_type=csv \
    --data_name="${WORKDIR}/data/test/source_data/fulltext/eng.csv" \
    --language='["en"]' \
    --labels="${LABELS}" \
    --split=0.1 \
    --batch_size=1 \
    --int_batch_size=1 \
    --n_steps=10 \
    --save_file="${WORKDIR}/explanations/test/source_data/fulltext/en/exp"

ELAPSED=$(( SECONDS - START ))
echo "END: $(date)"
echo "Elapsed: ${ELAPSED}s for ~90 docs → $(echo "scale=1; $ELAPSED/90" | bc) s/doc"
