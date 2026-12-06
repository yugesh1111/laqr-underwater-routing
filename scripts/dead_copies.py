"""Dead copies in holding-time anypath routing: data transmissions of packets that have already reached a sink.

Reads laqr-sim traces (run with --trace=FILE) and reports, per trace:
  dead share      data transmissions that start after their packet's first arrival at any sink;
  lag             how long after that arrival they are sent (median, 10th and 90th percentile);
  origin          retry (the node had sent this packet before), first send of a copy the node already held when the
                  packet arrived, or first send of a copy it received only afterwards (from another dead copy);
  senders         distinct nodes that sent each packet (median);
  notice reach    counterfactual: the share of dead copies that a notice broadcast by the surface sinks at the moment
                  of delivery would have reached before they were sent, for a notice range of 150 m (the sensors'
                  own range), 300 m and 500 m (sound speed 1500 m/s, 6 ms airtime; the nearest sink, as the sinks
                  share deliveries over their radio link).
The interference anatomy (which transmissions destroyed whole candidate lists) is scripts/anatomy_common_mode.py.
Usage: python3 scripts/dead_copies.py TRACE [TRACE ...]
"""

import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import anatomy_common_mode as A  # noqa: E402

NOTICE_AIRTIME = 0.006
RANGES = (150, 300, 500)


def sinks_of(path):
    out = []
    for line in open(path):
        if line.startswith("N,") and ",sink," in line:
            out.append(int(line.split(",")[1]))
    return out


def analyse(path):
    tr = A.Trace(path)
    sinks = sinks_of(path)
    first_rx = {}
    for rxn, lst in tr.rx_at.items():
        for t, _, src, pid in lst:
            k = (rxn, src, pid)
            if t < first_rx.get(k, float("inf")):
                first_rx[k] = t
    data = sorted(x for x in tr.tx if x[2])
    sent = defaultdict(int)
    senders = defaultdict(set)
    origin = dict(retry=0, held=0, later=0)
    lags, reach = [], dict.fromkeys(RANGES, 0)
    for t, i, _, src, pid, _ in data:
        key = (src, pid)
        senders[key].add(i)
        td = tr.delivered.get(key)
        if td is not None and td < t:
            lags.append(t - td)
            if sent[(i, src, pid)]:
                origin["retry"] += 1
            elif first_rx.get((i, src, pid), td) < td:
                origin["held"] += 1
            else:
                origin["later"] += 1
            dmin = min(tr.dist(k, i, td) for k in sinks)
            for rn in RANGES:
                reach[rn] += dmin <= rn and td + dmin / A.C + NOTICE_AIRTIME < t
        sent[(i, src, pid)] += 1
    lags.sort()
    n = len(lags)
    q = lambda p: lags[int(p * (n - 1))]  # noqa: E731
    ns = sorted(len(v) for v in senders.values())
    print(f"{Path(path).name}: {len(data)} data transmissions, dead {n} ({100 * n / len(data):.1f}%); "
          f"lag median {q(.5):.2f} s (p10 {q(.1):.2f}, p90 {q(.9):.2f}); "
          f"origin retry {100 * origin['retry'] / n:.0f}% / held before delivery {100 * origin['held'] / n:.0f}% / "
          f"received after delivery {100 * origin['later'] / n:.0f}%; senders per packet median {ns[len(ns) // 2]}; "
          "notice reach " + ", ".join(f"{rn} m {100 * reach[rn] / n:.0f}%" for rn in RANGES))


if __name__ == "__main__":
    for p in sys.argv[1:]:
        analyse(p)
