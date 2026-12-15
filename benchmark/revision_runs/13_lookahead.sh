#!/usr/bin/env bash
source "$(dirname "$0")/lib.sh"
# Step 13 (T27, optional): llama.cpp lookahead decoding. llama.cpp ships it as a
# separate example binary, not through llama-server, so the lm-eval harness
# cannot drive it. Not runnable without a new harness.
die "step 13 (optional) needs a lookahead harness (not built). See QUEUE.md." 4
