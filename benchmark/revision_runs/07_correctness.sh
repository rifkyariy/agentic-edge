#!/usr/bin/env bash
source "$(dirname "$0")/lib.sh"
# Step 7 (T05-T08): exactness evidence beyond reply text.
#  1. T65 identity test (flags off, -dump, -dump -top2)            ~1 h
#  2. T04 identity test (1 slot, 14 slots shuffled, + turn checkpoints) ~3-4 h
#  3. top-2 logit dumps for CoPR and for the same binary with every switch off,
#     on the held-out set: analysis compares token ids, logits and top-1 margins ~1.5 h
# Ring-wrap stress with adversarial prompts (T08) needs a prompt set that does
# not exist yet; it is not run here.
standard_board
start_step 07 "$GGUF_E2B"
"$B/tests/test_instr_identity.sh" e2b 2>&1 | tee "$OUTS/test_instr_identity.log"
"$B/tests/test_reuse_identity.sh" e2b 2>&1 | tee "$OUTS/test_reuse_identity.log"
samples=$(ls "$S"/mmlupro_subset*_h1_samples.json | head -1); [ -n "$samples" ] || die "no h1 set: run 09 first" 4
for v in base full; do
    mkdir -p "$OUTS/top2-$v"
    SRVLOG="$OUTS/top2-$v-e2b-h1/server.log" run "top2-$v-e2b-h1" env SUBSET=h1 VARIANT=$v OUT_DIR="$OUTS/top2-$v-e2b-h1" SAMPLES_FILE="$samples" \
        ENGINE_BIN="$BIN_NEW" EXTRA_FLAGS="-dump $OUTS/top2-$v -top2" "$B/std_mmlupro_lg_jetson.sh" e2b
done
