# Tasks (in working order)

Phases: **1** write now (no data) · **2** analyze existing logs · **3a** build code & harness · **3b** runs on current code · **3c** final runs on frozen code · **4** finish after results.
Priority P1–P3 comes from how many reviewers raised it and how central it is. `TSUSC` = Core / Keep / Lower for the TSUSC version.

| Order | ID | Task | Pri | TSUSC | Type | Raised by |
|---|---|---|---|---|---|---|
| 0.5 | T66 | Reframe for TSUSC as an energy-first story: 'energy savings with outputs held fixed'. Title, abstract, intro and contribution list lead with energy; byte identity is why no accuracy re-validation is needed | P1 | Core | Writing | — |
| 1 | T29 | Say explicitly that the 1.28× / 1.52× ratios use identical weights and quantization | P3 | Keep | Writing | R1 |
| 2 | T50 | Define abbreviations at first use: KV, B, E2B/E4B, VDD_IN, QAT, GGUF, CoT, BFCL, TTFT | P3 | Keep | Writing | R1 |
| 3 | T51 | Cite Tables III, V, VI, VII wherever their numbers appear | P3 | Keep | Writing | R1 |
| 4 | T52 | Add CoPR, exact-output inference, context-based speculative decoding to keywords | P3 | Keep | Writing | R2 |
| 5 | T57 | Check the conclusion's last sentence ('Measure where…') | P3 | Keep | Writing | R1 |
| 6 | T48 | Fix 'selects the verify width before any device time is spent': c still needs a device measurement | P3 | Keep | Writing | R5 |
| 7 | T56 | Terminology pass: 'module power' everywhere; label measured vs predicted results; give speedup factors separately from % reductions; distinguish thinking mode from few-shot CoT | P3 | Core | Writing | R5 |
| 8 | T58 | Add a table of variables (B, m, a, c, S) with definitions | P3 | Keep | Writing | R5 |
| 9 | T10 | Retitle: drop 'Never Compute Twice' and make exactness conditional (e.g., 'Byte-Identical Greedy Decoding Speedups for Gemma 4 on a 15 W Edge GPU via Context Drafting and Prefix Reuse') | P1 | Core | Writing | R2, R3, R5 |
| 10 | T09 | Scope all exactness wording to the tested setting: 'all 2,100 tested replies, greedy decoding, this board and build'; remove absolute phrasing | P1 | Core | Writing | R1, R2, R3, R5 |
| 11 | T11 | State the assumptions under which identical outputs mean unchanged application behaviour, and qualify 'adopt without re-validating applications' | P2 | Keep | Writing | R2, R5 |
| 12 | T39 | Raspberry Pi projection: validate live or label clearly as a hypothetical prediction | P2 | Lower | Writing | R2, R3, R5 |
| 13 | T40 | Table IX: annotate non-equivalent engines, quantizations and thermal states, or move to supplementary | P2 | Lower | Writing | R2, R3, R5 |
| 14 | T36 | Add 1–2 sentences on which edge deployments have shared few-shot prefixes and copy-heavy replies | P2 | Lower | Writing | R1 |
| 15 | T38 | Either add another device/engine/model family or narrow all claims to the tested Jetson configuration; phrase 'runtime-agnostic' as an expectation | P2 | Keep | Experiment | R1, R2, R3, R4, R5 |
| 16 | T59 | Put version pins in the paper: commit hashes (little-gemma, llama.cpp, lm-eval), model file checksums, CUDA/JetPack, compile flags, prompt IDs, seeds, commands | P1 | Core | Writing | R2, R3, R5 |
| 17 | T61 | Replace preprints / GitHub refs with peer-reviewed versions where they exist; add peer-reviewed spec-decoding and batch-invariance work | P3 | Keep | Writing | R2, R3 |
| 18 | T64 | Decide whether to cite the two IoT-edge-cloud papers R4 names (stochastic latency modeling; task offloading) — cite only if they support T35 | P3 | Lower | Writing | R4 |
| 19 | T44 | State Eq. 2 assumptions (constant c, one base token per step, no lookup/sync/rollback/prefill cost), derive break-even a > c−1, add sensitivity analysis | P2 | Core | Writing | R2, R5 |
| 20 | T47 | Separate decode-speedup prediction from end-to-end latency prediction (prefill share) | P3 | Keep | Writing | R5 |
| 21 | T43 | Specify snapshot replacement policy, exact token-key check, invalidation on model/config change, save/restore latency; characterize when reuse helps and when not | P2 | Keep | Writing | R5 |
| 22 | T42 | Discuss request isolation / retention of possibly sensitive KV state in multi-user IoT settings | P3 | Lower | Writing | R5 |
| 23 | T35 | Discuss how Eq. 2 could inform local vs edge/cloud offloading decisions | P3 | Lower | Writing | R4 |
| 24 | T53 | Add pseudocode for the full CoPR loop: context matching, draft verify, cache save/restore, fallback decoding | P2 | Keep | Writing | R2 |
| 25 | T54 | Add a system architecture / data-flow diagram (host shim, engine, drafter, verify, snapshot store) | P3 | Keep | Writing | R2 |
| 26 | T01 | Add a table that separates what little-gemma already had (batched verify, system-prompt KV snapshot with whole-ring copy) from what CoPR adds (context drafter, board-matched width, per-request snapshot keying, one-time buffer allocation) and from benchmark-only changes | P1 | Core | Writing | AE, R2, R3, R4, R5 |
| 26.5 | T67 | Add related work on energy-efficient and sustainable LLM inference | P1 | Core | Writing | — |
| 27 | T03 | Add a comparison table of related methods (PLD, LLMA, SuffixDecoding, REST, ANPD, lookahead, Medusa/EAGLE, Gemma draft heads, vLLM/SGLang prefix caching): overhead, memory, output preservation, edge fit; explain why configuring them would not give the same result | P2 | Keep | Writing | R2, R5 |
| 28 | T55 | Add a dedicated Limitations subsection and concrete future work (heterogeneous devices, dynamic/LCP prefix caching, non-greedy generation) | P2 | Keep | Writing | R2, R5 |
| 29 | T60 | Make supplementary material reachable and complete: raw token traces, run manifests, cache-correctness test, comparison and replay scripts linked to each table | P2 | Keep | Writing | R2, R5 |
| 30 | T13 | One audit table of reply counts: 2,100 = 1,900 MMLU-Pro (300 E2B + 300 E4B + 1,200 ablation + 100 repeat) + 200 BFCL; 224 width-sweep replies listed separately; 500 unique prompts; per-configuration and per-model counts; mismatches = 0 at token and reply level | P1 | Core | Writing | R1, R2, R5 |
| 31 | T15 | Report paired McNemar for E4B (65.3 vs 66.0) and every engine pair, not only E2B | P3 | Keep | Analysis | R1 |
| 32 | T16 | Stop reading non-significant McNemar as equivalence: use an equivalence test (e.g., TOST with a stated margin) or reword to 'no significant difference' | P3 | Keep | Analysis | R5 |
| 33 | T20 | Describe warm-up, cooldown between runs, thermal state and throttle flags per run | P2 | Core | Writing | R1, R5 |
| 34 | T41 | Report peak total memory, headroom, allocation failures, and draft-head resident memory | P2 | Core | Analysis | R1, R5 |
| 34.5 | T69 | Split energy into idle (static) and above-idle (dynamic) parts and build a duty-cycle model: node energy per day vs requests per day | P1 | Core | Analysis | — |
| 35 | T45 | Make the replay use exactly the live drafter rules (3-gram with 2-gram fallback, same padding/width) and rerun Table VII/VIII replays if needed | P2 | Core | Analysis | R5 |
| 35.5 | T68 | Extend Eq. 2 into an energy predictor: E_CoPR / E_base = (P_CoPR / P_base) / S; validate against measured J/token | P1 | Core | Analysis | — |
| 35.7 | T70 | Quantify the energy avoided by not re-validating accuracy | P1 | Core | Analysis | — |
| 36 | T33 | Report TTFT, P50/P95/P99 request latency and inter-token latency jitter | P2 | Lower | Experiment | R4, R5 |
| 37 | T05 | Compare token-ID sequences (not just decoded text), including EOS, special tokens, stop conditions and 2,048-cap behaviour; add first-divergence diagnostics | P2 | Core | Analysis | R5 |
| 38 | T65 | Instrument the engine and harness once, before any new run | P1 | Core | Experiment | R2, R4, R5 |
| 39 | T04 | Implement longest-common-prefix (or multi-slot) ring-aware prefix reuse and evaluate it on BFCL and on shuffled MMLU-Pro | P1 | Keep | Experiment | R1, R2, R3, R4, R5 |
| 40 | T30 | Add a representative IoT/edge-agent workload: e.g., tool calls over sensor readings, device-control commands, telemetry summarization or JSON extraction, multi-turn; report task success, latency, memory headroom | P1 | Lower | Experiment | AE, R2, R3, R4, R5 |
| 41 | T34 | Evaluate or at least discuss concurrent requests and co-located IoT load (stochastic arrivals, a background vision/sensor task competing for 8 GB and 15 W) | P2 | Lower | Experiment | R2, R3, R4, R5 |
| 42 | T25 | Fix the llama.cpp n-gram baseline: explain why width 3 never drafted and get a working matched config; tune it as carefully as CoPR's width; try other --spec-type ngram-* modes; document versions, command lines, draft lengths, acceptance rates; justify disabled host prompt cache | P1 | Core | Experiment | R1, R2, R4, R5 |
| 43 | T26 | Add Gemma 4 trained draft heads (in little-gemma) as a baseline: speed, energy, resident memory, byte identity | P1 | Core | Experiment | R1, R3, R4, R5 |
| 44 | T06 | Measure logits or top-1 margins: batched verify vs single-token decode on a sample of positions; report near-tie cases; relate to batch-invariant kernel / LLM nondeterminism literature | P1 | Core | Experiment | R2, R3, R4, R5 |
| 45 | T07 | Test condition (ii): KV rows from prefix + question prefill vs whole-prompt prefill | P2 | Keep | Experiment | R2, R5 |
| 46 | T08 | Stress-test cache state: rejected drafts, partial acceptance, ring wraparound, context limit, restore after unrelated requests; explain how speculative writes to rings are rolled back and why rings are W+16 rows | P2 | Core | Experiment | R5 |
| 47 | T28 | Isolate the cause of llama.cpp's divergence: first divergent token, logits there at batch 1 vs batch k; otherwise label kernel reduction order as a hypothesis | P2 | Keep | Experiment | R4, R5 |
| 48 | T18 | Pick verify width on a held-out calibration set disjoint from the 300 evaluation questions; report held-out speed | P1 | Core | Experiment | R3, R4, R5 |
| 49 | T24 | Measure verify cost, best width and speedup at the 25 W mode (and MAXN if available) | P3 | Core | Experiment | R2, R4 |
| 49.5 | T72 | Power-mode × width energy sweep (7 W, 15 W, 25 W): energy-optimal vs speed-optimal width | P1 | Core | Experiment | — |
| 50 | T12 | Address non-greedy decoding: at minimum replay acceptance under temperature sampling; say what exactness means there (distribution-preserving, not byte-identical) | P2 | Keep | Experiment | R2, R4 |
| 51 | T21 | Validate INA3221 VDD_IN against an external meter on a representative subset; separate module, board and wall energy; report uncertainty, idle subtraction and calibration | P2 | Core | Experiment | R2, R5 |
| 52 | T27 | Add one stronger model-free baseline: SuffixDecoding or lookahead decoding | P2 | Lower | Experiment | R2, R4 |
| 52.5 | T73 | Energy–accuracy Pareto: CoPR vs accuracy-trading options (E4B→E2B, other quantizations, capped or no chain of thought) | P1 | Core | Experiment | — |
| 53 | T14 | Repeat main configurations (≥3 independent runs, randomized order) and report mean ± SD or 95% CI for decode rate, wall time and energy, with paired/bootstrap CIs for speedup ratios | P1 | Core | Experiment | R1, R2, R4, R5 |
| 54 | T19 | Rerun reuse-only ablation and llama.cpp n-gram runs in the same unpinned clock state as the rest; fill the '–' energy cells | P1 | Core | Experiment | R2, R3, R4, R5 |
| 55 | T17 | Rerun the E4B little-gemma subset that re-sent 5 prompts, or report per-question corrected time and energy | P2 | Core | Experiment | R2, R5 |
| 56 | T62 | Run the full 300-question no-switch build (or state clearly which binary is the reference in each comparison) | P3 | Keep | Experiment | R5 |
| 57 | T32 | Run shuffled / interleaved request order (MMLU-Pro across subjects, BFCL) and report hit rate, prompt tokens, wall time | P1 | Keep | Experiment | R2, R3, R4, R5 |
| 58 | T31 | Run IFEval live on the Jetson (latency, energy, byte identity) instead of replay only | P1 | Keep | Experiment | R2, R4, R5 |
| 59 | T22 | Sample power faster than 1 Hz for short requests and report energy per request (not only per token), esp. BFCL | P2 | Core | Experiment | R4, R5 |
| 60 | T23 | Run a sustained (hours-long) test: thermal behaviour, memory stability, performance drift | P3 | Core | Experiment | R2, R5 |
| 61 | T46 | Report Eq. 2 prediction error on independent workloads and widths (BFCL already 0.748 vs 0.749; add live IFEval, shuffled order, another power mode/device) | P2 | Core | Analysis | R2, R3, R5 |
| 61.5 | T71 | Carbon accounting: operational gCO2e per 1,000 requests, with a stated grid emission factor and a sensitivity range | P2 | Core | Analysis | — |
| 61.7 | T74 | Off-grid node case study: requests per Wh and battery-life gain for a battery- or solar-powered node | P2 | Core | Analysis | — |
| 61.8 | T75 | Local vs offload energy paragraph (TSUSC version of T35): CoPR's J/request vs published per-query estimates for cloud LLMs plus network | P3 | Keep | Writing | R4 |
| 62 | T37 | State in abstract and conclusion that 1.15–1.17× applies to long chain-of-thought; tool calls gain 6% per request; free-form predicted ~2%; separate demonstrated from expected | P1 | Core | Writing | R1, R2, R3, R5 |
| 63 | T02 | Reframe the contribution list: put the byte-identity evaluation standard and the replay-based speedup predictor (Eq. 2) first, CoPR as the vehicle | P1 | Core | Writing | R3, R5 |
| 64 | T49 | Cut density: shorter sentences, move secondary numbers into tables, open Sec. VI with a 3-finding summary, rewrite the abstract's llama.cpp sentence | P1 | Core | Writing | AE, R3 |
| 65 | T63 | Prepare a point-by-point response letter and a change-tracked manuscript | P1 | Core | Writing | R1 |


