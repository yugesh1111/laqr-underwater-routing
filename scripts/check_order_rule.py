"""Checks the ordering rule of LAQR-E v2 (docs/35) by brute force.

A sender lists candidates; the one at rank r answers after r slots of k seconds if it received the packet (probability a_j,
independent), and the packet then needs D_j more seconds. Expected delay of an order:
    E = sum_r [prod_{s<r} (1 - a_s)] a_r (r k + D_r) + [prod_s (1 - a_s)] (L k + D_fail)
Claim: sorting by D_j + k / a_j gives the smallest E over all orders. D_fail is the same for every order.
"""
import itertools
import random

K = 0.15


def delay(order, a, d, fail):
    miss, e = 1.0, 0.0
    for r, j in enumerate(order):
        e += miss * a[j] * (r * K + d[j])
        miss *= 1 - a[j]
    return e + miss * (len(order) * K + fail)


rng, worst, better_than_depth, n = random.Random(1), 0.0, 0.0, 3000
for _ in range(n):
    m = rng.randint(2, 6)
    a = [rng.uniform(0.02, 0.98) for _ in range(m)]
    d = [rng.uniform(0, 2) for _ in range(m)]
    best = min(delay(o, a, d, 3.0) for o in itertools.permutations(range(m)))
    rule = delay(sorted(range(m), key=lambda j: d[j] + K / a[j]), a, d, 3.0)
    worst = max(worst, rule - best)
    better_than_depth += delay(sorted(range(m), key=lambda j: d[j]), a, d, 3.0) - rule
print(f"{n} random lists: largest gap to the best of all orders {worst:.1e} s; "
      f"mean saving over ordering by remaining delay alone {better_than_depth / n:.3f} s per hop")
assert worst < 1e-9
