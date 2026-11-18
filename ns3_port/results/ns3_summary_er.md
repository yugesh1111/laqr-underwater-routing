# Final LAQR-E against the base paper (ns-3, ALOHA)

LAQR-E has four parts:

- rank-attributed per-hop lists (ρ = 0.95);
- routing state carried in data headers, with beacons every 2nd round;
- a learned link-survival model;
- one implicit-ACK retransmission when no forward is overheard.

Settings were chosen on development seeds 101–103 (`ns3_retx_dev.csv`).

The baselines are QLFR as published (beacon every round, no retransmission) and QLFR given the same retransmission. All three are run on the evaluation seeds 0–9 and on **fresh seeds 200–209**, which no earlier experiment had used.

Verdicts use 95% CIs over 10 seeds (paired by seed and topology). J/pkt = network energy per delivered packet.

Consistency check: 27 of 27 QLFR runs on seeds 0–9 reproduce the committed earlier results exactly.

## Evaluation seeds 0–9

| Scenario | Baseline | ΔPDR | Energy ratio | J/pkt ratio | ΔDelay (s) | Verdict |
|---|---|---|---|---|---|---|
| Density 100–500, spread-out | QLFR (base paper, as published) | +0.101 ± 0.011 | 0.97 ± 0.02 | 0.88 ± 0.00 | +0.75 | **better on both** |
| Density 100–500, spread-out | QLFR + same retransmission | +0.039 ± 0.026 | 1.18 ± 0.79 | 1.12 ± 0.72 | +0.20 | higher PDR, same energy |
| Density 100–500, simultaneous | QLFR (base paper, as published) | +0.150 ± 0.019 | 1.03 ± 0.03 | 0.88 ± 0.01 | +0.86 | **higher PDR, less energy per delivered packet** |
| Density 100–500, simultaneous | QLFR + same retransmission | +0.043 ± 0.047 | 1.14 ± 0.80 | 1.07 ± 0.68 | +0.07 | no significant difference |
| 1 source | QLFR (base paper, as published) | +0.013 ± 0.054 | 0.68 ± 0.03 | 0.67 ± 0.07 | +0.36 | same PDR, less energy |
| 1 source | QLFR + same retransmission | +0.007 ± 0.084 | 0.68 ± 0.02 | 0.68 ± 0.07 | +0.40 | same PDR, less energy |
| 2 sources | QLFR (base paper, as published) | +0.067 ± 0.038 | 0.85 ± 0.09 | 0.79 ± 0.09 | +0.45 | **better on both** |
| 2 sources | QLFR + same retransmission | +0.040 ± 0.026 | 0.90 ± 0.09 | 0.86 ± 0.07 | +0.49 | **better on both** |
| 5 sources | QLFR (base paper, as published) | +0.107 ± 0.041 | 0.95 ± 0.01 | 0.84 ± 0.03 | +0.67 | **better on both** |
| 5 sources | QLFR + same retransmission | +0.037 ± 0.013 | 0.78 ± 0.03 | 0.75 ± 0.03 | +0.07 | **better on both** |
| 10 sources | QLFR (base paper, as published) | +0.127 ± 0.017 | 1.15 ± 0.01 | 0.96 ± 0.01 | +1.76 | **higher PDR, less energy per delivered packet** |
| 10 sources | QLFR + same retransmission | +0.004 ± 0.021 | 0.82 ± 0.00 | 0.81 ± 0.02 | -0.25 | same PDR, less energy |
| 1 m/s | QLFR (base paper, as published) | +0.108 ± 0.026 | 0.95 ± 0.02 | 0.84 ± 0.05 | +0.29 | **better on both** |
| 1 m/s | QLFR + same retransmission | +0.069 ± 0.013 | 0.90 ± 0.08 | 0.84 ± 0.07 | +0.07 | **better on both** |
| 5 m/s | QLFR (base paper, as published) | +0.053 ± 0.026 | 0.93 ± 0.04 | 0.87 ± 0.01 | +0.76 | **better on both** |
| 5 m/s | QLFR + same retransmission | +0.004 ± 0.024 | 0.81 ± 0.03 | 0.81 ± 0.02 | +0.28 | same PDR, less energy |

Absolute values:

| Scenario | Protocol | PDR | Delay (s) | Energy (J) | J/pkt |
|---|---|---|---|---|---|
| Density 100–500, spread-out | QLFR (base paper, as published) | 0.795 ± 0.008 | 2.01 | 4,669 | 22.4 |
| Density 100–500, spread-out | QLFR + same retransmission | 0.857 ± 0.024 | 2.55 | 4,453 | 20.2 |
| Density 100–500, spread-out | LAQR-E (ours) | 0.896 ± 0.007 | 2.75 | 4,534 | 19.8 |
| Density 100–500, simultaneous | QLFR (base paper, as published) | 0.702 ± 0.013 | 2.32 | 4,316 | 22.8 |
| Density 100–500, simultaneous | QLFR + same retransmission | 0.809 ± 0.055 | 3.11 | 4,565 | 21.4 |
| Density 100–500, simultaneous | LAQR-E (ours) | 0.852 ± 0.011 | 3.18 | 4,438 | 20.2 |
| 1 source | QLFR (base paper, as published) | 0.953 ± 0.040 | 0.72 | 2,379 | 50.0 |
| 1 source | QLFR + same retransmission | 0.960 ± 0.069 | 0.69 | 2,386 | 49.9 |
| 1 source | LAQR-E (ours) | 0.967 ± 0.015 | 1.08 | 1,623 | 33.6 |
| 2 sources | QLFR (base paper, as published) | 0.893 ± 0.015 | 0.85 | 2,717 | 30.4 |
| 2 sources | QLFR + same retransmission | 0.920 ± 0.013 | 0.80 | 2,557 | 27.8 |
| 2 sources | LAQR-E (ours) | 0.960 ± 0.023 | 1.29 | 2,294 | 23.9 |
| 5 sources | QLFR (base paper, as published) | 0.827 ± 0.024 | 2.09 | 4,612 | 22.3 |
| 5 sources | QLFR + same retransmission | 0.896 ± 0.010 | 2.69 | 5,603 | 25.0 |
| 5 sources | LAQR-E (ours) | 0.933 ± 0.020 | 2.76 | 4,379 | 18.8 |
| 10 sources | QLFR (base paper, as published) | 0.625 ± 0.013 | 2.76 | 5,178 | 16.6 |
| 10 sources | QLFR + same retransmission | 0.747 ± 0.011 | 4.77 | 7,274 | 19.5 |
| 10 sources | LAQR-E (ours) | 0.751 ± 0.029 | 4.52 | 5,950 | 15.8 |
| 1 m/s | QLFR (base paper, as published) | 0.860 ± 0.023 | 1.98 | 4,571 | 21.3 |
| 1 m/s | QLFR + same retransmission | 0.899 ± 0.003 | 2.20 | 4,807 | 21.4 |
| 1 m/s | LAQR-E (ours) | 0.968 ± 0.010 | 2.27 | 4,329 | 17.9 |
| 5 m/s | QLFR (base paper, as published) | 0.845 ± 0.036 | 2.18 | 4,724 | 22.4 |
| 5 m/s | QLFR + same retransmission | 0.895 ± 0.008 | 2.66 | 5,369 | 24.0 |
| 5 m/s | LAQR-E (ours) | 0.899 ± 0.021 | 2.94 | 4,372 | 19.5 |
