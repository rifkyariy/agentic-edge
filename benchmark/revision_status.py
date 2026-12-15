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


def steps():
    try:
        src = open(os.path.join(HERE, "revision_runs", "run_all.sh")).read()
    except OSError:
        return []
    return re.findall(r'^\s*"([^|"]+)\|(gate)?\|', src, re.M)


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
    for name, gate in steps():
        s = state.get(name)
        st = {"done": "completed", "failed": "failed", "skipped": "blocked"}.get(s)
        if st is None:
            st = "running" if name == current and chain_alive else "queued"
        out.append({"name": name, "gate": bool(gate), "state": st})
    stopped = next((l for l in reversed(lines) if "STOP:" in l), None)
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
        folders.append({"dir": d.rstrip("/"), "runs": runs, "identity": idents[-12:]})
    t07 = sorted(glob.glob(os.path.join(REV, "07-*.log")))
    return {
        "chain_alive": chain_alive, "current": current, "stopped": stopped,
        "steps": out, "log": lines[-40:],
        "correctness_log": tail(t07[-1], 25) if t07 else [],
        "correctness_alive": alive("[0]7_correctness.sh"),
        "folders": folders[:20],
    }


if __name__ == "__main__":
    print(json.dumps(status()))
