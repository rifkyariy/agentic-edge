#!/usr/bin/env python3
"""Rebuild the exact MMLU-Pro chat requests lm-eval sent, from a finished run's
samples, as a bench_prompts.py prompt file (T04/T32: shuffled-order runs).

    ./mmlupro_prompts.py RUN_DIR/samples.jsonl.gz > prompts_mmlupro_s1.jsonl
    ./mmlupro_prompts.py --compare REF_DIR/samples.jsonl.gz OUT_DIR/samples_mmlupro_s1.jsonl

lm-eval records every request's messages, stop strings and token budget in its
samples, so the replay sends byte-identical messages; the engine side renders
them through the same shim. --compare checks replies byte for byte against the
reference run, keyed by (category, question_id), whatever order they were sent
in, and exits non-zero on any difference. Stdlib only.
"""
import glob
import gzip
import json
import os
import sys


def opener(path):
    return gzip.open(path, "rt") if path.endswith(".gz") else open(path)


def lines(path):
    """Sample lines from a file, or from a run folder: lm-eval on the board
    writes one samples_<task>_*.jsonl per subject under <model>/, the collected
    copy in findings/ is one samples.jsonl.gz."""
    if os.path.isdir(path):
        files = sorted(glob.glob(os.path.join(path, "*", "samples_*.jsonl")) +
                       glob.glob(os.path.join(path, "samples_*.jsonl")) +
                       glob.glob(os.path.join(path, "samples*.jsonl.gz")))
        if not files:
            raise SystemExit("no lm-eval samples under %s" % path)
    else:
        files = [path]
    for f in files:
        yield from opener(f)


def prompts(samples_path):
    for line in lines(samples_path):
        s = json.loads(line)
        a = s["arguments"]["gen_args_0"]
        yield {"messages": json.loads(a["arg_0"][0]), "max_tokens": a["arg_1"]["max_gen_toks"],
               "stop": a["arg_1"]["until"], "category": s["doc"]["category"],
               "id": s["doc"]["question_id"]}


def replies(path):
    out = {}
    for line in lines(path):
        s = json.loads(line)
        out[(s["doc"]["category"], s["doc"].get("question_id", s["doc"].get("id")))] = s["resps"][0][0]
    return out


def main(argv):
    if argv[:1] == ["--compare"]:
        ref, got = replies(argv[1]), replies(argv[2])
        same = sum(1 for k in got if ref.get(k) == got[k])
        print("%d/%d byte-identical" % (same, len(got)))
        return 0 if got and same == len(got) and set(got) <= set(ref) else 1
    for p in prompts(argv[0]):
        print(json.dumps(p))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
