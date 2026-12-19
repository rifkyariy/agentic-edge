#!/usr/bin/env python3
"""One-shot JSON status of the revision chain (revision_runs/run_all.sh) for the
dashboard's Revision page: the step list with each step's state, the step
running now, the chain log's tail, and every step folder's runs.

    python3 revision_status.py

Reads only: revision_runs/run_all.sh (step order), ~/research/revision/run_all.state,
run_all.log, the newest 07-*.log, and <step folder>/runs.tsv. Stdlib only.
"""
import csv
import glob
import json
import os
import re
import subprocess
import time
from datetime import datetime

from probe_status import _TQDM   # lm-eval's progress bar, parsed the same way the Monitor does

# Planned hours per chain step (QUEUE.md), for the chain's estimated progress only.
HOURS = {"07-wait": 1.5, "t65-dump-legs": 0.7, "t04-reuse-identity": 3.5, "09-heldout-width": 3,
         "05-ngram-sweep": 3, "05-ngram-full": 7, "11-sampled": 1, "06-draft-sweep": 2,
         "06-draft-full": 6, "23-pareto": 10, "14-full-matrix": 44, "15-repeats": 24,
         "16-shuffled": 6.5, "21-sustained": 7, "20-bfcl-fast-power": 0.5, "19-ifeval-live": 2, "25-lg-mtp": 4, "26-mtp-tune": 5}

HERE = os.path.dirname(os.path.abspath(__file__))
REV = os.path.expanduser("~/research/revision")


def tail(path, n):
    try:
        with open(path, errors="replace") as f:
            return f.read().splitlines()[-n:]
    except OSError:
        return []


def alive(pattern):
    return subprocess.run(["pgrep", "-f", pattern], capture_output=True).returncode == 0


def procs(pattern):
    r = subprocess.run(["pgrep", "-af", pattern], capture_output=True, text=True)
    return r.stdout.splitlines()


def replay_progress(lines):
    """A replay gate (ae_gate.py or bench_prompts.py) working now: replies checked
    in the current leg (since the last '==' summary or step start), of how many."""
    gate, bench = procs("[a]e_gate.py"), procs("[b]ench_prompts.py")
    if not (gate or bench):
        return None
    total = None
    if gate:
        m = re.search(r"--per-category (\d+)", gate[0])
        total = 14 * int(m.group(1)) if m else None
        what = "ae_gate.py replay"
    else:
        m = re.search(r"--prompts (\S+)", bench[0])
        try:
            total = sum(1 for _ in open(m.group(1))) if m else None
        except OSError:
            pass
        what = "bench_prompts.py replay"
        # bench_prompts.py prints no per-reply line: count the replies it has written;
        # they are compared all at once when the leg ends.
        o = re.search(r"--out (\S+)", bench[0])
        written = sum(1 for f in glob.glob(os.path.join(o.group(1), "samples_*.jsonl")) for _ in open(f)) if o else 0
        return {"what": what + " (compared at the end of the leg)", "done": written, "total": total,
                "same": None, "diff": None, "pct": round(100 * written / total) if total else None}
    leg = []
    for l in reversed(lines):
        if l.startswith("==") or " start " in l:
            break
        leg.append(l)
    same = sum(1 for l in leg if l.startswith("same "))
    diff = sum(1 for l in leg if l.startswith("DIFF"))
    done = same + diff
    return {"what": what, "done": done, "total": total, "same": same, "diff": diff,
            "pct": round(100 * done / total) if total else None}


def run_progress():
    """The lm-eval run working now under ~/research/revision: questions done and
    lm-eval's own time estimate. None unless lm-eval is running right now."""
    if not procs("[l]m_eval run"):
        return None
    logs = [p for p in glob.glob(os.path.join(REV, "**", "lm_eval.log"), recursive=True)
            if time.time() - os.path.getmtime(p) < 600]
    if not logs:
        return None
    path = max(logs, key=os.path.getmtime)
    with open(path, errors="replace") as f:
        f.seek(max(0, os.path.getsize(path) - 8000))
        hits = _TQDM.findall(f.read().replace("\r", "\n"))
    if not hits:
        return None
    pct, done, total, elapsed, eta, rate = hits[-1]
    return {"run": os.path.relpath(os.path.dirname(path), REV), "pct": int(pct), "done": int(done),
            "total": int(total), "elapsed": elapsed, "eta": eta}


def results(d):
    """One row per finished run in a step folder: accuracy from lm-eval's results
    file, speed / energy / power from the measured summary.json."""
    rows = []
    for summ in sorted(glob.glob(os.path.join(d, "measured", "*", "summary.json"))):
        try:
            m = json.load(open(summ))
        except (OSError, ValueError):
            continue
        label = m.get("label") or os.path.basename(os.path.dirname(summ))
        acc = n = None
        res = sorted(glob.glob(os.path.join(d, label, "*", "results_*.json")))
        if res:
            try:
                r = json.load(open(res[-1]))["results"].get("mmlu_pro", {})
                acc, n = r.get("exact_match,custom-extract"), r.get("sample_len")
            except (OSError, ValueError, KeyError):
                pass
        t, e, pw = m.get("tokens", {}), m.get("efficiency", {}), m.get("power", {})
        rows.append({"label": label, "acc": round(100 * acc, 1) if acc is not None else None, "n": n,
                     "tok_s": t.get("decode_tok_s"), "tokens": t.get("generated_tokens"),
                     "j_tok": e.get("j_per_generated_token"), "w": pw.get("generation_mean_w"),
                     "wh": pw.get("energy_wh"), "min": round(m["wall_s"] / 60) if m.get("wall_s") else None})
    return rows


