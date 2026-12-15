#!/usr/bin/env bash
# T65 on-board check (Jetson only): the instrumented engine must reply byte for
# byte like the archived little-gemma run with every new flag off, with -dump,
# and with -dump -top2. Reuses ae_gate.py (replay + byte compare); 14 s1
# questions, one per category. Prints each run's decode tok/s from the engine
# log so the flags-off speed can be set against the archived sweep. ~1 h.
#
#   INSTR=1 ./little_gemma/setup_jetson.sh      # once
#   ./tests/test_instr_identity.sh e2b
set -euo pipefail
cd "$(dirname "$0")/.."
M="${1:-e2b}"
R=~/research
REF="$R/stdbench/mmlupro100-lg-$M-s1"
BIN=~/build/little-gemma-instr/build/run-cuda-i8
OUT="$R/stdbench/t65-identity-$M-$(date +%Y%m%d-%H%M%S)"
[ -x "$BIN" ] || { echo "build first: INSTR=1 ./little_gemma/setup_jetson.sh"; exit 1; }
mkdir -p "$OUT"
BASE="-reuse -ngram -block 3"
run() {   # name, extra flags
    ./ae_gate.py --model "$M" --engine "$BIN" --flags "$BASE $2" --against "$REF" \
        --per-category 1 --out "$OUT/$1" | tee "$OUT/$1.gate"
    grep -q "14/14 byte-identical" "$OUT/$1.gate" || { echo "FAIL: $1 changed replies"; exit 1; }
    python3 -c 'import re,sys; m=[re.match(r"^turn: \d+ in [\d.]+s .*?, (\d+) out ([\d.]+)s", l) for l in open(sys.argv[1])]; m=[x for x in m if x]; print("  %s decode %.2f tok/s" % (sys.argv[2], sum(int(x[1]) for x in m) / sum(float(x[2]) for x in m)))' \
        "$OUT/$1/engine.log" "$1"
}
run off ""
mkdir -p "$OUT/dump" "$OUT/top2"
run dump "-dump $OUT/dump"
run top2 "-dump $OUT/top2 -top2"
for d in dump top2; do
    n=$(ls "$OUT/$d"/req-*.jsonl | wc -l)
    [ "$n" -eq 14 ] || { echo "FAIL: $d wrote $n request files, want 14"; exit 1; }
done
[ "$(grep -c '"k":"logit"' "$OUT"/top2/req-*.jsonl | awk -F: '{s+=$2} END {print s}')" -gt 0 ] \
    || { echo "FAIL: -top2 wrote no logit rows"; exit 1; }
echo "PASS: 3 x 14/14 byte-identical; dumps in $OUT"
