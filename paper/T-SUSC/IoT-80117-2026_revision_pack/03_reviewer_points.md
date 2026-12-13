# Reviewer points → tasks

Use this for the response letter (T63). Full original text is in `source/`.


## AE

| # | Point and requested action | Section | Tasks | Check against manuscript |
|---|---|---|---|---|
| 1 | Reject: substantial concerns on technical contribution, methodological rigor and presentation that 'cannot be adequately addressed through revision' | — | T01, T14, T49 | Strongest wording of all six; harsher than any reviewer |

## R1

| # | Point and requested action | Section | Tasks | Check against manuscript |
|---|---|---|---|---|
| 1 | Reply counts disagree (1,900 in text, 2,100 in contributions, 224 excluded); use one count | Abstract; I; VI-A | T13 | 2,100 = 1,900 MMLU-Pro + 200 BFCL; never stated. Table V caption adds a third figure (1,800) |
| 2 | Clarify whether the 300 questions are counted once per model | VI-A | T13 | They are counted per model (300 E2B + 300 E4B) |
| 3 | Give paired McNemar for E4B too | VI-A | T15 | Only E2B p-value given |
| 4 | Report variance/CIs for speed and energy ratios and number of repeats | V | T14 | One run per subset; one 100-reply repeat |
| 5 | State how thermal state and warm-up were controlled | V | T20 | Not stated |
| 6 | Qualify 'without changing one byte of its answers' | X | T09 | Exactness for tool calls rests on 200 E2B prompts only |
| 7 | Phrase 'runtime-agnostic' generalization as expectation | IX | T38 | Stated as fact |
| 8 | Add a sentence or two on which edge deployments have shared prefixes and copy-heavy replies | I | T36 | Missing |
| 9 | Explain how llama.cpp n-gram settings were chosen; was it tuned as carefully as CoPR's width? | VI-C; IX | T25 | Three settings on one subset |
| 10 | Add a quantitative note on trained draft-head memory cost | IX | T26, T41 | Exclusion justified only qualitatively |
| 11 | Clarify 1.28×/1.52× use identical weights and quantization | VI-B | T29 | True per Table II; just not said there |
| 12 | Snapshot rule fails on per-request tool schemas: small LCP experiment or clearly future work | IV-B; VII; IX | T04 |  |
| 13 | Define KV, B, E2B/E4B, VDD_IN on first use | Throughout | T50 |  |
| 14 | Label and cite Tables III, V, VI, VII where their numbers appear | Throughout | T51 |  |
| 15 | Provide change-tracked version and response letter | — | T63 | Reads as if R1 expected a revision |
| 16 | Conclusion's last sentence looks truncated | X | T57 | Not truncated in the PDF: it continues on the next page |

## R2

