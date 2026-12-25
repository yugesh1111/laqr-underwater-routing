#!/usr/bin/env python3
"""How far were buoy notices and data packets heard? Reads an event trace (laqr-sim --trace=FILE) of a run with --rangeCut=R.

Usage: python3 scripts/check_notice_range.py TRACE [--R 150] [--within | --beyond]
--within: no notice of a buoy may be heard from farther than R (--noticeFar=0); --beyond: some must be (--noticeFar=1).
Data packets may never be heard from farther than R in either case. Positions in the trace are up to 1 m old, hence the 2 m of tolerance.
"""
import argparse
import math
import sys

a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
a.add_argument("trace")
a.add_argument("--R", type=float, default=150)
a.add_argument("--within", action="store_true")
a.add_argument("--beyond", action="store_true")
o = a.parse_args()
pos, sinks = {}, set()
notice, data = [], []
for line in open(o.trace):
    f = line.rstrip("\n").split(",")
    if f[0] == "N":
        pos[int(f[1])] = tuple(map(float, f[3:6]))
        if f[2] == "sink":
            sinks.add(int(f[1]))
    elif f[0] == "P":
        pos[int(f[2])] = tuple(map(float, f[3:6]))
    elif f[0] == "Q" and int(f[3]) in sinks:
        notice.append(math.dist(pos[int(f[2])], pos[int(f[3])]))
    elif f[0] == "R":
        data.append(math.dist(pos[int(f[2])], pos[int(f[3])]))
far = sum(d > o.R + 2 for d in notice)
ok = bool(notice) and bool(data) and max(data) <= o.R + 2 and not (o.within and far) and not (o.beyond and not far)
print(f"{len(notice)} notices heard, farthest {max(notice, default=0):.0f} m, {far} beyond R; data at most {max(data, default=0):.0f} m")
sys.exit(0 if ok else 1)
