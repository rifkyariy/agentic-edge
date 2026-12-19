#!/usr/bin/env bash
source "$(dirname "$0")/lib.sh"
# Step 26 (2026-12-19): tune little-gemma's MTP to beat llama.cpp + MTP (h1: E2B 30.66, E4B 20.45 tok/s).
#  1. MTP depth sweep: step 25 tried only N=3 (E2B) and N=4 (E4B).
#  2. MTP together with CoPR's n-gram drafting and reuse (copr-mtp) at each depth.
# Every reply checked byte for byte against step 09's reuse-only run.               ~5 h
standard_board
REF=$(ls -d "$R"/revision/09-2*/ 2>/dev/null | tail -1); [ -n "$REF" ] || die "no step 09 folder to compare against" 4
start_step 26 "$GGUF_E2B" "$GGUF_E4B"
check() { echo "== $1 vs $(basename "$REF")/reuse-$2-h1-w0: $(python3 "$B/mmlupro_prompts.py" --compare "$REF/reuse-$2-h1-w0" "$OUTS/$1" 2>&1 | tail -1)" | tee -a "$OUTS/identity.log"; }
for m in e2b e4b; do
    for n in 2 3 4 5; do
        # step 25 already has lg-mtp at E2B n3 and E4B n4
        { [ "$m-$n" = e2b-3 ] || [ "$m-$n" = e4b-4 ]; } || { MTP_N=$n mmlu lg-mtp "$m" h1 "-n$n"; check "lg-mtp-$m-h1-n$n" "$m"; }
        MTP_N=$n mmlu copr-mtp "$m" h1 "-n$n"; check "copr-mtp-$m-h1-n$n" "$m"
    done
done