| # | Point and requested action | Section | Tasks | Check against manuscript |
|---|---|---|---|---|
| 1 | Title implies unconditional exactness; qualify | Title | T10 |  |
| 2 | Abstract does not separate contribution from known speculative decoding / prefix caching | Abstract | T01, T02 |  |
| 3 | Keywords: add CoPR, exact-output inference, context-based speculative decoding | Index Terms | T52 |  |
| 4 | Show why identical outputs preserve application behaviour; state assumptions | I | T11 |  |
| 5 | Novelty is integration; separate own implementation from PLD, verification, prefix caching | I | T01 |  |
| 6 | Add comparative table: overhead, memory, output preservation, edge applicability | II | T03 |  |
| 7 | Show existing methods cannot match with suitable configuration | II | T03, T25, T27 |  |
| 8 | Profiling relies on MMLU-Pro; extend to other lengths, contexts, repetition levels | III | T30, T31 | Table VII/VIII partly cover this by replay |
| 9 | Quantify replay-vs-live prediction error across workloads and runtime conditions | III | T46 | BFCL: 0.748 vs 0.749 already |
| 10 | Identify newly developed components and their responsibilities | IV | T01, T53 |  |
| 11 | Byte identity relies on unproven numerical equivalence; add logit, token-selection, FP tests | IV | T06, T07 |  |
| 12 | Single snapshot depends on order; test randomized/interleaved; hit rate, memory, latency | IV | T32, T04 |  |
| 13 | One board, one power mode, one model family; expand hardware, power modes, architectures | V | T24, T38 |  |
| 14 | One run per subset; repeat and report CIs for latency, throughput, energy | V | T14 |  |
| 15 | Pinned vs unpinned clocks mixed; standardize | V | T19 |  |
| 16 | E4B subset with 5 repeated prompts; remove or correct | V | T17 |  |
| 17 | 2,100 identical replies do not prove universal exactness; test more prompts, context lengths, numerical boundary cases, hardware | VI | T09, T08, T06 |  |
| 18 | llama.cpp n-gram configs not optimized; tune for fairness | VI-C | T25 |  |
| 19 | Validate on-module energy sensor with an external meter; quantify uncertainty | VI | T21 |  |
| 20 | Repeat full ablation under identical clocks | VI-D | T19 |  |
| 21 | Reconcile baseline, ablation, repeat, BFCL, width-sweep counts | VI; Table V | T13 |  |
| 22 | Run IFEval live: latency, energy, identity | VII | T31 |  |
| 23 | Investigate flexible cache matching for agentic workflows | VII | T04 |  |
| 24 | Table IX mixes engines, quantizations, thermal states; no device-superiority claims | VIII | T40 |  |
| 25 | Pi speedup is projected; validate or stress hypothetical status | VIII | T39 | Paper already calls it a prediction |
| 26 | Evaluate CoPR in one representative IoT application | IX | T30 |  |
| 27 | Address concurrent inference, cache contention, workload variability | IX | T34 |  |
| 28 | Conclusion: separate demonstrated findings from expected generalization | X | T37, T38 |  |
| 29 | Concrete future work: heterogeneous devices, dynamic prefix caching, non-greedy | X | T55, T12 |  |
| 30 | Add a fuller system architecture / data-flow diagram | Figs. 1–2 | T54 |  |
| 31 | Annotate non-equivalent configurations in tables; add uncertainty estimates | Tables I–IX | T40, T14 |  |
| 32 | State Eq. 1–2 assumptions (lookup overhead, prefill variation); validate on more workloads | Eq. 1–2 | T44, T46 |  |
| 33 | Add pseudocode for the whole CoPR workflow | — | T53 |  |
| 34 | Too many preprints/repos; add peer-reviewed work | Refs | T61 |  |
| 35 | Give commits / release IDs for version-sensitive software | Refs | T59 |  |
| 36 | Strengthen novelty vs refs [9], [10], [16], [17] | II | T03 |  |
| 37 | Supplementary ZIP not accessible; provide configs, revisions, dependencies, raw records | Appendix | T60, T59 |  |
| 38 | Show gains are stable under sustained operation (thermal, memory, variability) | — | T23 |  |

## R3

| # | Point and requested action | Section | Tasks | Check against manuscript |
|---|---|---|---|---|
| 1 | Contribution over little-gemma is ~15% and small; say what is new beyond enabling prompt lookup; foreground byte-identity standard and Eq. 2; test prediction live on a second device/engine | I; II; IV | T01, T02, T46, T38 | Positive overall: 'careful and honest' |
| 2 | Missing baseline: Gemma 4 trained draft heads (speed, energy, memory, byte identity) | IX | T26 |  |
| 3 | Workload favours the method; add a real edge-agent workload (sensor tool calls, device control, kiosk/robot dialogue); say in abstract/conclusion that 1.15–1.17× is for long CoT | VII; Abstract; X | T30, T37 |  |
| 4 | Prefix reuse depends on lm-eval order; implement LCP or report shuffled order | IV-B | T04, T32 |  |
| 5 | Rerun pinned-clock configs unpinned so energy is complete in Table V | V; Table V | T19 |  |
| 6 | Check condition (i) directly with logits or top-1 margins; relate to batch-invariant kernels / nondeterminism discussion | IV-C | T06, T61 |  |
| 7 | Paper is very dense; shorter sentences, numbers into tables, results summary paragraph; title overstates | Abstract; III–VI; Title | T49, T10 | Contradicts R5's 'well organized and readable' |
| 8 | Minor: shorten/move Table IX; held-out width selection; comment on concurrent requests; commit hash for little-gemma in paper | VIII; VI-F; IX; Refs | T40, T18, T34, T59 |  |

## R4