def ts(line):
    try:
        return datetime.strptime(line[:19], "%Y-%m-%dT%H:%M:%S").timestamp()
    except ValueError:
        return None


def steps():
    try:
        src = open(os.path.join(HERE, "revision_runs", "run_all.sh")).read()
    except OSError:
        return []
    # name, gate flag and the exact command, as run_all.sh will run it
    # spell out run_all.sh's shorthands ($B benchmark, $M models, $R research) as full paths
    names = {"$B": HERE, "$M": os.path.expanduser("~/research/models"), "$R": os.path.expanduser("~/research")}
    def full(c):
        c = c.replace('\\"', '"').replace("\\$", "$")
        for k, v in names.items():
            c = c.replace(k + "/", v + "/")
        # steps start as ./NN_*.sh from revision_runs/: show that folder too
        return re.sub(r"(^|\s)\./", lambda m: m.group(1) + os.path.join(HERE, "revision_runs") + "/", c)
    return [(n, g, full(c)) for n, g, c in re.findall(r'^\s*"([^|"]+)\|(gate)?\|(.*)"\s*$', src, re.M)]


def status():
    state = {}
    for line in tail(os.path.join(REV, "run_all.state"), 1000):
        name, _, what = line.partition(" ")
        state[name] = what
    log = os.path.join(REV, "run_all.log")
    lines = tail(log, 4000)
    started = [l.split(" start ", 1)[1] for l in lines if " start " in l]
    ended = {l.split(" end ", 1)[1].split(" rc=")[0] for l in lines if " end " in l}
    current = started[-1] if started and started[-1] not in ended else None
    chain_alive = alive("[r]un_all.sh")
    out = []
    for name, gate, cmd in steps():
        s = state.get(name)
        st = {"done": "completed", "failed": "failed", "skipped": "blocked"}.get(s)
        if st is None:
            st = "running" if name == current and chain_alive else "queued"
        out.append({"name": name, "gate": bool(gate), "state": st, "cmd": cmd, "hours": HOURS.get(name)})
    stopped = next((l for l in reversed(lines) if "STOP:" in l), None)
    # Chain progress: finished steps count their planned hours, the running one
    # its elapsed share (capped at 95 % until it ends). An estimate, not a measurement.
    total_h = sum(HOURS.get(x["name"], 1) for x in out)
    done_h, cur_frac = 0.0, 0.0
    start = next((ts(l) for l in reversed(lines) if current and l.endswith(" start " + current)), None)
    for x in out:
        h = HOURS.get(x["name"], 1)
        if x["state"] in ("completed", "failed", "blocked"):
            done_h += h
        elif x["state"] == "running" and start:
            cur_frac = min((time.time() - start) / 3600 / h, 0.95)
            done_h += cur_frac * h
    left_h = max(total_h - done_h, 0)
    chain = {"pct": round(100 * done_h / total_h, 1) if total_h else 0, "hours_left": round(left_h, 1),
             "finish": datetime.fromtimestamp(time.time() + left_h * 3600).strftime("%a %d %b %H:%M"),
             "step_pct": round(100 * cur_frac), "step_hours": HOURS.get(current, None),
             "step_started": datetime.fromtimestamp(start).strftime("%H:%M") if start else None}
    folders = []
    for d in sorted(glob.glob(os.path.join(REV, "*-2*/")), reverse=True):
        runs = []
        try:
            with open(os.path.join(d, "runs.tsv")) as f:
                runs = list(csv.DictReader(f, delimiter="\t"))
        except OSError:
            pass
        idents = []
        for lg in glob.glob(os.path.join(d, "*.log")) + glob.glob(os.path.join(d, "*", "*.gate")):
            idents += [l.strip() for l in tail(lg, 400) if "byte-identical" in l or l.startswith(("PASS", "FAIL"))]
        folders.append({"dir": d.rstrip("/"), "runs": runs, "identity": idents[-12:], "results": results(d)})
    t07 = sorted(glob.glob(os.path.join(REV, "07-*.log")))
    return {
        "chain_alive": chain_alive, "current": current, "stopped": stopped,
        "chain": chain, "run": run_progress(), "replay": replay_progress(lines),
        "steps": out, "log": lines[-40:],
        "correctness_log": tail(t07[-1], 25) if t07 else [],
        "correctness_alive": alive("[0]7_correctness.sh"),
        "folders": folders[:20],
    }


if __name__ == "__main__":
    print(json.dumps(status()))
