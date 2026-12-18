#!/usr/bin/env bash
source "$(dirname "$0")/lib.sh"
# Step 14 (T14, T19, T17, T62): the clean full matrix on frozen code, unpinned,
# in a seeded random order: 7 configurations x 2 models x 3 subsets = 42 runs. ~44 h
# Keep the external meter on (step 24): METER_CMD=... ./14_full_matrix.sh
standard_board
[ -n "${METER_CMD:-}" ] || echo "WARNING: no METER_CMD: step 24 wants the external meter logging here"
# Resume the newest step-14 folder (finished runs kept, the rest run); RESUME_DIR= starts fresh.
RESUME_DIR=${RESUME_DIR-$(ls -d "$R"/revision/14-2*/ 2>/dev/null | tail -1)}
start_step 14 "$GGUF_E2B" "$GGUF_E4B"
for c in $(shuffled {llama,llama-ngram,lg,lookup,reuse,copr,copr-slots}:{e2b,e4b}:{s1,s2,s3}); do
    IFS=: read -r cfg m set <<< "$c"; mmlu "$cfg" "$m" "$set"
done
