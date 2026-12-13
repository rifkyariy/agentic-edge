# T04 — Prefix reuse that does not depend on request order (proposal, not built)

Status: **awaiting author OK.** No code written. Experiment plan step 2. It answers R4 ("implement LCP or multi-slot rather than defer"), R1, R2, R3 and R5, and feeds T32 (shuffled runs) and the paper's Sec. IV-B.

## 0. What the source says (little-gemma `aee759d` + our patches)

Read 2026-12-14 from `src/cuda/model-cuda.cuh` and `include/model.h`.

- **Global-attention layers** keep one row per position (`seq = max_seq`). A row for position p is written only when position p is computed.
- **Sliding-window layers** are rings: position p lives in row `p % seq`, with `seq = sliding_window + g_prefill_max_b`. The spare rows exist so a batched prefill chunk can write all its rows before its queries run.
- **`g_prefill_max_b` is at least `PREFILL_B` = 128.** On an integrated GPU, the default wide text chunk raises it to **768**, unless `LG_WIDE_CHUNK` is set.
- **Confirmed 2026-12-14 from the archived logs: the ring is W + 768 = 1,280 rows, not W + 16.** The layer dimensions in the logs (W = 512; E2B 15 cache-owning layers, 3 global, 1 KV head; E4B 24 owning, 4 global, 2 KV heads; f16 rows) give exactly the logged snapshot sizes 39.0 / 114.0 MiB with a 768-row spare and 30.2 / 84.6 MiB with 16. The original text follows.
- **So on the Jetson the ring is probably W + 768 rows, not W + 16.** The paper's Fig. 2 (`p mod (W+16)`), its future-work sentence ("can rewind only 16 positions"), the revision pack and `CLAUDE.md` all say W + 16. **This must be checked on the board before anything is written into the paper** (§6, check 1). If it holds, Fig. 2 and that sentence are wrong.
- **`kvcache_save_prefix(n)`** copies the first `min(n, seq)` rows of every layer that owns a cache. For a ring that is its whole content at position n. **`kvcache_restore_prefix`** copies them back with `cudaMemcpyAsync`, so the T65 restore timer measures only the enqueue (§6, check 4).
- **There is one snapshot buffer set** (`px_k` / `px_v`), capped at `PX_ROWS` = 4096 positions.

## 1. The problem, quantified without the board

With one slot, reuse depends on the order requests arrive in. MMLU-Pro's shared prefix (system turn plus five few-shot pairs) differs per subject, because the system turn names the subject. `analysis/t04_slots_sim.py` replays the 300 questions' subjects through an LRU set of K slots, under 20 seeded shuffles. These are **predicted** hit rates, not measured:

| Slots K | Subject-grouped order | Shuffled, mean | Shuffled, worst of 20 |
|---|---|---|---|
| 1 | 95.3 % | 8.2 % | 4.0 % |
| 2 | 95.3 % | 16.0 % | 10.7 % |
| 4 | 95.3 % | 30.6 % | 26.7 % |
| 8 | 95.3 % | 59.3 % | 56.3 % |
| 14 | 95.3 % | 95.3 % | 95.3 % |

The grouped figure pools all 300 questions. The measured 85–86 % per 100-question run is lower because each run misses once per subject.

**What this implies:**
- **For MMLU-Pro, longest-common-prefix (LCP) matching alone gains almost nothing.** Two prompts from different subjects share only the words before the subject name in the system turn, a handful of tokens.
- **What helps MMLU-Pro under shuffling is more slots,** keyed by the exact prefix.
- **LCP helps prompts that share a header and then diverge,** like BFCL's roughly 131-token header before per-request tool schemas.

So T04 needs both mechanisms.

## 2. Design A: K exact-prefix slots (multi-slot)

Generalise the existing snapshot from one slot to K.

- **Storage:** an array of K slot records. Each holds:
  - the key, the exact token sequence up to the start of the final user turn, as now;
  - its length n;
  - an LRU stamp;
  - its own `px_k[L]` / `px_v[L]` device buffers, allocated once at start-up, as `ae.patch` already does for one slot.
- **On a request:** pick the slot whose key is a prefix of the prompt, preferring the longest. A hit restores it, exactly as now. A miss prefills up to the final user turn and saves into the least-recently-used slot. Prefixes under 64 tokens are still skipped.
- **Engine changes:**
  - `kvcache_save_prefix` / `kvcache_restore_prefix` gain a slot index;
  - `struct kvcache` holds K buffer sets instead of one;
  - `run.c` holds K keys instead of one `snap[]`.
  - Copies stay the existing device-to-device copies. **No kernel changes.**
