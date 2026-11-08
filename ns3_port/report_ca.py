"""Collision-aware estimator evaluation: merge ns3_eval.csv (QLFR, LAQR) with ns3_eval_ca.csv (new variants)
and report means and paired comparisons. Writes results/ns3_summary_ca.md and results/ns3_eval_ca.png."""

import sys
from pathlib import Path
import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402  (backend must be set first)

HERE = Path(__file__).resolve().parent
MAC = sys.argv[1] if len(sys.argv) > 1 else "aloha"  # aloha | cw
SUF = "" if MAC == "aloha" else "_" + MAC
MACNAME = "ALOHA" if MAC == "aloha" else "UanMacCw"
T975 = {9: 2.262}
base = pd.read_csv(HERE / "results" / f"ns3_eval{SUF}.csv")
base = base[base.protocol.isin(["qlfr", "laqr"])]
ca = pd.read_csv(HERE / "results" / f"ns3_eval_ca{SUF}.csv")
df = pd.concat([base, ca], ignore_index=True)
NAMES = {
    "qlfr": "QLFR",
    "qlfr_retx1": "QLFR + R (1 implicit-ACK retry)",
    "laqr": "LAQR (beacon estimator)",
    "laqr_ca": "LAQR-CA (collision-aware, ρ = 0.9999)",
    "laqr_ca_r": "LAQR-CA+R (ρ = 0.95, 1 retry)",
}
ORDER = list(NAMES)
M = ["pdr", "delay", "lifetime", "energy_used", "tx_per_pkt"]


def ci(x):
    x = np.asarray(x, float)
    return T975.get(len(x) - 1, 1.96) * x.std(ddof=1) / np.sqrt(len(x))


def fmt(m, v, e):
    return (
        f"{v:.3f} ± {e:.3f}"
        if m in ("pdr", "delay")
        else (f"{v:.1f} ± {e:.1f}" if m == "tx_per_pkt" else f"{v:,.0f} ± {e:,.0f}")
    )


L = [
    f"# ns-3 evaluation of the collision-aware estimator ({MACNAME} MAC)",
    "",
    "Seeds 0–9, 100–500 nodes, 50 rounds of 20 s. Configurations were fixed on development seeds 101–103 beforehand. "
    f"QLFR and LAQR rows come from `ns3_eval{SUF}.csv` (same settings and binary defaults). Mean ± 95% CI over seeds.",
    "",
]
for sc, label in (("desync", "spread-out sources (J = 3.5 s)"), ("sync", "simultaneous sources (J = 0.5 s)")):
    g = df[df.scenario == sc]
    L += [
        f"## {label}",
        "",
        "| Protocol | PDR | Delay (s) | Lifetime (s) | Energy (J) | Tx/packet |",
        "|---|---|---|---|---|---|",
    ]
    for p in ORDER:
        s = g[g.protocol == p].groupby("seed")[M].mean()
        if len(s):
            L.append(f"| {NAMES[p]} | " + " | ".join(fmt(m, s[m].mean(), ci(s[m])) for m in M) + " |")
    L += [
        "",
        "| Comparison (paired by seed and density) | ΔPDR | ΔDelay (s) | Lifetime ratio | Energy ratio |",
        "|---|---|---|---|---|",
    ]
    for a, b in (("laqr_ca", "laqr"), ("laqr_ca", "qlfr"), ("laqr_ca_r", "qlfr_retx1"), ("laqr_ca_r", "qlfr")):
        A = g[g.protocol == a].set_index(["nodes", "seed"])
        B = g[g.protocol == b].set_index(["nodes", "seed"])
        j = A.join(B, lsuffix="_a", rsuffix="_b", how="inner")
        if j.empty:
            continue
        per = j.groupby(level="seed").apply(
            lambda x: pd.Series(
                {
                    "dp": (x.pdr_a - x.pdr_b).mean(),
                    "dd": (x.delay_a - x.delay_b).mean(),
                    "lr": (x.lifetime_a / x.lifetime_b).mean(),
                    "er": (x.energy_used_a / x.energy_used_b).mean(),
                }
            )
        )
        L.append(
            f"| {NAMES[a]} vs {NAMES[b]} | {per.dp.mean():+.3f} ± {ci(per.dp):.3f} | {per.dd.mean():+.3f} ± {ci(per.dd):.3f} | "
            f"{per.lr.mean():.2f} ± {ci(per.lr):.2f} | {per.er.mean():.2f} ± {ci(per.er):.2f} |"
        )
    L += [
        "",
        "Per density (PDR):",
        "",
        "| Nodes | " + " | ".join(NAMES[p].split(" (")[0] for p in ORDER) + " |",
        "|---" * (len(ORDER) + 1) + "|",
    ]
    for n, h in g.groupby("nodes"):
        L.append(f"| {n} | " + " | ".join(f"{h[h.protocol == p].pdr.mean():.3f}" for p in ORDER) + " |")
    L.append("")
(HERE / "results" / f"ns3_summary_ca{SUF}.md").write_text("\n".join(L) + "\n")
print("\n".join(L))

fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
for k, sc in enumerate(("desync", "sync")):
    g = df[df.scenario == sc]
    for p, mk in zip(ORDER, "osD^v", strict=True):
        s = g[g.protocol == p]
        ax[k].scatter(s.energy_used.mean(), s.pdr.mean(), marker=mk, s=70, label=NAMES[p])
    ax[k].set_xlabel("Network energy used (J)")
    ax[k].set_ylabel("Packet delivery ratio")
    ax[k].set_title("spread-out sources" if sc == "desync" else "simultaneous sources")
    ax[k].grid(alpha=0.3)
ax[0].legend(fontsize=7, loc="lower right")
fig.suptitle(f"Delivery vs energy in ns-3 ({MACNAME}), mean over seeds 0–9 and 100–500 nodes")
fig.tight_layout()
fig.savefig(HERE / "results" / f"ns3_eval_ca{SUF}.png", dpi=130)
