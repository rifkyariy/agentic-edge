# Where reviewers disagree

## C1 — Final decision
- **One side:** AE: reject; problems 'cannot be adequately addressed through revision'
- **Other side:** R5 (PDF): Major Revision, 3.6/5. R3: 'could become a solid contribution' with 4 additions. R4: lists fixes 'necessary before' publication. R2: concerns 'should be addressed'. No reviewer text in the email says reject outright
- **Suggested resolution:** Treat the reviews as a revision roadmap for the next venue; if returning to IoT-J it would be a new submission, so ask the AE first
- **Tasks:** —

## C2 — Clarity of writing
- **One side:** R5: 'generally well organized and readable'; R5 PDF clarity 4.0/5, 'clear presentation'
- **Other side:** R3: 'very dense', hard to follow; AE lists presentation as a reason to reject
- **Suggested resolution:** Side with R3 and the AE: the editor weighed it
- **Tasks:** T49

## C3 — Longest-common-prefix reuse
- **One side:** R1: small experiment OR state as future work
- **Other side:** R4: implement it 'rather than deferring it'; R3: implement OR at least shuffled order; R2, R5: evaluate flexible matching
- **Suggested resolution:** Implement it: one experiment satisfies all five
- **Tasks:** T04, T32

## C4 — Trained draft-head baseline
- **One side:** R1: exclusion is justified; just add the memory cost
- **Other side:** R3, R4: measure it as a baseline (speed, energy, memory, identity); R5 PDF: comparison or discussion
- **Suggested resolution:** Measure it; the memory figure then answers R1
- **Tasks:** T26, T41

## C5 — Generalization: more hardware or narrower claims
- **One side:** R1: phrase as expectations; R5 PDF: if more hardware is unavailable, restrict claims to the tested Jetson
- **Other side:** R2: expand hardware, power modes and model architectures; R4: test 25 W mode; R3: test prediction live on a second device
- **Suggested resolution:** Narrow the wording everywhere and add the cheap extra point (25 W mode on the same board)
- **Tasks:** T38, T24, T09

## C6 — Non-greedy decoding
- **One side:** R2: list as future work
- **Other side:** R4: quantify acceptance and energy under sampling
- **Suggested resolution:** Replay acceptance under sampling (no device time) and keep live runs as future work
- **Tasks:** T12

## C7 — Table IX (other devices)
- **One side:** R3: shorten or move to supplementary
- **Other side:** R2, R5: keep but annotate non-equivalent configs; R4 uses it as evidence (iPhone throttling)
- **Suggested resolution:** Move details to supplementary, keep one annotated sentence in the text
- **Tasks:** T40

## C8 — Cause of llama.cpp divergence
- **One side:** R4: states the difference stems from FP reduction order
- **Other side:** R5: plausible but not isolated; separate verified from hypothesised
- **Suggested resolution:** Run the first-divergence/logit check, or call it a hypothesis
- **Tasks:** T28

## C9 — How to raise the contribution
- **One side:** R3: foreground the byte-identity standard and Eq. 2 predictor
- **Other side:** R2, R4: add more algorithmic substance (flexible caching, stronger baselines)
- **Suggested resolution:** Compatible: reframe contributions AND add LCP reuse
- **Tasks:** T02, T04

## C10 — Energy methodology
- **One side:** R3 praises it ('energy sensor limitations discussed openly')
- **Other side:** R2, R4, R5: external meter, finer sampling, uncertainty
- **Suggested resolution:** Not truly opposed; add the validation
- **Tasks:** T21, T22

## C11 — Reviewer factual slips
- **One side:** R1: conclusion 'appears truncated'
- **Other side:** Manuscript: the sentence continues on the next page. R4: width-3 'never triggered due to setup issues' — the paper gives no cause
- **Suggested resolution:** Answer politely in the response letter; fix the real gap (why width 3 never drafted)
- **Tasks:** T57, T25
