"""Free sonar: ranges that holding-time anypath routing measures at no extra cost.

A sender i lists its candidates c_0, c_1, ... and candidate c_m forwards the packet after the holding time
tau_m = k*m (QLFR Eq. (15)). The sender hears that forward (it is how it learns the hop succeeded), so it
holds a two-way travel time on its own clock:

    t_heard - t_sent = 2 d / c + T_air(data) + T_air(forward) + k*m        ->   d = c (RTT - k*m - 2 T_air) / 2

The same holds for the surface sink's delivery notice (turnaround 1 ms), which gives a range to a buoy
with GPS. No clock synchronisation, no extra packets, no extra bytes.

This script reads a laqr-sim trace (--trace, 12-digit times) and returns, per measurement, the sender, the
peer, the measured range, the true range and whether the echo was caused by the sender's own copy
("clean"; a sender cannot tell this, so the estimators below never use the flag).
Usage: python3 free_sonar.py trace.csv [trace.csv ...]
"""
import bisect
import sys
from collections import defaultdict

import numpy as np

C = 1500.0            # sound speed used by ns-3's UAN channel (m/s)
K_HOLD = 0.15         # holding-time step k (s), --k
AIR = 0.0264          # data airtime: (63 + 3 MAC header) bytes * 8 / 20 kbit/s
AIR_N = (30 + 3) * 8 / 20000.0  # delivery notice airtime
TURN_N = 0.001        # sink notice turnaround (laqr-sim.cc: MilliSeconds(1))


def parse(path):
    tr = dict(pos=defaultdict(list), T=defaultdict(list), L={}, R=defaultdict(list), Q=[], K={},
              sinks=set())
    for line in open(path):
        if line[0] == '#':
            continue
        a = line.rstrip('\n').split(',')
        t = a[0]
        if t == 'N':
            i = int(a[1])
            tr['pos'][i].append((-1.0, float(a[3]), float(a[4]), float(a[5])))
            if a[2] == 'sink':
                tr['sinks'].add(i)
        elif t == 'P':
            tr['pos'][int(a[2])].append((float(a[1]), float(a[3]), float(a[4]), float(a[5])))
        elif t == 'T' and a[3] == '1':
            i, key, tt = int(a[2]), (int(a[4]), int(a[5])), float(a[1])
            tr['T'][(i, key)].append(tt)
        elif t == 'L':
            tr['L'][(int(a[2]), (int(a[3]), int(a[4])), float(a[1]))] = (
                [int(x) for x in a[5].split(';')] if a[5] else [])
        elif t == 'R':
            tt, rx, tx, key = float(a[1]), int(a[2]), int(a[3]), (int(a[4]), int(a[5]))
            tr['R'][(rx, key)].append((tt, tx, int(a[6])))
        elif t == 'Q':
            tr['Q'].append((float(a[1]), int(a[2]), int(a[3]), (int(a[4]), int(a[5])), int(a[6])))
        elif t == 'K':
            tr['K'].setdefault((int(a[2]), (int(a[3]), int(a[4]))), float(a[1]))
    tr['pt'] = {i: [x[0] for x in v] for i, v in tr['pos'].items()}
    return tr


def where(tr, i, t):
    k = bisect.bisect_right(tr['pt'][i], t) - 1
    return np.array(tr['pos'][i][k][1:])


def caused_by(tr, c, key, te, i, t0, tau):
    """Ground truth: c's transmission at te was triggered by decoding i's copy sent at t0 or later."""
    return any(tx == i and t0 < trx <= te and abs(te - trx - tau) < 1e-6
               for trx, tx, _ in tr['R'].get((c, key), []))


