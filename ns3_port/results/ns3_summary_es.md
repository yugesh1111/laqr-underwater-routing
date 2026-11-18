# LAQR-E+S: lifetime-oriented LAQR-E (ns-3)

LAQR-E+S = final LAQR-E + `--suppressHello=2`: a node skips a scheduled beacon if it sent a data packet in this or the previous round, because that packet already refreshed its neighbours. Chosen on development seeds 101–103 (`ns3_supp_dev.csv`), after drain-aware ranking (`ns3_drain_dev.csv`) and longer beacon intervals (`ns3_life_dev.csv`) were screened.

Lifetime = projected time until the most-drained node fails. Ratios are LAQR-E+S / baseline; ΔPDR in points. Mean ± 95% CI over 10 seeds.

## Evaluation seeds 0–9

| Scenario | Against | ΔPDR | Energy | J/pkt | Lifetime | Verdict |
|---|---|---|---|---|---|---|
| Density 100–500, spread-out | QLFR (base paper, as published) | +6.7 ± 0.8 | 0.91 ± 0.01 | 0.84 | 1.05 ± 0.03 | **better on both** |
| Density 100–500, spread-out | QLFR + same retransmission | -0.3 ± 0.9 | 0.77 ± 0.01 | 0.76 | 1.31 ± 0.05 | same PDR, less energy |
| Density 100–500, spread-out | QLFR + same sparse beacons + same retransmission | -0.3 ± 1.1 | 0.96 ± 0.02 | 0.94 | 1.15 ± 0.03 | same PDR, less energy |
| Density 100–500, spread-out | LAQR-E (delivery-first) | -2.7 ± 0.8 | 0.93 ± 0.01 | 0.94 | 1.15 ± 0.03 | **worse** (lower PDR) |
| Density 100–500, simultaneous | QLFR (base paper, as published) | +10.7 ± 1.0 | 0.95 ± 0.01 | 0.83 | 0.98 ± 0.04 | **better on both** |
| Density 100–500, simultaneous | QLFR + same retransmission | -2.8 ± 1.0 | 0.73 ± 0.01 | 0.73 | 1.41 ± 0.05 | **worse** (lower PDR) |
| Density 100–500, simultaneous | QLFR + same sparse beacons + same retransmission | -3.8 ± 0.6 | 0.90 ± 0.01 | 0.92 | 1.24 ± 0.03 | **worse** (lower PDR) |
| Density 100–500, simultaneous | LAQR-E (delivery-first) | -3.7 ± 0.9 | 0.92 ± 0.00 | 0.94 | 1.19 ± 0.03 | **worse** (lower PDR) |
| 1 source | QLFR (base paper, as published) | +0.2 ± 3.9 | 0.71 ± 0.05 | 0.71 | 1.31 ± 0.11 | same PDR, less energy |
| 1 source | QLFR + same retransmission | -0.4 ± 3.6 | 0.71 ± 0.05 | 0.71 | 1.32 ± 0.13 | same PDR, less energy |
| 1 source | QLFR + same sparse beacons + same retransmission | +6.0 ± 4.0 | 0.87 ± 0.04 | 0.82 | 1.22 ± 0.09 | **better on both** |
| 1 source | LAQR-E (delivery-first) | -0.6 ± 2.1 | 0.98 ± 0.01 | 0.99 | 1.04 ± 0.04 | same PDR, less energy |
| 2 sources | QLFR (base paper, as published) | +8.2 ± 1.5 | 0.82 ± 0.06 | 0.75 | 1.13 ± 0.14 | **better on both** |
| 2 sources | QLFR + same retransmission | +6.0 ± 1.0 | 0.88 ± 0.09 | 0.83 | 1.05 ± 0.15 | **better on both** |
| 2 sources | QLFR + same sparse beacons + same retransmission | +8.2 ± 1.2 | 0.98 ± 0.05 | 0.90 | 1.06 ± 0.09 | **higher PDR, less energy per delivered packet** |
| 2 sources | LAQR-E (delivery-first) | +1.3 ± 1.6 | 0.98 ± 0.05 | 0.96 | 1.07 ± 0.06 | no significant difference |
| 5 sources | QLFR (base paper, as published) | +8.1 ± 2.4 | 0.92 ± 0.02 | 0.84 | 1.06 ± 0.04 | **better on both** |
| 5 sources | QLFR + same retransmission | +3.2 ± 1.7 | 0.79 ± 0.04 | 0.76 | 1.24 ± 0.08 | **better on both** |
| 5 sources | QLFR + same sparse beacons + same retransmission | +2.8 ± 1.8 | 1.00 ± 0.02 | 0.97 | 1.05 ± 0.03 | higher PDR, same energy |
| 5 sources | LAQR-E (delivery-first) | -1.4 ± 0.9 | 0.94 ± 0.02 | 0.96 | 1.11 ± 0.05 | **worse** (lower PDR) |
| 10 sources | QLFR (base paper, as published) | +12.6 ± 2.1 | 1.06 ± 0.01 | 0.88 | 0.91 ± 0.04 | **higher PDR, less energy per delivered packet** |
| 10 sources | QLFR + same retransmission | -1.0 ± 2.0 | 0.75 ± 0.01 | 0.76 | 1.29 ± 0.05 | same PDR, less energy |
| 10 sources | QLFR + same sparse beacons + same retransmission | -1.0 ± 1.8 | 0.92 ± 0.01 | 0.93 | 1.14 ± 0.02 | same PDR, less energy |
| 10 sources | LAQR-E (delivery-first) | -1.6 ± 1.5 | 0.93 ± 0.01 | 0.95 | 1.13 ± 0.04 | **worse** (lower PDR) |
| 1 m/s | QLFR (base paper, as published) | +9.0 ± 1.6 | 0.90 ± 0.03 | 0.81 | 1.05 ± 0.06 | **better on both** |
| 1 m/s | QLFR + same retransmission | +5.5 ± 0.9 | 0.81 ± 0.04 | 0.76 | 1.15 ± 0.06 | **better on both** |
| 1 m/s | QLFR + same sparse beacons + same retransmission | +5.2 ± 1.1 | 1.09 ± 0.04 | 1.03 | 0.96 ± 0.04 | higher PDR, more energy |
| 1 m/s | LAQR-E (delivery-first) | -1.2 ± 0.9 | 0.94 ± 0.01 | 0.95 | 1.12 ± 0.03 | **worse** (lower PDR) |
| 5 m/s | QLFR (base paper, as published) | +5.3 ± 1.9 | 0.91 ± 0.02 | 0.85 | 1.09 ± 0.05 | **better on both** |
| 5 m/s | QLFR + same retransmission | +0.9 ± 1.2 | 0.78 ± 0.02 | 0.77 | 1.29 ± 0.06 | same PDR, less energy |
| 5 m/s | QLFR + same sparse beacons + same retransmission | +1.6 ± 1.6 | 0.93 ± 0.02 | 0.91 | 1.15 ± 0.05 | **better on both** |
| 5 m/s | LAQR-E (delivery-first) | +0.0 ± 1.2 | 0.94 ± 0.01 | 0.94 | 1.12 ± 0.03 | same PDR, less energy |

