#!/usr/bin/env bash
source "$(dirname "$0")/lib.sh"
# Step 16 (T32): request order shuffled with a fixed seed, so prefix reuse cannot
# rely on lm-eval's subject grouping. little-gemma, CoPR (1 slot) and CoPR with
# 14 slots + turn checkpoints, E2B, s1-s3. The requests are rebuilt from the
# archived lm-eval samples (benchmark/mmlupro_prompts.py), byte-identical messages. ~6.5 h
standard_board
start_step 16 "$GGUF_E2B"
for set in s1 s2 s3; do
    ref=$(ls "$S/mmlupro100-lg-e2b-$set"/samples*.jsonl* 2>/dev/null | head -1)
    [ -n "$ref" ] || die "no archived little-gemma samples for $set in $S" 4
    "$B/mmlupro_prompts.py" "$ref" > "$OUTS/prompts_mmlupro_$set.jsonl"
done
for c in $(shuffled {lg,copr,copr-slots}:{s1,s2,s3}); do
    eng=${c%:*} set=${c#*:}
    prompts "$eng" e2b "$OUTS/prompts_mmlupro_$set.jsonl" "$eng-e2b-$set" --shuffle-seed "$SEED"
done
