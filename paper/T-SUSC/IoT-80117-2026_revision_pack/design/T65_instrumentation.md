# T65 — Instrumentation design (proposal, not built)

Status: **awaiting author OK.** No code written. Experiment plan step 1; enables T05, T06, T22, T33 (TTFT, jitter), T43 (save/restore time), T59 and T32.

## Constraints (from the kickoff)

- With every new flag off, the engine's output must stay byte-identical to the current build, and decode speed must not move beyond run-to-run noise. A test checks both (§6).
- No change to GPU kernels, sampling or the tokenizer.
- Device-side code stays stdlib Python or POSIX bash (AGENTS.md §7). New engine code goes in a separate patch, `benchmark/little_gemma/instr.patch`, applied after `ae.patch`, so the paper's CoPR patch stays as published.

## 1. Engine: token IDs, per-token timestamps, top-2 logits (little-gemma)

Everything sits behind one switch, `-dump DIR`, off by default. Each check is a single `if (g_dump)`, and no arithmetic changes.

| Field, per emitted token | Source in the engine | Cost |
|---|---|---|
| token id | the `best` / `toks[e]` already passed to `send_piece` | none |
| step index, and how the token was produced: plain step, accepted draft, or the verify's own token | the existing serve loop (`adv`, `nd`) | none |
| `CLOCK_MONOTONIC` ns when the token is sent | `clock_gettime`, next to `send_piece` | ~50 ns |
| top-1 and top-2 token ids and logits, for every plain step and every verify position | see below | ~1 MB copy per position |
| snapshot save / restore wall time (T43) | timers around `kvcache_save_prefix` and `kvcache_restore_prefix` | none |

**Top-2 logits, the one hard part.** The greedy choice may be made on the GPU, with only one token id copied back. Getting a top-2 then has two options:
- copy the full logit row to the host, Gemma 4's vocabulary of about 262k floats or about 1 MB per position, and take top-2 on the CPU;
- or write a top-2 kernel, which the constraints forbid.

The copy uses an existing device buffer and changes no computed value, but it slows each step. **So top-2 dumps run only in dedicated correctness runs** (plan step 7), and never in runs whose speed or energy we report. Token ids, timestamps and save/restore times are cheap enough to leave on in every run.

To check in the source before building: whether the logits row exists as a device buffer after `model_forward_next` and `model_forward_spec`, or whether argmax is fused into the last matmul. If it is fused, top-2 is out of scope without touching a kernel, and T06 falls back to token-level comparison only.

Output: one `DIR/req-<n>.jsonl` per request (one line per token), gzipped by the harness when the run ends.

## 2. Shim: TTFT and inter-token latency

`lg_openai_shim.py` already reads the engine's stream piece by piece. It will stamp `time.monotonic_ns()`:
- when the HTTP request arrives;
- when the prompt has been sent;
- when each piece is received.

From these it derives TTFT (arrival to first piece) and the gaps between pieces, written to a per-run `latency.jsonl`. This is host-side only, so it can stay on in every run. The engine's own timestamps from §1 give the same quantities without socket and Python overhead; reporting both shows how much the shim adds.

**llama.cpp baseline:** use llama-server's existing request fields instead of changing its code:
- `n_probs: 2` for top-2 probabilities;
- streaming for per-token arrival times;
- token ids, if this build's `/completion` returns them; to verify on build `a894dae` first.

No llama.cpp code change.

## 3. Power sampler at 10–100 Hz (INA3221)

A new `benchmark/power_fast.py`, stdlib only:
- It reads only `VDD_IN` (`curr*_input` and `in*_input` from the INA3221 hwmon, the same files `telemetry.py` finds) at a set rate.
- It writes `power_fast.csv` with `t_ns, mV, mA`.
- `telemetry.py` stays at 1 Hz for everything else, and `summarize_run.py` prefers the fast file when it exists.

