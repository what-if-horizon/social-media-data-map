#!/bin/bash
# Submit make targets one after another; each job starts only after the previous one finished successfully.
#
#   launchers/chain.sh FROM TO step1 step2 step3 ...
#
# FROM and TO (both inclusive) pick a part of the list of steps; an empty FROM or TO means the first or the last step.
# Normally started with `make pipeline FROM=<step> TO=<step>`. Every step is submitted at once with
# `sbatch --dependency=afterok:<ids of the previous step>`: Slurm keeps it pending until the previous job has finished
# without error, and cancels it if the previous job failed (--kill-on-invalid-dep). A step that submits several jobs
# (flatten_dd) is waited for as a whole. With LOCAL=1 nothing is submitted: the steps run one after another in this
# shell and the chain stops at the first error.
set -u
from=${1:-}; to=${2:-}; shift 2
steps=("$@")
n=${#steps[@]}

start=0; end=$((n - 1))
for i in "${!steps[@]}"; do
    if [ -n "$from" ] && [ "${steps[$i]}" = "$from" ]; then start=$i; from_found=1; fi
    if [ -n "$to" ] && [ "${steps[$i]}" = "$to" ]; then end=$i; to_found=1; fi
done
if { [ -n "$from" ] && [ -z "${from_found:-}" ]; } || { [ -n "$to" ] && [ -z "${to_found:-}" ]; }; then
    echo "ERROR: FROM='$from' / TO='$to' must be steps of: ${steps[*]}" >&2; exit 1
fi
if [ "$start" -gt "$end" ]; then echo "ERROR: FROM comes after TO in: ${steps[*]}" >&2; exit 1; fi

prev=""
for ((i = start; i <= end; i++)); do
    step=${steps[$i]}
    if ! out=$(make --no-print-directory "$step" AFTER="$prev" 2>&1); then
        echo "$out" >&2
        echo "ERROR: step '$step' failed; the steps before it are already submitted (see: squeue -u \$USER)" >&2
        exit 1
    fi
    ids=$(printf '%s\n' "$out" | sed -n 's/^Submitted batch job \([0-9][0-9]*\).*/\1/p' | paste -sd: -)
    if [ -z "$ids" ]; then
        if [ -n "${LOCAL:-}" ]; then printf '%-24s ran in this shell\n' "$step"; prev=""; continue; fi
        echo "$out" >&2
        echo "ERROR: no job id for step '$step': it is not submitted with sbatch, so it cannot be chained" >&2
        exit 1
    fi
    printf '%-24s job %-24s %s\n' "$step" "$ids" "${prev:+(after $prev)}"
    prev=$ids
done
echo "Submitted $((end - start + 1)) steps. Follow with: squeue -u \$USER"
