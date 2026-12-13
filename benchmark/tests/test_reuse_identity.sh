#!/usr/bin/env bash
# T04 on-board check (Jetson only). Every configuration must reply byte for byte
# like the archived little-gemma run (no reuse) on the same questions:
#   1. K=1 C=0 in lm-eval's order (ae_gate.py, 14 s1 questions): today's -reuse
#   2. K=14 C=0 on all 100 s1 questions in a seeded random order (bench_prompts)
#   3. K=14 C=4 in the same shuffled order: splits prefill at turn boundaries,
#      the new exactness risk (condition ii at new split points)
# Prints the engine's ring-size line (design check 1) and the reuse hit counts.
#
#   REUSE=1 ./little_gemma/setup_jetson.sh      # once
#   ./tests/test_reuse_identity.sh e2b [slots]  # slots default 14 (use 8 for e4b)
set -euo pipefail
cd "$(dirname "$0")/.."
M="${1:-e2b}"; K="${2:-14}"
R=~/research
REF="$R/stdbench/mmlupro100-lg-$M-s1"
BIN=~/build/little-gemma-reuse/build/run-cuda-i8
OUT="$R/stdbench/t04-identity-$M-$(date +%Y%m%d-%H%M%S)"
[ -x "$BIN" ] || { echo "build first: REUSE=1 ./little_gemma/setup_jetson.sh"; exit 1; }
mkdir -p "$OUT"
./ae_gate.py --model "$M" --engine "$BIN" --flags "-reuse -ngram -block 3" --against "$REF" \
    --per-category 1 --out "$OUT/k1" | tee "$OUT/k1.gate"
grep -q "14/14 byte-identical" "$OUT/k1.gate" || { echo "FAIL: K=1 changed replies"; exit 1; }
grep -m1 "kv rows per layer" "$OUT/k1/engine.log" || echo "WARN: no ring-size line"
ls "$REF"/samples*.jsonl* >/dev/null
./mmlupro_prompts.py "$(ls "$REF"/samples*.jsonl* | head -1)" > "$OUT/prompts_mmlupro_s1.jsonl"
shuf_run() {   # name, flags
    # bench_prompts' ae engine is the S9 tree; point it at this build for the run
    BENCH_AE_BIN="$BIN" ./bench_prompts.py --engine ae --model "$M" --flags "$2" \
        --prompts "$OUT/prompts_mmlupro_s1.jsonl" --out "$OUT/$1" --shuffle-seed 20261214
    ./mmlupro_prompts.py --compare "$(ls "$REF"/samples*.jsonl* | head -1)" "$OUT/$1/samples_mmlupro_s1.jsonl" \
        || { echo "FAIL: $1 changed replies"; exit 1; }
    echo "  $1: $(grep -c '^reuse:  ' "$OUT/$1/engine.log" || true) of 100 requests restored a snapshot"
}
shuf_run k${K}c0 "-reuse -reuse-slots $K -ngram -block 3"
shuf_run k${K}c4 "-reuse -reuse-slots $K -reuse-turns 4 -ngram -block 3"
echo "PASS: K=1 14/14, K=$K C=0 and C=4 100/100 shuffled; results in $OUT"
