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

| Scenario | Baseline | ΔPDR | Energy ratio | J/pkt ratio | ΔDelay (s) | Verdict |
|---|---|---|---|---|---|---|
| Density 100–500, spread-out | QLFR (base paper, as published) | +0.093 ± 0.008 | 0.97 ± 0.01 | 0.89 ± 0.01 | +0.73 | **better on both** |
| Density 100–500, spread-out | QLFR + same retransmission | +0.023 ± 0.005 | 0.83 ± 0.01 | 0.81 ± 0.01 | +0.13 | **better on both** |
| Density 100–500, simultaneous | QLFR (base paper, as published) | +0.144 ± 0.009 | 1.03 ± 0.01 | 0.89 ± 0.01 | +0.86 | **higher PDR, less energy per delivered packet** |
| Density 100–500, simultaneous | QLFR + same retransmission | +0.009 ± 0.010 | 0.79 ± 0.01 | 0.78 ± 0.01 | -0.05 | same PDR, less energy |
| 1 source | QLFR (base paper, as published) | +0.008 ± 0.038 | 0.72 ± 0.05 | 0.72 ± 0.05 | +0.35 | same PDR, less energy |
| 1 source | QLFR + same retransmission | +0.002 ± 0.037 | 0.72 ± 0.05 | 0.72 ± 0.04 | +0.37 | same PDR, less energy |
| 2 sources | QLFR (base paper, as published) | +0.069 ± 0.020 | 0.84 ± 0.06 | 0.78 ± 0.05 | +0.46 | **better on both** |
| 2 sources | QLFR + same retransmission | +0.047 ± 0.016 | 0.90 ± 0.08 | 0.86 ± 0.07 | +0.51 | **better on both** |
| 5 sources | QLFR (base paper, as published) | +0.094 ± 0.020 | 0.97 ± 0.02 | 0.87 ± 0.03 | +0.72 | **better on both** |
| 5 sources | QLFR + same retransmission | +0.046 ± 0.014 | 0.84 ± 0.04 | 0.79 ± 0.03 | +0.20 | **better on both** |
| 10 sources | QLFR (base paper, as published) | +0.142 ± 0.019 | 1.14 ± 0.01 | 0.93 ± 0.03 | +1.60 | **higher PDR, less energy per delivered packet** |
| 10 sources | QLFR + same retransmission | +0.005 ± 0.010 | 0.81 ± 0.01 | 0.81 ± 0.01 | -0.30 | same PDR, less energy |
| 1 m/s | QLFR (base paper, as published) | +0.102 ± 0.020 | 0.96 ± 0.03 | 0.86 ± 0.03 | +0.22 | **better on both** |
| 1 m/s | QLFR + same retransmission | +0.067 ± 0.007 | 0.86 ± 0.04 | 0.80 ± 0.04 | -0.09 | **better on both** |
| 5 m/s | QLFR (base paper, as published) | +0.053 ± 0.019 | 0.96 ± 0.02 | 0.91 ± 0.02 | +0.91 | **better on both** |
| 5 m/s | QLFR + same retransmission | +0.009 ± 0.008 | 0.83 ± 0.02 | 0.82 ± 0.02 | +0.37 | **better on both** |

Absolute values:

| Scenario | Protocol | PDR | Delay (s) | Energy (J) | J/pkt |
|---|---|---|---|---|---|
| Density 100–500, spread-out | QLFR (base paper, as published) | 0.800 ± 0.008 | 2.00 | 4,663 | 22.3 |
| Density 100–500, spread-out | QLFR + same retransmission | 0.870 ± 0.005 | 2.60 | 5,457 | 24.5 |
| Density 100–500, spread-out | LAQR-E (ours) | 0.893 ± 0.004 | 2.73 | 4,537 | 19.8 |
| Density 100–500, simultaneous | QLFR (base paper, as published) | 0.703 ± 0.010 | 2.30 | 4,294 | 22.8 |
| Density 100–500, simultaneous | QLFR + same retransmission | 0.838 ± 0.006 | 3.20 | 5,645 | 25.9 |
| Density 100–500, simultaneous | LAQR-E (ours) | 0.847 ± 0.008 | 3.15 | 4,436 | 20.2 |
| 1 source | QLFR (base paper, as published) | 0.952 ± 0.029 | 0.74 | 2,314 | 48.8 |
| 1 source | QLFR + same retransmission | 0.958 ± 0.027 | 0.72 | 2,324 | 48.7 |
| 1 source | LAQR-E (ours) | 0.960 ± 0.042 | 1.09 | 1,657 | 34.6 |
| 2 sources | QLFR (base paper, as published) | 0.894 ± 0.007 | 0.95 | 2,864 | 32.0 |
| 2 sources | QLFR + same retransmission | 0.916 ± 0.011 | 0.90 | 2,680 | 29.3 |
| 2 sources | LAQR-E (ours) | 0.963 ± 0.019 | 1.41 | 2,380 | 24.7 |
| 5 sources | QLFR (base paper, as published) | 0.844 ± 0.015 | 2.07 | 4,617 | 21.9 |
| 5 sources | QLFR + same retransmission | 0.892 ± 0.008 | 2.59 | 5,391 | 24.2 |
| 5 sources | LAQR-E (ours) | 0.938 ± 0.010 | 2.80 | 4,489 | 19.1 |
| 10 sources | QLFR (base paper, as published) | 0.615 ± 0.011 | 2.80 | 5,186 | 16.9 |
| 10 sources | QLFR + same retransmission | 0.751 ± 0.015 | 4.70 | 7,291 | 19.4 |
| 10 sources | LAQR-E (ours) | 0.757 ± 0.020 | 4.40 | 5,911 | 15.6 |
| 1 m/s | QLFR (base paper, as published) | 0.860 ± 0.016 | 2.00 | 4,519 | 21.0 |
| 1 m/s | QLFR + same retransmission | 0.895 ± 0.004 | 2.32 | 5,049 | 22.6 |
| 1 m/s | LAQR-E (ours) | 0.962 ± 0.006 | 2.23 | 4,331 | 18.0 |
| 5 m/s | QLFR (base paper, as published) | 0.853 ± 0.018 | 2.11 | 4,655 | 21.8 |
| 5 m/s | QLFR + same retransmission | 0.897 ± 0.005 | 2.64 | 5,422 | 24.2 |
| 5 m/s | LAQR-E (ours) | 0.906 ± 0.010 | 3.01 | 4,476 | 19.8 |