## Phase 1 · Write now

### [x] T66 — Reframe for TSUSC as an energy-first story: 'energy savings with outputs held fixed'. Title, abstract, intro and contribution list lead with energy; byte identity is why no accuracy re-validation is needed
- **Priority:** P1 · **TSUSC:** Core · **Type:** Writing · **Theme:** Sustainability story · **Status:** To do
- **Raised by:** — (venue plan)
- **Plan / what you need:** Draft this storyline before anything else so later tasks point at it. Example title: 'Energy Savings Without Accuracy Trade-offs: Byte-Identical Speculative Decoding and Prefix Reuse for LLMs on a 15 W Edge GPU'. Lead metrics: J/request and J/token (module and wall), energy-delay product.
- **Where in manuscript:** Title; Abstract; Sec. I
- **What the manuscript has now:** IoT-first framing; energy is a secondary result
- **Notes:** Venue plan (TSUSC), not a reviewer comment.

### [x] T29 — Say explicitly that the 1.28× / 1.52× ratios use identical weights and quantization
- **Priority:** P3 · **TSUSC:** Keep · **Type:** Writing · **Theme:** Baselines · **Status:** To do
- **Raised by:** R1
- **Plan / what you need:** One clause next to the ratios: same QAT UD-Q4_K_XL GGUF and prompts (Table II).
- **Where in manuscript:** Abstract; Sec. VI-B
- **What the manuscript has now:** Table II and Sec. V say the same GGUF, but not next to the ratios
- **Notes:** One sentence.

