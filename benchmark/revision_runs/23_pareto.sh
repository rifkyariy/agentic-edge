#!/usr/bin/env bash
source "$(dirname "$0")/lib.sh"
# Step 23 (T73): energy against accuracy for the usual accuracy-trading options,
# on the same questions (s1, E2B unless noted): other quantizations of the same
# checkpoint (QUANTS: space-separated GGUF paths, run under CoPR and
# little-gemma), and a capped chain of thought (answer budget 512 and 256)
# under CoPR. The smaller model is E2B vs E4B from step 14. A "no CoT" prompt
# needs a different lm-eval task and is not run here.               ~10 h
standard_board
[ -n "${QUANTS:-}" ] || die "set QUANTS to the extra GGUF files of the same checkpoint" 4
for q in $QUANTS; do require_file "$q"; done
start_step 23 "$GGUF_E2B" $QUANTS
items="cap512 cap256"; for q in $QUANTS; do items="$items q:$q"; done
for c in $(shuffled $items); do
    case "$c" in
      cap*) LMEVAL_EXTRA="--gen_kwargs max_gen_toks=${c#cap}" mmlu copr e2b s1 "-$c" ;;
      q:*)  q=${c#q:}; tag=$(basename "$q" .gguf)
            MODEL_FILE="$q" mmlu lg e2b s1 "-$tag"; MODEL_FILE="$q" mmlu copr e2b s1 "-$tag" ;;
    esac
done
