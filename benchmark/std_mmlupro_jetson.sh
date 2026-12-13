#!/usr/bin/env bash
# MMLU-Pro on the Jetson Orin Nano, same subsets and task config as the Pi.
#
#   ./std_mmlupro_jetson.sh e2b            # subset s1, thinking off
#   SUBSET=s2 ./std_mmlupro_jetson.sh e4b
#
# Differences from the Pi script, and only these:
#   * llama.cpp is started directly (there is no systemd unit here) with
#     -ngl 99 so the whole model sits on the GPU — the point of this device.
#   * its stdout is timestamped through stamp.py so parse_llama_log.py can read
#     per-request timings from a file the way it reads them from the journal.
# Everything else — task, 5-shot CoT, greedy, max_gen_toks 2048, the question
# subset, -c 8192, --cache-ram 0 — matches the Pi exactly, or the two devices
# would not be comparable.
#
# SPEC=<cfg> adds llama.cpp's own n-gram speculative decoding, the baseline the
# S9 engine must beat on equal terms, into mmlupro100-ngram-<cfg>-<model>-<subset>:
#   default  --spec-type ngram-simple, every other knob at llama.cpp's default
#   n3mK     3-token lookup, K-token drafts (K = verify width - 1), as S9 does
set -uo pipefail
cd "$(dirname "$0")"
MODEL_KEY="${1:?usage: $0 e2b|e4b}"
SUBSET="${SUBSET:-s1}"
NGL="${NGL:-99}"
# Mirrors std_mmlupro.sh on the Pi. -rea on|off is the thinking switch;
# --reasoning-format is separate and defaults to auto, which moves the thoughts
# into reasoning_content where lm-eval cannot see them — so pin it to none
# whenever thinking is on. Off, there is nothing to extract.
THINKING="${THINKING:-off}"
FMT=""
[ "$THINKING" = on ] && FMT="--reasoning-format none"
# Thinking-on caps thoughts at 320 tokens, as on the Pi (baselines.json).
BUDGET=-1
[ "$THINKING" = on ] && BUDGET="${BUDGET_ON:-320}"
R=~/research
M_DIR=$R/models
S=$R/stdbench
SERVER=~/build/llama.cpp/build/bin/llama-server

case "$MODEL_KEY" in
  e2b) M=$M_DIR/gemma-4-E2B-it-qat-UD-Q4_K_XL.gguf; TAG=E2B ;;
  e4b) M=$M_DIR/gemma-4-E4B-it-qat-UD-Q4_K_XL.gguf; TAG=E4B ;;
  *) echo "unknown model key: $MODEL_KEY" >&2; exit 1 ;;
esac
M="${MODEL_FILE:-$M}"   # revision run scripts: same overrides as std_mmlupro_lg_jetson.sh
OUT=$S/mmlupro100-$MODEL_KEY-$SUBSET
SPEC="${SPEC:-}"
SPECF=""
if [ -n "$SPEC" ]; then
  OUT=$S/mmlupro100-ngram-$SPEC-$MODEL_KEY-$SUBSET
  case "$SPEC" in
    default) SPECF="--spec-type ngram-simple" ;;
    n3m[1-9]) K=${SPEC#n3m}
              SPECF="--spec-type ngram-simple --spec-ngram-simple-size-n 3 --spec-ngram-simple-size-m $K --spec-draft-n-max $K" ;;
    *) echo "unknown SPEC: $SPEC" >&2; exit 1 ;;
  esac
fi
[ "$THINKING" = on ] && OUT=$OUT-think
OUT="${OUT_DIR:-$OUT}"
mkdir -p "$OUT"
SRVLOG=$OUT/server.log

pkill -f "llama-server -m" 2>/dev/null; sleep 2
echo "$(date) starting llama.cpp (CUDA, -ngl $NGL) on $TAG spec='$SPECF'"
# The reasoning flags must match the Pi. Left unset, -rea defaults to auto
# (thinking on for Gemma) and --reasoning-format defaults to auto, so the
# thoughts land in reasoning_content where lm-eval cannot see them: answers
# come back truncated or entirely empty. That cost every Jetson MMLU-Pro run
# before 2026-09-22, ~5 points pooled.
nohup sh -c "$SERVER -m $M -c 8192 --host 127.0.0.1 --port 8080 \
  -ngl $NGL -rea $THINKING --reasoning-budget $BUDGET $FMT --cache-ram 0 $SPECF ${LLAMA_EXTRA:-} 2>&1 | python3 $PWD/stamp.py" \
  > "$SRVLOG" 2>&1 < /dev/null &
for _ in $(seq 150); do curl -sf localhost:8080/health >/dev/null 2>&1 && break; sleep 2; done
curl -s localhost:8080/props | grep -o '"model_path":"[^"]*"'
"$SERVER" --list-devices 2>/dev/null | grep -i cuda || true

echo "$(date) start MMLU-Pro subset100/$SUBSET  model=$TAG thinking=$THINKING"
~/venvs/eval/bin/lm_eval run --model local-chat-completions \
  --model_args "model=gemma4-$TAG,base_url=http://127.0.0.1:8080/v1/chat/completions,num_concurrent=1,max_retries=3,tokenized_requests=False,timeout=3600" \
  --tasks mmlu_pro --apply_chat_template \
  --samples "$(cat "${SAMPLES_FILE:-$S/mmlupro_subset100_${SUBSET}_samples.json}")" \
  --log_samples --use_cache "$OUT/cache" --output_path "$OUT" ${LMEVAL_EXTRA:-} \
  > "$OUT/lm_eval.log" 2>&1 && touch "$OUT/.done"
echo "$(date) end rc=$?"

pkill -f "llama-server -m" 2>/dev/null
echo finished
