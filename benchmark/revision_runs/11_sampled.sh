#!/usr/bin/env bash
source "$(dirname "$0")/lib.sh"
# Step 11 (T12): sampled replies (temperature 0.7, fixed seed) from llama.cpp,
# E2B, s1, to replay drafting acceptance offline under sampling.     ~1 h
standard_board
start_step 11 "$GGUF_E2B"
LMEVAL_EXTRA="--gen_kwargs temperature=0.7,do_sample=True" LLAMA_EXTRA="--seed $SEED" mmlu llama e2b s1 -t07
