"""Why does a whole candidate list miss a packet? Anatomy of common-mode hop failures in ns-3.

Reads a laqr-sim trace (run with --trace=FILE; needs the L and R events) and, for every data transmission whose
listed candidates all failed to decode it, finds the cause at each candidate under UanPhyGen's rules:
  deaf      the candidate was transmitting while the packet arrived (half duplex);
  locked    it was already receiving another packet when this one arrived (UanPhyGen never switches);
  start     interference at arrival pushed the SINR below the 10 dB reception threshold;
  range     too weak even without interference (stale list, node moved away);
  late      a transmission arriving during the packet lowered its SINR (packet error at the end);
  other     none of the above (random packet error near the threshold).
For the interfering transmissions it records what they were (a copy of the same packet, a transmission by a listed
candidate, a beacon, other data) and whether the sender could have known about them before it transmitted:
  heard     the interferer's transmission had already reached the sender, within decoding range;
  announced the sender had decoded an earlier copy of that packet whose header listed the interferer as a candidate,
            so the interferer's forwarding time followed from the holding-time rule;
  hidden    neither.
Channel constants are those of the evaluation runs: 114 dB source level, Thorp loss at 40 kHz with spreading 1.5,
10 dB reception threshold, noise calibrated from the longest decoded link, 1500 m/s.

Usage: python3 scripts/anatomy_common_mode.py TRACE [TRACE ...]
"""

import bisect
import math
import sys
from collections import Counter, defaultdict

C = 1500.0
SL = 114.0
THRESH = 10.0
A_DATA = 0.0264  # measured from the trace: reception end minus transmission start minus propagation
A_HELLO = 0.0132  # 30-byte beacon plus the same 3-byte MAC overhead as data (66 vs 63 bytes)
F_KHZ = 40.0


def thorp_db_km(f):
    f2 = f * f
    return 0.11 * f2 / (1 + f2) + 44 * f2 / (4100 + f2) + 2.75e-4 * f2 + 0.003


ATT = thorp_db_km(F_KHZ)


def tl(d):
    d = max(d, 1.0)
    return 15.0 * math.log10(d) + d / 1000.0 * ATT


def db2lin(x):
    return 10 ** (x / 10)


def lin2db(x):
    return 10 * math.log10(x) if x > 0 else -300.0


class Trace:
    def __init__(self, path):
        self.pos = defaultdict(list)
        tx = []
        self.lists = []
        self.rx = defaultdict(list)  # (tx node, src, pktId) -> [(t, rx node)]
        self.rx_at = defaultdict(list)  # receiver -> [(t, tx node, src, pktId)]
        self.delivered = {}  # (src, pktId) -> time a sink first received it
        for line in open(path):
            f = line.rstrip("\n").split(",")
            k = f[0]
            if k == "N":
                self.pos[int(f[1])].append((0.0, float(f[3]), float(f[4]), float(f[5])))
            elif k == "P":
                self.pos[int(f[2])].append((float(f[1]), float(f[3]), float(f[4]), float(f[5])))
            elif k == "T":
                d = f[3] == "1"
                tx.append((float(f[1]), int(f[2]), d, int(f[4]), int(f[5]), A_DATA if d else A_HELLO))
            elif k == "L":
                c = [int(x) for x in f[5].split(";")] if f[5] else []
                self.lists.append((float(f[1]), int(f[2]), int(f[3]), int(f[4]), c))
            elif k == "D":
                self.delivered.setdefault((int(f[3]), int(f[4])), float(f[1]))
            elif k == "R":
                t, j, s, src, pid = float(f[1]), int(f[2]), int(f[3]), int(f[4]), int(f[5])
                self.rx[(s, src, pid)].append((t, j))
                self.rx_at[j].append((t, s, src, pid))
        tx.sort()
        self.tx = tx
        self.tx_t = [x[0] for x in tx]
        self.by_node = defaultdict(list)
        for x in tx:
            self.by_node[x[1]].append(x)
        self.pos_t = {n: [p[0] for p in v] for n, v in self.pos.items()}
        for v in self.rx_at.values():
            v.sort()
        self.rx_at_t = {n: [r[0] for r in v] for n, v in self.rx_at.items()}
        # who listed whom: (sender, src, pktId) -> [(t, list)]
        self.list_of = defaultdict(list)
        for t, s, src, pid, c in self.lists:
            self.list_of[(s, src, pid)].append((t, c))

    def at(self, n, t):
        i = bisect.bisect_right(self.pos_t[n], t) - 1
        return self.pos[n][max(i, 0)][1:]

    def dist(self, a, b, t):
        return math.dist(self.at(a, t), self.at(b, t))

    def arrivals(self, j, lo, hi, skip):
        """Transmissions whose signal is at node j at some time in [lo, hi): (start, end, power dB, tx tuple)."""
        out = []
        i0 = bisect.bisect_left(self.tx_t, lo - 0.7)
        i1 = bisect.bisect_right(self.tx_t, hi)
        for x in self.tx[i0:i1]:
            t_u, u = x[0], x[1]
            if u == j or x is skip:
                continue
            d = self.dist(u, j, t_u)
            a = t_u + d / C
            if a < hi and a + x[5] > lo:
                out.append((a, a + x[5], SL - tl(d), x))
        return out


