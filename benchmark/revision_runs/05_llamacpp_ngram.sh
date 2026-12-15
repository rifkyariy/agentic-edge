#!/usr/bin/env bash
source "$(dirname "$0")/lib.sh"
# Step 5 (T25): llama.cpp's own n-gram drafting, tuned on the held-out set, then
# the best setting on all 300 questions x 2 models. (Debugging why width 3 never
# drafted is manual: read the server log of the n3m2 sweep run.)
#   ./05_llamacpp_ngram.sh sweep           # n3m1..n3m4 + default on h1, E2B   ~3 h
#   ./05_llamacpp_ngram.sh full n3m3       # chosen SPEC, both models, s1-s3   ~7 h
standard_board
case "${1:-}" in
  sweep) start_step 05-sweep "$GGUF_E2B"
         for spec in $(shuffled default n3m1 n3m2 n3m3 n3m4); do SPEC=$spec mmlu llama-ngram e2b h1 "-$spec"; done ;;
  full)  SPEC="${2:?which SPEC won the sweep?}"; start_step 05-full "$GGUF_E2B" "$GGUF_E4B"
         for c in $(shuffled {e2b,e4b}:{s1,s2,s3}); do SPEC=$SPEC mmlu llama-ngram "${c%:*}" "${c#*:}" "-$SPEC"; done ;;
  *) die "usage: $0 sweep | full <SPEC>" 1 ;;
esac
