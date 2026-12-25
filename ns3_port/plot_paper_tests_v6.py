"""The base paper's figures with LAQR-E v6 (docs/41): results/paper_tests/v6_loud/*.csv -> fig06.png ... fig15.png, throughput.png.

Same axes and style as report_paper_tests.py (v4), whose drawing code is used. Each point is the mean of 10 seeds (510-519), with 100
and 150 nodes of 30 (510-539); bars are 95% confidence intervals. Grey: the paper's own QLFR curve, read by eye from its figures.
Usage: python3 ns3_port/plot_paper_tests_v6.py [CSV_DIR OUT_DIR]     (needs pandas, scipy, matplotlib)
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import report_paper_tests as R  # noqa: E402

SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "results/paper_tests/v6_loud"
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else SRC
LOUD, RARE = ("loud.csv", "loud_rare.csv") if (SRC / "loud.csv").exists() else ("paper_v6.csv", "paper_v6_rare.csv")
V6 = "LAQR-E v6 (ours)"


def load(path):
    d = pd.read_csv(path)
    d = d[d.protocol.isin([R.Q, V6, R.B])]
    n = d.groupby(["protocol", "k_s", "speed_mps", "nodes"]).seed.nunique()
    assert (n >= 10).all(), f"{path}: fewer than 10 seeds at {n[n < 10].index[0]}"
    return d


def rare(k=0.05, v=3):
    x = R.DS[np.isclose(R.DS.k_s, k) & np.isclose(R.DS.speed_mps, v)]
    assert x[x.protocol == R.Q].nodes.nunique() == 9
    return [x]


if __name__ == "__main__":
    R.O = V6
    R.COLOR = {R.Q: "#d62728", R.O: "#1f77b4", R.B: "#7f7f7f"}
    R.D, R.DS, R.OUT, R.rare = load(SRC / LOUD), load(SRC / RARE), OUT, rare
    R.main_figures()
    (OUT / "computer_time.png").unlink(missing_ok=True)
    print("figures in", OUT)
