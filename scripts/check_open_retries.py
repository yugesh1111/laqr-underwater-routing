#!/usr/bin/env python3
"""Check the open copies and the repeated buoy notices of LAQR-E v5 in an event trace (laqr-sim --trace=FILE).

Usage: python3 scripts/check_open_retries.py TRACE [--retx 3] [--again 0.5] [--none] [--several] [--stepRetx 1]
A node "stepped in" if it sent a packet although no copy it had decoded listed it. For each such node the script checks that
  1. it had decoded the packet from a deeper node,
  2. it had heard only one node send the packet when it took the copy (--openHeard=1; not checked with --several),
  3. no node sent a packet more than 1 + retx times, and with --stepRetx a node that stepped in at most 1 + stepRetx times,
and that a buoy never repeated its notice for a packet within the --sinkAgain time. --none: expect no node to step in.
"""
import argparse
import collections
import sys

a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
a.add_argument("trace")
a.add_argument("--retx", type=int, default=3)
a.add_argument("--again", type=float, default=0.5)
a.add_argument("--stepRetx", type=int, default=-1)
a.add_argument("--round", type=float, default=20)
a.add_argument("--none", action="store_true")
a.add_argument("--several", action="store_true")
o = a.parse_args()

depth, before = {}, {}
last_list = {}  # (packet, sender) -> last list sent
heard = collections.defaultdict(list)  # (packet, node) -> [(time, sender, was listed, sender deeper)]
sends = collections.Counter()
notices = collections.defaultdict(list)
stepped, several, bad = 0, 0, []
stepper = set()
for line in open(o.trace):
    f = line.rstrip("\n").split(",")
    if f[0] == "N":
        depth[int(f[1])] = float(f[5])  # z = depth: 0 at the surface, growing downwards
    elif f[0] == "P":
        n = int(f[2])
        before[n] = depth[n]  # a copy sent just before a round's move carries the old depth
        depth[n] = float(f[5])
    elif f[0] == "K":
        notices[(f[2], f[3], f[4])].append(float(f[1]))
    elif f[0] == "L":
        t, i, k = float(f[1]), int(f[2]), (f[3], f[4])
        last_list[k, i] = set(map(int, f[5].split(";"))) if f[5] else set()
        sends[k, i] += 1
        if sends[k, i] > 1 or int(f[3]) == i:
            continue
        got = heard[k, i]
        if any(x[2] for x in got):
            continue
        stepped += 1
        stepper.add((k, i))
        if not got:
            bad.append(f"t={t}: node {i} sent {k} without having decoded it")
            continue
        # hearing the packet again ends a hold, so the copy it took is the last one it decoded before sending
        if not got[-1][3]:
            bad.append(f"t={t}: node {i} took {k} from a node that is not deeper")
        if len({x[1] for x in got if x[0] // o.round == got[-1][0] // o.round}) > 1:  # what a node heard is forgotten at the end of a round
            several += 1
    elif f[0] == "R":
        t, j, s, k = float(f[1]), int(f[2]), int(f[3]), (f[4], f[5])
        heard[k, j].append((t, s, j in last_list.get((k, s), ()), max(depth[s], before.get(s, 0)) > min(depth[j], before.get(j, 9e9))))
if several and not o.several:
    bad.append(f"{several} nodes stepped in after hearing several senders")
most = max(sends.values(), default=0)
if most > 1 + o.retx:
    bad.append(f"a node sent a packet {most} times")
most_step = max((sends[x] for x in stepper), default=0)
if o.stepRetx >= 0 and most_step > 1 + o.stepRetx:
    bad.append(f"a node that stepped in sent a packet {most_step} times")
gaps = [b - a for v in notices.values() for a, b in zip(v, v[1:])]
if gaps and min(gaps) < o.again:
    bad.append(f"a buoy repeated a notice after {min(gaps):.3f} s")
if o.none and stepped:
    bad.append("nodes stepped in although open copies are off")
if not o.none and not stepped:
    bad.append("no node ever stepped in")
print(f"{stepped} nodes stepped in ({several} after several senders), most sends {most}, after stepping in {most_step}, {len(gaps)} repeated notices"
      + (f", shortest gap {min(gaps):.2f} s" if gaps else "") + (f"; {len(bad)} problems: {bad[:3]}" if bad else ""))
sys.exit(1 if bad else 0)
