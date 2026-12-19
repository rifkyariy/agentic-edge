#!/usr/bin/env bash
source "$(dirname "$0")/lib.sh"
# Step 21 (T23): sustained CoPR load, E2B, subsets cycled until HOURS (default 7)
# have passed, to see thermal drift and throttling over a long run.  ~7 h
standard_board
start_step 21 "$GGUF_E2B"
end=$(( $(date +%s) + ${HOURS:-7} * 3600 )); i=0
while [ "$(date +%s)" -lt "$end" ]; do
    for set in s1 s2 s3; do [ "$(date +%s)" -lt "$end" ] && { i=$((i+1)); mmlu copr e2b "$set" "-loop$i"; }; done
done
exit 0  # the last loop test above is false when time runs out; that is not a failure
