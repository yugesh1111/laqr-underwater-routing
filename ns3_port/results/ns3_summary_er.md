# Final LAQR-E against the base paper (ns-3, ALOHA)

LAQR-E has four parts:

- rank-attributed per-hop lists (ρ = 0.95);
- routing state carried in data headers, with beacons every 2nd round;
- a learned link-survival model;
- one implicit-ACK retransmission when no forward is overheard.

Settings were chosen on development seeds 101–103 (`ns3_retx_dev.csv`).

The baselines are QLFR as published (beacon every round, no retransmission) and QLFR given the same retransmission. All three are run on the evaluation seeds 0–9 and on **fresh seeds 200–209**, which no earlier experiment had used.

Verdicts use 95% CIs over 10 seeds (paired by seed and topology). J/pkt = network energy per delivered packet.

Consistency check: 90 of 90 QLFR runs on seeds 0–9 reproduce the committed earlier results exactly.

## Evaluation seeds 0–9

| Scenario | Baseline | ΔPDR | Energy ratio | J/pkt ratio | Lifetime ratio | ΔDelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | QLFR (base paper, as published) | +0.093 ± 0.008 | 0.97 ± 0.01 | 0.89 ± 0.01 | 0.91 ± 0.02 | +0.73 | **better on both** |
| Density 100–500, spread-out | QLFR + same retransmission | +0.023 ± 0.005 | 0.83 ± 0.01 | 0.81 ± 0.01 | 1.14 ± 0.03 | +0.13 | **better on both** |
| Density 100–500, spread-out | QLFR + same sparse beacons + same retransmission | +0.023 ± 0.008 | 1.03 ± 0.02 | 0.99 ± 0.02 | 1.00 ± 0.02 | +0.07 | higher PDR, more energy |
| Density 100–500, simultaneous | QLFR (base paper, as published) | +0.144 ± 0.009 | 1.03 ± 0.01 | 0.89 ± 0.01 | 0.82 ± 0.02 | +0.86 | **higher PDR, less energy per delivered packet** |
| Density 100–500, simultaneous | QLFR + same retransmission | +0.009 ± 0.010 | 0.79 ± 0.01 | 0.78 ± 0.01 | 1.19 ± 0.02 | -0.05 | same PDR, less energy |
| Density 100–500, simultaneous | QLFR + same sparse beacons + same retransmission | -0.001 ± 0.007 | 0.97 ± 0.01 | 0.97 ± 0.01 | 1.04 ± 0.02 | -0.01 | same PDR, less energy |
| 1 source | QLFR (base paper, as published) | +0.008 ± 0.038 | 0.72 ± 0.05 | 0.72 ± 0.05 | 1.27 ± 0.12 | +0.35 | same PDR, less energy |
| 1 source | QLFR + same retransmission | +0.002 ± 0.037 | 0.72 ± 0.05 | 0.72 ± 0.04 | 1.27 ± 0.13 | +0.37 | same PDR, less energy |
| 1 source | QLFR + same sparse beacons + same retransmission | +0.066 ± 0.043 | 0.89 ± 0.05 | 0.83 ± 0.05 | 1.18 ± 0.11 | +0.10 | **better on both** |
| 2 sources | QLFR (base paper, as published) | +0.069 ± 0.020 | 0.84 ± 0.06 | 0.78 ± 0.05 | 1.06 ± 0.11 | +0.46 | **better on both** |
| 2 sources | QLFR + same retransmission | +0.047 ± 0.016 | 0.90 ± 0.08 | 0.86 ± 0.07 | 0.98 ± 0.11 | +0.51 | **better on both** |
| 2 sources | QLFR + same sparse beacons + same retransmission | +0.069 ± 0.022 | 1.01 ± 0.06 | 0.94 ± 0.05 | 1.00 ± 0.08 | +0.10 | **higher PDR, less energy per delivered packet** |
| 5 sources | QLFR (base paper, as published) | +0.094 ± 0.020 | 0.97 ± 0.02 | 0.87 ± 0.03 | 0.96 ± 0.04 | +0.72 | **better on both** |
| 5 sources | QLFR + same retransmission | +0.046 ± 0.014 | 0.84 ± 0.04 | 0.79 ± 0.03 | 1.12 ± 0.06 | +0.20 | **better on both** |
| 5 sources | QLFR + same sparse beacons + same retransmission | +0.041 ± 0.012 | 1.06 ± 0.02 | 1.02 ± 0.02 | 0.94 ± 0.03 | +0.16 | higher PDR, more energy |
| 10 sources | QLFR (base paper, as published) | +0.142 ± 0.019 | 1.14 ± 0.01 | 0.93 ± 0.03 | 0.81 ± 0.05 | +1.60 | **higher PDR, less energy per delivered packet** |
| 10 sources | QLFR + same retransmission | +0.005 ± 0.010 | 0.81 ± 0.01 | 0.81 ± 0.01 | 1.15 ± 0.06 | -0.30 | same PDR, less energy |
| 10 sources | QLFR + same sparse beacons + same retransmission | +0.006 ± 0.016 | 0.99 ± 0.02 | 0.98 ± 0.01 | 1.01 ± 0.05 | -0.00 | no significant difference |
| 1 m/s | QLFR (base paper, as published) | +0.102 ± 0.020 | 0.96 ± 0.03 | 0.86 ± 0.03 | 0.94 ± 0.05 | +0.22 | **better on both** |
| 1 m/s | QLFR + same retransmission | +0.067 ± 0.007 | 0.86 ± 0.04 | 0.80 ± 0.04 | 1.03 ± 0.05 | -0.09 | **better on both** |
| 1 m/s | QLFR + same sparse beacons + same retransmission | +0.065 ± 0.009 | 1.16 ± 0.05 | 1.09 ± 0.04 | 0.86 ± 0.05 | +0.24 | higher PDR, more energy |
| 5 m/s | QLFR (base paper, as published) | +0.053 ± 0.019 | 0.96 ± 0.02 | 0.91 ± 0.02 | 0.98 ± 0.04 | +0.91 | **better on both** |
| 5 m/s | QLFR + same retransmission | +0.009 ± 0.008 | 0.83 ± 0.02 | 0.82 ± 0.02 | 1.16 ± 0.05 | +0.37 | **better on both** |
| 5 m/s | QLFR + same sparse beacons + same retransmission | +0.016 ± 0.011 | 0.98 ± 0.02 | 0.97 ± 0.02 | 1.03 ± 0.04 | +0.00 | **higher PDR, less energy per delivered packet** |