## Fresh seeds 200–209

| Scenario | Baseline | ΔPDR | Energy ratio | J/pkt ratio | ΔDelay (s) | Verdict |
|---|---|---|---|---|---|---|
| Density 100–500, spread-out | QLFR (base paper, as published) | +0.102 ± 0.010 | 0.97 ± 0.01 | 0.88 ± 0.02 | +0.74 | **better on both** |
| Density 100–500, spread-out | QLFR + same retransmission | +0.030 ± 0.009 | 0.82 ± 0.02 | 0.80 ± 0.02 | +0.12 | **better on both** |
| Density 100–500, simultaneous | QLFR (base paper, as published) | +0.156 ± 0.012 | 1.03 ± 0.01 | 0.88 ± 0.02 | +0.90 | **higher PDR, less energy per delivered packet** |
| Density 100–500, simultaneous | QLFR + same retransmission | +0.018 ± 0.006 | 0.79 ± 0.02 | 0.78 ± 0.02 | -0.02 | **better on both** |
| 1 source | QLFR (base paper, as published) | +0.026 ± 0.022 | 0.71 ± 0.05 | 0.69 ± 0.05 | +0.39 | **better on both** |
| 1 source | QLFR + same retransmission | +0.026 ± 0.024 | 0.70 ± 0.04 | 0.68 ± 0.04 | +0.37 | **better on both** |
| 2 sources | QLFR (base paper, as published) | +0.075 ± 0.014 | 0.86 ± 0.06 | 0.79 ± 0.05 | +0.50 | **better on both** |
| 2 sources | QLFR + same retransmission | +0.054 ± 0.018 | 0.94 ± 0.06 | 0.89 ± 0.05 | +0.58 | **better on both** |
| 5 sources | QLFR (base paper, as published) | +0.097 ± 0.023 | 0.96 ± 0.03 | 0.86 ± 0.03 | +0.60 | **better on both** |
| 5 sources | QLFR + same retransmission | +0.035 ± 0.010 | 0.80 ± 0.04 | 0.77 ± 0.04 | -0.01 | **better on both** |
| 10 sources | QLFR (base paper, as published) | +0.153 ± 0.015 | 1.16 ± 0.02 | 0.92 ± 0.03 | +1.64 | **higher PDR, less energy per delivered packet** |
| 10 sources | QLFR + same retransmission | +0.028 ± 0.013 | 0.83 ± 0.01 | 0.80 ± 0.02 | -0.20 | **better on both** |
| 1 m/s | QLFR (base paper, as published) | +0.098 ± 0.014 | 0.94 ± 0.04 | 0.84 ± 0.04 | +0.24 | **better on both** |
| 1 m/s | QLFR + same retransmission | +0.058 ± 0.015 | 0.85 ± 0.05 | 0.80 ± 0.04 | -0.07 | **better on both** |
| 5 m/s | QLFR (base paper, as published) | +0.071 ± 0.022 | 0.96 ± 0.02 | 0.88 ± 0.03 | +0.86 | **better on both** |
| 5 m/s | QLFR + same retransmission | +0.009 ± 0.012 | 0.80 ± 0.04 | 0.79 ± 0.04 | +0.23 | same PDR, less energy |

Absolute values:

