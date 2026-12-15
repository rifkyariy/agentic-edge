#!/usr/bin/env bash
source "$(dirname "$0")/lib.sh"
# Step 8 (T28): where llama.cpp's drafting first changes a reply, and the logits
# there (batch 1 vs batch k). Needs a client that asks llama-server for top
# log-probabilities per token; bench_prompts.py does not yet. Not runnable.
die "step 8 needs a llama-server top-logprob client (not built). See QUEUE.md." 4
