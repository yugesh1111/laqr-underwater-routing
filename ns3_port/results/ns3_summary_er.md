# Final LAQR-E against the base paper (ns-3, ALOHA)

LAQR-E has four parts:

- rank-attributed per-hop lists (ρ = 0.95);
- routing state carried in data headers, with beacons every 2nd round;
- a learned link-survival model;
- one implicit-ACK retransmission when no forward is overheard.

Settings were chosen on development seeds 101–103 (`ns3_retx_dev.csv`).

The baselines are QLFR as published (beacon every round, no retransmission) and QLFR given the same retransmission. All three are run on the evaluation seeds 0–9 and on **fresh seeds 200–209**, which no earlier experiment had used.

Verdicts use 95% CIs over 10 seeds (paired by seed and topology). J/pkt = network energy per delivered packet.

Consistency check: 36 of 36 QLFR runs on seeds 0–9 reproduce the committed earlier results exactly.

## Evaluation seeds 0–9

| Scenario | Baseline | ΔPDR | Energy ratio | J/pkt ratio | ΔDelay (s) | Verdict |
|---|---|---|---|---|---|---|
| Density 100–500, spread-out | QLFR (base paper, as published) | +0.099 ± 0.009 | 0.97 ± 0.02 | 0.88 ± 0.00 | +0.72 | **better on both** |
| Density 100–500, spread-out | QLFR + same retransmission | +0.029 ± 0.010 | 0.86 ± 0.09 | 0.83 ± 0.09 | +0.08 | **better on both** |
| Density 100–500, simultaneous | QLFR (base paper, as published) | +0.145 ± 0.016 | 1.03 ± 0.02 | 0.89 ± 0.01 | +0.81 | **higher PDR, less energy per delivered packet** |
| Density 100–500, simultaneous | QLFR + same retransmission | +0.024 ± 0.005 | 0.82 ± 0.10 | 0.80 ± 0.10 | -0.07 | **better on both** |
| 1 source | QLFR (base paper, as published) | +0.035 ± 0.062 | 0.68 ± 0.02 | 0.66 ± 0.06 | +0.38 | same PDR, less energy |
| 1 source | QLFR + same retransmission | +0.020 ± 0.067 | 0.70 ± 0.03 | 0.68 ± 0.05 | +0.42 | same PDR, less energy |
| 2 sources | QLFR (base paper, as published) | +0.070 ± 0.028 | 0.84 ± 0.07 | 0.78 ± 0.07 | +0.42 | **better on both** |
| 2 sources | QLFR + same retransmission | +0.047 ± 0.025 | 0.87 ± 0.10 | 0.83 ± 0.10 | +0.46 | **better on both** |
| 5 sources | QLFR (base paper, as published) | +0.092 ± 0.044 | 0.95 ± 0.01 | 0.86 ± 0.04 | +0.66 | **better on both** |
| 5 sources | QLFR + same retransmission | +0.036 ± 0.010 | 0.79 ± 0.03 | 0.76 ± 0.03 | +0.08 | **better on both** |
| 10 sources | QLFR (base paper, as published) | +0.131 ± 0.015 | 1.15 ± 0.01 | 0.95 ± 0.02 | +1.66 | **higher PDR, less energy per delivered packet** |
| 10 sources | QLFR + same retransmission | +0.005 ± 0.015 | 0.82 ± 0.01 | 0.81 ± 0.02 | -0.35 | same PDR, less energy |
| 1 m/s | QLFR (base paper, as published) | +0.104 ± 0.021 | 0.94 ± 0.02 | 0.84 ± 0.03 | +0.26 | **better on both** |
| 1 m/s | QLFR + same retransmission | +0.066 ± 0.012 | 0.88 ± 0.07 | 0.82 ± 0.06 | +0.02 | **better on both** |
| 5 m/s | QLFR (base paper, as published) | +0.046 ± 0.025 | 0.94 ± 0.04 | 0.89 ± 0.05 | +0.79 | **better on both** |
| 5 m/s | QLFR + same retransmission | +0.003 ± 0.017 | 0.81 ± 0.02 | 0.81 ± 0.01 | +0.30 | same PDR, less energy |

Absolute values:

| Scenario | Protocol | PDR | Delay (s) | Energy (J) | J/pkt |
|---|---|---|---|---|---|
| Density 100–500, spread-out | QLFR (base paper, as published) | 0.798 ± 0.008 | 2.03 | 4,686 | 22.4 |
| Density 100–500, spread-out | QLFR + same retransmission | 0.867 ± 0.010 | 2.67 | 5,313 | 23.9 |
| Density 100–500, spread-out | LAQR-E (ours) | 0.896 ± 0.005 | 2.75 | 4,538 | 19.8 |
| Density 100–500, simultaneous | QLFR (base paper, as published) | 0.705 ± 0.011 | 2.35 | 4,327 | 22.9 |
| Density 100–500, simultaneous | QLFR + same retransmission | 0.827 ± 0.010 | 3.24 | 5,446 | 25.4 |
| Density 100–500, simultaneous | LAQR-E (ours) | 0.850 ± 0.008 | 3.17 | 4,445 | 20.2 |
| 1 source | QLFR (base paper, as published) | 0.935 ± 0.050 | 0.73 | 2,415 | 51.9 |
| 1 source | QLFR + same retransmission | 0.950 ± 0.054 | 0.68 | 2,357 | 49.8 |
| 1 source | LAQR-E (ours) | 0.976 ± 0.017 | 1.08 | 1,646 | 33.7 |
| 2 sources | QLFR (base paper, as published) | 0.893 ± 0.011 | 0.91 | 2,806 | 31.4 |
| 2 sources | QLFR + same retransmission | 0.915 ± 0.015 | 0.87 | 2,721 | 29.8 |
| 2 sources | LAQR-E (ours) | 0.968 ± 0.018 | 1.38 | 2,390 | 24.7 |
| 5 sources | QLFR (base paper, as published) | 0.840 ± 0.034 | 2.10 | 4,639 | 22.1 |
| 5 sources | QLFR + same retransmission | 0.896 ± 0.007 | 2.68 | 5,592 | 25.0 |
| 5 sources | LAQR-E (ours) | 0.930 ± 0.012 | 2.77 | 4,450 | 19.1 |
| 10 sources | QLFR (base paper, as published) | 0.621 ± 0.012 | 2.79 | 5,204 | 16.8 |
| 10 sources | QLFR + same retransmission | 0.746 ± 0.008 | 4.79 | 7,322 | 19.6 |
| 10 sources | LAQR-E (ours) | 0.757 ± 0.020 | 4.40 | 5,936 | 15.7 |
| 1 m/s | QLFR (base paper, as published) | 0.861 ± 0.016 | 1.99 | 4,604 | 21.4 |
| 1 m/s | QLFR + same retransmission | 0.899 ± 0.002 | 2.23 | 4,928 | 21.9 |
| 1 m/s | LAQR-E (ours) | 0.964 ± 0.008 | 2.24 | 4,366 | 18.1 |
| 5 m/s | QLFR (base paper, as published) | 0.850 ± 0.027 | 2.15 | 4,697 | 22.1 |
| 5 m/s | QLFR + same retransmission | 0.893 ± 0.007 | 2.65 | 5,414 | 24.2 |
| 5 m/s | LAQR-E (ours) | 0.896 ± 0.016 | 2.94 | 4,408 | 19.7 |