def ranges(tr):
    """One row per (send, first echo from a listed candidate, or a notice):
    kind (0 forward, 1 notice), i, peer, rank, t0, measured, true, accepted, clean.
    accepted uses only what the sender knows: the echo is the forwarder's first transmission
    (header attempt field) or the notice names the sender as the node whose copy the sink decoded."""
    rows = []
    T, R, L = tr['T'], tr['R'], tr['L']
    for (i, key), sends in T.items():
        heard = R.get((i, key), [])
        for n, t0 in enumerate(sends):
            t1 = sends[n + 1] if n + 1 < len(sends) else np.inf  # the next attempt starts a new window
            lst = L.get((i, key, t0), [])
            seen = set()
            for th, c, att in heard:
                if th <= t0 or th >= t1 or c not in lst or c in seen:
                    continue
                seen.add(c)
                m = lst.index(c)
                d_hat = C * (th - t0 - K_HOLD * m - 2 * AIR) / 2
                d = float(np.linalg.norm(where(tr, i, t0) - where(tr, c, t0)))
                fwd = T.get((c, key), [])
                k = bisect.bisect_right(fwd, th - AIR + 1e-9) - 1
                clean = k >= 0 and caused_by(tr, c, key, fwd[k], i, t0, K_HOLD * m)
                rows.append((0, i, c, m, t0, d_hat, d, att == 0, clean))
    for tq, i, s, key, via in tr['Q']:
        sends = T.get((i, key), [])
        n = bisect.bisect_left(sends, tq) - 1
        if n < 0:
            continue
        t0 = sends[n]
        d_hat = C * (tq - t0 - AIR - TURN_N - AIR_N) / 2
        d = float(np.linalg.norm(where(tr, i, t0) - where(tr, s, t0)))
        ks = tr['K'].get((s, key), -1.0)
        clean = caused_by(tr, s, key, ks, i, t0, TURN_N)
        rows.append((1, i, s, -1, t0, d_hat, d, via == i, clean))
    return np.array(rows, dtype=float)


def max_link(tr):
    """Longest distance over which any data packet was decoded (the sender's range gate)."""
    out = 0.0
    for (rx, key), lst in tr['R'].items():
        for tt, tx, _ in lst[:1]:
            out = max(out, float(np.linalg.norm(where(tr, rx, tt) - where(tr, tx, tt))))
    return out


def accepted(tr, r=None):
    """Echoes the sender keeps: first transmissions (header attempt 0), notices naming the sender, and
    ranges inside the longest decoded link."""
    r = ranges(tr) if r is None else r
    dmax = max_link(tr)
    return r[(r[:, 7] == 1) & (r[:, 5] >= 0) & (r[:, 5] <= dmax)]


def add_noise(a, rng, toa, turn_s, c_bias):
    """Realistic timing on top of ns-3's exact clocks: each echo has two packet detections, late by
    a draw from the measured peak-minus-first-arrival spread (toa, seconds), the forwarder's turnaround
    jitter (Gaussian, turn_s) and a sound-speed error common to the deployment (relative, c_bias)."""
    a = a.copy()
    n = len(a)
    late = rng.choice(toa, n) + rng.choice(toa, n) if len(toa) else np.zeros(n)
    rtt_err = late + rng.normal(0.0, turn_s, n)
    a[:, 5] = (a[:, 5] + C * rtt_err / 2) * (1 + c_bias)
    return a


