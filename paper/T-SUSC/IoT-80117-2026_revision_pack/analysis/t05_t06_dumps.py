"""T05 (token-level identity) and T06 (logit-level identity) from the T65 -dump -top2 runs.

Inputs: two dump folders of req-<n>.jsonl (instr.patch format), one run of little-gemma with
every switch off ("base") and one of CoPR ("full"), same questions in the same order.

    python3 analysis/t05_t06_dumps.py data/raw/07-20261215/top2-base data/raw/07-20261215/top2-full

T05: per request, token-ID sequences equal?, first divergence, how the reply ended (eot / eos /
2,048-token cap), length. T06: at every position both runs predicted, is the top-1 token equal
and is its logit bit-identical (same printed %.9g value)? And the top-1 minus top-2 margin, to
show how close any position came to flipping.

Which logit rows are comparable: a plain step's single row predicts the token after its
position. A verify pass at position p over B rows: row j predicts the token after p+j, but only
rows whose inputs were all accepted are valid, i.e. j < (next pass position - p); rows after a
rejected draft saw the wrong context and are skipped.

Writes results/t05_t06_summary.csv (one row per request) and results/t05_t06_macros.tex.
"""
import csv
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "results")
EOT_IDS = None   # token ids are not named in the dump; ends are inferred from the last token's id per run


def read(path):
    """-> prompt_n, [token ids], {position: (i1, l1, i2, l2)} of valid prediction rows."""
    recs = [json.loads(l) for l in open(path)]
    prompt_n = next(r["prompt_n"] for r in recs if r["k"] == "req")
    toks = [r["id"] for r in recs if r["k"] == "tok"]
    marks = [(i, r) for i, r in enumerate(recs) if r["k"] in ("step", "verify")]
    rows = {}
    for m, (i, r) in enumerate(marks):
        logits = []
        for x in recs[i + 1:]:
            if x["k"] == "logit":
                logits.append(x)
            elif x["k"] in ("step", "verify", "end"):
                break
        if r["k"] == "step":
            valid = 1
        else:   # rows 0..adv-1 are valid; adv = how far the next pass starts beyond this one
            nxt = marks[m + 1][1]["pos"] if m + 1 < len(marks) else r["pos"] + len(logits)
            valid = max(0, min(len(logits), nxt - r["pos"]))
        for j, x in enumerate(logits[:valid]):
            rows[r["pos"] + j] = (x["i1"], x["l1"], x["i2"], x["l2"])
    return prompt_n, toks, rows


def main(base_dir, full_dir):
    files = sorted(glob.glob(os.path.join(base_dir, "req-*.jsonl")), key=lambda p: int(p.split("-")[-1].split(".")[0]))
    assert files, base_dir
    per = []
    pos_total = pos_top1 = pos_bit = pos_both = 0
    max_dl1, min_margin, flips_near = 0.0, None, 0
    for fb in files:
        ff = os.path.join(full_dir, os.path.basename(fb))
        pb, tb, rb = read(fb)
        pf, tf, rf = read(ff)
        assert pb == pf, ("prompt length differs, requests out of order", fb, pb, pf)
        first_div = next((k for k, (a, b) in enumerate(zip(tb, tf)) if a != b),
                         None if len(tb) == len(tf) else min(len(tb), len(tf)))
        common = sorted(set(rb) & set(rf))
        t1 = sum(1 for p in common if rb[p][0] == rf[p][0])
        bit = sum(1 for p in common if rb[p][0] == rf[p][0] and rb[p][1] == rf[p][1])
        both = sum(1 for p in common if rb[p] == rf[p])   # top-1 and top-2: ids and logits
        for p in common:
            max_dl1 = max(max_dl1, abs(rb[p][1] - rf[p][1]))
            mg = rb[p][1] - rb[p][3]
            min_margin = mg if min_margin is None else min(min_margin, mg)
            flips_near += mg < 0.05
        pos_total += len(common); pos_top1 += t1; pos_bit += bit; pos_both += both
        per.append(dict(request=os.path.basename(fb), prompt_tokens=pb, reply_tokens_base=len(tb),
                        reply_tokens_copr=len(tf), tokens_identical=tb == tf,
                        first_divergence=first_div if first_div is not None else "",
                        last_token=tb[-1] if tb else "", capped=len(tb) >= 2048,
                        positions_compared=len(common), top1_equal=t1, logit_bitidentical=bit))
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "t05_t06_summary.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(per[0])); w.writeheader(); w.writerows(per)
    n = len(per)
    ident = sum(r["tokens_identical"] for r in per)
    ends = {}
    for r in per:
        ends[r["last_token"]] = ends.get(r["last_token"], 0) + 1
    mac = ["\\newcommand{\\TkReq}{%d}" % n, "\\newcommand{\\TkIdent}{%d}" % ident,
           "\\newcommand{\\TkPos}{%s}" % format(pos_total, ",").replace(",", "{,}"),
           "\\newcommand{\\TkTopOne}{%s}" % format(pos_top1, ",").replace(",", "{,}"),
           "\\newcommand{\\TkBit}{%s}" % format(pos_bit, ",").replace(",", "{,}"),
           "\\newcommand{\\TkBoth}{%s}" % format(pos_both, ",").replace(",", "{,}"),
           "\\newcommand{\\TkNear}{%d}" % flips_near,
           "\\newcommand{\\TkMaxDl}{%.3g}" % max_dl1,
           "\\newcommand{\\TkMinMargin}{%.3g}" % (min_margin or 0),
           "\\newcommand{\\TkCapped}{%d}" % sum(r["capped"] for r in per)]
    with open(os.path.join(OUT, "t05_t06_macros.tex"), "w") as f:
        f.write("% generated by analysis/t05_t06_dumps.py -- do not edit\n" + "\n".join(mac) + "\n")
    print("requests %d, token sequences identical %d/%d" % (n, ident, n))
    print("divergent requests:", [r["request"] for r in per if not r["tokens_identical"]])
    print("positions compared %d, top-1 equal %d, top-1 logit bit-identical %d, top-1 and top-2 (ids and logits) identical %d"
          % (pos_total, pos_top1, pos_bit, pos_both))
    print("max |logit diff| %.6g, smallest top-1/top-2 margin %.6g, positions with margin < 0.05: %d"
          % (max_dl1, min_margin or 0, flips_near))
    print("replies capped at 2,048 tokens: %d; last-token ids: %s" % (sum(r["capped"] for r in per), ends))


if __name__ == "__main__":
    main(*sys.argv[1:3])
