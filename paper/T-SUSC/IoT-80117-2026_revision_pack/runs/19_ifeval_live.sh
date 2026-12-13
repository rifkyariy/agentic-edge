#!/usr/bin/env bash
source "$(dirname "$0")/lib.sh"
# Step 19 (T31): IFEval live instead of replayed: 100 prompts x 3 engines, E2B. ~2 h
# Scoring uses IFEval's own checker on the saved replies afterwards.
standard_board
start_step 19 "$GGUF_E2B"
P="$REPO/findings/agentic/prompts_ifeval.jsonl"; require_file "$P"
for e in $(shuffled llama lg copr); do prompts "$e" e2b "$P" "ifeval-$e-e2b"; done
