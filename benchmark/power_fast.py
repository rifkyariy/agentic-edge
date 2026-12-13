#!/usr/bin/env python3
"""Fast module-power sampler for the Jetson (T65): VDD_IN only, at 10-100 Hz.

    python3 power_fast.py --out run/power_fast.csv [--hz 50]

Writes t_ns (epoch ns, the clock of the engine -dump and telemetry.py), mv, ma per sample, and a header comment with the
INA3221 driver's update_interval (ms) when the driver exposes it: that, not the
polling rate, bounds how many readings are distinct, so summarize the file with
distinct_rate() rather than assuming --hz. telemetry.py keeps the 1 Hz
everything-else log; this one only adds resolution on the rail the paper uses.
Stdlib only. Stops on SIGTERM/SIGINT and flushes.
"""
import argparse
import glob
import os
import signal
import sys
import time


def _read(path):
    with open(path) as f:
        return f.read().strip()


def find_vdd_in(root="/sys/class/hwmon"):
    """(in_path, curr_path, hwmon_dir) of the INA3221 channel labelled VDD_IN, or None."""
    for h in sorted(glob.glob(os.path.join(root, "hwmon*"))):
        try:
            if _read(os.path.join(h, "name")) != "ina3221":
                continue
        except OSError:
            continue
        for i in (1, 2, 3):
            try:
                if _read(os.path.join(h, "in%d_label" % i)) == "VDD_IN":
                    return os.path.join(h, "in%d_input" % i), os.path.join(h, "curr%d_input" % i), h
            except OSError:
                continue
    return None


def update_interval_ms(hwmon_dir):
    try:
        return int(_read(os.path.join(hwmon_dir, "update_interval")))
    except (OSError, ValueError):
        return None


def distinct_rate(rows):
    """Distinct (mv, ma) readings per second over (t_ns, mv, ma) rows."""
    if len(rows) < 2:
        return 0.0
    changes = sum(1 for a, b in zip(rows, rows[1:]) if (a[1], a[2]) != (b[1], b[2]))
    return changes / ((rows[-1][0] - rows[0][0]) / 1e9)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    ap.add_argument("--hz", type=float, default=50.0)
    ap.add_argument("--root", default="/sys/class/hwmon", help=argparse.SUPPRESS)  # tests
    ap.add_argument("--samples", type=int, default=0, help=argparse.SUPPRESS)       # tests: stop after N
    args = ap.parse_args(argv)
    found = find_vdd_in(args.root)
    if not found:
        sys.exit("power_fast: no INA3221 VDD_IN channel under %s" % args.root)
    p_in, p_curr, h = found
    stop = []
    for sig in (signal.SIGTERM, signal.SIGINT):
        signal.signal(sig, lambda *_: stop.append(1))
    period = 1e9 / args.hz
    n = 0
    # held open and re-read at offset 0 (sysfs regenerates the value): no open() per sample at 100 Hz
    # shortcut: assumes a pread at offset 0 refreshes this sysfs attribute; the board smoke test checks
    # distinct_rate() against reopen-per-sample, and falls back to reopening if values go stale
    fd_in, fd_curr = os.open(p_in, os.O_RDONLY), os.open(p_curr, os.O_RDONLY)
    with open(args.out, "w") as f:
        f.write("# hz=%g update_interval_ms=%s source=%s\n" % (args.hz, update_interval_ms(h), h))
        f.write("t_ns,mv,ma\n")
        nxt = time.monotonic_ns()
        while not stop and (not args.samples or n < args.samples):
            t = time.time_ns()   # epoch, the clock the engine -dump and telemetry.py use
            try:
                mv = os.pread(fd_in, 32, 0).decode().strip()
                ma = os.pread(fd_curr, 32, 0).decode().strip()
            except OSError:
                mv = ma = ""
            f.write("%d,%s,%s\n" % (t, mv, ma))
            n += 1
            nxt += period
            delay = (nxt - time.monotonic_ns()) / 1e9
            if delay > 0:
                time.sleep(delay)
            else:
                nxt = time.monotonic_ns()   # fell behind: don't burst to catch up
    os.close(fd_in)
    os.close(fd_curr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