- **Switch:** `-reuse-slots K`. The default K = 1 reproduces today's `-reuse` exactly, so the archived runs stay comparable.
- **Memory:** about K × 39 MiB (E2B) or K × 114 MiB (E4B), from the paper's measured single-snapshot sizes.
  - K = 14 costs ~546 MiB (E2B) and ~1.6 GiB (E4B). E4B with CoPR has only ~1.6 GiB free (T41), so **K = 14 does not fit on E4B**.
  - Proposal: K = 14 for E2B and K = 8 for E4B (~0.9 GiB, predicted 59 % hit rate when shuffled), with K chosen from free memory at start-up and reported.
  - The engine prints the real snapshot size, as now.

## 3. Design B: longest common prefix with ring checkpoints

For prompts that share a header and then diverge, reuse the live cache down to the longest common prefix l between the new prompt and the previous request's tokens.

- **Global layers:** rows 0..l−1 in the live cache are still correct, because they were computed from the same tokens. Nothing is copied: prefill restarts at position l.
- **Ring layers:** rows for positions l−W..l−1 are still in the ring only if the previous request wrote at most `seq − W − 1` positions past l (767 on the Jetson if §0 holds, else 15). A previous reply of up to 2,048 tokens usually exceeds that, so the ring alone isn't enough.
- **Ring checkpoints:** while prefilling a request, save the ring layers' rows at each turn boundary (each `<|turn>` token), plus the global row count. A checkpoint is ring layers only, `seq × kv_dim` per sliding layer, the same size whatever its position. Global rows are not copied.
- **On the next request:**
  1. Compute l.
  2. Find the latest checkpoint at position c ≤ l whose tokens match.
  3. Restore its ring rows, keep the live global rows below c, and prefill from c.
  4. If the ring still holds the window at l, skip the checkpoint and start from l.
- **Checkpoint count:** a cap of C per request, default 4 (the system turn and the first few-shot pairs), kept for the previous request only. Size is measured at start-up and reported.
- **Switch:** `-reuse-lcp`, combinable with `-reuse-slots`. On a slot hit the slot wins; LCP is the fallback on a miss.

## 4. Correctness, and how we test it

Exactness rests on condition (ii) of Sec. IV-C: prefilling a prompt in two spans must write the same rows as prefilling it at once. Design A splits only where today's `-reuse` already splits. **Design B splits at new places** (any checkpoint c, or l itself, mid-chunk), so it needs its own evidence:

1. **Unit, on the board:** for 20 prompts, prefill whole and dump every layer's rows (a T65-style debug dump). Then, separately, prefill to c, restore a checkpoint and prefill the rest, and dump again. Compare the rows byte for byte, per layer.
2. **End to end, with `ae_gate.py`:**
   - 28 MMLU-Pro s1 questions in the original order;
   - the same 28 shuffled with `bench_prompts.py --shuffle-seed`;
   - 50 BFCL prompts.

   All replies must be byte-identical to little-gemma without reuse.
3. **Stress:** prompts near the 8,192-token context limit, and replies long enough to wrap the ring more than once (T08).

**Risk:** if condition (ii) fails at arbitrary split points, for example because a chunk boundary changes the reduction order, Design B would be restricted to the split points chunk alignment allows. That is the first thing check 1 tells us.

## 5. What it buys, and what it does not

- **Shuffled MMLU-Pro (T32):** prefill work and energy per question, measured, with K slots against one slot against llama.cpp's longest-common-prefix reuse. Predicted hit rates are in §1.
- **BFCL:** today reuse fires 0 times. Design B should reuse the shared ~131-token header, a few percent of a 599-token prompt, so a small gain. The paper should say so plainly.
- **Not addressed:** prefix reuse across users with different system prompts, and saving snapshots across restarts. These stay limitations, alongside the isolation paragraph from T42.

## 6. Checks on the board before building (~0.5 h, before plan step 2's 2 h)

1. **Ring size:** have the engine print `kv->seq[L]` for one sliding layer and one global layer. This settles W + 16 against W + 768.
2. **`LG_WIDE_CHUNK`:** is it set in the archived runs' environment? `command.log` and `meta.json` may show it.
3. **Snapshot size per layer type,** to size slots and checkpoints from real numbers instead of the paper's totals.
4. **Synchronized restore timing:** time a restore with a stream synchronize, to get the real number for T43.

## 7. Decisions for the authors

1. **Build both A and B, or A only?** A is small and fixes shuffled MMLU-Pro. B is the algorithmic content R4 asked for, but its gain on our workloads is predicted to be small.
2. **Slot count:** accept K = 14 for E2B and K = 8 for E4B, set from measured free memory?
3. **Paper correction:** if §6 check 1 confirms W + 768, Fig. 2 and the future-work sentence change now. Should I wait for that check before touching the paper?
4. **Patch layout:** T04 would go in its own `reuse.patch` after `instr.patch`, with `-reuse` alone unchanged. Same rule as T65?