## Fresh seeds 200–209

| Scenario | Against | ΔPDR | Energy | J/pkt | Lifetime | Verdict |
|---|---|---|---|---|---|---|
| Density 100–500, spread-out | QLFR (base paper, as published) | +7.6 ± 1.2 | 0.90 ± 0.01 | 0.83 | 1.02 ± 0.03 | **better on both** |
| Density 100–500, spread-out | QLFR + same retransmission | +0.4 ± 0.7 | 0.77 ± 0.02 | 0.75 | 1.30 ± 0.04 | same PDR, less energy |
| Density 100–500, spread-out | QLFR + same sparse beacons + same retransmission | -0.1 ± 0.9 | 0.96 ± 0.02 | 0.94 | 1.15 ± 0.02 | same PDR, less energy |
| Density 100–500, spread-out | LAQR-E (delivery-first) | -2.6 ± 1.0 | 0.93 ± 0.01 | 0.94 | 1.15 ± 0.03 | **worse** (lower PDR) |
| Density 100–500, simultaneous | QLFR (base paper, as published) | +11.6 ± 1.5 | 0.95 ± 0.01 | 0.83 | 0.95 ± 0.04 | **better on both** |
| Density 100–500, simultaneous | QLFR + same retransmission | -2.2 ± 1.1 | 0.73 ± 0.02 | 0.73 | 1.37 ± 0.05 | **worse** (lower PDR) |
| Density 100–500, simultaneous | QLFR + same sparse beacons + same retransmission | -3.4 ± 1.0 | 0.90 ± 0.01 | 0.91 | 1.22 ± 0.04 | **worse** (lower PDR) |
| Density 100–500, simultaneous | LAQR-E (delivery-first) | -4.0 ± 0.8 | 0.92 ± 0.01 | 0.94 | 1.19 ± 0.02 | **worse** (lower PDR) |
| 1 source | QLFR (base paper, as published) | +4.2 ± 2.1 | 0.70 ± 0.05 | 0.67 | 1.34 ± 0.18 | **better on both** |
| 1 source | QLFR + same retransmission | +4.2 ± 1.7 | 0.70 ± 0.04 | 0.67 | 1.35 ± 0.17 | **better on both** |
| 1 source | QLFR + same sparse beacons + same retransmission | +8.2 ± 1.4 | 0.88 ± 0.03 | 0.81 | 1.20 ± 0.08 | **better on both** |
| 1 source | LAQR-E (delivery-first) | +1.6 ± 2.3 | 0.99 ± 0.02 | 0.98 | 1.02 ± 0.03 | no significant difference |
| 2 sources | QLFR (base paper, as published) | +8.0 ± 1.9 | 0.84 ± 0.05 | 0.77 | 1.06 ± 0.09 | **better on both** |
| 2 sources | QLFR + same retransmission | +5.9 ± 1.9 | 0.92 ± 0.07 | 0.87 | 0.95 ± 0.10 | **better on both** |
| 2 sources | QLFR + same sparse beacons + same retransmission | +8.0 ± 1.5 | 0.97 ± 0.04 | 0.89 | 1.07 ± 0.06 | **higher PDR, less energy per delivered packet** |
| 2 sources | LAQR-E (delivery-first) | +0.5 ± 1.7 | 0.98 ± 0.03 | 0.97 | 1.06 ± 0.04 | no significant difference |
| 5 sources | QLFR (base paper, as published) | +9.0 ± 2.2 | 0.90 ± 0.02 | 0.81 | 1.05 ± 0.07 | **better on both** |
| 5 sources | QLFR + same retransmission | +2.9 ± 1.5 | 0.76 ± 0.04 | 0.73 | 1.28 ± 0.11 | **better on both** |
| 5 sources | QLFR + same sparse beacons + same retransmission | +3.2 ± 1.0 | 1.00 ± 0.03 | 0.97 | 1.04 ± 0.07 | higher PDR, same energy |
| 5 sources | LAQR-E (delivery-first) | -0.6 ± 1.1 | 0.94 ± 0.02 | 0.95 | 1.08 ± 0.04 | same PDR, less energy |
| 10 sources | QLFR (base paper, as published) | +14.0 ± 1.8 | 1.06 ± 0.03 | 0.86 | 0.91 ± 0.06 | **higher PDR, less energy per delivered packet** |
| 10 sources | QLFR + same retransmission | +1.5 ± 1.3 | 0.76 ± 0.02 | 0.75 | 1.27 ± 0.07 | **better on both** |
| 10 sources | QLFR + same sparse beacons + same retransmission | -2.3 ± 1.6 | 0.91 ± 0.02 | 0.94 | 1.18 ± 0.03 | **worse** (lower PDR) |
| 10 sources | LAQR-E (delivery-first) | -1.3 ± 0.9 | 0.92 ± 0.01 | 0.94 | 1.12 ± 0.03 | **worse** (lower PDR) |
| 1 m/s | QLFR (base paper, as published) | +9.4 ± 2.1 | 0.89 ± 0.03 | 0.80 | 1.03 ± 0.07 | **better on both** |
| 1 m/s | QLFR + same retransmission | +5.4 ± 1.4 | 0.81 ± 0.04 | 0.76 | 1.15 ± 0.06 | **better on both** |
| 1 m/s | QLFR + same sparse beacons + same retransmission | +5.5 ± 1.5 | 1.10 ± 0.05 | 1.04 | 0.92 ± 0.03 | higher PDR, more energy |
| 1 m/s | LAQR-E (delivery-first) | -0.4 ± 1.1 | 0.95 ± 0.02 | 0.96 | 1.08 ± 0.05 | same PDR, less energy |
| 5 m/s | QLFR (base paper, as published) | +5.8 ± 1.9 | 0.90 ± 0.02 | 0.85 | 1.10 ± 0.08 | **better on both** |
| 5 m/s | QLFR + same retransmission | -0.3 ± 1.1 | 0.75 ± 0.04 | 0.75 | 1.33 ± 0.10 | same PDR, less energy |
| 5 m/s | QLFR + same sparse beacons + same retransmission | -0.4 ± 1.2 | 0.92 ± 0.03 | 0.92 | 1.16 ± 0.07 | same PDR, less energy |
| 5 m/s | LAQR-E (delivery-first) | -1.2 ± 1.4 | 0.94 ± 0.01 | 0.96 | 1.11 ± 0.05 | same PDR, less energy |