### [x] T50 — Define abbreviations at first use: KV, B, E2B/E4B, VDD_IN, QAT, GGUF, CoT, BFCL, TTFT
- **Priority:** P3 · **TSUSC:** Keep · **Type:** Writing · **Theme:** Presentation · **Status:** To do
- **Raised by:** R1
- **Plan / what you need:** List all abbreviations; define each at first use.
- **Where in manuscript:** Throughout
- **What the manuscript has now:** KV first appears undefined in Sec. I/II

### [x] T51 — Cite Tables III, V, VI, VII wherever their numbers appear
- **Priority:** P3 · **TSUSC:** Keep · **Type:** Writing · **Theme:** Presentation · **Status:** To do
- **Raised by:** R1
- **Plan / what you need:** Add '(Table X)' where each number first appears.
- **Where in manuscript:** Secs. IV, VI
- **What the manuscript has now:** Several numbers given without table pointer (e.g., Sec. IV 'Why it improves performance')

### [x] T52 — Add CoPR, exact-output inference, context-based speculative decoding to keywords
- **Priority:** P3 · **TSUSC:** Keep · **Type:** Writing · **Theme:** Presentation · **Status:** To do
- **Raised by:** R2
- **Plan / what you need:** Edit Index Terms (note: some IEEE venues restrict to their taxonomy).
- **Where in manuscript:** Index Terms
- **What the manuscript has now:** Not present

### [x] T57 — Check the conclusion's last sentence ('Measure where…')
- **Priority:** P3 · **TSUSC:** Keep · **Type:** Writing · **Theme:** Presentation · **Status:** To do
- **Raised by:** R1
- **Plan / what you need:** No text change needed; say in the response letter that the sentence continues on the next page.
- **Where in manuscript:** Sec. X
- **What the manuscript has now:** Not truncated: it continues at the top of the next page
- **Notes:** Reply in the letter; consider shortening the slogan.

### [x] T48 — Fix 'selects the verify width before any device time is spent': c still needs a device measurement
- **Priority:** P3 · **TSUSC:** Keep · **Type:** Writing · **Theme:** Predictor (Eq. 2) · **Status:** To do
- **Raised by:** R5
- **Plan / what you need:** Reword Sec. I bullet: 'replay plus a one-minute verify-cost measurement selects the width'.
- **Where in manuscript:** Sec. I bullet 4 vs Sec. VI-G ('one-minute measurement of verify cost')
- **What the manuscript has now:** Internal inconsistency

### [x] T56 — Terminology pass: 'module power' everywhere; label measured vs predicted results; give speedup factors separately from % reductions; distinguish thinking mode from few-shot CoT
- **Priority:** P3 · **TSUSC:** Core · **Type:** Writing · **Theme:** Presentation · **Status:** To do
- **Raised by:** R5
- **Plan / what you need:** Search 'board power' → 'module power'; tag predicted numbers; give factors and % separately; thinking mode vs few-shot CoT.
- **Where in manuscript:** Sec. VI-B ('Board power while generating'); Table VII; abstract
- **What the manuscript has now:** Sec. VI-B says 'board power' for a module-rail measurement

### [x] T58 — Add a table of variables (B, m, a, c, S) with definitions
- **Priority:** P3 · **TSUSC:** Keep · **Type:** Writing · **Theme:** Presentation · **Status:** To do
- **Raised by:** R5
- **Plan / what you need:** Small table: B, m, a, c, S, tokens/step with definitions.
- **Where in manuscript:** Sec. III; Sec. VI-G
- **What the manuscript has now:** Defined inline

### [x] T10 — Retitle: drop 'Never Compute Twice' and make exactness conditional (e.g., 'Byte-Identical Greedy Decoding Speedups for Gemma 4 on a 15 W Edge GPU via Context Drafting and Prefix Reuse')
- **Priority:** P1 · **TSUSC:** Core · **Type:** Writing · **Theme:** Exactness · **Status:** To do
- **Raised by:** R2, R3, R5
- **Plan / what you need:** Choose a title. E.g., 'Byte-Identical Decoding Speedups for Gemma 4 on a 15 W Edge GPU via Context Drafting and Prefix Reuse'.
- **Where in manuscript:** Title
- **What the manuscript has now:** 'Never Compute Twice: Exact-Output Speedups…'
- **Notes:** R3: only the shared prefix is reused and drafts still need a verify pass.

### [x] T09 — Scope all exactness wording to the tested setting: 'all 2,100 tested replies, greedy decoding, this board and build'; remove absolute phrasing
- **Priority:** P1 · **TSUSC:** Core · **Type:** Writing · **Theme:** Exactness · **Status:** To do
- **Raised by:** R1, R2, R3, R5
- **Plan / what you need:** Edit abstract, Sec. I bullet 2, Sec. IX, Sec. X. Pattern: 'in all N tested replies, under greedy decoding on this board and build'.
- **Where in manuscript:** Abstract ('without changing a single output byte'); Sec. X ('without changing one byte'); Sec. I bullet 2
- **What the manuscript has now:** Sec. IV-C already says exactness is empirical; title, abstract and conclusion do not
- **Notes:** R1 suggests the exact qualifier: 'under greedy decoding on this benchmark and the tool-call sample'.

### [x] T11 — State the assumptions under which identical outputs mean unchanged application behaviour, and qualify 'adopt without re-validating applications'
- **Priority:** P2 · **TSUSC:** Keep · **Type:** Writing · **Theme:** Exactness · **Status:** To do
- **Raised by:** R2, R5
- **Plan / what you need:** Paragraph: identical text preserves app behaviour only if the app is deterministic in the model's text and uses the same tokenizer, template and greedy settings; the byte check must be redone per hardware/build.
- **Where in manuscript:** Sec. I para 1; Sec. IX 'Implications for IoT deployments'
- **What the manuscript has now:** Already conditions on repeating the byte check on target hardware

### [x] T39 — Raspberry Pi projection: validate live or label clearly as a hypothetical prediction
- **Priority:** P2 · **TSUSC:** Lower · **Type:** Writing · **Theme:** Workload & IoT · **Status:** To do
- **Raised by:** R2, R3, R5
- **Plan / what you need:** Put 'prediction, not a measurement' in the first sentence of the Pi paragraph.
- **Where in manuscript:** Sec. VIII
- **What the manuscript has now:** Already says 'a prediction, not a measured speedup'
- **Notes:** Mostly done; make labelling more visible.

### [x] T40 — Table IX: annotate non-equivalent engines, quantizations and thermal states, or move to supplementary
- **Priority:** P2 · **TSUSC:** Lower · **Type:** Writing · **Theme:** Workload & IoT · **Status:** To do
- **Raised by:** R2, R3, R5
- **Plan / what you need:** Move Table IX to supplementary; keep one sentence with the caveats (engine, quantization, throttling).
- **Where in manuscript:** Sec. VIII; Table IX
- **What the manuscript has now:** Caption says 'not an engine comparison'

### [x] T36 — Add 1–2 sentences on which edge deployments have shared few-shot prefixes and copy-heavy replies
- **Priority:** P2 · **TSUSC:** Lower · **Type:** Writing · **Theme:** Workload & IoT · **Status:** To do
- **Raised by:** R1
- **Plan / what you need:** Two sentences in Sec. I: e.g., kiosk/assistant agents with fixed system + few-shot prompts, robots emitting structured plans, tool calls that echo argument names from the prompt.
- **Where in manuscript:** Sec. I
- **What the manuscript has now:** Robots, kiosks, offline assistants named without workload link

### [x] T38 — Either add another device/engine/model family or narrow all claims to the tested Jetson configuration; phrase 'runtime-agnostic' as an expectation
- **Priority:** P2 · **TSUSC:** Keep · **Type:** Experiment · **Theme:** Workload & IoT · **Status:** To do
- **Raised by:** R1, R2, R3, R4, R5
- **Plan / what you need:** Now: rewrite 'runtime-agnostic' as an expectation and limit claims to the tested Jetson. Optional: another Jetson (Orin NX/AGX) if your lab has one.
- **Where in manuscript:** Sec. IX 'What generalizes'
- **What the manuscript has now:** 'The two mechanisms are runtime-agnostic' stated as fact
- **Notes:** R5 PDF explicitly allows narrowing if hardware is unavailable.

