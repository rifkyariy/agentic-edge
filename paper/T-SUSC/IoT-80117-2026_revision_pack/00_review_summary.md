# IoT-80117-2026 — decision and review summary

**Paper:** *Never Compute Twice: Exact-Output Speedups for Gemma 4 on an IoT Edge GPU*
**Authors:** Rifky Ari Yunanto, Jenq-Shiou Leu, Setya Widyawan Prakosa (NTUST)
**Journal:** IEEE Internet of Things Journal. **Decision date:** 13 Dec 2026.
**Decision:** **Reject.** This is not "reject and resubmit" or "major revision". The EiC (Dr. Bo Li) writes that the paper "has merit" and suggests submitting it to another journal.
**AE (Dr. Gautam Srivastava):** gives three reasons: technical contribution, methodological rigor and presentation. He says these "cannot be adequately addressed through revision". Questions about the reviews go to him (srivastavag@brandonu.ca).

The attached PDF review is **Reviewer 5's full report**: its 8 items and 5 questions match R5's email comments one for one. It rates the paper 3.6/5 and recommends **Major Revision**.

Original texts are in `source/`.

## Each reviewer in one paragraph

- **R1:** mostly tidying up, with no new experiments demanded. Make the reply counts consistent, report McNemar for E4B, add variance figures and describe warm-up, qualify the exactness and generalization wording, explain how the llama.cpp settings were chosen, give the draft-head memory cost, define abbreviations, provide a change-tracked version.
- **R2:** the longest list (38 points), section by section: novelty, a related-work comparison table, numerical tests, shuffled request order, more hardware and power modes, repeated runs, live IFEval, pseudocode, keywords, an architecture diagram, more peer-reviewed references, commit IDs.
- **R3:** the most positive ("careful and honest"), but calls the contribution small (about 15% over little-gemma). Would see a solid paper with four fixes: a draft-head baseline, a realistic IoT workload, prefix reuse that doesn't depend on request order, and rerunning the pinned-clock runs unpinned. Finds the writing too dense. Suggests foregrounding the byte-identity standard and the Eq. 2 predictor.
- **R4:** the most IoT-systems-minded. Wants TTFT and P95/P99 latency, stochastic arrivals, an offloading discussion, longest-common-prefix (LCP) reuse implemented rather than called future work, stronger baselines (draft heads, SuffixDecoding), faster than 1 Hz power sampling, non-greedy decoding. Suggests citing two specific IoT-edge-cloud papers.
- **R5 (email + PDF):** correctness of the exactness claim (token IDs, cache rollback, ring-buffer wraparound), Eq. 2 assumptions, checking the power sensor against an external meter, one table reconciling all reply counts, held-out width selection, reproducibility details.

## Issues several reviewers agree on

| Issue | Raised by | Task |
|---|---|---|
| Separate what little-gemma already had from what CoPR adds | AE, R2, R3, R4, R5 | T01 |
| LCP prefix reuse, or results with shuffled request order | R1, R2, R3, R4, R5 | T04, T32 |
| A realistic IoT / agent workload | AE, R2, R3, R4, R5 | T30 |
| Narrow the generalization claims or test more hardware | R1, R2, R3, R4, R5 | T38 |
| Repeated runs with confidence intervals | R1, R2, R4, R5 | T14 |
| Rerun the pinned-clock configurations unpinned | R2, R3, R4, R5 | T19 |
| Fix and tune the llama.cpp n-gram baseline | R1, R2, R4, R5 | T25 |
| Trained draft-head baseline | R1, R3, R4, R5 | T26 |
| Compare logits, not just output bytes | R2, R3, R4, R5 | T06 |
| Soften "exact" in the title, abstract and conclusion | R1, R2, R3, R5 | T09, T10 |
| Reconcile reply counts (2,100 / 1,900 / 224) | R1, R2, R5 | T13 |
| Choose the width on held-out questions | R3, R4, R5 | T18 |
| Live IFEval instead of replay only | R2, R4, R5 | T31 |

## Where they contradict each other

See `04_conflicts.md`. The main ones:
- the AE rejected, but every reviewer text reads like a revision request;
- R5 calls the writing clear, R3 calls it too dense, and the AE sided with R3;
- R1 accepts LCP reuse as future work, R4 says implement it;
- R1 accepts leaving draft heads out, R3 and R4 want them measured;
- R2 wants more hardware, R1 and R5 accept narrower claims instead.

## Things found checking the reviews against the manuscript

- 2,100 = 1,900 MMLU-Pro replies + 200 BFCL replies, but the paper never says so. The Table V caption adds a third number (1,800).
- R1 is wrong that the conclusion is truncated: "Measure where…" continues on the next page.
- Sec. I says the width is chosen "before any device time", but Sec. VI-G needs a one-minute verify-cost measurement.
- Sec. III describes the replay as a 3-gram lookup, but the live drafter falls back to 2-grams (Sec. IV-A).
- Sec. VI-B says "board power" for a measurement taken on the module rail.
- Fig. 2's ring has W+16 rows, so a snapshot can only rewind 16 positions. **Corrected 2026-12-14:** the ring is W+768 = 1,280 rows (see CHANGELOG), so it can rewind at most 767 positions; the conclusion below still holds because replies are longer. Reusing a shorter shared prefix (LCP) therefore needs ring checkpoints at turn boundaries or several snapshot slots. This is real new technical content for T04.

## Venue

The plan is to retarget to **IEEE Transactions on Sustainable Computing** with an energy-first story; see `05_tsusc_plan.md`. Other options considered: IEEE Embedded Systems Letters (4 pages, extra pages charged, 8-page hard limit, fast first decision), ACM TECS, Journal of Systems Architecture, ACM Transactions on IoT.