def calibrate_noise(tr):
    """Noise level that puts the longest decoded link exactly at the reception threshold."""
    ds = []
    for (s, src, pid), sent in list(tr.list_of.items())[:20000]:
        for t, j in tr.rx.get((s, src, pid), []):
            t0 = max((ts for ts, _ in sent if ts <= t), default=None)  # positions when the copy was sent
            if t0 is not None and t - t0 < 0.7:
                ds.append(tr.dist(s, j, t0))
    ds.sort()
    dmax = ds[int(0.999 * (len(ds) - 1))]  # 99.9th percentile: robust to the odd mismatched copy
    return SL - tl(dmax) - THRESH, dmax


def analyse(tr, noise_db):
    noise = db2lin(noise_db)
    hops = fails = 0
    cause = Counter()
    hop_kind = Counter()
    itype = Counter()
    known = Counter()
    dead = Counter()  # interfering data transmissions of packets a sink had already received
    single = 0
    n_int_hops = 0
    for t, s, src, pid, cands in tr.lists:
        cands = [c for c in cands]
        if not cands:
            continue
        hops += 1
        got = {j for (tt, j) in tr.rx.get((s, src, pid), []) if t <= tt <= t + 0.7}
        if any(c in got for c in cands):
            continue
        fails += 1
        me = None
        i0 = bisect.bisect_left(tr.tx_t, t - 1e-9)
        for x in tr.tx[i0:i0 + 50]:
            if x[1] == s and x[2] and x[3] == src and x[4] == pid and abs(x[0] - t) < 1e-9:
                me = x
                break
        per_cand = []
        culprits = []
        for j in cands:
            d = tr.dist(s, j, t)
            a, e = t + d / C, t + d / C + A_DATA
            p_sig = SL - tl(d)
            # deaf: j's own transmission overlaps the arrival
            deaf = any(x[0] < e and x[0] + x[5] > a for x in tr.by_node.get(j, []) if abs(x[0] - a) < 1.0)
            if deaf:
                per_cand.append("deaf")
                culprits.append([("self", j)])
                continue
            arr = tr.arrivals(j, a - 0.05, e, me)
            # locked: an arrival that started before a, still on at a, and was itself above threshold at its start
            locked = []
            for (aa, ee, pw, x) in arr:
                if aa < a <= ee:
                    others = sum(db2lin(p2) for (a2, e2, p2, x2) in arr if x2 is not x and a2 < aa < e2)
                    if lin2db(db2lin(pw) / (noise + others)) > THRESH:
                        locked.append(x)
            if locked:
                per_cand.append("locked")
                culprits.append([("tx", x) for x in locked])
                continue
            snr = p_sig - noise_db
            if snr <= THRESH:
                per_cand.append("range")
                culprits.append([])
                continue
            at_start = [(pw, x) for (aa, ee, pw, x) in arr if aa <= a < ee]
            sinr0 = lin2db(db2lin(p_sig) / (noise + sum(db2lin(pw) for pw, _ in at_start)))
            if sinr0 <= THRESH:
                per_cand.append("start")
                culprits.append([("tx", x) for _, x in at_start])
                continue
            during = [(pw, x) for (aa, ee, pw, x) in arr if a < aa < e]
            if during:
                per_cand.append("late")
                culprits.append([("tx", x) for _, x in during])
                continue
            per_cand.append("other")
            culprits.append([])
        for c in per_cand:
            cause[c] += 1
        kinds = set(per_cand)
        if kinds == {"range"}:
            hop_kind["all out of range"] += 1
            continue
        inter = [k for k in per_cand if k in ("deaf", "locked", "start", "late")]
        if not inter:
            hop_kind["no interference found"] += 1
            continue
        hop_kind["interference involved"] += 1
        n_int_hops += 1
        # one transmission (or one node's own transmission) explains every interfered candidate?
        sets = []
        for k, cl in zip(per_cand, culprits):
            if k in ("deaf", "locked", "start", "late"):
                ids = set()
                for kind, v in cl:
                    ids.add(("node", v) if kind == "self" else ("tx", id(v)))
                    if kind == "self":
                        # a deaf candidate's own transmission is the culprit transmission
                        for x in tr.by_node.get(v, []):
                            if abs(x[0] - t) < 1.0:
                                ids.add(("tx", id(x)))
                sets.append(ids)
        common = set.intersection(*sets) if sets else set()
        if any(k == "tx" for k, _ in common):
            single += 1
        # characterise every interfering transmission of this hop once
        seen = set()
        for k, cl in zip(per_cand, culprits):
            for kind, v in cl:
                xs = []
                if kind == "self":
                    xs = [x for x in tr.by_node.get(v, []) if abs(x[0] - t) < 1.0]
                else:
                    xs = [v]
                for x in xs:
                    if id(x) in seen:
                        continue
                    seen.add(id(x))
                    t_u, u, isd, usrc, upid, air = x
                    if isd and usrc == src and upid == pid:
                        ty = "same packet (duplicate copy)"
                    elif u in cands:
                        ty = "listed candidate, other packet"
                    elif not isd:
                        ty = "beacon"
                    else:
                        ty = "other data"
                    itype[ty] += 1
                    if isd and tr.delivered.get((usrc, upid), float("inf")) < t_u:
                        dead[ty] += 1
                    # could s have known before transmitting at t?
                    d_su = tr.dist(s, u, t_u)
                    how = "hidden"
                    if t_u + d_su / C < t and SL - tl(d_su) - noise_db > THRESH:
                        how = "heard (already on air)"
                    elif isd:
                        # announced: s decoded an earlier copy of (usrc, upid) whose header listed u
                        for (tt, w, s2, p2) in tr.rx_at.get(s, []):
                            if tt >= t:
                                break
                            if s2 == usrc and p2 == upid and any(
                                    u in c and tl_ <= tt for tl_, c in tr.list_of.get((w, usrc, upid), [])):
                                how = "announced (listed in a header s decoded)"
                                break
                        if how == "hidden":
                            # or s itself listed u for that packet
                            if any(u in c and tl_ < t for tl_, c in tr.list_of.get((s, usrc, upid), [])):
                                how = "announced (s listed it itself)"
                    known[how] += 1
    return dict(hops=hops, fails=fails, cause=cause, hop_kind=hop_kind, itype=itype, known=known, single=single,
                n_int_hops=n_int_hops, dead=dead)


