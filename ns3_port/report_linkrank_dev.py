"""Development screen of LAQR-E's list and ranking rules against QLFR + every add-on, no cap (results/ns3_linkrank_dev.csv)."""
import sys
from pathlib import Path

import pandas as pd

R = Path(__file__).resolve().parent / "results"
d = pd.read_csv(R / "ns3_linkrank_dev.csv")
ref = sys.argv[1] if len(sys.argv) > 1 else "qlfr_max"
key = ["nodes", "sources", "fadingK", "seed"]
print(len(d), "rows,", d.duplicated(key + ["variant"]).sum(), "duplicates,", d.pdr.isna().sum(), "without a result")
b = d[d.variant == ref].set_index(key)
rows = []
for v, g in d.groupby("variant"):
    g = g.set_index(key)
    m = b.index.intersection(g.index)
    x, y = g.loc[m], b.loc[m]
    diff = 100 * (x.pdr - y.pdr)
    cells = diff.groupby(level=[0, 1, 2]).mean()
    rows.append({"variant": v, "n": len(m), "PDR": x.pdr.mean(), "dPDR": diff.mean(), "se": diff.std() / len(m) ** 0.5,
                 **{f"{n}/{s}/{k:g}": c for (n, s, k), c in cells.items()},
                 "E": (x.energy_used / y.energy_used).mean(), "delay": x.delay.mean(), "dDelay": (x.delay - y.delay).mean(),
                 "life": (x.lifetime / y.lifetime).mean()})
print(f"dPDR in points against {ref}; columns nodes/sources/K; E and life are ratios")
print(pd.DataFrame(rows).sort_values("dPDR", ascending=False).round(3).to_string(index=False))
