"""Prepare a NetAnim file of laqr-sim for run_netanim.sh, from two records of the same run:
RUN.xml (ns-3's AnimationInterface, --anim) and RUN.csv (the event log, --trace).

NetAnim's own file has positions, sends and receptions, but not what was sent. The event log has it, so this adds
  - to every send, NetAnim's "meta-info" text: hello / data packet P of source S, send K by this node[, ARRIVED at sink X] / arrived notice of a buoy / answer of a relay;
  - two counters at the end of each round: packets made and arrived so far, and sends so far by kind;
  - with --view side, the depth in place of y (0 = surface, at the top), because NetAnim draws two coordinates and ns-3 writes x and y.
Every position and every send is checked against the log; a file of another run is refused. Nothing else is changed. Everything that
starts at or after --seconds is left out, so NetAnim opens the file quickly.

Usage: python3 netanim_prepare.py RUN.xml RUN.csv OUT.xml [--view side|top] [--seconds S] [--round 20]
"""
import argparse
import bisect
import collections
import re

ap = argparse.ArgumentParser()
ap.add_argument("xml")
ap.add_argument("log")
ap.add_argument("out")
ap.add_argument("--view", choices=["side", "top"], default="side")
ap.add_argument("--seconds", type=float, default=float("inf"))
ap.add_argument("--round", type=float, default=20)
a = ap.parse_args()
end = a.seconds


def key(t, i):
    return float(t), int(i)


pos, kind, text, made, arrived = {}, {}, {}, [], []
sent = collections.defaultdict(list)  # (source, packet, node) -> [(time, key)]
got = set()
last_rx = None
with open(a.log) as f:
    for line in f:
        p = line.rstrip().split(",")
        if p[0] == "N":
            pos[key(0, p[1])] = float(p[3]), float(p[4]), p[5]
        elif p[0] == "P":
            pos[key(p[1], p[2])] = float(p[3]), float(p[4]), p[5]
        elif p[0] == "T":
            k = key(p[1], p[2])
            if p[3] == "0":
                kind[k], text[k] = "hello", "hello"
            else:
                s = sent[(p[4], p[5], p[2])]
                s.append((float(p[1]), k))
                kind[k], text[k] = "data", f"data packet {p[5]} of source {p[4]}, send {len(s)} by this node"
        elif p[0] == "K":
            k = key(p[1], p[2])
            kind[k], text[k] = "notice", f"arrived notice for packet {p[4]} of source {p[3]}"
        elif p[0] == "A":  # v6: a relay answers a late copy; counted with the notices
            k = key(p[1], p[2])
            kind[k], text[k] = "notice", f"answer by a relay: packet {p[4]} of source {p[3]} has already arrived"
        elif p[0] == "G":
            made.append(float(p[1]))
        elif p[0] == "R":
            last_rx = p
        elif p[0] == "D" and (p[3], p[4]) not in got:
            got.add((p[3], p[4]))
            arrived.append(float(p[1]))
            # the reception logged just before it names the node whose copy arrived; its latest send before that is the one
            if not last_rx or last_rx[1] != p[1] or last_rx[2] != p[2] or last_rx[4:6] != p[3:5]:
                raise SystemExit(f"no reception in the log for the arrival at {p[1]} s")
            s = [k for t, k in sent[(p[3], p[4], last_rx[3])] if t < float(p[1])]
            text[s[-1]] += f", ARRIVED at sink {p[2]}"

by_node = collections.defaultdict(list)
for k in sorted(text):
    by_node[k[1]].append(k[0])


def find_send(t, i):
    """The log's send of node i at time t; NetAnim's file has the same time with fewer digits."""
    q = by_node[int(i)]
    j = bisect.bisect_left(q, float(t))
    near = min(q[max(0, j - 1) : j + 1], key=lambda x: abs(x - float(t)), default=-1)
    if abs(near - float(t)) > 2e-6:
        raise SystemExit(f"send of node {i} at {t} s is not in the log: not the same run")
    return near, int(i)


node = re.compile(r'^<node id="(\d+)" (.*)locX="([^"]+)" locY="([^"]+)"(.*)$')
move = re.compile(r'^<nu p="p" t="([^"]+)" id="(\d+)" x="([^"]+)" y="([^"]+)"(.*)$')
send = re.compile(r'^<pr uId="(\d+)" fId="(\d+)" fbTx="([^"]+)" />$')
when = re.compile(r'^<n[uc] .*?t="([^"]+)"')
recv = re.compile(r'^<wpr uId="(\d+)"')
names = re.compile(r'^<ncs ncId="(\d+)"')
kept, counters = {}, []
round_ends = []
n_pos = 0


def place(t, i, x, y):
    global n_pos
    lx, ly, z = pos[key(t, i)]
    if abs(lx - float(x)) > 1e-5 or abs(ly - float(y)) > 1e-5:
        raise SystemExit(f"node {i} at {t} s: the animation and the log are not of the same run")
    n_pos += 1
    return z if a.view == "side" else y


with open(a.xml) as f, open(a.out, "w") as g:
    for line in f:
        if line.startswith("<wpr "):  # a reception belongs to the send with the same id
            if recv.match(line).group(1) in kept:
                g.write(line)
            continue
        if line.startswith("<pr "):
            m = send.match(line)
            uid, i, t = m.groups()
            if float(t) >= end:
                continue
            kept[uid] = k = find_send(t, i)
            g.write(f'<pr uId="{uid}" fId="{i}" fbTx="{t}" meta-info="{text[k]}" />\n')
            continue
        if line.startswith(("<nu ", "<nc ")):
            t = when.match(line).group(1)
            if float(t) >= end:
                continue
            if line.startswith("<nc "):
                round_ends.append(float(t))
        if m := names.match(line):
            counters.append(line)  # written once it is known which of them have values
            continue
        if m := node.match(line):
            i, mid, x, y, rest = m.groups()
            line = f'<node id="{i}" {mid}locX="{x}" locY="{place(0, i, x, y)}"{rest}\n'
        elif m := move.match(line):
            t, i, x, y, rest = m.groups()
            line = f'<nu p="p" t="{t}" id="{i}" x="{x}" y="{place(t, i, x, y)}"{rest}\n'
        elif line.startswith("<node") or '<nu p="p"' in line:
            raise SystemExit("position line not understood: " + line)
        if line.startswith("</anim>"):
            # ns-3 announces a battery counter that this model never fills (id 0); it would only be an empty chart
            for c in counters:
                if 'ncId="0"' not in c:
                    g.write(c)
            g.write('<ncs ncId="10" n="Packets so far (made / arrived)" t="DOUBLE" />\n')
            g.write('<ncs ncId="11" n="Sends so far (hello / data / notice)" t="DOUBLE" />\n')
            made.sort()
            arrived.sort()
            by = {q: sorted(k[0] for k in kept.values() if kind[k] == q) for q in ("hello", "data", "notice")}
            for t in [0.0] + sorted(set(round_ends)):
                for c, lists in ((10, (made, arrived)), (11, (by["hello"], by["data"], by["notice"]))):
                    for i, q in enumerate(lists):
                        g.write(f'<nc c="{c}" i="{i}" t="{t:g}" v="{bisect.bisect_right(q, t)}" />\n')
        g.write(line)
log_sends = sum(k[0] < end for k in text)
if len(kept) != log_sends or len(set(kept.values())) != log_sends:
    raise SystemExit(f"{len(kept)} sends in the animation, {log_sends} in the log")
t = min(end, 1e9)
print(f"{a.out}: {n_pos} positions and {len(kept)} sends match the log; made {sum(x < t for x in made)}, arrived {sum(x < t for x in arrived)}")
