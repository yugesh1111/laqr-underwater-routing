"""Check of Theorem 2 (loss floor and partial time diversity). Usage: python3 check_floor_theorem.py

Model. Each transmission attempt of a hop sees a shared channel state: blocked with probability pi (every listed
candidate misses the copy) or clear (candidate c decodes independently with probability p_c). The state of a retry
is blocked with probability kappa given that the first attempt's was blocked (pi <= kappa <= 1; kappa = pi means the
retry is an independent draw, kappa = 1 that the blocking persists). Given the state, link draws are independent.
With Q = prod_c (1 - p_c):
  (i)   F1 = pi + (1 - pi) Q  >=  pi for every list (the floor);
        the gain of adding candidate L+1 is p_{L+1} (F1(L) - pi).
  (ii)  F2 = P(both attempts fail) = pi kappa + 2 pi (1 - kappa) Q + (1 - 2 pi + pi kappa) Q^2  ->  pi kappa as Q -> 0.
  (iii) F2 - F1^2 = pi (kappa - pi) (1 - Q)^2  >= 0, so P(retry fails | first failed) / F1 = 1 + pi (kappa - pi)(1 - Q)^2 / F1^2.

Part A: Monte Carlo of (i)-(iii) over random configurations.
Part B: ns-3 test. pi per load is the mixture fit of docs/16 (0.084 at 5 sources, 0.130 at 10). kappa is fitted on
development seeds 101-105 of ns3_port/results/ns3_retry_dev.csv (per list length L: first-attempt failures and
P(retry fails | first truly failed)); the fitted model then predicts P(retry fails | first failed) per L on seeds
106-110, compared with the independent-retry model (kappa = pi) and the fully persistent one (kappa = 1).
"""
import csv
import os
from pathlib import Path

import numpy as np

rng = np.random.default_rng(2)

# ---------- Part A ----------
N = 400_000
worst = 0.0
for trial in range(200):
    L = int(rng.integers(1, 9))
    p = rng.uniform(0.05, 0.9, L)
    pi = rng.uniform(0.0, 0.3)
    kappa = rng.uniform(pi, 1.0)
    b1 = rng.random(N) < pi
    stay = rng.random(N)
    # stationary two-state chain: P(B2 | B1) = kappa, P(B2 | C1) = pi (1 - kappa) / (1 - pi)
    b2 = np.where(b1, stay < kappa, stay < pi * (1 - kappa) / (1 - pi))
    r1 = (rng.random((N, L)) < p).any(1) & ~b1
    r2 = (rng.random((N, L)) < p).any(1) & ~b2
    Q = np.prod(1 - p)
    F1, F2 = pi + (1 - pi) * Q, pi * kappa + 2 * pi * (1 - kappa) * Q + (1 - 2 * pi + pi * kappa) * Q * Q
    e1, e2 = (~r1).mean(), (~r1 & ~r2).mean()
    z1 = abs(e1 - F1) / np.sqrt(F1 * (1 - F1) / N)
    z2 = abs(e2 - F2) / np.sqrt(max(F2 * (1 - F2), 1e-12) / N)
    assert F2 - F1 * F1 >= -1e-12 and abs((F2 - F1 * F1) - pi * (kappa - pi) * (1 - Q) ** 2) < 1e-12
    worst = max(worst, z1, z2)
print(f"Part A: 200 configurations, worst deviation {worst:.2f} standard errors -> {'PASS' if worst < 4.5 else 'FAIL'}")

# ---------- Part B ----------
D = Path(os.environ.get("LAQR_RESULTS", Path(__file__).resolve().parents[1] / "ns3_port" / "results"))
R = D / "ns3_retry_dev.csv"
rows = list(csv.DictReader(open(R)))
# pi: the mixture fit of ns3_port/report_mixture.py on seeds 101-105 of the same platform's ns3_mixture_dev.csv
PI = {"5": 0.084, "10": 0.130} if "macos" in D.parts else {"5": 0.086, "10": 0.132}


def bins(cfg, src, seeds):
    a = np.zeros((8, 4))
    for r in rows:
        if r["config"] == cfg and r["sources"] == src and int(r["seed"]) in seeds:
            a += np.array([[float(v) for v in t.split(":")] for t in r["retry"].split(";")])
    return a  # per L = 1..8: first-attempt n, first fails, retries of true failures n, retry fails


def cond(pi, kappa, F1):
    Q = np.clip((F1 - pi) / (1 - pi), 0, 1)
    F2 = pi * kappa + 2 * pi * (1 - kappa) * Q + (1 - 2 * pi + pi * kappa) * Q * Q
    return F2 / np.maximum(F1, 1e-9)


print("\nPart B: P(retry fails | first truly failed), held-out seeds 106-110, weighted mean absolute error")
print("config sources | pi | fitted kappa (101-105) | fitted model | independent (kappa = pi) | persistent (kappa = 1) | observed overall")
per_l = []
for cfg in ("cb", "e"):
    for src in ("5", "10"):
        pi = PI[src]
        dev, ev = bins(cfg, src, range(101, 106)), bins(cfg, src, range(106, 111))

        def err(a, kappa):
            m = (a[:, 0] > 30) & (a[:, 2] > 10)
            F1 = np.clip(a[m, 1] / a[m, 0], pi + 1e-6, 1)
            obs = a[m, 3] / a[m, 2]
            w = a[m, 2]
            return float(np.sum(w * np.abs(cond(pi, kappa, F1) - obs)) / w.sum())

        grid = np.linspace(pi, 1, 500)
        k = grid[int(np.argmin([err(dev, g) for g in grid]))]
        obs = ev[:, 3].sum() / ev[:, 2].sum()
        print(f"{cfg:>2} {src:>2} | {pi:.3f} | {k:.2f} | {err(ev, k):.3f} | {err(ev, pi):.3f} | {err(ev, 1.0):.3f} | {obs:.3f}")
        m = (ev[:, 0] > 30) & (ev[:, 2] > 10)
        L = np.arange(1, 9)[m]
        res = cond(pi, k, np.clip(ev[m, 1] / ev[m, 0], pi + 1e-6, 1)) - ev[m, 3] / ev[m, 2]
        per_l.append((cfg, src, " ".join(f"L{l}:{r:+.2f}" for l, r in zip(L, res))))
print("\nFitted model minus observed, per list length (held-out seeds 106-110):")
for cfg, src, txt in per_l:
    print(f"{cfg:>2} {src:>2} | {txt}")
