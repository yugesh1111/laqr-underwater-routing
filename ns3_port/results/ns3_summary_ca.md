# ns-3 evaluation of the collision-aware estimator (ALOHA MAC)

Seeds 0–9, 100–500 nodes, 50 rounds of 20 s. Configurations were fixed on development seeds 101–103 beforehand. QLFR and LAQR rows come from `ns3_eval.csv` (same settings and binary defaults). Mean ± 95% CI over seeds.

## spread-out sources (J = 3.5 s)

| Protocol | PDR | Delay (s) | Lifetime (s) | Energy (J) | Tx/packet |
|---|---|---|---|---|---|
| QLFR | 0.800 ± 0.008 | 1.997 ± 0.036 | 46,045 ± 549 | 4,663 ± 39 | 37.5 ± 0.6 |
| QLFR + R (1 implicit-ACK retry) | 0.870 ± 0.005 | 2.600 ± 0.073 | 36,796 ± 1,120 | 5,457 ± 109 | 54.6 ± 1.8 |
| LAQR (beacon estimator) | 0.572 ± 0.015 | 0.825 ± 0.011 | 83,316 ± 1,307 | 2,808 ± 17 | 8.3 ± 0.1 |
| LAQR-CA (collision-aware, ρ = 0.9999) | 0.793 ± 0.008 | 1.975 ± 0.033 | 46,078 ± 891 | 4,607 ± 34 | 36.4 ± 0.2 |
| LAQR-CA+R (ρ = 0.95, 1 retry) | 0.895 ± 0.007 | 2.691 ± 0.064 | 34,770 ± 836 | 5,787 ± 67 | 58.4 ± 1.0 |

| Comparison (paired by seed and density) | ΔPDR | ΔDelay (s) | Lifetime ratio | Energy ratio |
|---|---|---|---|---|
| LAQR-CA (collision-aware, ρ = 0.9999) vs LAQR (beacon estimator) | +0.221 ± 0.013 | +1.150 ± 0.030 | 0.55 ± 0.01 | 1.61 ± 0.01 |
| LAQR-CA (collision-aware, ρ = 0.9999) vs QLFR | -0.007 ± 0.009 | -0.022 ± 0.026 | 1.00 ± 0.02 | 0.99 ± 0.01 |
| LAQR-CA+R (ρ = 0.95, 1 retry) vs QLFR + R (1 implicit-ACK retry) | +0.025 ± 0.007 | +0.090 ± 0.038 | 0.94 ± 0.01 | 1.04 ± 0.01 |
| LAQR-CA+R (ρ = 0.95, 1 retry) vs QLFR | +0.095 ± 0.009 | +0.694 ± 0.051 | 0.76 ± 0.01 | 1.26 ± 0.01 |

Per density (PDR):

| Nodes | QLFR | QLFR + R | LAQR | LAQR-CA | LAQR-CA+R |
|---|---|---|---|---|---|
| 100 | 0.637 | 0.768 | 0.521 | 0.640 | 0.772 |
| 200 | 0.800 | 0.891 | 0.588 | 0.782 | 0.906 |
| 300 | 0.844 | 0.892 | 0.596 | 0.836 | 0.926 |
| 400 | 0.862 | 0.900 | 0.590 | 0.854 | 0.944 |
| 500 | 0.858 | 0.899 | 0.562 | 0.853 | 0.926 |

## simultaneous sources (J = 0.5 s)

| Protocol | PDR | Delay (s) | Lifetime (s) | Energy (J) | Tx/packet |
|---|---|---|---|---|---|
| QLFR | 0.703 ± 0.010 | 2.296 ± 0.057 | 53,760 ± 1,069 | 4,294 ± 42 | 33.2 ± 0.5 |
| QLFR + R (1 implicit-ACK retry) | 0.838 ± 0.006 | 3.202 ± 0.081 | 37,246 ± 712 | 5,645 ± 106 | 61.3 ± 1.6 |
| LAQR (beacon estimator) | 0.250 ± 0.008 | 0.938 ± 0.011 | 101,465 ± 1,318 | 2,452 ± 14 | 4.9 ± 0.1 |
| LAQR-CA (collision-aware, ρ = 0.9999) | 0.703 ± 0.012 | 2.295 ± 0.047 | 54,365 ± 590 | 4,236 ± 35 | 32.1 ± 0.4 |
| LAQR-CA+R (ρ = 0.95, 1 retry) | 0.842 ± 0.008 | 3.211 ± 0.072 | 37,720 ± 903 | 5,636 ± 51 | 59.3 ± 0.8 |

| Comparison (paired by seed and density) | ΔPDR | ΔDelay (s) | Lifetime ratio | Energy ratio |
|---|---|---|---|---|
| LAQR-CA (collision-aware, ρ = 0.9999) vs LAQR (beacon estimator) | +0.454 ± 0.008 | +1.357 ± 0.048 | 0.53 ± 0.01 | 1.70 ± 0.01 |
| LAQR-CA (collision-aware, ρ = 0.9999) vs QLFR | +0.000 ± 0.009 | -0.001 ± 0.035 | 1.01 ± 0.02 | 0.99 ± 0.01 |
| LAQR-CA+R (ρ = 0.95, 1 retry) vs QLFR + R (1 implicit-ACK retry) | +0.004 ± 0.007 | +0.009 ± 0.057 | 1.01 ± 0.02 | 0.99 ± 0.01 |
| LAQR-CA+R (ρ = 0.95, 1 retry) vs QLFR | +0.139 ± 0.009 | +0.914 ± 0.051 | 0.71 ± 0.01 | 1.34 ± 0.01 |

Per density (PDR):

| Nodes | QLFR | QLFR + R | LAQR | LAQR-CA | LAQR-CA+R |
|---|---|---|---|---|---|
| 100 | 0.462 | 0.674 | 0.214 | 0.468 | 0.658 |
| 200 | 0.699 | 0.854 | 0.246 | 0.685 | 0.853 |
| 300 | 0.767 | 0.889 | 0.267 | 0.772 | 0.893 |
| 400 | 0.797 | 0.885 | 0.261 | 0.794 | 0.904 |
| 500 | 0.791 | 0.888 | 0.260 | 0.797 | 0.902 |