### [ ] T59 — Put version pins in the paper: commit hashes (little-gemma, llama.cpp, lm-eval), model file checksums, CUDA/JetPack, compile flags, prompt IDs, seeds, commands
- **Priority:** P1 · **TSUSC:** Core · **Type:** Writing · **Theme:** Reproducibility · **Status:** To do
- **Raised by:** R2, R3, R5
- **Plan / what you need:** Reproducibility table: commits, model sha256, JetPack/CUDA/L4T, nvpmodel, build flags, seeds. New runs get these from the T65 manifest.
- **Where in manuscript:** Appendix; refs [3],[4],[5],[23]
- **What the manuscript has now:** Repository link only
- **Notes:** Cheap, three reviewers.

### [x] T61 — Replace preprints / GitHub refs with peer-reviewed versions where they exist; add peer-reviewed spec-decoding and batch-invariance work
- **Priority:** P3 · **TSUSC:** Keep · **Type:** Writing · **Theme:** Reproducibility · **Status:** To do
- **Raised by:** R2, R3
- **Plan / what you need:** Check each preprint for a published version; add 2–3 peer-reviewed refs on batch invariance / inference nondeterminism.
- **Where in manuscript:** References
- **What the manuscript has now:** [1],[4],[8],[9],[10],[17],[18] etc. are preprints/repos

### [x] T64 — Decide whether to cite the two IoT-edge-cloud papers R4 names (stochastic latency modeling; task offloading) — cite only if they support T35
- **Priority:** P3 · **TSUSC:** Lower · **Type:** Writing · **Theme:** Workload & IoT · **Status:** To do
- **Raised by:** R4
- **Plan / what you need:** Read both papers; cite only if used in the offloading paragraph (T35).
- **Where in manuscript:** Sec. IX
- **What the manuscript has now:** Not cited
- **Notes:** Check relevance before adding.

### [x] T44 — State Eq. 2 assumptions (constant c, one base token per step, no lookup/sync/rollback/prefill cost), derive break-even a > c−1, add sensitivity analysis
- **Priority:** P2 · **TSUSC:** Core · **Type:** Writing · **Theme:** Predictor (Eq. 2) · **Status:** To do
- **Raised by:** R2, R5
- **Plan / what you need:** Write the assumptions list, the break-even (with m>0, S>1 iff a > c−1), and a small sensitivity table of S over m, a, c.
- **Where in manuscript:** Sec. VI-G; Eq. (1)–(2)
- **What the manuscript has now:** Derived in prose; assumptions implicit

### [x] T47 — Separate decode-speedup prediction from end-to-end latency prediction (prefill share)
- **Priority:** P3 · **TSUSC:** Keep · **Type:** Writing · **Theme:** Predictor (Eq. 2) · **Status:** To do
- **Raised by:** R5
- **Plan / what you need:** Add end-to-end formula: speedup = 1 / (p + (1−p)/S), with p = prefill share; BFCL shows why +12% decode gives 6% per request.
- **Where in manuscript:** Sec. VI-G; Sec. VII
- **What the manuscript has now:** BFCL shows decode +12% but request only 6% sooner; not generalized

### [ ] T43 — Specify snapshot replacement policy, exact token-key check, invalidation on model/config change, save/restore latency; characterize when reuse helps and when not
- **Priority:** P2 · **TSUSC:** Keep · **Type:** Writing · **Theme:** Workload & IoT · **Status:** To do
- **Raised by:** R5
- **Plan / what you need:** Add to Sec. IV-B: replacement rule (a miss replaces), key = exact token sequence, invalidated on model/config reload; save and restore times (from logs).
- **Where in manuscript:** Sec. IV-B
- **What the manuscript has now:** Single snapshot, keyed at start of final user turn; no latency or invalidation detail

### [x] T42 — Discuss request isolation / retention of possibly sensitive KV state in multi-user IoT settings
- **Priority:** P3 · **TSUSC:** Lower · **Type:** Writing · **Theme:** Workload & IoT · **Status:** To do
- **Raised by:** R5
- **Plan / what you need:** One paragraph: the snapshot holds only shared-prefix KV; options are per-tenant keys or clearing on tenant switch.
- **Where in manuscript:** Sec. IX
- **What the manuscript has now:** Not discussed
- **Notes:** From R5's PDF only.

### [x] T35 — (not pursued) Discuss how Eq. 2 could inform local vs edge/cloud offloading decisions
- **Priority:** P3 · **TSUSC:** Lower · **Type:** Writing · **Theme:** Workload & IoT · **Status:** To do
- **Raised by:** R4
- **Plan / what you need:** One paragraph: Eq. 2 plus measured prefill/decode rates give a per-request latency estimate that a scheduler can compare to a deadline to choose local vs offload.
- **Where in manuscript:** Sec. IX
- **What the manuscript has now:** Not discussed
- **Notes:** See T64 on R4's suggested citations.

### [x] T53 — Add pseudocode for the full CoPR loop: context matching, draft verify, cache save/restore, fallback decoding
- **Priority:** P2 · **TSUSC:** Keep · **Type:** Writing · **Theme:** Presentation · **Status:** To do
- **Raised by:** R2
- **Plan / what you need:** Algorithm 1: lookup 3→2-gram, pad to B, verify, accept prefix, roll back, snapshot save/restore, fallback decode.
- **Where in manuscript:** Sec. IV
- **What the manuscript has now:** No algorithm block
- **Notes:** Also helps T01.

### [x] T54 — Add a system architecture / data-flow diagram (host shim, engine, drafter, verify, snapshot store)
- **Priority:** P3 · **TSUSC:** Keep · **Type:** Writing · **Theme:** Presentation · **Status:** To do
- **Raised by:** R2
- **Plan / what you need:** One block diagram: harness/shim → server → tokenizer → snapshot store → drafter → verify → greedy select, with data flow.
- **Where in manuscript:** Figs. 1–2
- **What the manuscript has now:** Mechanism figures only

### [x] T01 — Add a table that separates what little-gemma already had (batched verify, system-prompt KV snapshot with whole-ring copy) from what CoPR adds (context drafter, board-matched width, per-request snapshot keying, one-time buffer allocation) and from benchmark-only changes
- **Priority:** P1 · **TSUSC:** Core · **Type:** Writing · **Theme:** Contribution · **Status:** To do
- **Raised by:** AE, R2, R3, R4, R5
- **Plan / what you need:** Table with three columns: in upstream little-gemma / added by CoPR / benchmark-only changes. Rows: batched verify, drafter, width choice, snapshot save/restore, per-request keying, buffer allocation, chat-prompt API, 2,048 cap. Add patch size (lines changed).
- **Where in manuscript:** Sec. I contributions; Sec. II little-gemma paragraph; Sec. IV opening
- **What the manuscript has now:** Split is described only in prose (Sec. II last paragraph, Sec. IV first paragraph)
- **Notes:** Most repeated criticism. The AE named technical contribution first.

### [x] T67 — Add related work on energy-efficient and sustainable LLM inference
- **Priority:** P1 · **TSUSC:** Core · **Type:** Writing · **Theme:** Sustainability story · **Status:** To do
- **Raised by:** — (venue plan)
- **Plan / what you need:** Cover: DVFS / frequency-aware edge LLM inference, energy studies of quantized LLMs on edge boards, Jetson small-model energy characterization, carbon-aware edge LLM routing, Jetson power-sensor calibration [27]. Position CoPR as saving energy with the output held fixed.
- **Where in manuscript:** Sec. II
- **What the manuscript has now:** Only the short 'Edge measurements' paragraph ([21], [22])
- **Notes:** Venue plan (TSUSC).

### [x] T03 — Add a comparison table of related methods (PLD, LLMA, SuffixDecoding, REST, ANPD, lookahead, Medusa/EAGLE, Gemma draft heads, vLLM/SGLang prefix caching): overhead, memory, output preservation, edge fit; explain why configuring them would not give the same result
- **Priority:** P2 · **TSUSC:** Keep · **Type:** Writing · **Theme:** Contribution · **Status:** To do
- **Raised by:** R2, R5
- **Plan / what you need:** Columns: draft source, extra memory, training needed, exact under greedy, runs on edge, where implemented. ~10 rows (PLD, LLMA, SuffixDecoding, REST, ANPD, lookahead, Medusa/EAGLE, draft heads, vLLM/SGLang prefix caching, CoPR).
- **Where in manuscript:** Sec. II
- **What the manuscript has now:** Prose only; [9],[10],[16],[17] each get one clause
- **Notes:** R2 names refs [9],[10],[16],[17] explicitly.