Absolute values:

| Scenario | Protocol | PDR | Delay (s) | Energy (J) | J/pkt | Lifetime (s) |
|---|---|---|---|---|---|---|
| Density 100–500, spread-out | QLFR (base paper, as published) | 0.800 ± 0.008 | 2.00 | 4,663 | 22.3 | 46,045 |
| Density 100–500, spread-out | QLFR + same retransmission | 0.870 ± 0.005 | 2.60 | 5,457 | 24.5 | 36,796 |
| Density 100–500, spread-out | QLFR + same sparse beacons + same retransmission | 0.870 ± 0.005 | 2.66 | 4,421 | 19.9 | 42,028 |
| Density 100–500, spread-out | LAQR-E (ours) | 0.893 ± 0.004 | 2.73 | 4,537 | 19.8 | 41,822 |
| Density 100–500, simultaneous | QLFR (base paper, as published) | 0.703 ± 0.010 | 2.30 | 4,294 | 22.8 | 53,760 |
| Density 100–500, simultaneous | QLFR + same retransmission | 0.838 ± 0.006 | 3.20 | 5,645 | 25.9 | 37,246 |
| Density 100–500, simultaneous | QLFR + same sparse beacons + same retransmission | 0.849 ± 0.005 | 3.16 | 4,552 | 20.7 | 42,525 |
| Density 100–500, simultaneous | LAQR-E (ours) | 0.847 ± 0.008 | 3.15 | 4,436 | 20.2 | 44,319 |
| 1 source | QLFR (base paper, as published) | 0.952 ± 0.029 | 0.74 | 2,314 | 48.8 | 94,051 |
| 1 source | QLFR + same retransmission | 0.958 ± 0.027 | 0.72 | 2,324 | 48.7 | 94,063 |
| 1 source | QLFR + same sparse beacons + same retransmission | 0.894 ± 0.007 | 0.99 | 1,881 | 42.1 | 101,247 |
| 1 source | LAQR-E (ours) | 0.960 ± 0.042 | 1.09 | 1,657 | 34.6 | 117,718 |
| 2 sources | QLFR (base paper, as published) | 0.894 ± 0.007 | 0.95 | 2,864 | 32.0 | 71,747 |
| 2 sources | QLFR + same retransmission | 0.916 ± 0.011 | 0.90 | 2,680 | 29.3 | 77,904 |
| 2 sources | QLFR + same sparse beacons + same retransmission | 0.894 ± 0.008 | 1.32 | 2,370 | 26.5 | 75,178 |
| 2 sources | LAQR-E (ours) | 0.963 ± 0.019 | 1.41 | 2,380 | 24.7 | 74,803 |
| 5 sources | QLFR (base paper, as published) | 0.844 ± 0.015 | 2.07 | 4,617 | 21.9 | 39,930 |
| 5 sources | QLFR + same retransmission | 0.892 ± 0.008 | 2.59 | 5,391 | 24.2 | 34,276 |
| 5 sources | QLFR + same sparse beacons + same retransmission | 0.897 ± 0.005 | 2.64 | 4,222 | 18.8 | 40,385 |
| 5 sources | LAQR-E (ours) | 0.938 ± 0.010 | 2.80 | 4,489 | 19.1 | 38,151 |
| 10 sources | QLFR (base paper, as published) | 0.615 ± 0.011 | 2.80 | 5,186 | 16.9 | 36,782 |
| 10 sources | QLFR + same retransmission | 0.751 ± 0.015 | 4.70 | 7,291 | 19.4 | 25,811 |
| 10 sources | QLFR + same sparse beacons + same retransmission | 0.751 ± 0.024 | 4.40 | 5,967 | 15.9 | 29,297 |
| 10 sources | LAQR-E (ours) | 0.757 ± 0.020 | 4.40 | 5,911 | 15.6 | 29,643 |
| 1 m/s | QLFR (base paper, as published) | 0.860 ± 0.016 | 2.00 | 4,519 | 21.0 | 35,595 |
| 1 m/s | QLFR + same retransmission | 0.895 ± 0.004 | 2.32 | 5,049 | 22.6 | 32,540 |
| 1 m/s | QLFR + same sparse beacons + same retransmission | 0.898 ± 0.005 | 1.98 | 3,730 | 16.6 | 39,072 |
| 1 m/s | LAQR-E (ours) | 0.962 ± 0.006 | 2.23 | 4,331 | 18.0 | 33,424 |
| 5 m/s | QLFR (base paper, as published) | 0.853 ± 0.018 | 2.11 | 4,655 | 21.8 | 44,785 |
| 5 m/s | QLFR + same retransmission | 0.897 ± 0.005 | 2.64 | 5,422 | 24.2 | 37,736 |
| 5 m/s | QLFR + same sparse beacons + same retransmission | 0.890 ± 0.005 | 3.01 | 4,553 | 20.5 | 42,397 |
| 5 m/s | LAQR-E (ours) | 0.906 ± 0.010 | 3.01 | 4,476 | 19.8 | 43,633 |

