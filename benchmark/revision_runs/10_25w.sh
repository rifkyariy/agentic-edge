#!/usr/bin/env bash
source "$(dirname "$0")/lib.sh"
# Step 10 (T24): the board's 25 W mode. Switch first (sudo nvpmodel -m <id>);
# MODE is the name nvpmodel -q prints for it (default 25W). Width sweep on h1,
# then little-gemma vs CoPR on s1, E2B.                              ~3 h
require_mode "${MODE:-25W}"; require_unpinned; require_idle_board
start_step 10 "$GGUF_E2B"
for c in $(shuffled w0 w2 w3 w4 lg-s1 copr-s1); do
    case "$c" in w0) mmlu reuse e2b h1 -w0;; w*) BLOCK=${c#w} mmlu copr e2b h1 "-$c";;
                  lg-s1) mmlu lg e2b s1;; copr-s1) mmlu copr e2b s1;; esac
done