## UanMacCw, seeds 0–9

| Scenario | Against | ΔPDR | Energy | J/pkt | Lifetime | Verdict |
|---|---|---|---|---|---|---|
| Density, desync | QLFR (base paper, as published) | +6.4 ± 0.6 | 0.90 ± 0.02 | 0.83 | 1.08 ± 0.03 | **better on both** |
| Density, desync | QLFR + same retransmission | +0.7 ± 0.5 | 0.82 ± 0.02 | 0.79 | 1.25 ± 0.03 | **better on both** |
| Density, desync | QLFR + same sparse beacons + same retransmission | +1.1 ± 0.9 | 1.00 ± 0.01 | 0.97 | 1.12 ± 0.02 | **higher PDR, less energy per delivered packet** |
| Density, desync | LAQR-E (delivery-first) | -2.2 ± 0.9 | 0.93 ± 0.01 | 0.94 | 1.18 ± 0.02 | **worse** (lower PDR) |
| Density, sync | QLFR (base paper, as published) | +9.5 ± 1.5 | 0.94 ± 0.01 | 0.84 | 1.00 ± 0.04 | **better on both** |
| Density, sync | QLFR + same retransmission | -1.0 ± 0.5 | 0.75 ± 0.01 | 0.74 | 1.37 ± 0.04 | **worse** (lower PDR) |
| Density, sync | QLFR + same sparse beacons + same retransmission | -1.7 ± 0.6 | 0.96 ± 0.01 | 0.95 | 1.17 ± 0.02 | **worse** (lower PDR) |
| Density, sync | LAQR-E (delivery-first) | -3.4 ± 0.8 | 0.93 ± 0.01 | 0.94 | 1.19 ± 0.02 | **worse** (lower PDR) |