## Fresh seeds 200–209

| Scenario | Baseline | ΔPDR | Energy ratio | J/pkt ratio | Lifetime ratio | ΔDelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | QLFR (base paper, as published) | +0.102 ± 0.010 | 0.97 ± 0.01 | 0.88 ± 0.02 | 0.89 ± 0.03 | +0.74 | **better on both** |
| Density 100–500, spread-out | QLFR + same retransmission | +0.030 ± 0.009 | 0.82 ± 0.02 | 0.80 ± 0.02 | 1.13 ± 0.04 | +0.12 | **better on both** |
| Density 100–500, spread-out | QLFR + same sparse beacons + same retransmission | +0.025 ± 0.005 | 1.03 ± 0.02 | 0.99 ± 0.02 | 1.00 ± 0.02 | +0.06 | higher PDR, more energy |
| Density 100–500, simultaneous | QLFR (base paper, as published) | +0.156 ± 0.012 | 1.03 ± 0.01 | 0.88 ± 0.02 | 0.80 ± 0.03 | +0.90 | **higher PDR, less energy per delivered packet** |
| Density 100–500, simultaneous | QLFR + same retransmission | +0.018 ± 0.006 | 0.79 ± 0.02 | 0.78 ± 0.02 | 1.15 ± 0.03 | -0.02 | **better on both** |
| Density 100–500, simultaneous | QLFR + same sparse beacons + same retransmission | +0.006 ± 0.006 | 0.98 ± 0.01 | 0.97 ± 0.01 | 1.02 ± 0.02 | +0.05 | same PDR, less energy |
| 1 source | QLFR (base paper, as published) | +0.026 ± 0.022 | 0.71 ± 0.05 | 0.69 ± 0.05 | 1.31 ± 0.17 | +0.39 | **better on both** |
| 1 source | QLFR + same retransmission | +0.026 ± 0.024 | 0.70 ± 0.04 | 0.68 ± 0.04 | 1.32 ± 0.16 | +0.37 | **better on both** |
| 1 source | QLFR + same sparse beacons + same retransmission | +0.066 ± 0.027 | 0.89 ± 0.03 | 0.83 ± 0.03 | 1.18 ± 0.06 | +0.10 | **better on both** |
| 2 sources | QLFR (base paper, as published) | +0.075 ± 0.014 | 0.86 ± 0.06 | 0.79 ± 0.05 | 1.00 ± 0.08 | +0.50 | **better on both** |
| 2 sources | QLFR + same retransmission | +0.054 ± 0.018 | 0.94 ± 0.06 | 0.89 ± 0.05 | 0.89 ± 0.08 | +0.58 | **better on both** |
| 2 sources | QLFR + same sparse beacons + same retransmission | +0.075 ± 0.009 | 0.99 ± 0.05 | 0.91 ± 0.04 | 1.02 ± 0.05 | +0.08 | **higher PDR, less energy per delivered packet** |
| 5 sources | QLFR (base paper, as published) | +0.097 ± 0.023 | 0.96 ± 0.03 | 0.86 ± 0.03 | 0.97 ± 0.06 | +0.60 | **better on both** |
| 5 sources | QLFR + same retransmission | +0.035 ± 0.010 | 0.80 ± 0.04 | 0.77 ± 0.04 | 1.18 ± 0.07 | -0.01 | **better on both** |
| 5 sources | QLFR + same sparse beacons + same retransmission | +0.038 ± 0.008 | 1.07 ± 0.05 | 1.02 ± 0.05 | 0.96 ± 0.07 | +0.14 | higher PDR, more energy |
| 10 sources | QLFR (base paper, as published) | +0.153 ± 0.015 | 1.16 ± 0.02 | 0.92 ± 0.03 | 0.82 ± 0.05 | +1.64 | **higher PDR, less energy per delivered packet** |
| 10 sources | QLFR + same retransmission | +0.028 ± 0.013 | 0.83 ± 0.01 | 0.80 ± 0.02 | 1.14 ± 0.05 | -0.20 | **better on both** |
| 10 sources | QLFR + same sparse beacons + same retransmission | -0.010 ± 0.013 | 0.99 ± 0.02 | 1.00 ± 0.02 | 1.05 ± 0.03 | -0.10 | no significant difference |
| 1 m/s | QLFR (base paper, as published) | +0.098 ± 0.014 | 0.94 ± 0.04 | 0.84 ± 0.04 | 0.95 ± 0.05 | +0.24 | **better on both** |
| 1 m/s | QLFR + same retransmission | +0.058 ± 0.015 | 0.85 ± 0.05 | 0.80 ± 0.04 | 1.06 ± 0.06 | -0.07 | **better on both** |
| 1 m/s | QLFR + same sparse beacons + same retransmission | +0.059 ± 0.015 | 1.16 ± 0.06 | 1.08 ± 0.05 | 0.86 ± 0.04 | +0.25 | higher PDR, more energy |
| 5 m/s | QLFR (base paper, as published) | +0.071 ± 0.022 | 0.96 ± 0.02 | 0.88 ± 0.03 | 0.99 ± 0.06 | +0.86 | **better on both** |
| 5 m/s | QLFR + same retransmission | +0.009 ± 0.012 | 0.80 ± 0.04 | 0.79 ± 0.04 | 1.21 ± 0.09 | +0.23 | same PDR, less energy |
| 5 m/s | QLFR + same sparse beacons + same retransmission | +0.009 ± 0.011 | 0.97 ± 0.02 | 0.96 ± 0.02 | 1.05 ± 0.04 | -0.01 | same PDR, less energy |

