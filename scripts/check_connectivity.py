#!/usr/bin/env python3
"""How often does a source have any path to a buoy? (docs/42, section 5.3)

Places nodes as laqr-sim does (500 m cube, sources on the floor, buoys at random points of the surface, the rest uniform) and links every two nodes within 150 m.
"any path": some chain of links to a buoy; "upward": a chain in which each hop goes to a shallower node, the only kind that a depth-based list can use.
No collisions, fading or movement: this is geometry, an upper limit for a packet that is not carried by a moving node. 2,000 random networks per case.
Usage: python3 scripts/check_connectivity.py
"""
import numpy as np

rng = np.random.default_rng(1)
AREA, R, NETS = 500.0, 150.0, 2000


def share(nodes, buoys, sources=5, alive=1.0, hole=0.0):
    got = np.zeros(2)
    for _ in range(NETS):
        n = nodes - sources
        p = rng.uniform(0, AREA, (n, 3))
        while hole and (bad := np.linalg.norm(p - AREA / 2, axis=1) < hole).any():
            p[bad] = rng.uniform(0, AREA, (bad.sum(), 3))
        p = p[:round(alive * n)]
        s = np.c_[rng.uniform(0, AREA, (sources, 2)), np.full(sources, AREA)]
        b = np.c_[rng.uniform(0, AREA, (buoys, 2)), np.zeros(buoys)]
        x = np.vstack([b, s, p])
        link = np.linalg.norm(x[:, None] - x[None], axis=2) <= R
        for k, a in enumerate((link, link & (x[:, None, 2] > x[None, :, 2]))):  # a[i, j]: i may hand to j
            ok = np.zeros(len(x), bool)
            ok[:buoys] = True
            while (new := ok | (a & ok).any(axis=1)).sum() > ok.sum():
                ok = new
            got[k] += ok[buoys:buoys + sources].mean()
    return 100 * got / NETS


if __name__ == "__main__":
    print("| Case | any path | upward path |\n|---|---|---|")
    for lab, a in (("50 nodes", (50, 5)), ("75 nodes", (75, 5)), ("100 nodes", (100, 5)), ("150 nodes", (150, 5)), ("300 nodes", (300, 5)), ("100 nodes, 1 buoy", (100, 1)), ("300 nodes, 1 buoy", (300, 1))):
        print("| {} | {:.0f}% | {:.0f}% |".format(lab, *share(*a)))
    print("| 100 nodes, 40% and 2 buoys failed | {:.0f}% | {:.0f}% |".format(*share(100, 3, alive=0.6)))
    print("| 300 nodes, 40% and 2 buoys failed | {:.0f}% | {:.0f}% |".format(*share(300, 3, alive=0.6)))
