# Supplementary material: "Never Compute Twice: Exact-Output Speedups for Gemma 4 on an IoT Edge GPU"

A frozen copy of the code change and the raw records behind every table in the paper.
Everything below runs with Python 3 and the standard library only.

## Check the paper's numbers

```
python3 benchmark/paper_tables.py
```

This recomputes Tables I–VI and VIII from the raw per-run files under `findings/` and
compares every number with the manuscript, including the byte-identity counts (CoPR's
replies against unmodified little-gemma's, question by question). It ends with
"every number matches the manuscript". Table VII and the Sec. III replay need a
tokenizer cache (`replay_lookup.py`) and are not rebuilt here.

## Contents

| Path | What it is |
|---|---|
| `benchmark/little_gemma/ae.patch` | CoPR itself: the `-ngram`, `-reuse` and `-block` switches |
| `benchmark/little_gemma/agentic-edge.patch` | The benchmark changes both little-gemma rows carry (rendered prompts, 2,048-token replies) |
| `benchmark/little_gemma/setup_jetson.sh` | Fetches little-gemma at the pinned upstream version, applies both patches, builds |
| `benchmark/lg_openai_shim.py` | OpenAI-style HTTP front end for little-gemma, so lm-eval drives it unchanged |
| `benchmark/std_mmlupro_jetson.sh`, `std_mmlupro_lg_jetson.sh` | MMLU-Pro run scripts for llama.cpp and little-gemma/CoPR |
| `benchmark/run_measured.sh`, `telemetry.py`, `summarize_run.py` | 1 Hz telemetry (INA3221 power, clocks, temperatures) and per-run energy |
| `benchmark/ae_gate.py` | The byte-identity gate used before every CoPR run |
| `benchmark/mmlupro_subset.py` | Draws the three seeded, disjoint 100-question MMLU-Pro subsets |
| `benchmark/replay_lookup.py` | Prompt-lookup acceptance replayed on recorded replies (Table VII) |
| `findings/runs/jetson/<run>/` | One directory per Jetson run: `samples.jsonl.gz` (every reply), `results.json`, `measured/` (telemetry, per-request timings, energy summary, command line), `queue/fingerprint.json` (serving flags captured while the run was live), `engine_build.txt` |
| `findings/runs/jetson/failed/` | Failed runs, kept as recorded |
| `findings/export/experiment-full.json.gz` | Raspberry Pi 5 runs (Sec. VIII) |
| `findings/phone/` | iPhone 15 Pro runs (Sec. VIII), superseded runs included |
| `findings/stdbench/mmlupro_subset100_s*_ids.json` | The question ids of subsets s1–s3 |

Run names: `lg` is little-gemma, `ae-full` is CoPR, `ae-ngram` / `ae-reuse` are the
ablation rows, `ae-sweep-*-bN` the verify-width sweep, `ngram-*` llama.cpp's own
drafting, and plain `mmlupro100-<model>-<subset>` is llama.cpp.