### [x] T55 — Add a dedicated Limitations subsection and concrete future work (heterogeneous devices, dynamic/LCP prefix caching, non-greedy generation)
- **Priority:** P2 · **TSUSC:** Keep · **Type:** Writing · **Theme:** Presentation · **Status:** To do
- **Raised by:** R2, R5
- **Plan / what you need:** New 'Limitations' subsection in Sec. IX and a 'Future work' paragraph in Sec. X with 3 concrete items.
- **Where in manuscript:** Sec. IX; Sec. X
- **What the manuscript has now:** Limitations spread over Sec. IX paragraphs; no future-work paragraph

### [ ] T60 — Make supplementary material reachable and complete: raw token traces, run manifests, cache-correctness test, comparison and replay scripts linked to each table
- **Priority:** P2 · **TSUSC:** Keep · **Type:** Writing · **Theme:** Reproducibility · **Status:** To do
- **Raised by:** R2, R5
- **Plan / what you need:** Tag a repo release; one folder per table with raw logs and the script; include the T08 cache tests.
- **Where in manuscript:** Appendix; supplementary ZIP
- **What the manuscript has now:** ZIP (14.3 MB) was not converted for reviewers


## Phase 2 · Analyze existing logs

### [x] T13 — One audit table of reply counts: 2,100 = 1,900 MMLU-Pro (300 E2B + 300 E4B + 1,200 ablation + 100 repeat) + 200 BFCL; 224 width-sweep replies listed separately; 500 unique prompts; per-configuration and per-model counts; mismatches = 0 at token and reply level
- **Priority:** P1 · **TSUSC:** Core · **Type:** Writing · **Theme:** Counts & statistics · **Status:** To do
- **Raised by:** R1, R2, R5
- **Plan / what you need:** From logs: one row per run set (main E2B/E4B, ablations, repeat, BFCL, width sweep), columns = model, unique prompts, replies, mismatches (token/reply). Draft now, update after Phase 3.
- **Where in manuscript:** Abstract; Sec. I; Sec. V Quality; Sec. VI-A; Table V caption
- **What the manuscript has now:** Sec. VI-A gives 1,900, abstract 2,100, Table V caption 1,800 (CoPR + ablation rows); the link 1,900 + 200 BFCL = 2,100 is never written
- **Notes:** Easy fix that three reviewers flagged. Also say each 300 is per model.

### [x] T15 — Report paired McNemar for E4B (65.3 vs 66.0) and every engine pair, not only E2B
- **Priority:** P3 · **TSUSC:** Keep · **Type:** Analysis · **Theme:** Counts & statistics · **Status:** To do
- **Raised by:** R1
- **Plan / what you need:** Exact McNemar from per-question correctness for every pair (E2B and E4B, Tables III and IV). Python, no device time.
- **Where in manuscript:** Sec. VI-A
- **What the manuscript has now:** E2B p = 1.00 given; E4B no p-value
- **Notes:** No device time.

### [x] T16 — Stop reading non-significant McNemar as equivalence: use an equivalence test (e.g., TOST with a stated margin) or reword to 'no significant difference'
- **Priority:** P3 · **TSUSC:** Keep · **Type:** Analysis · **Theme:** Counts & statistics · **Status:** To do
- **Raised by:** R5
- **Plan / what you need:** TOST on paired accuracy difference with a stated margin (e.g., ±3 pts), or reword 'tied' to 'no significant difference'.
- **Where in manuscript:** Sec. VI-A, VI-C; Table III note a; Sec. VIII
- **What the manuscript has now:** Uses 'statistically tied'
- **Notes:** Applies only to llama.cpp/iPhone comparisons; CoPR vs little-gemma accuracy is identical by construction.

### [x] T20 — Describe warm-up, cooldown between runs, thermal state and throttle flags per run
- **Priority:** P2 · **TSUSC:** Core · **Type:** Writing · **Theme:** Clocks & energy · **Status:** To do
- **Raised by:** R1, R5
- **Plan / what you need:** From existing telemetry: start temperature, idle gap between runs, throttle flags, clock histograms. Write a protocol paragraph in Sec. V.
- **Where in manuscript:** Sec. V
- **What the manuscript has now:** Sampler logs temps and throttle flags but protocol is not stated
- **Notes:** Data likely already in telemetry.

### [ ] T41 — Report peak total memory, headroom, allocation failures, and draft-head resident memory
- **Priority:** P2 · **TSUSC:** Core · **Type:** Analysis · **Theme:** Workload & IoT · **Status:** To do
- **Raised by:** R1, R5
- **Plan / what you need:** From telemetry: peak RAM per engine and model, headroom on 8 GB. Add draft-head memory after T26.
- **Where in manuscript:** Sec. VI-E
- **What the manuscript has now:** Snapshot only: 39 MiB (E2B), 114 MiB (E4B)
- **Notes:** Sampler already logs memory.

### [x] T69 — Split energy into idle (static) and above-idle (dynamic) parts and build a duty-cycle model: node energy per day vs requests per day
- **Priority:** P1 · **TSUSC:** Core · **Type:** Analysis · **Theme:** Sustainability story · **Status:** To do
- **Raised by:** — (venue plan)
- **Plan / what you need:** You already record 30 s idle baselines and above-idle J/token. Model: E_day = P_idle · T_idle + N · E_request. Plot saving (%) vs requests/day; say where CoPR matters at node level and where idle power dominates.
- **Where in manuscript:** Sec. VI-B
- **What the manuscript has now:** Only the 'above idle' row of Table III
- **Notes:** Venue plan (TSUSC). Honest limit TSUSC reviewers will look for.

### [x] T45 — Make the replay use exactly the live drafter rules (3-gram with 2-gram fallback, same padding/width) and rerun Table VII/VIII replays if needed
- **Priority:** P2 · **TSUSC:** Core · **Type:** Analysis · **Theme:** Predictor (Eq. 2) · **Status:** To do
- **Raised by:** R5
- **Plan / what you need:** Rerun the replay script with the exact live rules (3-gram then 2-gram, same width padding); update Sec. III and Tables VII–VIII if numbers move.
- **Where in manuscript:** Sec. III (says '3-gram lookup'); Sec. IV-A (3 then 2)
- **What the manuscript has now:** Possible mismatch between replay and live drafter
- **Notes:** No device time.

### [x] T68 — Extend Eq. 2 into an energy predictor: E_CoPR / E_base = (P_CoPR / P_base) / S; validate against measured J/token
- **Priority:** P1 · **TSUSC:** Core · **Type:** Analysis · **Theme:** Sustainability story · **Status:** To do
- **Raised by:** — (venue plan)
- **Plan / what you need:** Use measured generating power (Table III) and replayed S; compare predicted vs measured energy ratios for E2B, E4B and BFCL. No device time. Gives the 'predict energy savings from logs before deployment' claim.
- **Where in manuscript:** Sec. VI-G
- **What the manuscript has now:** Eq. 2 predicts speed only
- **Notes:** Venue plan (TSUSC).

### [x] T70 — Quantify the energy avoided by not re-validating accuracy
- **Priority:** P1 · **TSUSC:** Core · **Type:** Analysis · **Theme:** Sustainability story · **Status:** To do
- **Raised by:** — (venue plan)
- **Plan / what you need:** From existing runs: energy of one accuracy re-validation campaign (e.g., MMLU-Pro 300 Q × 2 models) that an accuracy-changing speedup would need per model update or hardware; compare with CoPR's byte check on N prompts. This turns 'exactness' into a sustainability argument.
- **Where in manuscript:** Sec. IX
- **What the manuscript has now:** Argued only in words (Sec. I, IX)
- **Notes:** Venue plan (TSUSC).

