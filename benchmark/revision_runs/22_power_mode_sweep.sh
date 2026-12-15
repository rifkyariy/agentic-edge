#!/usr/bin/env bash
source "$(dirname "$0")/lib.sh"
# Step 22 (T72): power mode x verify width. Run once per mode, switching the mode
# yourself between runs (sudo nvpmodel -m <id>):
#   MODE=7W ./22_power_mode_sweep.sh ; MODE=15W ... ; MODE=25W ...   ~6 h total
# Widths none/2/3/4 on h1, E2B; E4B too at 15 W and 25 W. Meter strongly wanted.
require_mode "${MODE:?set MODE to the nvpmodel name}"; require_unpinned; require_idle_board
[ -n "${METER_CMD:-}" ] || echo "WARNING: no METER_CMD: this step's point is energy, wall energy needs the meter"
models="e2b"; [ "$MODE" != 7W ] && models="e2b e4b"
start_step "22-$MODE" "$GGUF_E2B" "$GGUF_E4B"
for c in $(shuffled $(for m in $models; do echo $m:{0,2,3,4}; done)); do
    m=${c%:*} b=${c#*:}
    if [ "$b" = 0 ]; then mmlu reuse "$m" h1 "-$MODE-w0"; else BLOCK=$b mmlu copr "$m" h1 "-$MODE-w$b"; fi
done
