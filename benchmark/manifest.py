#!/usr/bin/env python3
"""Per-run manifest (T65/T59): what software, model files and clocks a run used.

    python3 manifest.py --out RUN/manifest.json [--model PATH ...] [--binary PATH ...] \
        [--extra KEY=VALUE ...]

Records commits, patch/binary/model sha256, L4T, JetPack, CUDA, kernel, nvpmodel
and the CPU/GPU clocks read from sysfs (jetson_clocks --show needs sudo). Any
probe that fails is recorded as null, never guessed. Model hashes are cached in
~/.cache/agentic-edge/sha256.json keyed by path, size and mtime: hashing a
3-5 GB GGUF takes ~30 s. Stdlib only.
"""
import argparse
import glob
import hashlib
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.expanduser("~/.cache/agentic-edge/sha256.json")


def sh(*cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=20).stdout.strip() or None
    except (OSError, subprocess.SubprocessError):
        return None


def read(path):
    try:
        return open(path).read().strip()
    except OSError:
        return None


def sha256(path, cache_path=CACHE):
    try:
        st = os.stat(path)
    except OSError:
        return None
    key = "%s|%d|%d" % (os.path.abspath(path), st.st_size, int(st.st_mtime))
    try:
        cache = json.load(open(cache_path))
    except (OSError, ValueError):
        cache = {}
    if key not in cache:
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for block in iter(lambda: f.read(1 << 20), b""):
                h.update(block)
        cache[key] = h.hexdigest()
        os.makedirs(os.path.dirname(cache_path), exist_ok=True)
        json.dump(cache, open(cache_path, "w"), indent=1)
    return cache[key]


def clocks():
    cpu = {os.path.basename(os.path.dirname(c)): {k: read(os.path.join(c, k)) for k in
           ("scaling_governor", "scaling_cur_freq", "scaling_min_freq", "scaling_max_freq")}
           for c in sorted(glob.glob("/sys/devices/system/cpu/cpu*/cpufreq"))}
    # every devfreq device: on the Orin Nano the GPU is 17000000.gpu; keep all rather than guess names
    devfreq = {os.path.basename(d): {k: read(os.path.join(d, k)) for k in
               ("governor", "cur_freq", "min_freq", "max_freq")}
               for d in sorted(glob.glob("/sys/class/devfreq/*"))}
    return {"cpu": cpu, "devfreq": devfreq}


def manifest(models=(), binaries=(), extra=()):
    patches = sorted(glob.glob(os.path.join(HERE, "little_gemma", "*.patch")))
    return {
        "created": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "agentic_edge": {"commit": sh("git", "-C", HERE, "rev-parse", "HEAD"),
                         "dirty": bool(sh("git", "-C", HERE, "status", "--porcelain"))},
        "patches": {os.path.basename(p): sha256(p) for p in patches},
        "binaries": {b: sha256(b) for b in binaries},
        "models": {m: sha256(m) for m in models},
        "l4t": read("/etc/nv_tegra_release"),
        "jetpack": sh("dpkg-query", "-W", "-f=${Version}", "nvidia-jetpack"),
        "cuda": sh("nvcc", "--version"),
        "kernel": sh("uname", "-r"),
        "nvpmodel": sh("nvpmodel", "-q"),
        "clocks": clocks(),
        "extra": dict(e.split("=", 1) for e in extra),
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    ap.add_argument("--model", action="append", default=[])
    ap.add_argument("--binary", action="append", default=[])
    ap.add_argument("--extra", action="append", default=[], help="KEY=VALUE, e.g. shuffle_seed=7")
    args = ap.parse_args(argv)
    with open(args.out, "w") as f:
        json.dump(manifest(args.model, args.binary, args.extra), f, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
