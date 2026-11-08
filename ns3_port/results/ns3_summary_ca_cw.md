# ns-3 evaluation of the collision-aware estimator (UanMacCw MAC)

Seeds 0–9, 100–500 nodes, 50 rounds of 20 s. Configurations were fixed on development seeds 101–103 beforehand. QLFR and LAQR rows come from `ns3_eval_cw.csv` (same settings and binary defaults). Mean ± 95% CI over seeds.

## spread-out sources (J = 3.5 s)

| Protocol | PDR | Delay (s) | Lifetime (s) | Energy (J) | Tx/packet |
|---|---|---|---|---|---|
| QLFR | 0.821 ± 0.007 | 2.466 ± 0.041 | 41,517 ± 644 | 5,168 ± 75 | 43.1 ± 0.8 |
| QLFR + R (1 implicit-ACK retry) | 0.878 ± 0.004 | 2.966 ± 0.106 | 35,815 ± 916 | 5,645 ± 174 | 55.2 ± 2.9 |
| LAQR (beacon estimator) | 0.589 ± 0.013 | 0.947 ± 0.011 | 80,390 ± 1,557 | 2,922 ± 15 | 8.8 ± 0.1 |
| LAQR-CA (collision-aware, ρ = 0.9999) | 0.820 ± 0.006 | 2.473 ± 0.046 | 41,507 ± 696 | 5,158 ± 48 | 42.8 ± 0.7 |
| LAQR-CA+R (ρ = 0.95, 1 retry) | 0.911 ± 0.004 | 3.384 ± 0.068 | 31,824 ± 562 | 6,532 ± 83 | 69.9 ± 1.3 |

| Comparison (paired by seed and density) | ΔPDR | ΔDelay (s) | Lifetime ratio | Energy ratio |
|---|---|---|---|---|
| LAQR-CA (collision-aware, ρ = 0.9999) vs LAQR (beacon estimator) | +0.231 ± 0.012 | +1.526 ± 0.045 | 0.51 ± 0.00 | 1.73 ± 0.01 |
| LAQR-CA (collision-aware, ρ = 0.9999) vs QLFR | -0.001 ± 0.006 | +0.007 ± 0.040 | 1.00 ± 0.01 | 1.00 ± 0.01 |
| LAQR-CA+R (ρ = 0.95, 1 retry) vs QLFR + R (1 implicit-ACK retry) | +0.032 ± 0.004 | +0.418 ± 0.074 | 0.88 ± 0.01 | 1.13 ± 0.02 |
| LAQR-CA+R (ρ = 0.95, 1 retry) vs QLFR | +0.090 ± 0.005 | +0.918 ± 0.051 | 0.77 ± 0.01 | 1.28 ± 0.02 |

Per density (PDR):

| Nodes | QLFR | QLFR + R | LAQR | LAQR-CA | LAQR-CA+R |
|---|---|---|---|---|---|
| 100 | 0.663 | 0.802 | 0.552 | 0.657 | 0.796 |
| 200 | 0.826 | 0.898 | 0.600 | 0.824 | 0.920 |
| 300 | 0.868 | 0.900 | 0.621 | 0.874 | 0.941 |
| 400 | 0.872 | 0.897 | 0.597 | 0.876 | 0.953 |
| 500 | 0.876 | 0.893 | 0.577 | 0.870 | 0.944 |

## simultaneous sources (J = 0.5 s)

| Protocol | PDR | Delay (s) | Lifetime (s) | Energy (J) | Tx/packet |
|---|---|---|---|---|---|
| QLFR | 0.747 ± 0.013 | 2.853 ± 0.045 | 47,279 ± 650 | 4,885 ± 41 | 40.3 ± 0.6 |
| QLFR + R (1 implicit-ACK retry) | 0.852 ± 0.002 | 3.822 ± 0.109 | 34,665 ± 652 | 6,141 ± 121 | 67.7 ± 2.2 |
| LAQR (beacon estimator) | 0.310 ± 0.006 | 1.167 ± 0.014 | 96,141 ± 1,353 | 2,599 ± 13 | 5.7 ± 0.1 |
| LAQR-CA (collision-aware, ρ = 0.9999) | 0.747 ± 0.012 | 2.836 ± 0.040 | 47,713 ± 802 | 4,834 ± 35 | 39.4 ± 0.6 |
| LAQR-CA+R (ρ = 0.95, 1 retry) | 0.874 ± 0.007 | 3.920 ± 0.064 | 32,923 ± 692 | 6,479 ± 80 | 72.3 ± 1.0 |

| Comparison (paired by seed and density) | ΔPDR | ΔDelay (s) | Lifetime ratio | Energy ratio |
|---|---|---|---|---|
| LAQR-CA (collision-aware, ρ = 0.9999) vs LAQR (beacon estimator) | +0.438 ± 0.010 | +1.669 ± 0.037 | 0.49 ± 0.00 | 1.81 ± 0.01 |
| LAQR-CA (collision-aware, ρ = 0.9999) vs QLFR | +0.000 ± 0.008 | -0.018 ± 0.037 | 1.01 ± 0.01 | 0.99 ± 0.01 |
| LAQR-CA+R (ρ = 0.95, 1 retry) vs QLFR + R (1 implicit-ACK retry) | +0.022 ± 0.008 | +0.098 ± 0.071 | 0.95 ± 0.01 | 1.04 ± 0.01 |
| LAQR-CA+R (ρ = 0.95, 1 retry) vs QLFR | +0.127 ± 0.012 | +1.067 ± 0.041 | 0.71 ± 0.01 | 1.36 ± 0.01 |

Per density (PDR):

| Nodes | QLFR | QLFR + R | LAQR | LAQR-CA | LAQR-CA+R |
|---|---|---|---|---|---|
| 100 | 0.514 | 0.695 | 0.278 | 0.497 | 0.704 |
| 200 | 0.727 | 0.874 | 0.321 | 0.748 | 0.876 |
| 300 | 0.821 | 0.901 | 0.342 | 0.826 | 0.924 |
| 400 | 0.831 | 0.894 | 0.314 | 0.832 | 0.936 |
| 500 | 0.842 | 0.896 | 0.295 | 0.834 | 0.931 |

