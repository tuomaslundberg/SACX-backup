#!/bin/bash

set -euo pipefail

langs=("en" "fr" "ur" "zh") # List of languages
styles=("exact" "contains" "all" "false_classf") # List of keyword selection styles
thresholds=(0.4 0.7) # List of selection thresholds

rm -f param-grid.txt

# Generate parameter grid
for lang in "${langs[@]}"; do
    for style in "${styles[@]}"; do
		for threshold in "${thresholds[@]}"; do
			echo "$lang $style $threshold" >> param-grid.txt
		done
    done
done