Absolute values:

| Scenario | Protocol | PDR | Delay (s) | Energy (J) | J/pkt | Lifetime (s) |
|---|---|---|---|---|---|---|
| Density 100–500, spread-out | QLFR (base paper, as published) | 0.792 ± 0.007 | 1.99 | 4,670 | 22.5 | 46,850 |
| Density 100–500, spread-out | QLFR + same retransmission | 0.864 ± 0.007 | 2.61 | 5,520 | 24.9 | 37,054 |
| Density 100–500, spread-out | QLFR + same sparse beacons + same retransmission | 0.869 ± 0.005 | 2.67 | 4,417 | 19.9 | 41,808 |
| Density 100–500, spread-out | LAQR-E (ours) | 0.894 ± 0.005 | 2.73 | 4,543 | 19.8 | 41,821 |
| Density 100–500, simultaneous | QLFR (base paper, as published) | 0.695 ± 0.013 | 2.28 | 4,314 | 23.0 | 54,949 |
| Density 100–500, simultaneous | QLFR + same retransmission | 0.832 ± 0.005 | 3.21 | 5,641 | 25.9 | 38,141 |
| Density 100–500, simultaneous | QLFR + same sparse beacons + same retransmission | 0.844 ± 0.005 | 3.13 | 4,539 | 20.8 | 42,879 |
| Density 100–500, simultaneous | LAQR-E (ours) | 0.851 ± 0.007 | 3.18 | 4,457 | 20.2 | 43,847 |
| 1 source | QLFR (base paper, as published) | 0.938 ± 0.027 | 0.73 | 2,380 | 51.0 | 92,962 |
| 1 source | QLFR + same retransmission | 0.938 ± 0.025 | 0.75 | 2,388 | 51.1 | 91,914 |
| 1 source | QLFR + same sparse beacons + same retransmission | 0.898 ± 0.005 | 1.02 | 1,880 | 41.9 | 100,982 |
| 1 source | LAQR-E (ours) | 0.964 ± 0.026 | 1.12 | 1,663 | 34.6 | 118,594 |
| 2 sources | QLFR (base paper, as published) | 0.900 ± 0.008 | 0.92 | 2,864 | 31.8 | 72,294 |
| 2 sources | QLFR + same retransmission | 0.921 ± 0.012 | 0.84 | 2,608 | 28.3 | 81,321 |
| 2 sources | QLFR + same sparse beacons + same retransmission | 0.900 ± 0.007 | 1.34 | 2,469 | 27.4 | 70,708 |
| 2 sources | LAQR-E (ours) | 0.975 ± 0.010 | 1.42 | 2,439 | 25.0 | 71,660 |
| 5 sources | QLFR (base paper, as published) | 0.837 ± 0.022 | 2.17 | 4,652 | 22.3 | 40,390 |
| 5 sources | QLFR + same retransmission | 0.898 ± 0.005 | 2.78 | 5,547 | 24.7 | 33,268 |
| 5 sources | QLFR + same sparse beacons + same retransmission | 0.896 ± 0.005 | 2.63 | 4,183 | 18.7 | 40,781 |
| 5 sources | LAQR-E (ours) | 0.934 ± 0.009 | 2.77 | 4,449 | 19.1 | 39,113 |
| 10 sources | QLFR (base paper, as published) | 0.600 ± 0.022 | 2.73 | 5,149 | 17.2 | 37,320 |
| 10 sources | QLFR + same retransmission | 0.725 ± 0.024 | 4.56 | 7,180 | 19.8 | 26,865 |
| 10 sources | QLFR + same sparse beacons + same retransmission | 0.763 ± 0.012 | 4.47 | 6,037 | 15.8 | 28,989 |
| 10 sources | LAQR-E (ours) | 0.753 ± 0.017 | 4.37 | 5,955 | 15.8 | 30,529 |
| 1 m/s | QLFR (base paper, as published) | 0.856 ± 0.018 | 2.04 | 4,621 | 21.6 | 34,989 |
| 1 m/s | QLFR + same retransmission | 0.896 ± 0.003 | 2.35 | 5,117 | 22.8 | 31,369 |
| 1 m/s | QLFR + same sparse beacons + same retransmission | 0.896 ± 0.005 | 2.03 | 3,757 | 16.8 | 38,935 |
| 1 m/s | LAQR-E (ours) | 0.955 ± 0.015 | 2.28 | 4,320 | 18.1 | 33,166 |
| 5 m/s | QLFR (base paper, as published) | 0.834 ± 0.019 | 2.19 | 4,644 | 22.3 | 44,095 |
| 5 m/s | QLFR + same retransmission | 0.896 ± 0.005 | 2.83 | 5,614 | 25.1 | 36,419 |
| 5 m/s | QLFR + same sparse beacons + same retransmission | 0.896 ± 0.005 | 3.07 | 4,590 | 20.5 | 41,784 |
| 5 m/s | LAQR-E (ours) | 0.905 ± 0.011 | 3.06 | 4,451 | 19.7 | 43,619 |

