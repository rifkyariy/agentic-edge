# Shared by every benchmark/revision_runs/NN_*.sh (sourced, not run). Jetson only.
#
# Each step script declares its board state and calls these. A script:
#   - refuses to start if nvpmodel or the clocks differ from what it declares
#     (exit 2), or if another engine or queue job is running (exit 3);
#   - writes a manifest (benchmark/manifest.py) into its step folder;
#   - logs the external meter if METER_CMD is set (a command that streams the
#     meter's CSV to stdout), plus the 50 Hz INA3221 sampler, for the whole step;
#   - runs its configurations in an order shuffled by a fixed seed;
#   - writes everything under $R/revision/<step>/ (index in runs.tsv).
#
# Environment: SEED (default 20261214), METER_CMD (optional), DUMP=0 to drop
# the engine's -dump in timing runs (default on: token ids + timestamps).
set -uo pipefail
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && git rev-parse --show-toplevel)"
B="$REPO/benchmark"
R=~/research
S=$R/stdbench
SEED="${SEED:-20261214}"
BIN_LG=~/build/little-gemma/build/run-cuda-i8          # S3, unchanged
BIN_NEW=~/build/little-gemma-reuse/build/run-cuda-i8   # frozen code: ae + instr + reuse
GGUF_E2B=$R/models/gemma-4-E2B-it-qat-UD-Q4_K_XL.gguf
GGUF_E4B=$R/models/gemma-4-E4B-it-qat-UD-Q4_K_XL.gguf
GPU_DEVFREQ=$(ls -d /sys/class/devfreq/*gpu* 2>/dev/null | head -1)

die() { echo "REFUSED: $1" >&2; exit "${2:-2}"; }   # 2 board state, 3 board busy, 4 missing prerequisite

require_mode() {                    # e.g. require_mode 15W
    local q; q=$(nvpmodel -q 2>/dev/null | head -1)
    case "$q" in *"$1"*) ;; *) die "nvpmodel says '$q', this step declares '$1' (switch it yourself: sudo nvpmodel -m <id>)";; esac
}

require_unpinned() {                # jetson_clocks not applied: GPU and CPU free to scale (T19)
    [ -n "$GPU_DEVFREQ" ] || die "no GPU devfreq node found"
    [ "$(cat "$GPU_DEVFREQ/min_freq")" -lt "$(cat "$GPU_DEVFREQ/max_freq")" ] \
        || die "GPU clock is pinned (min = max); this step runs unpinned. Reboot or restore DVFS first."
    local c=/sys/devices/system/cpu/cpu0/cpufreq
    [ "$(cat $c/scaling_min_freq)" -lt "$(cat $c/scaling_max_freq)" ] || die "CPU clock is pinned (min = max)"
}

require_gpu_cap_mhz() {             # the paper's 15 W cap is 612 MHz
    local got=$(( $(cat "$GPU_DEVFREQ/max_freq") / 1000000 ))
    [ "$got" = "$1" ] || die "GPU max clock is $got MHz, this step declares $1 MHz"
}

require_idle_board() {
    pgrep -f "[r]un-cuda-i8 -m|[l]lama-server -m|[l]m_eval run" >/dev/null && die "an engine or lm-eval is already running (AGENTS rule 9)" 3
    [ -x "$B/queue_ctl.py" ] && "$B/queue_ctl.py" --status 2>/dev/null \
        | python3 -c 'import json,sys; sys.exit(0 if json.load(sys.stdin).get("active") else 1)' 2>/dev/null \
        && die "a queue job is running (AGENTS rule 9)" 3
    return 0
}

require_file() { [ -e "$1" ] || die "missing prerequisite: $1${2:+ ($2)}" 4; }

start_step() {                      # start_step <name> [models...]: folder, manifest, samplers
    STEP="$1"; shift
    # RESUME_DIR=<an earlier folder of this step>: keep its finished runs, add to it
    if [ -n "${RESUME_DIR:-}" ]; then OUTS="${RESUME_DIR%/}"; [ -f "$OUTS/runs.tsv" ] || die "RESUME_DIR has no runs.tsv: $OUTS"
    else OUTS="$R/revision/$STEP-$(date +%Y%m%d-%H%M%S)"; fi
    mkdir -p "$OUTS"
    local mf="$OUTS/manifest.json"; [ -n "${RESUME_DIR:-}" ] && mf="$OUTS/manifest-resume-$(date +%Y%m%d-%H%M%S).json"
    local margs=() m; for m in "$@"; do margs+=(--model "$m"); done
    python3 "$B/manifest.py" --out "$mf" "${margs[@]}" \
        --binary "$BIN_LG" --binary "$BIN_NEW" --binary ~/build/llama.cpp/build/bin/llama-server \
        --extra "step=$STEP" --extra "seed=$SEED" --extra "meter=${METER_CMD:+on}" || die "manifest failed"
    local pf="$OUTS/power_fast.csv"; [ -n "${RESUME_DIR:-}" ] && pf="$OUTS/power_fast-resume-$(date +%Y%m%d-%H%M%S).csv"
    python3 "$B/power_fast.py" --out "$pf" --hz 50 & PF_PID=$!
    if [ -n "${METER_CMD:-}" ]; then sh -c "$METER_CMD" > "$OUTS/meter.csv" 2> "$OUTS/meter.err" & METER_PID=$!; fi
    trap 'kill ${PF_PID:-} ${METER_PID:-} 2>/dev/null' EXIT
    [ -n "${RESUME_DIR:-}" ] || printf "label\tstart\tend\trc\n" > "$OUTS/runs.tsv"
    echo "step $STEP -> $OUTS${RESUME_DIR:+ (resumed: $(awk -F'\t' '$4=="0"' "$OUTS/runs.tsv" | wc -l) runs already done)} (seed $SEED, meter ${METER_CMD:+on}${METER_CMD:-off})"
}

shuffled() {                        # shuffled <items...>: one per line, fixed-seed order
    python3 -c 'import random,sys; a=sys.argv[2:]; random.Random(int(sys.argv[1])).shuffle(a); print("\n".join(a))' "$SEED" "$@"
}

run() {                             # run <label> <command...>: measured, logged in runs.tsv
    local label="$1"; shift
    if awk -F'\t' -v l="$label" '$1==l && $4=="0"{f=1} END{exit !f}' "$OUTS/runs.tsv"; then
        echo "skip $label: finished earlier in this folder"; return 0
    fi
    # an earlier attempt that did not finish keeps its files, renamed, and its runs.tsv line
    [ -e "$OUTS/$label" ] && mv "$OUTS/$label" "$OUTS/$label.attempt-$(date +%Y%m%d-%H%M%S)"
    require_idle_board
    local t0; t0=$(date -Is)
    MEASURED_ROOT="$OUTS/measured" "$B/run_measured.sh" "$label" -- "$@"
    local rc=$?
    printf "%s\t%s\t%s\t%s\n" "$label" "$t0" "$(date -Is)" "$rc" >> "$OUTS/runs.tsv"
    return 0                        # a failed run is recorded, not hidden, and the step goes on
}

dumpflag() { [ "${DUMP:-1}" = 1 ] && { mkdir -p "$OUTS/dump/$1"; echo "-dump $OUTS/dump/$1"; }; }

gguf() { [ "$1" = e2b ] && echo "$GGUF_E2B" || echo "$GGUF_E4B"; }

# One MMLU-Pro run of an engine configuration on one question set.
#   mmlu <cfg> <model> <set> [label-suffix]
# cfg: llama | llama-ngram | lg | lookup | reuse | copr | copr-slots | lg-mtp | reuse-mtp | copr-mtp
# set: s1|s2|s3 (the paper's subsets) or a tag with $S/mmlupro_subset*_<tag>_samples.json
mmlu() {
    local cfg="$1" m="$2" set="$3" suf="${4:-}" label out samples
    label="$cfg-$m-$set$suf"; out="$OUTS/$label"
    samples=$(ls "$S"/mmlupro_subset*_"$set"_samples.json 2>/dev/null | head -1)
    [ -n "$samples" ] || die "no question set '$set' in $S" 4
    # E4B at 8 slots left ~0.76 GB free: the mapped embedding tables were re-read from the SSD
    # every token (37 MB/s, GPU idle; 2026-12-18). 2 slots keeps it near plain little-gemma.
    local slots=14; [ "$m" = e4b ] && slots=${E4B_SLOTS:-2}
    local blk="${BLOCK:-3}"
    case "$cfg" in
      llama)       SRVLOG="$out/server.log" run "$label" env SUBSET="$set" OUT_DIR="$out" SAMPLES_FILE="$samples" "$B/std_mmlupro_jetson.sh" "$m" ;;
      llama-ngram) SRVLOG="$out/server.log" run "$label" env SUBSET="$set" SPEC="${SPEC:-n3m3}" OUT_DIR="$out" SAMPLES_FILE="$samples" "$B/std_mmlupro_jetson.sh" "$m" ;;
      lg)          SRVLOG="$out/server.log" run "$label" env SUBSET="$set" OUT_DIR="$out" SAMPLES_FILE="$samples" ENGINE_BIN="$BIN_LG" "$B/std_mmlupro_lg_jetson.sh" "$m" ;;
      lookup|reuse|copr|copr-slots)
        local v=full extra=""
        case "$cfg" in lookup) v=ngram;; reuse) v=reuse;; copr-slots) extra="-reuse-slots $slots -reuse-turns 4";; esac
        SRVLOG="$out/server.log" run "$label" env SUBSET="$set" VARIANT="$v" BLOCK="$blk" OUT_DIR="$out" SAMPLES_FILE="$samples" \
            ENGINE_BIN="$BIN_NEW" EXTRA_FLAGS="$extra $(dumpflag "$label")" "$B/std_mmlupro_lg_jetson.sh" "$m" ;;
      lg-mtp|reuse-mtp|copr-mtp)   # little-gemma's own MTP draft head (LG_MTP_N deep): plain, + reuse, + full CoPR
        local mtp="$R/models/mtp-gemma-4-${m^^}-it.gguf"; [ -f "$mtp" ] || die "no $mtp" 4
        local bin="$BIN_LG" v=""; [ "$cfg" = reuse-mtp ] && { bin="$BIN_NEW"; v=reuse; }
        [ "$cfg" = copr-mtp ] && { bin="$BIN_NEW"; v=full; }
        SRVLOG="$out/server.log" run "$label" env SUBSET="$set" VARIANT="$v" BLOCK="${BLOCK:-3}" OUT_DIR="$out" SAMPLES_FILE="$samples" \
            LG_MTP_N="${MTP_N:-3}" ENGINE_BIN="$bin" EXTRA_FLAGS="-mtp $mtp" "$B/std_mmlupro_lg_jetson.sh" "$m" ;;
      *) die "unknown cfg $cfg" ;;
    esac
}

# A raw prompt set through bench_prompts.py (BFCL, IFEval, shuffled MMLU-Pro).
#   prompts <engine: llama|lg|copr|copr-slots> <model> <prompts.jsonl> <label> [extra bench_prompts args]
prompts() {
    local eng="$1" m="$2" file="$3" label="$4"; shift 4
    local slots=14; [ "$m" = e4b ] && slots=${E4B_SLOTS:-2}
    case "$eng" in
      llama)      run "$label" "$B/bench_prompts.py" --engine llama --model "$m" --prompts "$file" --out "$OUTS/$label" "$@" ;;
      lg)         run "$label" env BENCH_AE_BIN="$BIN_LG" "$B/bench_prompts.py" --engine ae --model "$m" --flags "" --prompts "$file" --out "$OUTS/$label" --latency "$@" ;;
      copr)       run "$label" env BENCH_AE_BIN="$BIN_NEW" "$B/bench_prompts.py" --engine ae --model "$m" --flags "-reuse -ngram -block 3 $(dumpflag "$label")" --prompts "$file" --out "$OUTS/$label" --latency "$@" ;;
      copr-slots) run "$label" env BENCH_AE_BIN="$BIN_NEW" "$B/bench_prompts.py" --engine ae --model "$m" --flags "-reuse -reuse-slots $slots -reuse-turns 4 -ngram -block 3 $(dumpflag "$label")" --prompts "$file" --out "$OUTS/$label" --latency "$@" ;;
      *) die "unknown engine $eng" ;;
    esac
}

# The 15 W configuration every step uses unless it says otherwise.
standard_board() { require_mode 15W; require_gpu_cap_mhz 612; require_unpinned; require_idle_board; }
