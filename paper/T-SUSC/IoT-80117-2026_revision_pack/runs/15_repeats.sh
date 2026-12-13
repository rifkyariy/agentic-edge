#!/usr/bin/env bash
source "$(dirname "$0")/lib.sh"
# Step 15 (T14): two more repeats of little-gemma and CoPR, both models, all
# subsets, for run-to-run confidence intervals. 24 runs.            ~24 h
standard_board
[ -n "${METER_CMD:-}" ] || echo "WARNING: no METER_CMD: step 24 wants the external meter logging here"
start_step 15 "$GGUF_E2B" "$GGUF_E4B"
for c in $(shuffled {lg,copr}:{e2b,e4b}:{s1,s2,s3}:{r2,r3}); do
    IFS=: read -r cfg m set r <<< "$c"; mmlu "$cfg" "$m" "$set" "-$r"
done