Two caveats:
- **Distinct samples are limited by the sensor.** The INA3221's own conversion and averaging setting decides how many truly distinct samples there are. The sampler will log the driver's `update_interval` and count distinct readings, so we report the real rate, not the polling rate. Changing `update_interval` needs root, and the Jetson has no passwordless sudo: open question 2.
- **The sampler's own cost must be measured.** The smoke test logs idle power with the sampler off, then at 10 Hz and at 100 Hz, and reports the difference. If 100 Hz moves idle power measurably, we use the highest rate that doesn't.

## 4. Seeded shuffle (T32)

lm-eval decides the request order itself: it sends each subject's questions together, which is why prefix reuse hits 85–86 % of the time. So the shuffle can't be a flag in lm-eval. Proposal:
- Dump lm-eval's fully rendered MMLU-Pro requests once to `prompts_mmlupro_<subset>.jsonl`.
- Extend the existing `bench_prompts.py` with `--shuffle-seed N`, which sends them in a seeded random order.
- Score the replies with lm-eval's own answer-extraction rule.

Validation: with no shuffle, this client must give replies byte-identical to the archived lm-eval runs, and therefore the same accuracy, before any shuffled run counts.

## 5. Per-run manifest (T59)

A new `benchmark/manifest.py` writes `manifest.json` at run start, next to `meta.json`:
- git commit and dirty flag of agentic-edge;
- little-gemma upstream commit, sha256 of each applied patch, and sha256 of the engine binary;
- llama.cpp commit and binary sha256;
- GGUF sha256, cached by path, size and mtime, since hashing a 3–5 GB file takes about 30 s;
- L4T (`/etc/nv_tegra_release`), JetPack (`dpkg-query -W nvidia-jetpack`), CUDA (`nvcc --version`) and kernel;
- `nvpmodel -q`;
- current and maximum clocks from sysfs (`/sys/devices/system/cpu/cpu*/cpufreq`, the GPU's devfreq). `jetson_clocks --show` needs sudo, so it isn't used;
- lm-eval version, harness command line, subset seeds, shuffle seed, and dump flags.

The refuse-to-start check (clocks or nvpmodel differing from the declared config) belongs to the step 5–24 run scripts, which compare their declared config against this manifest.

## 6. Tests: byte identity and speed with the flags off

`benchmark/tests/test_instr_identity.sh`, run on the Jetson:
1. Build the engine with `instr.patch`. Run the 14-question smoke set (from subset s1, which the archived run `mmlupro100-ae-full-e2b-s1` also answered) with every new flag off. The replies must be byte-identical to the archived ones.
2. Same 14 questions with `-dump` on, top-2 off. Replies must again be identical, and the dumped token ids, detokenized, must equal the reply text.
3. Same with top-2 on. Replies must still be identical; only the timing may change.
4. Decode tok/s with the flags off must be within noise of the archived run on the same 14 questions. The noise level comes from the repeat run, about 1 point.

A stdlib unittest checks the parsing side: dump schema, manifest keys, the shuffle's determinism for a given seed, and that the scorer agrees with lm-eval.

Device time: about 1 h, the plan's estimate for step 1.

## 7. Open questions for the authors

1. **Top-2 cost:** is it acceptable that top-2 logit dumps slow decoding, and so run only in separate correctness runs, never in speed or energy runs?
2. **INA3221 rate:** can someone with the Jetson's sudo password read and, if needed, change the sensor's `update_interval`? Without that, the true sample rate is whatever it is set to now.
3. **Shuffle method:** is a raw client that replays lm-eval's rendered prompts, scored with lm-eval's rule, acceptable, or must shuffled runs go through lm-eval itself (which would mean patching its request order)?
4. **Patch layout:** a separate `instr.patch` keeps `ae.patch` as published. Fine, or should the instrumentation be folded into `ae.patch`?

## Not in this design

- T04 (prefix reuse that doesn't depend on request order) gets its own design after this one is approved, as the kickoff asks.
- The external meter (T21) is hardware. The fast sampler only lines up its log with the meter's by timestamp.
