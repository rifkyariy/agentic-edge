# Project: revise IoT-80117-2026 (CoPR on Gemma 4 / Jetson Orin Nano) for a new venue

IEEE IoT Journal rejected the paper on 13 Dec 2026. We are revising it, most likely for **IEEE Transactions on Sustainable Computing** with an energy-first story.

## Files in this folder

- `00_review_summary.md`: the decision, each reviewer's focus, consensus issues, and inconsistencies found in the manuscript. Read this first.
- `01_tasks.md`: all 75 tasks in working order (phase 1 → 4), each with its plan, reviewers, manuscript location and what the paper says now.
- `02_experiment_plan.md`: run matrix with estimated device hours and what is needed for each step.
- `03_reviewer_points.md`: every reviewer comment mapped to task IDs. Use it for the response letter (T63).
- `04_conflicts.md`: where reviewers disagree and the suggested resolution.
- `05_tsusc_plan.md`: the TSUSC storyline and the venue-specific tasks.
- `data/*.csv` and `data/*.json`: the same data in machine-readable form (`tasks.csv` is the source of truth for status).
- `source/`: decision letter and reviews (decoded), R5's PDF report, the submitted manuscript PDF.

## How to work

- Work in `order` order. Phase 1 needs no new data; phase 2 uses existing logs only; phase 3 needs the board; phase 4 waits for results.
- Phase 3c runs need frozen code: finish T65 (instrumentation) and T04 (LCP reuse) first.
- When a task is done, set its `status` to `Done` in `data/tasks.csv` and tick it in `01_tasks.md`.
- Never claim exactness beyond what was tested: "in all N tested replies, under greedy decoding, on this board and build".
- Keep "module power" (INA3221 VDD_IN), "board power" and "wall power" distinct.
- Label every predicted number as predicted (replay / Eq. 2), separately from measured numbers.
- Some suggestions in the plans are marked as guesses (e.g., why llama.cpp width 3 never drafted). Verify them before writing them into the paper.

## Title (T-SUSC, chosen 2026-12-14)

Same Answers, Less Energy: Byte-Identical Speculative Decoding and Prefix Reuse for Gemma 4 on a 15 W Edge GPU. Running head: Same Answers, Less Energy for Gemma 4 on a 15 W Edge GPU. Keep "Gemma 4" (author decision); avoid absolute words such as "never" or "exact" (R2, R3, R5).

## Key facts from the submitted paper

- Board: Jetson Orin Nano 8 GB, 15 W mode, GPU 612 MHz, CPU 1,497.6 MHz caps.
- Models: Gemma 4 E2B and E4B, same QAT UD-Q4_K_XL GGUF for all engines; greedy decoding; 2,048-token cap; 8,192 context.
- MMLU-Pro 5-shot CoT, 3 seeded subsets of 100 (n = 300).
- Decode tok/s, E2B: llama.cpp 23.00 / little-gemma 25.58 / CoPR 29.52. E4B: 11.62 / 15.05 / 17.67.
- J per generated token, E2B: 0.465 / 0.446 / 0.370. E4B: 0.965 / 0.838 / 0.676.
- CoPR switches: -ngram -reuse -block 3. Ring rows = W+768 = 1,280 (W = 512; corrected 2026-12-14 from the logged snapshot sizes, the IoT-J paper said W+16). Snapshot 39 MiB (E2B), 114 MiB (E4B).
- IoT-J paper: 2,100 byte-identical replies = 1,900 MMLU-Pro + 200 BFCL. T-SUSC draft (2026-12-14): headline count is 1,800 = CoPR, lookup-only and reuse-only x 300 questions x 2 models; the 100-reply E2B repeat (clock-pinning check) and the 224 width-sweep replies match too but are counted separately; BFCL is in the supplement.
- Repository: https://github.com/rifkyariy/agentic-edge

## T-SUSC author guidelines (read before any layout or length decision)

Source: https://www.computer.org/csdl/journal/su/write-for-us/15092 (read 2026-12-14). General Computer Society rules: the "Author Guidelines" page linked there; template via the IEEE Template Selector.

- **Regular paper: 10-12 double-column pages** before Mandatory Overlength Page Charges (MOPC). **Under 10 pages is not considered a regular paper.** Hard maximum 14 pages with MOPC (16 only with prior EiC approval).
- Page counts **include references and author biographies**. References **capped at 45**. Each author biography **at most 145 words**.
- Short paper: exactly 8 pages, references capped at 25, no biographies. Anything other than 8 pages is not considered.
- Page = two columns, at most 7.875 x 10.75 in, 9.5-pt type on 11.5-pt spacing; figures must stay readable.
- **Supplemental material goes in separate files**, never in the main PDF; no page limit on it.
- No surveys or reviews. A conference-paper extension needs at least 40 % new technical content and under 30 % verbatim similarity (CrossRef), and must include the conference paper plus a summary of differences. Not our case: the IoT-J version was rejected, never published.
- Hybrid journal: traditional submission or author-paid open access.

**Where the draft stands (2026-12-14, after phase 2):** `paper/T-SUSC/tsusc.tex` builds to 11 pages without biographies (2026-12-14, after adding the cumulative-energy figure); biographies at acceptance add about half a page, still under 12. Watch the 12-page MOPC line as phase 3 results are added; the supplement can take overflow. Phase 2/3 figures and tables (T68, T69, T73) are the intended growth, not padding. Keep references at 45 or fewer. Template (settled 2026-12-14): the authors supplied the IEEE Transactions LaTeX2e template (`bare_jrnl_new_sample4.tex`, IEEEtran v1.8b, `[lettersize,journal]`, not `compsoc`); `tsusc.tex` follows it. Biographies removed 2026-12-14 (author decision: added at acceptance); without them the draft is exactly 10 pages, the regular-paper minimum, so do not cut length before phase 3 results are added. The guideline counts biographies in the page limit, so adding three (<= 145 words each) at acceptance adds roughly half a page.

## IEEE CS Transactions art guide (figures), read 2026-12-14

Source: https://ieeecs-media.computer.org/assets/pdf/transactions_art_guide.pdf (2011). Most CS journals print in greyscale; colour online is free.
- Lines at least 1 pt; meaningful tones darker than 30 % grey; avoid bright, light or neon colours.
- Figure labels 8 pt Helvetica; no descriptions inside figures (they are moved to the caption), so explanations go in the body text and captions stay short (title + key).
- One-column figures at most 3.39 in (244 pt) wide; draw at final size, do not scale text down. Algorithms are one column. Vector PDF/EPS preferred; embed fonts.
The paper follows this: figbase TikZ style (8 pt sans, 1 pt lines), tintA = serA!55 (~31 % grey), every figure under 244 pt at full size.

## Where things live (2026-12-15)

The phase 3 run scripts moved to `benchmark/revision_runs/` (public, no review content). This revision pack and the T-SUSC draft are private: they live only on the local branch `copr-engine-private`; the public `copr-engine` carries the benchmark code only, and nothing under `paper/` differs from origin there.