def localize(tr, a, rng, z_sd=0.5, gps_sd=3.0, t_end=np.inf, tol=5.0, min_partners=4):
    """GPS-free 2-D positions of sensors from free ranges. Depth is known (pressure sensor, z_sd), the
    surface sinks are buoys with GPS (gps_sd). Each pair is reduced to the median of its ranges (robust to
    the few echoes that another node's copy caused).
      1. start: place, one sweep after another, every node that three placed partners (not on a line)
         constrain; the rest start from DV-distance (Niculescu and Nath: distance to each buoy along the
         shortest chain of ranged links);
      2. refine all positions together with a robust (soft-L1) loss;
      3. self-check, from measurements only: a sensor is reported when it has four or more partners and
         its ranges fit its position (median residual below tol).
    Returns {node: (estimated xy, true xy)} for the reported sensors."""
    from scipy.optimize import least_squares
    from scipy.sparse import coo_matrix, lil_matrix
    from scipy.sparse.csgraph import shortest_path
    a = a[a[:, 4] < t_end]
    obs = defaultdict(list)
    for row in a:
        i, j = int(row[1]), int(row[2])
        obs[(min(i, j), max(i, j))].append(row[5])
    med = {p: float(np.median(v)) for p, v in obs.items()}
    nb = defaultdict(dict)
    for (i, j), d in med.items():
        nb[i][j] = d
        nb[j][i] = d
    truth = {i: where(tr, i, 0.0) for i in tr['pos']}
    z = {i: truth[i][2] + (0 if i in tr['sinks'] else rng.normal(0, z_sd)) for i in truth}
    anchors = sorted(tr['sinks'])
    xy = {i: truth[i][:2] + rng.normal(0, gps_sd, 2) for i in anchors}
    hor = lambda i, j, d: np.sqrt(max(d * d - (z[i] - z[j]) ** 2, 0.0))

    def multilat(u, refs, h):
        P = np.array([xy[v] for v in refs])
        A = 2 * (P[1:] - P[0])
        b = h[0] ** 2 - h[1:] ** 2 + (P[1:] ** 2).sum(1) - (P[0] ** 2).sum()
        q0 = np.linalg.lstsq(A, b, rcond=None)[0]
        f = lambda q: np.hypot(*(q - P).T) - h
        return least_squares(f, q0, loss='soft_l1', f_scale=3.0).x, P

    # 1a. sequential placement
    progress = True
    while progress:
        progress = False
        for u in sorted((u for u in nb if u not in xy), key=lambda u: -sum(v in xy for v in nb[u])):
            refs = [v for v in nb[u] if v in xy]
            if len(refs) < 3:
                continue
            P = np.array([xy[v] for v in refs])
            if np.linalg.matrix_rank(P[1:] - P[0], tol=10.0) < 2:
                continue
            h = np.array([hor(u, v, nb[u][v]) for v in refs])
            q, P = multilat(u, refs, h)
            if np.median(np.abs(np.hypot(*(q - P).T) - h)) < tol:
                xy[u] = q
                progress = True
    # 1b. DV-distance start for the rest
    nodes = sorted(set(nb) | set(anchors))
    ix = {u: n for n, u in enumerate(nodes)}
    rows, cols, w = [], [], []
    for (i, j), d in med.items():
        rows += [ix[i], ix[j]]
        cols += [ix[j], ix[i]]
        w += [hor(i, j, d) + 1e-6] * 2
    G = coo_matrix((w, (rows, cols)), shape=(len(nodes), len(nodes))).tocsr()
    sp = shortest_path(G, directed=False, indices=[ix[k] for k in anchors])
    PA = np.array([xy[k] for k in anchors])
    for u in nodes:
        if u in xy or len(nb[u]) < 3:
            continue
        dv = sp[:, ix[u]]
        ok = np.isfinite(dv)
        if ok.sum() >= 3:
            f = lambda q: np.hypot(*(q - PA[ok]).T) - dv[ok]
            xy[u] = least_squares(f, PA[ok].mean(0)).x
    free = sorted(u for u in xy if u not in tr['sinks'])
    if not free:
        return {}
    # 2. joint robust refinement (anchors fixed)
    fx = {u: n for n, u in enumerate(free)}
    pr = [(i, j, d) for (i, j), d in med.items() if i in xy and j in xy and (i in fx or j in fx)]
    I = np.array([i for i, _, _ in pr])
    J = np.array([j for _, j, _ in pr])
    D = np.array([d for _, _, d in pr])
    DZ2 = np.array([(z[i] - z[j]) ** 2 for i, j, _ in pr])
    fi = np.array([fx.get(i, -1) for i in I])
    fj = np.array([fx.get(j, -1) for j in J])
    base_i = np.array([xy[i] if i not in fx else (0.0, 0.0) for i in I])
    base_j = np.array([xy[j] if j not in fx else (0.0, 0.0) for j in J])

    def g(x):
        X = x.reshape(-1, 2)
        pi = np.where(fi[:, None] >= 0, X[np.maximum(fi, 0)], base_i)
        pj = np.where(fj[:, None] >= 0, X[np.maximum(fj, 0)], base_j)
        return np.sqrt(((pi - pj) ** 2).sum(1) + DZ2) - D
    S = lil_matrix((len(pr), 2 * len(free)), dtype=int)
    for r in range(len(pr)):
        for f_ in (fi[r], fj[r]):
            if f_ >= 0:
                S[r, 2 * f_] = S[r, 2 * f_ + 1] = 1
    sol = least_squares(g, np.concatenate([xy[u] for u in free]), loss='soft_l1', f_scale=3.0,
                        jac_sparsity=S, x_scale='jac')
    # second pass: drop the ranges that disagree with the first solution (echoes another copy caused)
    keep = np.abs(g(sol.x)) < 4 * tol
    I, J, D, DZ2, fi, fj, base_i, base_j = (v[keep] for v in (I, J, D, DZ2, fi, fj, base_i, base_j))
    pr = [p for p, k in zip(pr, keep) if k]
    S = S.tocsr()[np.flatnonzero(keep)]
    sol = least_squares(g, sol.x, loss='soft_l1', f_scale=3.0, jac_sparsity=S, x_scale='jac')
    res = np.abs(g(sol.x))
    # 3. self-check
    per = defaultdict(list)
    for r in range(len(pr)):
        for f_ in (fi[r], fj[r]):
            if f_ >= 0:
                per[f_].append(res[r])
    X = sol.x.reshape(-1, 2)
    return {u: (X[fx[u]], truth[u][:2]) for u in free
            if len(per[fx[u]]) >= min_partners and np.median(per[fx[u]]) < tol}


