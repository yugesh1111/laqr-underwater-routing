"""Monte-Carlo check of the rank-attributed estimator theorem (paper, Theorem 1).

Model: candidates r = 0..L-1 are active (received and willing to forward) independently with probability a_r;
the first active candidate forwards and suppresses the rest; the sender overhears that forward with probability
q_r. Records: if a forward from rank m is heard, ranks < m get y = 0 and rank m gets y = 1 (ranks > m censored);
if none is heard, every rank gets y = 0. Theorem: the long-run mean of rank r's records is
    a_r q_r P_r / (1 - h_{<r}),  P_r = prod_{s<r} (1 - a_s),  h_{<r} = sum_{s<r} a_s q_s P_s,
which equals a_r exactly when q = 1. The naive estimator (every non-first candidate is a failure) has mean
a_r q_r P_r. Usage: python3 check_estimator_theorem.py
"""
import numpy as np

rng = np.random.default_rng(1)
N = 400_000
worst = 0.0
for trial in range(200):
    L = rng.integers(1, 7)
    a = rng.uniform(0.05, 0.95, L)
    q = rng.uniform(0.3, 1.0, L) if trial % 2 else np.ones(L)
    act = rng.random((N, L)) < a
    first = np.where(act.any(1), act.argmax(1), -1)
    heard = (first >= 0) & (rng.random(N) < q[np.maximum(first, 0)])
    for r in range(L):
        rec = (~heard) | (first >= r)  # rank r has a record
        ys = heard & (first == r)
        emp = ys.sum() / rec.sum()
        P = np.prod(1 - a[:r])
        h = sum(a[s] * q[s] * np.prod(1 - a[:s]) for s in range(r))
        th = a[r] * q[r] * P / (1 - h)
        se = np.sqrt(th * (1 - th) / rec.sum())
        worst = max(worst, abs(emp - th) / max(se, 1e-9))
        if q.min() == 1:
            assert abs(th - a[r]) < 1e-12
print(f"200 random configurations, max |empirical - theorem| = {worst:.2f} standard errors")
assert worst < 4.5
print("PASS")