### [ ] T33 — Report TTFT, P50/P95/P99 request latency and inter-token latency jitter
- **Priority:** P2 · **TSUSC:** Lower · **Type:** Experiment · **Theme:** Workload & IoT · **Status:** To do
- **Raised by:** R4, R5
- **Plan / what you need:** Now: P50/P95/P99 request latency from existing per-request timings. TTFT and inter-token jitter need T65 timestamps and come from the Phase 3c runs.
- **Where in manuscript:** Sec. V metrics; Tables III, VIII
- **What the manuscript has now:** Pooled rates and mean wall time only
- **Notes:** Per-request logs may already allow percentiles.

### [ ] T05 — Compare token-ID sequences (not just decoded text), including EOS, special tokens, stop conditions and 2,048-cap behaviour; add first-divergence diagnostics
- **Priority:** P2 · **TSUSC:** Core · **Type:** Analysis · **Theme:** Exactness · **Status:** To do
- **Raised by:** R5
- **Plan / what you need:** If token IDs are already in your logs, diff them now and count EOS/stop reasons and 2,048-cap hits per config. If not, it comes free with T65 in later runs.
- **Where in manuscript:** Sec. IV-C; Sec. V Quality
- **What the manuscript has now:** Byte comparison of reply text only
- **Notes:** Cheap if token IDs are already in logs; otherwise rerun with token dump.


## Phase 3a · Build code & harness

### [ ] T65 — Instrument the engine and harness once, before any new run
- **Priority:** P1 · **TSUSC:** Core · **Type:** Experiment · **Theme:** Prep · **Status:** To do
- **Raised by:** R2, R4, R5
- **Plan / what you need:** Exp. plan step 1. Add: token-ID and top-2 logit dumps (verify and single decode); per-token timestamps for TTFT and inter-token latency; power sampler at 10–100 Hz reading INA3221 directly; seeded shuffle flag in the harness; a per-run manifest (git commits, model sha256, JetPack/CUDA/L4T, nvpmodel, clocks). Smoke-test on 14 questions.
- **Where in manuscript:** Sec. V
- **What the manuscript has now:** 1 Hz sampler; reply-text comparison only; no per-token timing
- **Notes:** New task (not from one comment): enables T05, T06, T22, T33, T59 so each later run collects everything at once.

### [ ] T04 — Implement longest-common-prefix (or multi-slot) ring-aware prefix reuse and evaluate it on BFCL and on shuffled MMLU-Pro
- **Priority:** P1 · **TSUSC:** Keep · **Type:** Experiment · **Theme:** Contribution · **Status:** To do
- **Raised by:** R1, R2, R3, R4, R5
- **Plan / what you need:** Exp. plan step 2. Global layers: truncate to the common prefix. Ring layers can only roll back ≤16 positions from a snapshot (ring = W+16 rows), so save ring checkpoints at turn boundaries (end of system / tool-schema block) or keep several slots. Test on BFCL and shuffled MMLU-Pro.
- **Where in manuscript:** Sec. IV-B; Sec. VII; Sec. IX 'Prefix reuse for agent prompts'
- **What the manuscript has now:** Called 'the obvious extension'; BFCL restores = 0 (Table VIII) while llama.cpp reuses ~131-token header
- **Notes:** R1 accepts 'future work', R4 says implement. Doing it settles both and adds algorithmic content.

### [ ] T30 — Add a representative IoT/edge-agent workload: e.g., tool calls over sensor readings, device-control commands, telemetry summarization or JSON extraction, multi-turn; report task success, latency, memory headroom
- **Priority:** P1 · **TSUSC:** Lower · **Type:** Experiment · **Theme:** Workload & IoT · **Status:** To do
- **Raised by:** AE, R2, R3, R4, R5
- **Plan / what you need:** Exp. plan steps 3 and 17. Build ~200 prompts: tool calls over sensor readings, device control, JSON extraction from telemetry, 2–4 turns with a mock device simulator that executes calls. Measure task success, latency, energy, identity for 3 engines.
- **Where in manuscript:** New subsection in Sec. VII
- **What the manuscript has now:** None; Sec. IX says 'we did not test a fielded IoT system'
- **Notes:** Key for any IoT venue.

### [ ] T34 — Evaluate or at least discuss concurrent requests and co-located IoT load (stochastic arrivals, a background vision/sensor task competing for 8 GB and 15 W)
- **Priority:** P2 · **TSUSC:** Lower · **Type:** Experiment · **Theme:** Workload & IoT · **Status:** To do
- **Raised by:** R2, R3, R4, R5
- **Plan / what you need:** Exp. plan steps 4 and 18. Client with Poisson arrivals at 2–3 rates (requests queue at batch 1) plus a background GPU job (e.g., a TensorRT detector on a video loop); measure latency percentiles, energy, identity.
- **Where in manuscript:** Sec. IX
- **What the manuscript has now:** All runs batch 1 on an idle board
- **Notes:** R3 asks only for a comment; R4 asks for evaluation.


## Phase 3b · Runs on current code

