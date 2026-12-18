#!/usr/bin/env bash
source "$(dirname "$0")/lib.sh"
# Step 25 (2026-12-18): little-gemma's own MTP draft head, and the E4B slot cap.
#  1. CoPR multi-slot on E4B at 2 slots: does it stay near plain little-gemma's memory
#     (>= ~1.9 GB available, no SSD reads)? 8 slots thrashed (0.76 GB, 37 MB/s, GPU idle).
#  2. little-gemma -mtp (depth 3 on E2B, 4 on E4B, upstream's choice), plain and with
#     -reuse, on the 56 held-out questions; every reply checked byte for byte against
#     step 09's reuse-only run (which matched plain little-gemma).          ~4 h
standard_board
ls "$S"/mmlupro_subset*_h1_samples.json >/dev/null 2>&1 || die "no h1 set in $S" 4
REF=$(ls -d "$R"/revision/09-2*/ 2>/dev/null | tail -1); [ -n "$REF" ] || die "no step 09 folder to compare against" 4
start_step 25 "$GGUF_E2B" "$GGUF_E4B"
E4B_SLOTS=2 mmlu copr-slots e4b h1 -k2
for m in e2b e4b; do
    n=3; [ "$m" = e4b ] && n=4
    for cfg in lg-mtp reuse-mtp; do
        MTP_N=$n mmlu "$cfg" "$m" h1 "-n$n"
        l="$cfg-$m-h1-n$n"
        echo "== $l vs $(basename "$REF")/reuse-$m-h1-w0: $(python3 "$B/mmlupro_prompts.py" --compare "$REF/reuse-$m-h1-w0" "$OUTS/$l" 2>&1 | tail -1)" | tee -a "$OUTS/identity.log"
    done
done
