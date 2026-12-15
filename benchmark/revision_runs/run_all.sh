#!/usr/bin/env bash
# Unattended chain of the revision steps on the Jetson. Start it once and it
# keeps going without the Mac or any ssh session:
#
#   nohup ./run_all.sh > ~/research/revision/run_all.log 2>&1 < /dev/null &
#   DRY=1 ./run_all.sh        # print the plan and what is already done, run nothing
#
# - Waits for a running 07_correctness.sh to finish first, then reruns the two
#   tests whose first pass hit script bugs (T65 dump legs, full T04 reuse test)
#   as gates: any failure stops the whole chain.
# - A step that refuses because the board changed (exit 2: power mode, pinned
#   clocks) or is busy (3) stops the chain; one missing a prerequisite (4) is
#   skipped and logged; any other failure is logged and the chain goes on,
#   because every run is recorded (runs.tsv) and nothing is quietly replaced.
# - Progress lives in ~/research/revision/run_all.state: after a reboot, start it
#   again with the same command and it resumes at the first step not yet done.
# - Steps that need a person stay out: 12 (external meter), 10 and 22 (power
#   modes need sudo). They are listed as pending at the end of the log.
set -uo pipefail
cd "$(dirname "$0")"
R=~/research
STATE=$R/revision/run_all.state
mkdir -p "$R/revision"; touch "$STATE"
M=$R/models
B="$(cd .. && pwd)"

# name | gate? | command   (order = the queue in QUEUE.md, meter/manual steps left out)
STEPS=(
  "07-wait||while pgrep -f '[0]7_correctness.sh' >/dev/null; do sleep 60; done"
  "t65-dump-legs|gate|LEGS='dump top2' '$B/tests/test_instr_identity.sh' e2b"
  "t04-reuse-identity|gate|'$B/tests/test_reuse_identity.sh' e2b 14"
  "09-heldout-width||./09_heldout_width.sh"
  "05-ngram-sweep||./05_llamacpp_ngram.sh sweep"
  "05-ngram-full||./05_llamacpp_ngram.sh full n3m3"
  "11-sampled||./11_sampled.sh"
  "06-draft-sweep||DRAFT_E2B=$M/mtp-gemma-4-E2B-it.gguf DRAFT_E4B=$M/mtp-gemma-4-E4B-it.gguf ./06_draft_heads.sh sweep"
  "06-draft-full||DRAFT_E2B=$M/mtp-gemma-4-E2B-it.gguf DRAFT_E4B=$M/mtp-gemma-4-E4B-it.gguf ./06_draft_heads.sh full 3"
  "23-pareto||QUANTS=$M/gemma-4-E2B-it-Q8_0.gguf ./23_pareto.sh"
  "14-full-matrix||./14_full_matrix.sh"
  "15-repeats||./15_repeats.sh"
  "16-shuffled||./16_shuffled.sh"
  "21-sustained||HOURS=7 ./21_sustained.sh"
  "20-bfcl-fast-power||./20_bfcl_fast_power.sh"
  "19-ifeval-live||./19_ifeval_live.sh"
)
PENDING="12-meter-validation (external meter), 22-power-mode-sweep and 10-25w (switch modes with sudo nvpmodel), 08/13/17/18 (harness not built)"

log() { echo "$(date +%Y-%m-%dT%H:%M:%S) $*"; }
done_step() { grep -qx "$1 done" "$STATE"; }

log "run_all: ${#STEPS[@]} steps; state in $STATE"
for s in "${STEPS[@]}"; do
    IFS='|' read -r name gate cmd <<< "$s"
    if done_step "$name"; then log "skip $name (done earlier)"; continue; fi
    if [ "${DRY:-0}" = 1 ]; then log "would run $name${gate:+ (gate)}: $cmd"; continue; fi
    log "start $name"
    bash -c "$cmd"; rc=$?
    log "end $name rc=$rc"
    if [ "$rc" = 0 ]; then echo "$name done" >> "$STATE"; continue; fi
    if [ -n "$gate" ]; then log "STOP: gate $name failed; nothing after it runs"; exit 1; fi
    case "$rc" in
      2|3) log "STOP: $name refused, the board state changed or it is busy; fix it and start run_all.sh again"; exit 1 ;;
      4)   log "skipped $name: a prerequisite is missing"; echo "$name skipped" >> "$STATE" ;;
      *)   log "$name failed (rc=$rc), recorded; going on"; echo "$name failed" >> "$STATE" ;;
    esac
done
log "run_all: finished. Still needs a person: $PENDING"