## UanMacCw MAC, seeds 0–9 (no re-tuning)

| Scenario | Baseline | ΔPDR | Energy ratio | J/pkt ratio | Lifetime ratio | ΔDelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | QLFR (base paper, as published) | +0.086 ± 0.012 | 0.96 ± 0.02 | 0.88 ± 0.02 | 0.92 ± 0.02 | +0.63 | **better on both** |
| Density 100–500, spread-out | QLFR + same retransmission | +0.029 ± 0.008 | 0.88 ± 0.02 | 0.84 ± 0.02 | 1.06 ± 0.02 | +0.14 | **better on both** |
| Density 100–500, spread-out | QLFR + same sparse beacons + same retransmission | +0.033 ± 0.003 | 1.07 ± 0.02 | 1.03 ± 0.01 | 0.95 ± 0.02 | +0.11 | higher PDR, more energy |
| Density 100–500, simultaneous | QLFR (base paper, as published) | +0.128 ± 0.016 | 1.01 ± 0.01 | 0.89 ± 0.01 | 0.85 ± 0.02 | +0.73 | **higher PDR, less energy per delivered packet** |
| Density 100–500, simultaneous | QLFR + same retransmission | +0.023 ± 0.005 | 0.80 ± 0.01 | 0.78 ± 0.01 | 1.15 ± 0.02 | -0.24 | **better on both** |
| Density 100–500, simultaneous | QLFR + same sparse beacons + same retransmission | +0.017 ± 0.005 | 1.03 ± 0.02 | 1.00 ± 0.02 | 0.99 ± 0.02 | +0.09 | higher PDR, more energy |

