# Run queue for the Jetson (experiment plan steps 5–24)

Nothing here has been run. These scripts were written on the Mac on 2026-12-14. Run them on the Jetson, one at a time (AGENTS rule 9), in this order.

## What every script does (`lib.sh`)

- **Refuses to start** in three cases:
  - the board differs from the step's declared state (exit 2). For most steps that is nvpmodel `15W`, GPU cap 612 MHz, and clocks not pinned (DVFS on);
  - an engine, lm-eval or a queue job is already running (exit 3);
  - a prerequisite is missing (exit 4).

  It checks the board again before every run inside the step.
- **Writes `manifest.json`** (`benchmark/manifest.py`): commits, patch, binary and model sha256, L4T, JetPack, CUDA, nvpmodel and clocks.
- **Logs power for the whole step:** the 50 Hz INA3221 sampler (`power_fast.csv`), and the external meter (`meter.csv`) when `METER_CMD` is set to a command that streams the meter's samples to stdout.
- **Shuffles the configuration order** with a fixed seed (`SEED`, default 20261214).
- **Writes everything** under `~/research/revision/<step>-<stamp>/`, with one `runs.tsv` row per run (label, start, end, exit code). A failed run is recorded and the step goes on, so no run is quietly dropped.
- **Uses the frozen build** `~/build/little-gemma-reuse` (ae + instr + reuse patches) for every CoPR configuration. Unmodified little-gemma stays `~/build/little-gemma`.

## Before the first script

1. **Get the code to the board:** pull `copr-engine` on the Jetson. These scripts live in `benchmark/revision_runs/`. Never update a script that is running (AGENTS rule 1).
2. **Build:**
   ```bash
   cd ~/research/agentic-edge/benchmark && INSTR=1 ./little_gemma/setup_jetson.sh && REUSE=1 ./little_gemma/setup_jetson.sh
   ```
3. **Create the held-out set** `h1`: 56 questions, seeded, disjoint from s1–s3. Its prompt-length check talks to a llama-server on :8080, so start one first:
   ```bash
   ~/venvs/eval/bin/python ~/research/agentic-edge/benchmark/mmlupro_subset.py --seed 20261214 --n 56 --tag h1 --exclude s1,s2,s3
   ```
4. **Set the power mode** with `sudo nvpmodel -m <id>`; the scripts can't, since sudo needs a password. Confirm that the GPU and CPU clocks are not pinned.

## Order

| # | Script | Plan step / tasks | Hours | Needs |
|---|---|---|---|---|
| 1 | `07_correctness.sh` | 7 · T05–T08 | 6 | h1. Includes both board tests (T65 1 h, T04 3–4 h) and top-2 dumps. **Stop here if either test fails.** |
| 2 | `09_heldout_width.sh` | 9 · T18 | 3 | h1 |
| 3 | `05_llamacpp_ngram.sh sweep` | 5 · T25 | 3 | h1. Read the result, pick SPEC |
| 4 | `05_llamacpp_ngram.sh full <SPEC>` | 5 · T25 | 7 | |
| 5 | `11_sampled.sh` | 11 · T12 | 1 | |
| 6 | `12_meter_validation.sh` | 12 · T21 | 1.5 | **external meter**, `METER_CMD` |
| 7 | `06_draft_heads.sh sweep`, then `full <w>` | 6 · T26, T41 | 8 | draft-head files `DRAFT_E2B`, `DRAFT_E4B` |
| 8 | `MODE=7W 22_power_mode_sweep.sh`, `MODE=15W ...`, `MODE=25W ...` | 22 · T72 | 6 | switch the mode between runs; meter wanted |
| 9 | `10_25w.sh` | 10 · T24 | 3 | 25 W mode (`MODE=` if nvpmodel names it differently). Overlaps #8's 25 W run, so skip it if #8 covered what you need |
| 10 | `QUANTS="..." 23_pareto.sh` | 23 · T73 | 10 | extra GGUF quantizations of the same checkpoint |
| — | **Freeze the code here.** No engine or harness change after this point. | | | |
| 11 | `METER_CMD=... 14_full_matrix.sh` | 14 · T14, T19, T17, T62 | 44 | meter on (step 24) |
| 12 | `METER_CMD=... 15_repeats.sh` | 15 · T14 | 24 | meter on |
| 13 | `METER_CMD=... 16_shuffled.sh` | 16 · T32 | 6.5 | archived little-gemma samples in `~/research/stdbench` |
| 14 | `METER_CMD=... 19_ifeval_live.sh` | 19 · T31 | 2 | |
| 15 | `METER_CMD=... 20_bfcl_fast_power.sh` | 20 · T22 | 0.5 | |
| 16 | `METER_CMD=... HOURS=7 21_sustained.sh` | 21 · T23 | 7 | |

**Runnable total: about 132 h**, roughly 5.5 days of board time. Steps 14 and 15 are 68 h of it. As the plan notes, running the repeats on one subset instead of three would cut step 15 from 24 h to 8 h. All hours are estimates from the plan, not measured.

**Step 24** is not a script. It means keeping `METER_CMD` set for steps 14–21, so every final number also has board or wall energy.

## Running it all unattended

`run_all.sh` chains the steps above (except 12, 22 and 10, which need the meter or a
manual power-mode switch) and keeps going without the Mac or any ssh session:

```bash
cd ~/research/agentic-edge/benchmark/revision_runs
nohup ./run_all.sh > ~/research/revision/run_all.log 2>&1 < /dev/null &
DRY=1 ./run_all.sh            # the plan and what is already done; runs nothing
tail -f ~/research/revision/run_all.log
```

It waits for a running `07_correctness.sh`, then reruns the T65 dump legs and the full
T04 reuse test as gates (their first pass hit script bugs), then runs 09, 05, 11, 06, 23, 14, 15, 16, 21, 20, 19. A failed
gate, or a step refusing because the board changed (exit 2/3), stops the chain; a
missing prerequisite (exit 4) is skipped and logged. Progress is kept in
`~/research/revision/run_all.state`: after a reboot, run the same command and it
resumes. Choices it makes without asking: llama.cpp's full run uses n3m3 (the
paper's setting), the draft heads run at width 3, and the trade-off chart uses
the only extra E2B quantization on the board (Q8_0). Check the sweep logs and rerun a
step by hand if a sweep points elsewhere.

## Not runnable yet (they refuse with exit 4)

| Script | Why |
|---|---|
| `08_llamacpp_divergence.sh` (T28) | needs a client that asks llama-server for top log-probabilities per token |
| `13_lookahead.sh` (T27, optional) | llama.cpp's lookahead is a separate example binary that the lm-eval harness can't drive |
| `17_agent_workload.sh` (T30) | the agent benchmark (plan step 3) isn't built |
| `18_concurrency.sh` (T34) | the arrival client and background GPU load (plan step 4) aren't built |

Also not covered: T08's adversarial prompts for ring-wrap stress, and a "no chain of thought" row in step 23, which would need a different lm-eval task.

## After each step

Copy the step folder into the repository's findings with `collect_runs.py` (AGENTS §6). Then rerun the `revision/analysis/` scripts. Every number in the paper must come from those outputs.

## Unverified until the first run on the board

- **`--gen_kwargs` overrides** in steps 11 and 23 assume lm-eval's local-chat-completions honours them for `mmlu_pro`. Check the first run's `lm_eval.log` and samples.
- **`require_unpinned`** reads the GPU's devfreq `min_freq` and `max_freq`. If JetPack names that node differently, the script refuses with "no GPU devfreq node found".
- **The 25 W mode's name** in `nvpmodel -q` may not be `25W`; pass `MODE=<name>`.
