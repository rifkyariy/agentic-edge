#!/usr/bin/env bash
source "$(dirname "$0")/lib.sh"
# Step 20 (T22): BFCL 200 x 3 engines, E2B, with the 50 Hz sampler running for
# per-request energy on ~1 s requests.                              ~0.5 h
standard_board
start_step 20 "$GGUF_E2B"
P="$REPO/findings/agentic/prompts_bfcl.jsonl"; require_file "$P"
for e in $(shuffled llama lg copr); do prompts "$e" e2b "$P" "bfcl-$e-e2b"; done