Absolute values:

| Scenario | Protocol | PDR | Delay (s) | Energy (J) | J/pkt | Lifetime (s) |
|---|---|---|---|---|---|---|
| Density 100–500, spread-out | QLFR (base paper, as published) | 0.821 ± 0.007 | 2.47 | 5,168 | 24.2 | 41,517 |
| Density 100–500, spread-out | QLFR + same retransmission | 0.878 ± 0.004 | 2.97 | 5,645 | 25.3 | 35,815 |
| Density 100–500, spread-out | QLFR + same sparse beacons + same retransmission | 0.874 ± 0.006 | 2.99 | 4,622 | 20.8 | 40,197 |
| Density 100–500, spread-out | LAQR-E (ours) | 0.907 ± 0.006 | 3.10 | 4,962 | 21.3 | 38,085 |
| Density 100–500, simultaneous | QLFR (base paper, as published) | 0.747 ± 0.013 | 2.85 | 4,885 | 24.4 | 47,279 |
| Density 100–500, simultaneous | QLFR + same retransmission | 0.852 ± 0.002 | 3.82 | 6,141 | 27.8 | 34,665 |
| Density 100–500, simultaneous | QLFR + same sparse beacons + same retransmission | 0.858 ± 0.004 | 3.49 | 4,786 | 21.6 | 40,552 |
| Density 100–500, simultaneous | LAQR-E (ours) | 0.875 ± 0.005 | 3.59 | 4,926 | 21.7 | 39,987 |