| Scenario | Protocol | PDR | Delay (s) | Energy (J) | J/pkt |
|---|---|---|---|---|---|
| Density 100–500, spread-out | QLFR (base paper, as published) | 0.792 ± 0.007 | 1.99 | 4,670 | 22.5 |
| Density 100–500, spread-out | QLFR + same retransmission | 0.864 ± 0.007 | 2.61 | 5,520 | 24.9 |
| Density 100–500, spread-out | LAQR-E (ours) | 0.894 ± 0.005 | 2.73 | 4,543 | 19.8 |
| Density 100–500, simultaneous | QLFR (base paper, as published) | 0.695 ± 0.013 | 2.28 | 4,314 | 23.0 |
| Density 100–500, simultaneous | QLFR + same retransmission | 0.832 ± 0.005 | 3.21 | 5,641 | 25.9 |
| Density 100–500, simultaneous | LAQR-E (ours) | 0.851 ± 0.007 | 3.18 | 4,457 | 20.2 |
| 1 source | QLFR (base paper, as published) | 0.938 ± 0.027 | 0.73 | 2,380 | 51.0 |
| 1 source | QLFR + same retransmission | 0.938 ± 0.025 | 0.75 | 2,388 | 51.1 |
| 1 source | LAQR-E (ours) | 0.964 ± 0.026 | 1.12 | 1,663 | 34.6 |
| 2 sources | QLFR (base paper, as published) | 0.900 ± 0.008 | 0.92 | 2,864 | 31.8 |
| 2 sources | QLFR + same retransmission | 0.921 ± 0.012 | 0.84 | 2,608 | 28.3 |
| 2 sources | LAQR-E (ours) | 0.975 ± 0.010 | 1.42 | 2,439 | 25.0 |
| 5 sources | QLFR (base paper, as published) | 0.837 ± 0.022 | 2.17 | 4,652 | 22.3 |
| 5 sources | QLFR + same retransmission | 0.898 ± 0.005 | 2.78 | 5,547 | 24.7 |
| 5 sources | LAQR-E (ours) | 0.934 ± 0.009 | 2.77 | 4,449 | 19.1 |
| 10 sources | QLFR (base paper, as published) | 0.600 ± 0.022 | 2.73 | 5,149 | 17.2 |
| 10 sources | QLFR + same retransmission | 0.725 ± 0.024 | 4.56 | 7,180 | 19.8 |
| 10 sources | LAQR-E (ours) | 0.753 ± 0.017 | 4.37 | 5,955 | 15.8 |
| 1 m/s | QLFR (base paper, as published) | 0.856 ± 0.018 | 2.04 | 4,621 | 21.6 |
| 1 m/s | QLFR + same retransmission | 0.896 ± 0.003 | 2.35 | 5,117 | 22.8 |
| 1 m/s | LAQR-E (ours) | 0.955 ± 0.015 | 2.28 | 4,320 | 18.1 |
| 5 m/s | QLFR (base paper, as published) | 0.834 ± 0.019 | 2.19 | 4,644 | 22.3 |
| 5 m/s | QLFR + same retransmission | 0.896 ± 0.005 | 2.83 | 5,614 | 25.1 |
| 5 m/s | LAQR-E (ours) | 0.905 ± 0.011 | 3.06 | 4,451 | 19.7 |

## UanMacCw MAC, seeds 0–9 (no re-tuning)

| Scenario | Baseline | ΔPDR | Energy ratio | J/pkt ratio | ΔDelay (s) | Verdict |
|---|---|---|---|---|---|---|
| Density 100–500, spread-out | QLFR (base paper, as published) | +0.086 ± 0.012 | 0.96 ± 0.02 | 0.88 ± 0.02 | +0.63 | **better on both** |
| Density 100–500, spread-out | QLFR + same retransmission | +0.029 ± 0.008 | 0.88 ± 0.02 | 0.84 ± 0.02 | +0.14 | **better on both** |
| Density 100–500, simultaneous | QLFR (base paper, as published) | +0.128 ± 0.016 | 1.01 ± 0.01 | 0.89 ± 0.01 | +0.73 | **higher PDR, less energy per delivered packet** |
| Density 100–500, simultaneous | QLFR + same retransmission | +0.023 ± 0.005 | 0.80 ± 0.01 | 0.78 ± 0.01 | -0.24 | **better on both** |

Absolute values:

| Scenario | Protocol | PDR | Delay (s) | Energy (J) | J/pkt |
|---|---|---|---|---|---|
| Density 100–500, spread-out | QLFR (base paper, as published) | 0.821 ± 0.007 | 2.47 | 5,168 | 24.2 |
| Density 100–500, spread-out | QLFR + same retransmission | 0.878 ± 0.004 | 2.97 | 5,645 | 25.3 |
| Density 100–500, spread-out | LAQR-E (ours) | 0.907 ± 0.006 | 3.10 | 4,962 | 21.3 |
| Density 100–500, simultaneous | QLFR (base paper, as published) | 0.747 ± 0.013 | 2.85 | 4,885 | 24.4 |
| Density 100–500, simultaneous | QLFR + same retransmission | 0.852 ± 0.002 | 3.82 | 6,141 | 27.8 |
| Density 100–500, simultaneous | LAQR-E (ours) | 0.875 ± 0.005 | 3.59 | 4,926 | 21.7 |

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
