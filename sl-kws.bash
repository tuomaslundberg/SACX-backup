#!/bin/bash

#SBATCH --job-name=kws
#SBATCH --account=project_462000353
#SBATCH --time=06:00:00
#SBATCH --partition=small
#SBATCH --cpus-per-task=4
#SBATCH --mem-per-cpu=15G
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=1
#SBATCH --output=slurm-logs/array_%A_%a.out
#SBATCH --error=slurm-logs/array_%A_%a.err
#SBATCH --array=0-31

# If run without sbatch, invoke here
if [ -z "$SLURM_JOB_ID" ]; then
	sbatch "$0" "$@"
    exit
fi

# See http://redsymbol.net/articles/unofficial-bash-strict-mode/
set -euo pipefail

rm -f "slurm-logs/current_${SLURM_JOB_NAME}_${SLURM_ARRAY_TASK_ID}.err"
rm -f "slurm-logs/current_${SLURM_JOB_NAME}_${SLURM_ARRAY_TASK_ID}.out"
ln -s "array_${SLURM_ARRAY_JOB_ID}_${SLURM_ARRAY_TASK_ID}.err" "slurm-logs/current_${SLURM_JOB_NAME}_${SLURM_ARRAY_TASK_ID}.err"
ln -s "array_${SLURM_ARRAY_JOB_ID}_${SLURM_ARRAY_TASK_ID}.out" "slurm-logs/current_${SLURM_JOB_NAME}_${SLURM_ARRAY_TASK_ID}.out"

read -r lang style threshold < <(sed -n "$((SLURM_ARRAY_TASK_ID + 1))p" param-grid-stripped.txt)

data_name="hplt"

case $lang in
  "zh")
    data="/scratch/project_462000353/amanda/keywords-zh/explanations/${data_name}/*/${lang}/exp_123_${lang}_shard*.tsv"
  ;;
  *)
    data="/scratch/project_462000353/amanda/keywords/SACX-backup/explanations/${data_name}/*/${lang}/exp_123_${lang}_shard*.tsv"
  ;;
esac

module purge
module use /appl/local/csc/modulefiles
module load pytorch

[[ "$PYTHONPATH" != *"/users/tlundber/pythonuserbase/lib/python3.10/site-packages"* ]] && \
export PYTHONPATH="/users/tlundber/pythonuserbase/lib/python3.10/site-packages:$PYTHONPATH"

python kws.py \
	--data="$data" \
	--save_file="keywords/${data_name}-bge/style-${style}/threshold-${threshold//./}/${lang}/${lang}_" \
	--style="$style" \
	--prediction_th="$threshold"

wait