## Stress tests (seeds 0–9, 300 nodes)

| Scenario | Baseline | ΔPDR | Energy ratio | J/pkt ratio | ΔDelay (s) | Verdict |
|---|---|---|---|---|---|---|
| 7 m/s | QLFR (base paper, as published) | +0.028 ± 0.017 | 0.91 ± 0.02 | 0.89 ± 0.03 | +0.90 | **better on both** |
| 7 m/s | QLFR + same retransmission | -0.007 ± 0.014 | 0.77 ± 0.03 | 0.78 ± 0.02 | +0.34 | same PDR, less energy |
| 20 sources | QLFR (base paper, as published) | +0.116 ± 0.011 | 1.25 ± 0.03 | 0.96 ± 0.01 | +2.55 | **higher PDR, less energy per delivered packet** |
| 20 sources | QLFR + same retransmission | +0.019 ± 0.010 | 0.88 ± 0.02 | 0.85 ± 0.02 | +0.04 | **better on both** |
| 100 rounds (twice as long) | QLFR (base paper, as published) | +0.097 ± 0.015 | 0.97 ± 0.01 | 0.87 ± 0.02 | +0.69 | **better on both** |
| 100 rounds (twice as long) | QLFR + same retransmission | +0.045 ± 0.008 | 0.84 ± 0.03 | 0.80 ± 0.03 | +0.16 | **better on both** |

## Sensitivity: one LAQR-E setting changed at a time (300 nodes, 5 sources, seeds 0–9)

Default: ρ = 0.95, beacon every 2 rounds, 1 retransmission.

| Setting | PDR | Energy (J) | ΔPDR vs QLFR | Energy ratio vs QLFR | Verdict vs QLFR |
|---|---|---|---|---|---|
| default | 0.938 | 4,489 | — | — | — |
| ρ = 0.9 | 0.888 | 4,048 | +0.044 ± 0.024 | 0.88 ± 0.02 | **better on both** |
| ρ = 0.99 | 0.952 | 4,689 | +0.108 ± 0.020 | 1.02 ± 0.02 | **higher PDR, less energy per delivered packet** |
| beacon every 3 rounds | 0.911 | 3,549 | +0.067 ± 0.019 | 0.77 ± 0.03 | **better on both** |
| 2 retransmissions | 0.965 | 5,688 | +0.121 ± 0.019 | 1.23 ± 0.04 | higher PDR, more energy |