| # | Point and requested action | Section | Tasks | Check against manuscript |
|---|---|---|---|---|
| 1 | Report TTFT, P95/P99 latency and per-token jitter; analyse stochastic multi-request arrivals (cites an IoT-edge-cloud latency paper) | V | T33, T34, T64 |  |
| 2 | Gap between IoT motivation and latency (24.1 s, 41.6 s per question; 1.13 s per tool call); board idle otherwise; discuss local vs offload using Eq. 2 (cites an offloading paper) | IX | T34, T35, T64 |  |
| 3 | Novelty narrow; prefix reuse fires 0 times on BFCL; hit rate depends on grouping; implement LCP or multi-slot cache rather than defer | II; IV; VII | T01, T04, T32 | Strongest push for implementation |
| 4 | Baselines incomplete: host prompt cache disabled; width-3 never drafted; pinned clocks leave energy blank; no draft heads, SuffixDecoding or lookahead; width from overlapping 28-Q sweep, B=3 beats B=2 by <1% | V; VI-C; VI-F | T25, T19, T26, T27, T18 | R4 says width 3 failed 'due to setup issues'; paper does not say why |
| 5 | Gains beyond MCQ CoT weak: BFCL 6%, IFEval replay ~2%; greedy only; run IFEval live, add telemetry/JSON workload, test non-greedy sampling | VII | T31, T30, T12 |  |
| 6 | 1 Hz sampling too coarse for 1.13 s requests; no SD/CI; frame llama.cpp 'lost exactness' carefully; no logit-level check across kernels or power modes | V; VI | T22, T14, T28, T06, T24 | Treats FP reduction order as the established cause |

## R5

| # | Point and requested action | Section | Tasks | Check against manuscript |
|---|---|---|---|---|
| 1 | Exactness: compare token IDs; EOS, special tokens, limits; explain KV rollback of rejected drafts; test partial/full rejection, ring wraparound, near-tie logits. PDF adds: first-divergence diagnostics, purpose of the +16 ring rows, qualify revalidation claim | IV-C; Fig. 2; IX | T05, T06, T08, T09, T11 | R5's PDF report expands these 8 comments item by item |
| 2 | 2,100 comparisons are not independent; break down unique prompts, per-config counts, repeats, mismatch counts; held-out width selection; repeated runs, randomized order, CIs; McNemar is not equivalence | V; VI-F | T13, T18, T14, T16 |  |
| 3 | Baselines: explain/fix width-3 llama.cpp; separate verified from hypothesised divergence cause; give versions, configs, context, quant, clocks, cache settings; separate CoPR gain from little-gemma's own lead. PDF adds: other n-gram modes, draft-head comparison or discussion | VI-C; Table IV | T25, T28, T26, T59 |  |
| 4 | Energy: bias may not cancel; external meter; module vs board vs system; uncertainty; sync of sampler; is 1 Hz enough; thermal/frequency; same clocks; energy per request. PDF adds: idle subtraction, clean E4B rerun | V | T21, T22, T19, T20, T17, T56 |  |
| 5 | Eq. 2: validate independently of width-selection data; c vs context length; partial acceptance; rollback, lookup, sync, launch overhead; EOS/truncation; replay = live rules; sensitivity; decode vs end-to-end. PDF adds: break-even a > c−1; 'before device time' wording | III; VI-F/G | T44, T45, T46, T47, T48 |  |
| 6 | Prefix reuse realism: randomized order, prefix lengths, cold/warm, arrivals, multiple agents, eviction, memory; when it helps. PDF adds: save/restore latency, TTFT, tail latency, replacement policy, invalidation, KV isolation | IV-B; VII | T32, T43, T33, T42, T04 |  |
| 7 | Generalization: one platform, two models; label measured vs predicted; longer contexts, free-form, multi-turn, concurrency, sustained thermal, peak memory, TTFT/tail; IoT demo. PDF: if no more hardware, restrict claims | VII–IX | T30, T31, T56, T34, T23, T41, T40, T38 |  |
| 8 | Novelty and reproducibility: consolidated existing-vs-new table; commits, checksums, seeds, commands, raw data, scripts. PDF: one audit table of reply counts; which binary is the reference | II; IV; Appendix | T01, T59, T60, T13, T62 |  |
| 9 | Minor 1–10: qualify title/abstract; 2,100 vs 500 prompts; module/board/system terms; variable table; EOS/caps in model; E4B re-sends; uncertainty intervals; no equivalence from non-significance; label replay predictions; limitations subsection | Various | T09, T10, T13, T56, T58, T44, T17, T14, T16, T55 |  |
| 10 | PDF scores: technical 3.5, originality 3.0, IoT significance 4.0, clarity 4.0, feasibility 3.5 (mean 3.6/5) → Major Revision | — | — | Recommendation disagrees with the AE's reject |
