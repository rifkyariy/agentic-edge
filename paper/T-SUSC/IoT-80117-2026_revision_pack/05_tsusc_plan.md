# Plan for IEEE Transactions on Sustainable Computing (TSUSC)

TSUSC requires contributions to address sustainability problems in computing. In the current paper, energy is a side result. The new storyline puts energy first.

## Storyline: accuracy-preserving energy savings for edge LLM inference

1. **Problem.** The usual ways to cut edge LLM energy (a smaller model, coarser quantization, shorter reasoning) change the answers. Every change then means re-running accuracy evaluations on every model and device, and that re-testing costs energy too.
2. **Insight.** On a 15 W board, decoding dominates the energy. Chain-of-thought replies copy so much of their own context that many tokens can be produced per pass over the weights with the output unchanged.
3. **Method.** CoPR, plus Eq. 2 extended into an energy predictor that works from logged replies.
4. **Evidence.** Wall- or board-measured energy per request; an energy–accuracy trade-off chart against accuracy-trading alternatives; the energy-optimal width per power mode.
5. **Deployment value.** A duty-cycle model, gCO2e per 1,000 requests, and battery life for an off-grid node.

Example title: *Energy Savings Without Accuracy Trade-offs: Byte-Identical Speculative Decoding and Prefix Reuse for LLMs on a 15 W Edge GPU*

## New tasks (T66–T75)

| ID | Task | Phase |
|---|---|---|
| T66 | Reframe title, abstract, intro and contributions around energy | Write now (do first) |
| T67 | Related work on energy-efficient and sustainable LLM inference | Write now |
| T68 | Energy predictor: E_CoPR / E_base = (P_CoPR / P_base) / S; validate vs measured J/token | Existing logs |
| T69 | Idle vs active energy split and duty-cycle model (node energy per day vs requests per day) | Existing logs |
| T70 | Energy avoided by not re-validating accuracy | Existing logs |
| T72 | Power mode (7/15/25 W) × verify width energy sweep | Experiment |
| T73 | Energy–accuracy trade-off chart vs smaller model, other quantizations, capped/no CoT | Experiment |
| T71 | Carbon per 1,000 requests with a stated grid emission factor and sensitivity range | After results |
| T74 | Off-grid battery / solar node case study | After results |
| T75 | Local vs offload energy paragraph (literature estimate, clearly labelled) | After results |

## What changes in the existing plan

- **Core for TSUSC:** the external meter (T21) becomes essential. Module-only energy won't be accepted as the headline number. Keep the meter logging through all final runs (Experiment plan step 24). Also Core: per-request energy (T22), sustained runs (T23), and module/board/wall terminology (T56).
- **Lower for TSUSC:** the IoT agent workload (T30; you still need one realistic workload, but it doesn't have to be IoT-specific), concurrency (T34), latency percentiles (T33), the Pi/iPhone material (T39, T40), and R4's suggested citations (T64).
- **Must-haves:** T69, T70 and T73 are what make this a sustainability paper rather than a renamed speedup paper.

The `tsusc` field in `data/tasks.csv` marks every task Core, Keep or Lower.
