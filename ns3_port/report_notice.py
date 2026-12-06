"""Delivery notices from the surface sinks: development-seed screen (results/ns3_notice_dev.csv).

Every notice variant is compared with the same protocol without notices on the same seed, load and channel
(seeds 101-103 only; held-out seeds are not used to choose anything). Energy is sensor energy: sinks are powered
surface buoys and are excluded, as in every other table. J/pkt is sensor energy per delivered packet.
Usage: python3 report_notice.py
"""

from pathlib import Path

import pandas as pd

R = Path(__file__).resolve().parent / "results"
ROUNDS = 50
BASE = {"e": "e", "e_n1_114": "e", "e_n1_126": "e", "e_n2_120": "e", "e_n2_126": "e",
        "e_n1r1_126": "e", "e_n1r2_126": "e", "e_n1c_126": "e", "e_n1cr1_126": "e",
        "pm2": "pm2", "pm2_n1_126": "pm2", "pm2_n2_126": "pm2"}
LABEL = {
    "e": "LAQR-E",
    "e_n1_114": "LAQR-E + notice, receiving sink, 114 dB",
    "e_n1_126": "LAQR-E + notice, receiving sink, 126 dB",
    "e_n2_120": "LAQR-E + notice, every sink, 120 dB",
    "e_n2_126": "LAQR-E + notice, every sink, 126 dB",
    "e_n1r1_126": "LAQR-E + notice, receiving sink, 126 dB, sent twice",
    "e_n1r2_126": "LAQR-E + notice, receiving sink, 126 dB, sent three times",
    "e_n1c_126": "LAQR-E + notice, receiving sink, 126 dB + notice censoring",
    "e_n1cr1_126": "LAQR-E + notice, receiving sink, 126 dB, sent twice + notice censoring",
    "pm2": "LAQR-E + memory + 2 retries",
    "pm2_n1_126": "LAQR-E + memory + 2 retries + notice, receiving sink, 126 dB",
    "pm2_n2_126": "LAQR-E + memory + 2 retries + notice, every sink, 126 dB",
}


def main():
    d = pd.read_csv(R / "ns3_notice_dev.csv")
    extra = R / "ns3_notice_repeat_dev.csv"  # second screen: repeated notices, notice censoring
    if extra.exists():
        d = pd.concat([d, pd.read_csv(extra)], ignore_index=True)
    d["jpp"] = d.energy_used / (d.sources * ROUNDS * d.pdr.clip(lower=1e-3))
    key = ["fadingK", "sources", "seed"]
    out = []
    for k, kl in ((9, "measured fading (K = 9)"), (-1, "no fading")):
        dk = d[d.fadingK == k]
        out += [f"## {kl}, 300 nodes, seeds 101-103", "",
                "| Variant | Sources | PDR | ΔPDR (pts) | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) "
                "| Tx/pkt |",
                "|---|---|---|---|---|---|---|---|---|"]
        for v in LABEL:
            for src in sorted(dk.sources.unique()):
                a = dk[(dk.variant == v) & (dk.sources == src)].set_index(key)
                b = dk[(dk.variant == BASE[v]) & (dk.sources == src)].set_index(key)
                ix = a.index.intersection(b.index)
                if not len(ix):
                    continue
                a, b = a.loc[ix], b.loc[ix]
                out.append(
                    f"| {LABEL[v]} | {src} | {a.pdr.mean():.3f} | {100 * (a.pdr - b.pdr).mean():+.1f} | "
                    f"{(a.energy_used / b.energy_used).mean():.2f} | {(a.jpp / b.jpp).mean():.2f} | "
                    f"{(a.lifetime / b.lifetime).mean():.2f} | {(a.delay - b.delay).mean():+.2f} | "
                    f"{a.tx_per_pkt.mean():.1f} |")
        out.append("")
        # more redundancy, recalled: the 2-retry variant with notices against plain LAQR-E
        out += [f"### {kl}: LAQR-E + memory + 2 retries + notice vs plain LAQR-E (same seeds)", "",
                "| Variant | Sources | ΔPDR (pts) | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) |",
                "|---|---|---|---|---|---|---|"]
        for v in ("pm2", "pm2_n1_126", "pm2_n2_126"):
            for src in sorted(dk.sources.unique()):
                a = dk[(dk.variant == v) & (dk.sources == src)].set_index(key)
                b = dk[(dk.variant == "e") & (dk.sources == src)].set_index(key)
                ix = a.index.intersection(b.index)
                if not len(ix):
                    continue
                a, b = a.loc[ix], b.loc[ix]
                out.append(f"| {LABEL[v].strip()} | {src} | {100 * (a.pdr - b.pdr).mean():+.1f} | "
                           f"{(a.energy_used / b.energy_used).mean():.2f} | {(a.jpp / b.jpp).mean():.2f} | "
                           f"{(a.lifetime / b.lifetime).mean():.2f} | {(a.delay - b.delay).mean():+.2f} |")
        out.append("")
    text = "\n".join(out)
    (R / "ns3_notice_dev_summary.md").write_text("# Delivery notices: development screen\n\n" + text)
    print(text)


if __name__ == "__main__":
    main()
