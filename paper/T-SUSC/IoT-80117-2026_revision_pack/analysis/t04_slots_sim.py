"""T04 sizing (predicted, no device): prefix-snapshot hit rate vs. number of slots K
when the 300 MMLU-Pro questions arrive in a seeded random order instead of lm-eval's
subject-grouped order. The shared prefix (system turn + 5 few-shot pairs) is per
subject, so a hit = the request's subject is in an LRU set of K slots.
Writes results/t04_slots_sim.csv. Stdlib only.
"""
import csv, gzip, json, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "benchmark"))
import paper_tables as pt

subj = []
for s in pt.SUBSETS:
    with gzip.open(os.path.join(pt.run_dir(pt.ROW["little-gemma"], "e2b", s), "samples.jsonl.gz"), "rt") as f:
        subj += [json.loads(l)["doc"]["category"] for l in f]
assert len(subj) == 300

def hits(order, k):
    lru, h = [], 0
    for x in order:
        if x in lru:
            h += 1; lru.remove(x)
        elif len(lru) == k:
            lru.pop(0)
        lru.append(x)
    return h

assert hits(["a", "a", "b", "a"], 1) == 1 and hits(["a", "b", "a"], 2) == 1
rows = []
grouped = sorted(subj)
for k in (1, 2, 4, 8, 14):
    sh = []
    for seed in range(20):
        o = subj[:]; random.Random(seed).shuffle(o); sh.append(hits(o, k))
    rows.append(dict(slots=k, grouped_hit_pct=round(100 * hits(grouped, k) / 300, 1),
                     shuffled_hit_pct_mean=round(100 * sum(sh) / len(sh) / 300, 1),
                     shuffled_hit_pct_min=round(100 * min(sh) / 300, 1)))
with open(os.path.join(HERE, "..", "results", "t04_slots_sim.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print("subjects:", len(set(subj)))
for r in rows: print(r)
