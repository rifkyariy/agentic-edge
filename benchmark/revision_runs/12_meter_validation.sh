#!/usr/bin/env bash
source "$(dirname "$0")/lib.sh"
# Step 12 (T21): external meter against the INA3221, three engines, E2B, h1.
# METER_CMD must stream the meter's samples (>= 10 Hz, epoch timestamps) to stdout.  ~1.5 h
standard_board
[ -n "${METER_CMD:-}" ] || die "set METER_CMD to the external meter's logging command" 4
start_step 12 "$GGUF_E2B"
for c in $(shuffled llama lg copr); do mmlu "$c" e2b h1; done