def load_toa(path):
    """{site: peak-minus-first-arrival samples (s)} from scripts/uwa_toa_spread.py."""
    out = defaultdict(list)
    for line in open(path).readlines()[1:]:
        site, _, v = line.strip().split(',')
        out[site].append(float(v))
    return {k: np.array(v) for k, v in out.items()}


NOISE = {
    # name: (sites whose peak-detector lateness is drawn, turnaround jitter s, sound-speed error, depth sd m,
    #        buoy GPS sd m). Our links are 50-300 m long; the closest measured analogues are green (270 m)
    #        and purple_5 (1 km). All five sites (up to 14 km, far more multipath) are the pessimistic case.
    'exact': ((), 0.0, 0.0, 0.0, 0.0),                       # ns-3 timing only
    'measured': (('green', 'purple_5'), 1e-4, 0.01, 0.5, 3.0),
    'pessimistic': (('green', 'purple_5', 'yellow_4', 'pink_3', 'black'), 1e-3, 0.02, 1.0, 5.0),
}


def evaluate(path, toa, seed=0):
    """Rows of (noise, metrics) for one trace."""
    tr = parse(path)
    r = ranges(tr)
    a = accepted(tr, r)
    n_sens = len([i for i in tr['pos'] if i not in tr['sinks']])
    data_tx = sum(len(v) for v in tr['T'].values())
    ranged = set(a[:, 1].astype(int)) - tr['sinks']
    head = dict(sensors=n_sens, data_tx=data_tx, echoes=len(r), accepted_fwd=int((a[:, 0] == 0).sum()),
                accepted_notice=int((a[:, 0] == 1).sum()), clean=float(a[:, 8].mean()),
                sensors_with_range=len(ranged),
                sensors_with_buoy_range=len(set(a[a[:, 0] == 1, 1].astype(int))))
    out = []
    static = all(np.allclose(np.array(v)[:, 1:], np.array(v)[0, 1:]) for v in tr['pos'].values())
    for name, (sites, turn, cb, zsd, gsd) in NOISE.items():
        rng = np.random.default_rng(seed)
        late = np.concatenate([toa[k] for k in sites]) if sites else np.zeros(0)
        an = add_noise(a, rng, late, turn, cb * rng.choice([-1, 1]))
        e = np.abs(an[:, 5] - an[:, 6])
        loc = localize(tr, an, rng, zsd, gsd) if static else {}  # moving nodes: ranging only
        le = np.array([np.linalg.norm(p - t) for p, t in loc.values()])
        out.append(dict(head, noise=name, range_err_p50=np.percentile(e, 50), range_err_p90=np.percentile(e, 90),
                        range_err_clean_p90=np.percentile(e[an[:, 8] == 1], 90), localized=len(le),
                        loc_err_p50=np.percentile(le, 50) if len(le) else np.nan,
                        loc_err_p90=np.percentile(le, 90) if len(le) else np.nan,
                        loc_within_10m=float((le <= 10).mean()) if len(le) else np.nan))
    return out


if __name__ == '__main__':
    import argparse
    import csv
    import os
    import re
    ap = argparse.ArgumentParser()
    ap.add_argument('traces', nargs='+')
    ap.add_argument('--toa', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data',
                                                   'uwa_channels_sample', 'toa_peak_minus_first.csv'))
    ap.add_argument('--out', default='')
    args = ap.parse_args()
    toa = load_toa(args.toa)
    rows = []
    for path in args.traces:
        m = re.search(r'sp(\d+)_s(\d+)', os.path.basename(path))
        for row in evaluate(path, toa):
            row = dict(trace=os.path.basename(path), speed=int(m.group(1)) if m else -1,
                       seed=int(m.group(2)) if m else -1, **row)
            rows.append(row)
            print(', '.join('%s=%s' % (k, ('%.3g' % v) if isinstance(v, float) else v) for k, v in row.items()))
    if args.out:
        with open(args.out, 'w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
