# Experiment plan

**Total estimated device time: 142.5 h (≈ 5.9 days of continuous board time).**
Hours are estimates from the wall time per question in Table III. Step 14 (full matrix, 44 h) and step 15 (repeats, 24 h) dominate; running the repeats on one 100-question subset cuts this substantially.
Steps 1–4 build code; 5–13 and 22–23 run on current code; 14–21 and 24 run after the code is frozen.

| Step | Stage | Tasks | What to run | Device h | What you need | Feeds |
|---|---|---|---|---|---|---|
| 1 | 3a Build | T65 | Add token-ID/logit dumps, per-token timestamps, 10–100 Hz power sampler, shuffle flag, run manifest; smoke test on 14 Q | 1 | Engine + shim source; INA3221 sysfs path | Every later run |
| 2 | 3a Build | T04 | Implement longest-common-prefix reuse with ring checkpoints (or multi-slot); unit-test on 50 BFCL + 28 MMLU-Pro | 2 | Coding time: the largest engineering item | Steps 16–17; Sec. IV-B, VII |
| 3 | 3a Build | T30 | Build IoT agent benchmark: ~200 sensor / device-control / telemetry-JSON prompts, 2–4 turns, mock device simulator, success metric | 0 | Prompt set, tool schemas, simulator script | Step 17; new Sec. VII part |
| 4 | 3a Build | T34 | Build Poisson arrival client + background GPU load | 0 | Client script; TensorRT detector + video clip | Step 18 |
| 5 | 3b Current code | T25 | Debug llama.cpp width 3; sweep ngram modes × lookup size × draft max on calibration set; best config × 300 Q × 2 models | 10 | Pinned llama.cpp commit; calibration set (step 9) | Tables III, IV |
| 6 | 3b Current code | T26, T41 | Gemma 4 draft heads: width sweep on calibration set, then 300 Q × 2 models; resident memory, byte identity | 8 | Draft-head weights little-gemma can load | Table III; Sec. IX |
| 7 | 3b Current code | T05, T06, T07, T08 | Correctness: logit/top-1 margin compare, split-prefill KV compare, rollback and ring-wrap stress tests | 2 | Step 1 dumps; adversarial prompts (long replies, near 8,192 ctx) | Sec. IV-C |
| 8 | 3b Current code | T28 | llama.cpp first-divergence logits, batch 1 vs batch k, ~20 replies | 1 | llama.cpp top-logit output | Sec. VI-C |
| 9 | 3b Current code | T18 | Held-out width sweep: 28–56 Q outside eval subsets × widths none/2/3/4 × 2 models | 3 | Seeded held-out question list | Table VI |
| 10 | 3b Current code | T24 | 25 W mode: width sweep + one 100-Q subset, little-gemma vs CoPR, E2B | 3 | nvpmodel 25 W | Sec. IX; T46 |
| 11 | 3b Current code | T12 | Sampled replies (T=0.7, seeded) from llama.cpp, 100 Q E2B; replay acceptance offline | 1 | — | Sec. IX |
| 12 | 3b Current code | T21 | External meter vs INA3221: 28 Q × 3 engines, E2B | 1.5 | Inline DC logging meter ≥10 Hz for the 19 V input | Sec. V |
| 13 | 3b Current code | T27 | Optional: llama.cpp lookahead on s1, E2B | 3 | — | Sec. II / VI |
| 22 | 3b Current code | T72 | Power-mode × width energy sweep: 7 W, 15 W, 25 W × widths none/2/3/4 on calibration set, E2B (+E4B at 15/25 W) | 6 | nvpmodel modes; external meter logging | Sec. VI-F (TSUSC) |
| 23 | 3b Current code | T73 | Energy–accuracy Pareto: smaller model, other quantization, capped/no CoT vs CoPR, same questions | 10 | Extra GGUF quantizations of the same checkpoint | New Sec. VI part (TSUSC) |
| 14 | 3c Frozen code | T14, T19, T17, T62 | Clean full matrix, all unpinned, random config order: llama.cpp, llama.cpp+n-gram, little-gemma, lookup-only, reuse-only, CoPR, CoPR+LCP × 2 models × 300 Q | 44 | Code frozen; clock check on; T65 manifest | Tables III, V |
| 15 | 3c Frozen code | T14 | 2 extra repeats of little-gemma and CoPR, both models | 24 | — | CIs in Tables III, V |
| 16 | 3c Frozen code | T32 | Shuffled order: little-gemma, CoPR, CoPR+LCP on E2B, 300 Q | 6.5 | Seeded shuffle | Sec. IV-B |
| 17 | 3c Frozen code | T30 | IoT agent workload: 3 engines, E2B (add E4B if time) | 3 | Step 3 benchmark | New Sec. VII part |
| 18 | 3c Frozen code | T34 | Concurrency + background load at 2–3 arrival rates | 3 | Step 4 harness | Sec. IX |
| 19 | 3c Frozen code | T31 | Live IFEval: 3 engines, E2B, 100 prompts | 2 | — | Table VIII |
| 20 | 3c Frozen code | T22 | BFCL 200 × 3 engines with fast power sampler | 0.5 | — | Table VIII |
| 21 | 3c Frozen code | T23 | Sustained 6–8 h CoPR loop, E2B | 8 | — | Sec. VI-E |
| 24 | 3c Frozen code | T21, T71, T74 | Keep the external meter logging through steps 14–21 so every final number also has board/wall energy | 0 | Inline DC logging meter on the board's input | Tables III, V, VIII (TSUSC) |

## Things to get before starting

- An inline DC power meter that logs at ≥10 Hz, for the board's 19 V barrel input (T21, T72, step 24).
- Gemma 4 draft-head weights that little-gemma can load (T26).
- 28–56 MMLU-Pro questions outside the three evaluation subsets, seeded, for width selection (T18).
- Extra GGUF quantizations of the same checkpoint (T73).
- For T34: a background GPU job (e.g., a TensorRT detector on a video loop).
