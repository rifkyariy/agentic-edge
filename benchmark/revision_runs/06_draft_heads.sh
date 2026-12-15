#!/usr/bin/env bash
source "$(dirname "$0")/lib.sh"
# Step 6 (T26, T41): Gemma 4's trained draft heads through little-gemma's -mtp,
# a baseline reviewers asked for. Needs the head files (DRAFT_E2B, DRAFT_E4B).
#   DRAFT_E2B=... DRAFT_E4B=... ./06_draft_heads.sh sweep      # widths 2-4 on h1   ~2 h
#   DRAFT_E2B=... DRAFT_E4B=... ./06_draft_heads.sh full 3     # chosen width, s1-s3 ~6 h
standard_board
require_file "${DRAFT_E2B:-/nonexistent}" "set DRAFT_E2B to the E2B draft-head file"
require_file "${DRAFT_E4B:-/nonexistent}" "set DRAFT_E4B to the E4B draft-head file"
head_run() {  # model set width
    local m=$1 set=$2 b=$3 d=$DRAFT_E2B samples; [ "$m" = e4b ] && d=$DRAFT_E4B
    samples=$(ls "$S"/mmlupro_subset*_"$set"_samples.json | head -1)
    SRVLOG="$OUTS/mtp$b-$m-$set/server.log" run "mtp$b-$m-$set" env SUBSET="$set" VARIANT=base OUT_DIR="$OUTS/mtp$b-$m-$set" \
        SAMPLES_FILE="$samples" ENGINE_BIN="$BIN_NEW" EXTRA_FLAGS="-mtp $d -block $b $(dumpflag mtp$b-$m-$set)" "$B/std_mmlupro_lg_jetson.sh" "$m"
}
case "${1:-}" in
  sweep) start_step 06-sweep "$GGUF_E2B" "$GGUF_E4B" "$DRAFT_E2B" "$DRAFT_E4B"
         for c in $(shuffled {e2b,e4b}:{2,3,4}); do head_run "${c%:*}" h1 "${c#*:}"; done ;;
  full)  b="${2:?width}"; start_step 06-full "$GGUF_E2B" "$GGUF_E4B" "$DRAFT_E2B" "$DRAFT_E4B"
         for c in $(shuffled {e2b,e4b}:{s1,s2,s3}); do head_run "${c%:*}" "${c#*:}" "$b"; done ;;
  *) die "usage: $0 sweep | full <width>" 1 ;;
esac