### [ ] T25 — Fix the llama.cpp n-gram baseline: explain why width 3 never drafted and get a working matched config; tune it as carefully as CoPR's width; try other --spec-type ngram-* modes; document versions, command lines, draft lengths, acceptance rates; justify disabled host prompt cache
- **Priority:** P1 · **TSUSC:** Core · **Type:** Experiment · **Theme:** Baselines · **Status:** To do
- **Raised by:** R1, R2, R4, R5
- **Plan / what you need:** Exp. plan step 5. First find why width 3 drafted nothing (my unverified guess: the build's minimum draft length exceeds the 2-token max at width 3; check --draft-min/--draft-max defaults). Then sweep ngram modes × lookup size × draft max on the calibration set; run the best at 300 × 2 models.
- **Where in manuscript:** Sec. V Engines; Sec. VI-C; Table IV
- **What the manuscript has now:** Three settings on s1 only; width 3 logged zero drafts

### [ ] T26 — Add Gemma 4 trained draft heads (in little-gemma) as a baseline: speed, energy, resident memory, byte identity
- **Priority:** P1 · **TSUSC:** Core · **Type:** Experiment · **Theme:** Baselines · **Status:** To do
- **Raised by:** R1, R3, R4, R5
- **Plan / what you need:** Exp. plan step 6. Need Gemma 4 draft-head weights that little-gemma loads. Width sweep on calibration set, then 300 × 2 models; record resident memory and byte identity.
- **Where in manuscript:** Sec. IX 'Baselines'
- **What the manuscript has now:** Excluded as out of scope because of extra resident weights; memory cost not given
- **Notes:** R1 only wants the memory number; R3/R4 want the full baseline.

### [ ] T06 — Measure logits or top-1 margins: batched verify vs single-token decode on a sample of positions; report near-tie cases; relate to batch-invariant kernel / LLM nondeterminism literature
- **Priority:** P1 · **TSUSC:** Core · **Type:** Experiment · **Theme:** Exactness · **Status:** To do
- **Raised by:** R2, R3, R4, R5
- **Plan / what you need:** Exp. plan step 7. With T65 dumps, at ~10k positions (28 Q × 2 models) compare top-1/top-2 logits from verify (B=3) vs single-token decode; report max |Δlogit|, smallest top-1 margin, any argmax flips.
- **Where in manuscript:** Sec. IV-C condition (i)
- **What the manuscript has now:** States 'we did not compare logits'
- **Notes:** R4 also wants this across power modes (25 W).

### [ ] T07 — Test condition (ii): KV rows from prefix + question prefill vs whole-prompt prefill
- **Priority:** P2 · **TSUSC:** Keep · **Type:** Experiment · **Theme:** Exactness · **Status:** To do
- **Raised by:** R2, R5
- **Plan / what you need:** Exp. plan step 7. For ~50 prompts, prefill whole vs prefix + question; compare KV rows per layer (bitwise or max abs diff).
- **Where in manuscript:** Sec. IV-C condition (ii)
- **What the manuscript has now:** Not tested directly; inferred from byte identity

### [ ] T08 — Stress-test cache state: rejected drafts, partial acceptance, ring wraparound, context limit, restore after unrelated requests; explain how speculative writes to rings are rolled back and why rings are W+16 rows
- **Priority:** P2 · **TSUSC:** Core · **Type:** Experiment · **Theme:** Exactness · **Status:** To do
- **Raised by:** R5
- **Plan / what you need:** Exp. plan step 7. Stress tests: forced all-reject, partial accept at each offset, replies longer than the window (ring wrap), context near 8,192, restore after an unrelated request; check token-for-token equality. Then document rollback and the +16 rows in Sec. IV.
- **Where in manuscript:** Sec. IV-A/B; Fig. 2
- **What the manuscript has now:** Fig. 2 shows 'row p mod (W+16)' with no explanation of the +16
- **Notes:** R5 Specific Question 1 / PDF Q1.

### [ ] T28 — Isolate the cause of llama.cpp's divergence: first divergent token, logits there at batch 1 vs batch k; otherwise label kernel reduction order as a hypothesis
- **Priority:** P2 · **TSUSC:** Keep · **Type:** Experiment · **Theme:** Baselines · **Status:** To do
- **Raised by:** R4, R5
- **Plan / what you need:** Exp. plan step 8. At the first divergent token of ~20 llama.cpp n-gram replies, dump top logits at batch 1 vs batch k; show whether argmax flips at near-ties.
- **Where in manuscript:** Sec. VI-C
- **What the manuscript has now:** 'The likely mechanism…'; 'We did not isolate which kernel'

### [ ] T18 — Pick verify width on a held-out calibration set disjoint from the 300 evaluation questions; report held-out speed
- **Priority:** P1 · **TSUSC:** Core · **Type:** Experiment · **Theme:** Counts & statistics · **Status:** To do
- **Raised by:** R3, R4, R5
- **Plan / what you need:** Exp. plan step 9. Draw 28–56 MMLU-Pro questions outside the 3 evaluation subsets (seeded, 2–4 per subject); sweep widths none/2/3/4 on both models; report the 300-Q results as held-out.
- **Where in manuscript:** Sec. VI-F; Table VI
- **What the manuscript has now:** 28 sweep questions are inside the evaluation set (acknowledged); B=3 beats B=2 by only 0.8–1.0%

### [ ] T24 — Measure verify cost, best width and speedup at the 25 W mode (and MAXN if available)
- **Priority:** P3 · **TSUSC:** Core · **Type:** Experiment · **Theme:** Clocks & energy · **Status:** To do
- **Raised by:** R2, R4
- **Plan / what you need:** Exp. plan step 10. Switch nvpmodel to 25 W; width sweep on the calibration set, then one 100-Q subset, little-gemma vs CoPR on E2B.
- **Where in manuscript:** Sec. IX 'What does not generalize'
- **What the manuscript has now:** Listed as limitation
- **Notes:** Cheapest way to add a second hardware configuration on the same board.

### [ ] T72 — Power-mode × width energy sweep (7 W, 15 W, 25 W): energy-optimal vs speed-optimal width
- **Priority:** P1 · **TSUSC:** Core · **Type:** Experiment · **Theme:** Sustainability story · **Status:** To do
- **Raised by:** — (venue plan)
- **Plan / what you need:** Exp. plan step 22. nvpmodel modes × widths none/2/3/4 on the held-out calibration set, E2B (and E4B at 15/25 W). Report J/token, J/request, energy-delay product. Supersedes T24.
- **Where in manuscript:** Sec. VI-F
- **What the manuscript has now:** 15 W mode only
- **Notes:** Venue plan (TSUSC). Also answers R2/R4 on power modes.

### [ ] T12 — Address non-greedy decoding: at minimum replay acceptance under temperature sampling; say what exactness means there (distribution-preserving, not byte-identical)
- **Priority:** P2 · **TSUSC:** Keep · **Type:** Experiment · **Theme:** Exactness · **Status:** To do
- **Raised by:** R2, R4
- **Plan / what you need:** Exp. plan step 11. Generate sampled replies (T=0.7, fixed seed) with llama.cpp for 100 E2B questions; replay acceptance offline. Otherwise one paragraph of future work.
- **Where in manuscript:** Sec. IX 'What does not generalize'; Sec. X
- **What the manuscript has now:** One sentence: 'Under sampling… acceptance falls'
- **Notes:** R2 accepts it as future work; R4 asks for numbers.

### [ ] T21 — Validate INA3221 VDD_IN against an external meter on a representative subset; separate module, board and wall energy; report uncertainty, idle subtraction and calibration
- **Priority:** P2 · **TSUSC:** Core · **Type:** Experiment · **Theme:** Clocks & energy · **Status:** To do
- **Raised by:** R2, R5
- **Plan / what you need:** Exp. plan step 12. Buy/borrow an inline DC logging power meter (≥10 Hz) for the 19 V barrel input; run 28 Q × 3 engines on E2B with both sensors; report whether the engine ratios agree.
- **Where in manuscript:** Sec. V 'Energy and speed'
- **What the manuscript has now:** Relies on cited 25% under-read [26]; argues scale factor cancels
- **Notes:** R5: load-dependent or additive bias may not cancel in ratios.

### [ ] T27 — Add one stronger model-free baseline: SuffixDecoding or lookahead decoding
- **Priority:** P2 · **TSUSC:** Lower · **Type:** Experiment · **Theme:** Baselines · **Status:** To do
- **Raised by:** R2, R4
- **Plan / what you need:** Exp. plan step 13 (optional). llama.cpp's lookahead example on subset s1 E2B. SuffixDecoding runs in vLLM-based stacks and may not run on the Jetson; if not, justify its exclusion in Sec. II.
- **Where in manuscript:** Sec. II; Sec. VI
- **What the manuscript has now:** Cited only

### [ ] T73 — Energy–accuracy Pareto: CoPR vs accuracy-trading options (E4B→E2B, other quantizations, capped or no chain of thought)
- **Priority:** P1 · **TSUSC:** Core · **Type:** Experiment · **Theme:** Sustainability story · **Status:** To do
- **Raised by:** — (venue plan)
- **Plan / what you need:** Exp. plan step 23. Run each alternative on the same questions; plot accuracy vs J/question. Show CoPR lowers energy at fixed accuracy and stacks with the other options.
- **Where in manuscript:** New subsection in Sec. VI
- **What the manuscript has now:** E2B and E4B reported separately; no trade-off plot
- **Notes:** Venue plan (TSUSC). Directly backs the abstract's motivation.


## Phase 3c · Final runs (frozen code)

### [ ] T14 — Repeat main configurations (≥3 independent runs, randomized order) and report mean ± SD or 95% CI for decode rate, wall time and energy, with paired/bootstrap CIs for speedup ratios
- **Priority:** P1 · **TSUSC:** Core · **Type:** Experiment · **Theme:** Counts & statistics · **Status:** To do
- **Raised by:** R1, R2, R4, R5
- **Plan / what you need:** Exp. plan steps 14–15: full Table III+V matrix once, all unpinned, random config order; plus 2 extra repeats of little-gemma and CoPR. Report mean ± 95% CI (bootstrap over questions for ratios).
- **Where in manuscript:** Sec. V 'Each configuration ran once per subset'; Tables III, V
- **What the manuscript has now:** Only between-subset spread (≤2.2%) and one 100-reply repeat
- **Notes:** AE cites 'methodological rigor'. Biggest device-time item.

### [ ] T19 — Rerun reuse-only ablation and llama.cpp n-gram runs in the same unpinned clock state as the rest; fill the '–' energy cells
- **Priority:** P1 · **TSUSC:** Core · **Type:** Experiment · **Theme:** Clocks & energy · **Status:** To do
- **Raised by:** R2, R3, R4, R5
- **Plan / what you need:** Covered by Exp. plan step 14: every row runs in the same unpinned state, which fills the missing energy cells.
- **Where in manuscript:** Sec. V 'Clock state'; Tables III, IV, V
- **What the manuscript has now:** Energy omitted for pinned runs; speed differences ≤3% not attributed
- **Notes:** R3: 'a small amount of device time'. Removes the reason energy vs llama.cpp+n-gram is missing.

### [ ] T17 — Rerun the E4B little-gemma subset that re-sent 5 prompts, or report per-question corrected time and energy
- **Priority:** P2 · **TSUSC:** Core · **Type:** Experiment · **Theme:** Counts & statistics · **Status:** To do
- **Raised by:** R2, R5
- **Plan / what you need:** Covered by the clean full matrix (Exp. plan step 14). Fallback: rerun that one E4B subset (100 Q, ~1.4 h).
- **Where in manuscript:** Table III note d; Table V (1,446 prompt tok/q)
- **What the manuscript has now:** Figures include the 5 re-sends

### [ ] T62 — Run the full 300-question no-switch build (or state clearly which binary is the reference in each comparison)
- **Priority:** P3 · **TSUSC:** Keep · **Type:** Experiment · **Theme:** Reproducibility · **Status:** To do
- **Raised by:** R5
- **Plan / what you need:** Covered by Exp. plan step 14: the little-gemma row is the no-switch build at 300 Q.
- **Where in manuscript:** Table V caption
- **What the manuscript has now:** Only 14 + 28 question gate checks of the no-switch build

### [ ] T32 — Run shuffled / interleaved request order (MMLU-Pro across subjects, BFCL) and report hit rate, prompt tokens, wall time
- **Priority:** P1 · **TSUSC:** Keep · **Type:** Experiment · **Theme:** Workload & IoT · **Status:** To do
- **Raised by:** R2, R3, R4, R5
- **Plan / what you need:** Exp. plan step 16. Seeded shuffle across subjects; run little-gemma, CoPR, CoPR+LCP on E2B; report hit rate, prompt tokens/q, wall time.
- **Where in manuscript:** Sec. IV-B
- **What the manuscript has now:** States interleaving 'would miss on almost every request'
- **Notes:** Pair with T04 to show LCP fixes it.

### [ ] T31 — Run IFEval live on the Jetson (latency, energy, byte identity) instead of replay only
- **Priority:** P1 · **TSUSC:** Keep · **Type:** Experiment · **Theme:** Workload & IoT · **Status:** To do
- **Raised by:** R2, R4, R5
- **Plan / what you need:** Exp. plan step 19. Run the same 100 IFEval prompts live (llama.cpp, little-gemma, CoPR, E2B); report latency, energy, identity, and the replay prediction error.
- **Where in manuscript:** Sec. VII; Table VIII
- **What the manuscript has now:** Replay only; ≈+2% predicted
- **Notes:** Also a free validation point for Eq. 2.

### [ ] T22 — Sample power faster than 1 Hz for short requests and report energy per request (not only per token), esp. BFCL
- **Priority:** P2 · **TSUSC:** Core · **Type:** Experiment · **Theme:** Clocks & energy · **Status:** To do
- **Raised by:** R4, R5
- **Plan / what you need:** Exp. plan step 20. With the fast sampler from T65, rerun 200 BFCL × 3 engines; report J/request and J/token.
- **Where in manuscript:** Sec. V; Table VIII
- **What the manuscript has now:** 1 Hz sampler; no energy in Table VIII; BFCL requests take ~1.1 s

### [ ] T23 — Run a sustained (hours-long) test: thermal behaviour, memory stability, performance drift
- **Priority:** P3 · **TSUSC:** Core · **Type:** Experiment · **Theme:** Clocks & energy · **Status:** To do
- **Raised by:** R2, R5
- **Plan / what you need:** Exp. plan step 21. Loop CoPR on E2B for 6–8 h; log temps, clocks, decode rate and memory per request; plot drift.
- **Where in manuscript:** Sec. V / new
- **What the manuscript has now:** Not reported


## Phase 4 · Finish after results

### [ ] T46 — Report Eq. 2 prediction error on independent workloads and widths (BFCL already 0.748 vs 0.749; add live IFEval, shuffled order, another power mode/device)
- **Priority:** P2 · **TSUSC:** Core · **Type:** Analysis · **Theme:** Predictor (Eq. 2) · **Status:** To do
- **Raised by:** R2, R3, R5
- **Plan / what you need:** After Phase 3: table of predicted vs measured S for held-out MMLU-Pro, BFCL, live IFEval, 25 W mode, shuffled order.
- **Where in manuscript:** Sec. VI-G; Sec. VII
- **What the manuscript has now:** Validated on the same 28-question sweep used to choose width, plus BFCL
- **Notes:** Falls out of T24, T31, T32.

### [ ] T71 — Carbon accounting: operational gCO2e per 1,000 requests, with a stated grid emission factor and a sensitivity range
- **Priority:** P2 · **TSUSC:** Core · **Type:** Analysis · **Theme:** Sustainability story · **Status:** To do
- **Raised by:** — (venue plan)
- **Plan / what you need:** After wall-meter numbers: J/request × grid factor. Cite the official factor you use (e.g., Taiwan's published electricity emission factor) and show 2–3 other grids. Mention embodied carbon only qualitatively unless you have data.
- **Where in manuscript:** New subsection in Sec. VI
- **What the manuscript has now:** None
- **Notes:** Venue plan (TSUSC).

### [ ] T74 — Off-grid node case study: requests per Wh and battery-life gain for a battery- or solar-powered node
- **Priority:** P2 · **TSUSC:** Core · **Type:** Analysis · **Theme:** Sustainability story · **Status:** To do
- **Raised by:** — (venue plan)
- **Plan / what you need:** Use the T69 duty-cycle model and wall-meter J/request; e.g., a 100 Wh battery at K requests per hour. State assumptions and show hours gained.
- **Where in manuscript:** Sec. IX
- **What the manuscript has now:** None
- **Notes:** Venue plan (TSUSC).

### [ ] T75 — Local vs offload energy paragraph (TSUSC version of T35): CoPR's J/request vs published per-query estimates for cloud LLMs plus network
- **Priority:** P3 · **TSUSC:** Keep · **Type:** Writing · **Theme:** Sustainability story · **Status:** To do
- **Raised by:** R4
- **Plan / what you need:** Literature-based estimate, clearly labelled as such. Answers R4's offloading point in sustainability terms.
- **Where in manuscript:** Sec. IX
- **What the manuscript has now:** Not discussed
- **Notes:** Venue plan (TSUSC).

### [ ] T37 — State in abstract and conclusion that 1.15–1.17× applies to long chain-of-thought; tool calls gain 6% per request; free-form predicted ~2%; separate demonstrated from expected
- **Priority:** P1 · **TSUSC:** Core · **Type:** Writing · **Theme:** Workload & IoT · **Status:** To do
- **Raised by:** R1, R2, R3, R5
- **Plan / what you need:** After results: abstract and conclusion give per-workload numbers (long CoT, tool calls per request, IFEval measured, IoT workload).
- **Where in manuscript:** Abstract last sentence; Sec. X
- **What the manuscript has now:** Abstract says 'moderate for tool calls'; headline figures unqualified

### [ ] T02 — Reframe the contribution list: put the byte-identity evaluation standard and the replay-based speedup predictor (Eq. 2) first, CoPR as the vehicle
- **Priority:** P1 · **TSUSC:** Core · **Type:** Writing · **Theme:** Contribution · **Status:** To do
- **Raised by:** R3, R5
- **Plan / what you need:** After results: reorder bullets as (1) byte-identity evaluation standard, (2) replay predictor of speedup, (3) CoPR (with LCP reuse if built), (4) measured comparison.
- **Where in manuscript:** Abstract; Sec. I bullets
- **What the manuscript has now:** CoPR is bullet 1; predictor is bullet 4
- **Notes:** R3 says these are the stronger contributions; R5 PDF credits hardware-aware width selection.

### [ ] T49 — Cut density: shorter sentences, move secondary numbers into tables, open Sec. VI with a 3-finding summary, rewrite the abstract's llama.cpp sentence
- **Priority:** P1 · **TSUSC:** Core · **Type:** Writing · **Theme:** Presentation · **Status:** To do
- **Raised by:** AE, R3
- **Plan / what you need:** Last pass once numbers are final: shorter sentences, secondary numbers into tables, a 3-finding opener for Sec. VI.
- **Where in manuscript:** Abstract; Secs. III–VI
- **What the manuscript has now:** Dense; R3 quotes the '1.28×, 1.52× and 20–30%' sentence
- **Notes:** AE cited presentation as a reason for rejection.

### [ ] T63 — Prepare a point-by-point response letter and a change-tracked manuscript
- **Priority:** P1 · **TSUSC:** Core · **Type:** Writing · **Theme:** Reproducibility · **Status:** To do
- **Raised by:** R1
- **Plan / what you need:** Last: response letter mapping each row of 'Reviewer points' to a change; tracked-changes PDF.
- **Where in manuscript:** —
- **What the manuscript has now:** —
- **Notes:** Needed for any resubmission.
