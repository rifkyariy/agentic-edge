#!/usr/bin/env bash
source "$(dirname "$0")/lib.sh"
# Step 9 (T18): choose the verify width on questions outside the evaluation
# subsets. Needs the held-out set h1 (56 questions, seeded, disjoint from s1-s3):
#   ~/venvs/eval/bin/python $B/mmlupro_subset.py --seed 20261214 --n 56 --tag h1 --exclude s1,s2,s3
# (it checks prompt length against a llama-server on :8080, so start one first).
# Then: widths none/2/3/4 x 2 models on h1.                          ~3 h
standard_board
ls "$S"/mmlupro_subset*_h1_samples.json >/dev/null 2>&1 || die "no h1 set in $S; create it with the command in this script's header" 4
start_step 09 "$GGUF_E2B" "$GGUF_E4B"
for c in $(shuffled {e2b,e4b}:{0,2,3,4}); do
    m=${c%:*} b=${c#*:}
    if [ "$b" = 0 ]; then mmlu reuse "$m" h1 -w0; else BLOCK=$b mmlu copr "$m" h1 "-w$b"; fi
done