def pct(c, n):
    return f"{c} ({100 * c / n:.1f}%)" if n else "0"


def main():
    for path in sys.argv[1:]:
        tr = Trace(path)
        noise_db, dmax = calibrate_noise(tr)
        r = analyse(tr, noise_db)
        print(f"== {path}")
        print(f"noise {noise_db:.1f} dB (longest decoded link {dmax:.0f} m); hops {r['hops']}, all candidates "
              f"missed {pct(r['fails'], r['hops'])}")
        nc = sum(r["cause"].values())
        print("per-candidate cause:", ", ".join(f"{k} {pct(v, nc)}" for k, v in r["cause"].most_common()))
        print("hop-level:", ", ".join(f"{k} {pct(v, r['fails'])}" for k, v in r["hop_kind"].most_common()))
        print(f"one transmission explains every interfered candidate: {pct(r['single'], r['n_int_hops'])}")
        ni = sum(r["itype"].values())
        print("interfering transmissions:", ", ".join(f"{k} {pct(v, ni)}" for k, v in r["itype"].most_common()))
        nd = sum(r["dead"].values())
        print(f"interfering transmissions that were copies of an already-delivered packet: {pct(nd, ni)} "
              "(" + ", ".join(f"{k} {v}" for k, v in r["dead"].most_common()) + ")")
        data = [x for x in tr.tx if x[2]]
        late = sum(1 for x in data if tr.delivered.get((x[3], x[4]), float("inf")) < x[0])
        print(f"all data transmissions sent after their packet had reached a sink: {pct(late, len(data))}")
        print("known to the sender beforehand:", ", ".join(f"{k} {pct(v, ni)}" for k, v in r["known"].most_common()))


if __name__ == "__main__":
    main()
