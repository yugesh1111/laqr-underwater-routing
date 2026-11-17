# Delivery-energy trade-off: QLFR with every fixed list length vs LAQR-CB across ρ (ns-3)

300 nodes, spread-out traffic, ALOHA, evaluation seeds 0–9. QLFR fixed L uses `--fixedL` (no list adaptation); QLFR adaptive is the base paper's rule (P_th = 0.90). Mean ± 95% CI over seeds.

**Equal-energy gain:** per seed, QLFR's fixed-L curve is interpolated at the energy the protocol used; the column is the paired PDR difference (positive = above QLFR's best achievable curve).

## 2 sources

| Protocol | Setting | PDR | Energy (J) | Tx/packet | Delay (s) | Equal-energy ΔPDR vs QLFR curve | Seeds |
|---|---|---|---|---|---|---|---|
| QLFR fixed L | L = 1 | 0.727 ± 0.052 | 2,245 | 5.8 | 0.66 | (the curve) | 10 |
| QLFR fixed L | L = 2 | 0.824 ± 0.034 | 2,405 | 11.0 | 0.75 | (the curve) | 10 |
| QLFR fixed L | L = 3 | 0.887 ± 0.023 | 2,605 | 17.8 | 0.86 | (the curve) | 10 |
| QLFR fixed L | L = 4 | 0.932 ± 0.014 | 2,829 | 25.8 | 0.94 | (the curve) | 10 |
| QLFR fixed L | L = 6 | 0.961 ± 0.017 | 3,323 | 44.3 | 1.15 | (the curve) | 10 |
| QLFR fixed L | L = 8 | 0.981 ± 0.010 | 3,746 | 60.1 | 1.21 | (the curve) | 10 |
| QLFR (adaptive, P_th = 0.90) |  | 0.894 ± 0.007 | 2,864 | 27.9 | 0.95 | -0.031 ± 0.022 (10/10 in range) | 10 |
| LAQR-CA (ρ = 0.9999) |  | 0.964 ± 0.016 | 3,451 | 49.2 | 1.16 | -0.004 ± 0.020 (10/10 in range) | 10 |
| LAQR-CB | ρ = 0.9 | 0.738 ± 0.052 | 2,270 | 6.6 | 0.68 | -0.005 ± 0.012 (10/10 in range) | 10 |
| LAQR-CB | ρ = 0.99 | 0.898 ± 0.028 | 2,790 | 23.9 | 0.93 | -0.024 ± 0.023 (10/10 in range) | 10 |
| LAQR-CB | ρ = 0.999 | 0.952 ± 0.023 | 3,210 | 39.9 | 1.08 | -0.000 ± 0.030 (10/10 in range) | 10 |
| LAQR-CB | ρ = 0.9999 | 0.963 ± 0.014 | 3,411 | 47.5 | 1.16 | -0.004 ± 0.019 (10/10 in range) | 10 |

## 5 sources

| Protocol | Setting | PDR | Energy (J) | Tx/packet | Delay (s) | Equal-energy ΔPDR vs QLFR curve | Seeds |
|---|---|---|---|---|---|---|---|
| QLFR fixed L | L = 1 | 0.501 ± 0.031 | 2,448 | 4.5 | 0.64 | (the curve) | 10 |
| QLFR fixed L | L = 2 | 0.605 ± 0.025 | 2,713 | 8.1 | 0.79 | (the curve) | 10 |
| QLFR fixed L | L = 3 | 0.675 ± 0.023 | 3,036 | 13.0 | 1.01 | (the curve) | 10 |
| QLFR fixed L | L = 4 | 0.736 ± 0.020 | 3,379 | 18.6 | 1.29 | (the curve) | 10 |
| QLFR fixed L | L = 6 | 0.813 ± 0.020 | 4,096 | 31.5 | 1.81 | (the curve) | 10 |
| QLFR fixed L | L = 8 | 0.848 ± 0.014 | 4,757 | 43.4 | 2.13 | (the curve) | 10 |
| QLFR (adaptive, P_th = 0.90) |  | 0.844 ± 0.015 | 4,617 | 41.1 | 2.07 | +0.003 ± 0.019 (10/10 in range) | 10 |
| LAQR-CA (ρ = 0.9999) |  | 0.836 ± 0.016 | 4,581 | 40.2 | 2.06 | -0.003 ± 0.012 (10/10 in range) | 10 |
| LAQR-CB | ρ = 0.9 | 0.612 ± 0.020 | 2,859 | 9.8 | 0.93 | -0.025 ± 0.016 (10/10 in range) | 10 |
| LAQR-CB | ρ = 0.99 | 0.790 ± 0.017 | 4,079 | 30.3 | 1.75 | -0.020 ± 0.015 (10/10 in range) | 10 |
| LAQR-CB | ρ = 0.999 | 0.807 ± 0.019 | 4,381 | 35.8 | 1.91 | -0.022 ± 0.019 (10/10 in range) | 10 |
| LAQR-CB | ρ = 0.9999 | 0.816 ± 0.019 | 4,485 | 37.9 | 1.97 | -0.018 ± 0.017 (10/10 in range) | 10 |

## Hop-level loss correlation (LAQR-CB, ρ = 0.999, 300 nodes, seeds 0–4)

For every packet sent to a list without a sink: observed = fraction of packets that **no** listed candidate decoded (ns-3 ground truth); predicted = Π(1 − p) over the list, with p the list rule's own corrected estimate, or the true per-link reception rate (assuming independent losses). Ratio > 1 means losses are positively correlated: candidates fail together more often than independence predicts.

| Sources | Hops | Observed hop failure | Predicted (rule's estimates) | Predicted (true marginals) | Observed / predicted (true) | Seeds |
|---|---|---|---|---|---|---|
| 1 | 5,573 | 0.079 ± 0.009 | 0.056 ± 0.012 | 0.103 ± 0.004 | 0.77 ± 0.09 | 5 |
| 2 | 14,389 | 0.098 ± 0.004 | 0.120 ± 0.008 | 0.080 ± 0.006 | 1.22 ± 0.11 | 5 |
| 5 | 35,118 | 0.157 ± 0.011 | 0.201 ± 0.010 | 0.078 ± 0.004 | 2.01 ± 0.14 | 5 |
| 10 | 50,867 | 0.215 ± 0.005 | 0.278 ± 0.007 | 0.089 ± 0.004 | 2.42 ± 0.16 | 5 |
