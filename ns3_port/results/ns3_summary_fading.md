# LAQR-E under fading and collisions (ns-3)

Per-packet, per-receiver Rician block fading on top of Thorp loss and ALOHA collisions (validated against Monte-Carlo link probabilities, `validate_ns3.py`). ρ = 0.95 is LAQR-E as frozen without fading; ρ = 0.99 was chosen for fading on development seeds 101–103 only.

Ratios are ours / baseline; ΔPDR in points; lifetime = projected time until the most-drained node fails. Mean ± 95% CI over 10 seeds.

## Rician K = 5, evaluation seeds 0–9

Absolute means (PDR, energy J, delay s):

| Scenario | QLFR (base paper, as published) | QLFR + same retransmission | QLFR + same sparse beacons + same retransmission | LAQR-E (ρ 0.95) | LAQR-E (ρ 0.99) |
|---|---|---|---|---|---|
| Density 100–500, spread-out | 0.762 / 4467 / 2.34 | 0.860 / 5517 / 3.02 | 0.877 / 4244 / 3.07 | 0.870 / 4090 / 3.08 | 0.893 / 4282 / 3.14 |
| Density 100–500, simultaneous | 0.698 / 4235 / 2.53 | 0.838 / 5554 / 3.28 | 0.853 / 4193 / 3.22 | 0.840 / 3965 / 3.26 | 0.863 / 4170 / 3.28 |
| 1 source | 0.884 / 2720 / 1.42 | 0.892 / 2905 / 1.52 | 0.894 / 1974 / 1.78 | 0.958 / 1907 / 1.93 | 0.978 / 1982 / 1.89 |
| 2 sources | 0.895 / 3185 / 1.68 | 0.901 / 3509 / 1.79 | 0.894 / 2525 / 1.99 | 0.941 / 2495 / 2.18 | 0.976 / 2681 / 2.19 |
| 5 sources | 0.826 / 4366 / 2.37 | 0.891 / 5414 / 3.05 | 0.891 / 4098 / 3.02 | 0.899 / 3987 / 3.02 | 0.923 / 4187 / 3.05 |
| 10 sources | 0.621 / 4988 / 3.00 | 0.763 / 7223 / 4.70 | 0.751 / 5310 / 4.16 | 0.754 / 5206 / 4.13 | 0.765 / 5390 / 4.21 |
| 1 m/s | 0.834 / 4208 / 2.37 | 0.901 / 5158 / 2.90 | 0.894 / 3565 / 2.62 | 0.938 / 3779 / 2.76 | 0.942 / 3938 / 2.78 |
| 5 m/s | 0.823 / 4416 / 2.37 | 0.897 / 5524 / 3.01 | 0.874 / 4272 / 3.27 | 0.858 / 4027 / 3.30 | 0.879 / 4264 / 3.40 |

| Scenario | Ours | Against | ΔPDR | Energy | J/pkt | Lifetime | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | LAQR-E (ρ 0.95) | QLFR (base paper, as published) | +10.8 ± 1.5 | 0.92 ± 0.01 | 0.85 | 0.91 ± 0.02 | +0.74 | **better on both** |
| Density 100–500, spread-out | LAQR-E (ρ 0.95) | QLFR + same retransmission | +1.1 ± 1.1 | 0.74 ± 0.01 | 0.74 | 1.23 ± 0.04 | +0.06 | same PDR, less energy |
| Density 100–500, spread-out | LAQR-E (ρ 0.95) | QLFR + same sparse beacons + same retransmission | -0.7 ± 0.9 | 0.96 ± 0.01 | 0.97 | 1.06 ± 0.02 | +0.01 | same PDR, less energy |
| Density 100–500, spread-out | LAQR-E (ρ 0.99) | QLFR (base paper, as published) | +13.1 ± 1.1 | 0.96 ± 0.01 | 0.86 | 0.86 ± 0.02 | +0.80 | **better on both** |
| Density 100–500, spread-out | LAQR-E (ρ 0.99) | QLFR + same retransmission | +3.3 ± 0.8 | 0.78 ± 0.01 | 0.76 | 1.15 ± 0.03 | +0.12 | **better on both** |
| Density 100–500, spread-out | LAQR-E (ρ 0.99) | QLFR + same sparse beacons + same retransmission | +1.6 ± 0.7 | 1.01 ± 0.01 | 0.99 | 1.00 ± 0.01 | +0.08 | **higher PDR, less energy per delivered packet** |
| Density 100–500, simultaneous | LAQR-E (ρ 0.95) | QLFR (base paper, as published) | +14.2 ± 1.7 | 0.94 ± 0.01 | 0.83 | 0.87 ± 0.01 | +0.74 | **better on both** |
| Density 100–500, simultaneous | LAQR-E (ρ 0.95) | QLFR + same retransmission | +0.2 ± 1.0 | 0.71 ± 0.01 | 0.73 | 1.27 ± 0.03 | -0.01 | same PDR, less energy |
| Density 100–500, simultaneous | LAQR-E (ρ 0.95) | QLFR + same sparse beacons + same retransmission | -1.3 ± 0.6 | 0.95 ± 0.01 | 0.96 | 1.08 ± 0.02 | +0.04 | **worse** (lower PDR) |
| Density 100–500, simultaneous | LAQR-E (ρ 0.99) | QLFR (base paper, as published) | +16.5 ± 1.6 | 0.98 ± 0.01 | 0.85 | 0.82 ± 0.02 | +0.75 | **better on both** |
| Density 100–500, simultaneous | LAQR-E (ρ 0.99) | QLFR + same retransmission | +2.5 ± 1.0 | 0.75 ± 0.01 | 0.75 | 1.19 ± 0.03 | +0.00 | **better on both** |
| Density 100–500, simultaneous | LAQR-E (ρ 0.99) | QLFR + same sparse beacons + same retransmission | +1.0 ± 0.8 | 0.99 ± 0.01 | 0.98 | 1.01 ± 0.02 | +0.06 | **higher PDR, less energy per delivered packet** |
| 1 source | LAQR-E (ρ 0.95) | QLFR (base paper, as published) | +7.4 ± 1.7 | 0.70 ± 0.01 | 0.65 | 1.29 ± 0.05 | +0.52 | **better on both** |
| 1 source | LAQR-E (ρ 0.95) | QLFR + same retransmission | +6.6 ± 2.3 | 0.66 ± 0.03 | 0.61 | 1.39 ± 0.05 | +0.42 | **better on both** |
| 1 source | LAQR-E (ρ 0.95) | QLFR + same sparse beacons + same retransmission | +6.4 ± 2.1 | 0.97 ± 0.02 | 0.90 | 1.01 ± 0.05 | +0.16 | **better on both** |
| 1 source | LAQR-E (ρ 0.99) | QLFR (base paper, as published) | +9.4 ± 1.0 | 0.73 ± 0.01 | 0.66 | 1.24 ± 0.05 | +0.47 | **better on both** |
| 1 source | LAQR-E (ρ 0.99) | QLFR + same retransmission | +8.6 ± 2.5 | 0.68 ± 0.02 | 0.62 | 1.34 ± 0.06 | +0.37 | **better on both** |
| 1 source | LAQR-E (ρ 0.99) | QLFR + same sparse beacons + same retransmission | +8.4 ± 2.0 | 1.01 ± 0.03 | 0.92 | 0.97 ± 0.04 | +0.11 | **higher PDR, less energy per delivered packet** |
| 2 sources | LAQR-E (ρ 0.95) | QLFR (base paper, as published) | +4.6 ± 1.1 | 0.78 ± 0.03 | 0.75 | 1.18 ± 0.10 | +0.50 | **better on both** |
| 2 sources | LAQR-E (ρ 0.95) | QLFR + same retransmission | +4.0 ± 1.1 | 0.71 ± 0.03 | 0.68 | 1.35 ± 0.13 | +0.39 | **better on both** |
| 2 sources | LAQR-E (ρ 0.95) | QLFR + same sparse beacons + same retransmission | +4.7 ± 1.7 | 0.99 ± 0.03 | 0.94 | 1.04 ± 0.06 | +0.19 | **higher PDR, less energy per delivered packet** |
| 2 sources | LAQR-E (ρ 0.99) | QLFR (base paper, as published) | +8.1 ± 1.9 | 0.84 ± 0.02 | 0.77 | 1.06 ± 0.07 | +0.51 | **better on both** |
| 2 sources | LAQR-E (ρ 0.99) | QLFR + same retransmission | +7.5 ± 1.2 | 0.76 ± 0.02 | 0.71 | 1.21 ± 0.09 | +0.40 | **better on both** |
| 2 sources | LAQR-E (ρ 0.99) | QLFR + same sparse beacons + same retransmission | +8.2 ± 1.5 | 1.06 ± 0.04 | 0.97 | 0.93 ± 0.03 | +0.20 | higher PDR, more energy |
| 5 sources | LAQR-E (ρ 0.95) | QLFR (base paper, as published) | +7.3 ± 1.3 | 0.91 ± 0.02 | 0.84 | 1.03 ± 0.05 | +0.65 | **better on both** |
| 5 sources | LAQR-E (ρ 0.95) | QLFR + same retransmission | +0.8 ± 1.1 | 0.74 ± 0.03 | 0.73 | 1.28 ± 0.07 | -0.03 | same PDR, less energy |
| 5 sources | LAQR-E (ρ 0.95) | QLFR + same sparse beacons + same retransmission | +0.8 ± 1.6 | 0.97 ± 0.03 | 0.97 | 1.09 ± 0.06 | +0.01 | no significant difference |
| 5 sources | LAQR-E (ρ 0.99) | QLFR (base paper, as published) | +9.7 ± 1.7 | 0.96 ± 0.02 | 0.86 | 0.95 ± 0.04 | +0.68 | **better on both** |
| 5 sources | LAQR-E (ρ 0.99) | QLFR + same retransmission | +3.2 ± 1.8 | 0.77 ± 0.03 | 0.75 | 1.18 ± 0.07 | +0.00 | **better on both** |
| 5 sources | LAQR-E (ρ 0.99) | QLFR + same sparse beacons + same retransmission | +3.2 ± 1.8 | 1.02 ± 0.03 | 0.99 | 1.01 ± 0.05 | +0.04 | higher PDR, same energy |
| 10 sources | LAQR-E (ρ 0.95) | QLFR (base paper, as published) | +13.3 ± 1.8 | 1.04 ± 0.01 | 0.86 | 0.89 ± 0.04 | +1.13 | **higher PDR, less energy per delivered packet** |
| 10 sources | LAQR-E (ρ 0.95) | QLFR + same retransmission | -1.0 ± 1.6 | 0.72 ± 0.01 | 0.73 | 1.34 ± 0.04 | -0.56 | same PDR, less energy |
| 10 sources | LAQR-E (ρ 0.95) | QLFR + same sparse beacons + same retransmission | +0.3 ± 1.5 | 0.98 ± 0.01 | 0.98 | 1.08 ± 0.04 | -0.02 | same PDR, less energy |
| 10 sources | LAQR-E (ρ 0.99) | QLFR (base paper, as published) | +14.4 ± 1.7 | 1.08 ± 0.01 | 0.88 | 0.84 ± 0.04 | +1.21 | **higher PDR, less energy per delivered packet** |
| 10 sources | LAQR-E (ρ 0.99) | QLFR + same retransmission | +0.1 ± 1.6 | 0.75 ± 0.01 | 0.75 | 1.27 ± 0.04 | -0.48 | same PDR, less energy |
| 10 sources | LAQR-E (ρ 0.99) | QLFR + same sparse beacons + same retransmission | +1.4 ± 1.4 | 1.02 ± 0.01 | 1.00 | 1.02 ± 0.03 | +0.06 | no significant difference |
| 1 m/s | LAQR-E (ρ 0.95) | QLFR (base paper, as published) | +10.4 ± 1.1 | 0.90 ± 0.02 | 0.80 | 1.02 ± 0.04 | +0.38 | **better on both** |
| 1 m/s | LAQR-E (ρ 0.95) | QLFR + same retransmission | +3.7 ± 1.3 | 0.74 ± 0.03 | 0.71 | 1.26 ± 0.06 | -0.15 | **better on both** |
| 1 m/s | LAQR-E (ρ 0.95) | QLFR + same sparse beacons + same retransmission | +4.4 ± 1.5 | 1.06 ± 0.04 | 1.01 | 0.96 ± 0.04 | +0.14 | higher PDR, more energy |
| 1 m/s | LAQR-E (ρ 0.99) | QLFR (base paper, as published) | +10.8 ± 1.6 | 0.94 ± 0.02 | 0.83 | 0.97 ± 0.05 | +0.41 | **better on both** |
| 1 m/s | LAQR-E (ρ 0.99) | QLFR + same retransmission | +4.1 ± 1.1 | 0.77 ± 0.03 | 0.73 | 1.20 ± 0.06 | -0.12 | **better on both** |
| 1 m/s | LAQR-E (ρ 0.99) | QLFR + same sparse beacons + same retransmission | +4.8 ± 0.8 | 1.11 ± 0.03 | 1.05 | 0.91 ± 0.04 | +0.17 | higher PDR, more energy |
| 5 m/s | LAQR-E (ρ 0.95) | QLFR (base paper, as published) | +3.5 ± 3.4 | 0.91 ± 0.02 | 0.88 | 1.07 ± 0.05 | +0.93 | **better on both** |
| 5 m/s | LAQR-E (ρ 0.95) | QLFR + same retransmission | -3.9 ± 2.5 | 0.73 ± 0.03 | 0.76 | 1.36 ± 0.07 | +0.29 | **worse** (lower PDR) |
| 5 m/s | LAQR-E (ρ 0.95) | QLFR + same sparse beacons + same retransmission | -1.6 ± 2.5 | 0.94 ± 0.02 | 0.96 | 1.13 ± 0.03 | +0.02 | same PDR, less energy |
| 5 m/s | LAQR-E (ρ 0.99) | QLFR (base paper, as published) | +5.6 ± 2.6 | 0.97 ± 0.01 | 0.90 | 0.98 ± 0.04 | +1.03 | **better on both** |
| 5 m/s | LAQR-E (ρ 0.99) | QLFR + same retransmission | -1.8 ± 2.0 | 0.77 ± 0.03 | 0.79 | 1.25 ± 0.07 | +0.39 | same PDR, less energy |
| 5 m/s | LAQR-E (ρ 0.99) | QLFR + same sparse beacons + same retransmission | +0.5 ± 2.3 | 1.00 ± 0.02 | 0.99 | 1.04 ± 0.04 | +0.12 | no significant difference |

## Rician K = 5, fresh seeds 200–209

Absolute means (PDR, energy J, delay s):

| Scenario | QLFR (base paper, as published) | QLFR + same retransmission | QLFR + same sparse beacons + same retransmission | LAQR-E (ρ 0.95) | LAQR-E (ρ 0.99) |
|---|---|---|---|---|---|
| Density 100–500, spread-out | 0.755 / 4484 / 2.35 | 0.852 / 5622 / 3.02 | 0.868 / 4163 / 3.03 | 0.870 / 4096 / 3.08 | 0.894 / 4311 / 3.16 |
| Density 100–500, simultaneous | 0.689 / 4254 / 2.51 | 0.830 / 5610 / 3.29 | 0.856 / 4148 / 3.23 | 0.837 / 3985 / 3.30 | 0.858 / 4175 / 3.32 |
| 1 source | 0.896 / 2680 / 1.44 | 0.898 / 2888 / 1.55 | 0.893 / 1972 / 1.69 | 0.951 / 1883 / 1.88 | 0.980 / 1995 / 1.94 |
| 2 sources | 0.892 / 3185 / 1.65 | 0.896 / 3539 / 1.79 | 0.900 / 2537 / 2.09 | 0.941 / 2530 / 2.27 | 0.974 / 2730 / 2.25 |
| 5 sources | 0.810 / 4390 / 2.47 | 0.890 / 5585 / 3.16 | 0.894 / 4130 / 3.00 | 0.905 / 4005 / 3.05 | 0.933 / 4200 / 3.15 |
| 10 sources | 0.604 / 4938 / 2.97 | 0.756 / 7152 / 4.66 | 0.749 / 5397 / 4.12 | 0.747 / 5302 / 4.16 | 0.766 / 5435 / 4.16 |
| 1 m/s | 0.829 / 4305 / 2.43 | 0.899 / 5362 / 3.06 | 0.899 / 3722 / 2.69 | 0.920 / 3797 / 2.73 | 0.938 / 3994 / 2.81 |
| 5 m/s | 0.831 / 4476 / 2.51 | 0.896 / 5551 / 3.06 | 0.889 / 4358 / 3.42 | 0.865 / 4082 / 3.39 | 0.876 / 4263 / 3.45 |

| Scenario | Ours | Against | ΔPDR | Energy | J/pkt | Lifetime | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | LAQR-E (ρ 0.95) | QLFR (base paper, as published) | +11.2 ± 1.4 | 0.91 ± 0.01 | 0.84 | 0.89 ± 0.04 | +0.73 | **better on both** |
| Density 100–500, spread-out | LAQR-E (ρ 0.95) | QLFR + same retransmission | +1.6 ± 1.1 | 0.73 ± 0.02 | 0.73 | 1.22 ± 0.04 | +0.05 | **better on both** |
| Density 100–500, spread-out | LAQR-E (ρ 0.95) | QLFR + same sparse beacons + same retransmission | +0.1 ± 1.0 | 0.97 ± 0.01 | 0.97 | 1.06 ± 0.02 | +0.05 | same PDR, less energy |
| Density 100–500, spread-out | LAQR-E (ρ 0.99) | QLFR (base paper, as published) | +13.6 ± 1.2 | 0.96 ± 0.01 | 0.86 | 0.84 ± 0.03 | +0.80 | **better on both** |
| Density 100–500, spread-out | LAQR-E (ρ 0.99) | QLFR + same retransmission | +3.9 ± 0.8 | 0.77 ± 0.02 | 0.74 | 1.15 ± 0.04 | +0.13 | **better on both** |
| Density 100–500, spread-out | LAQR-E (ρ 0.99) | QLFR + same sparse beacons + same retransmission | +2.5 ± 0.8 | 1.02 ± 0.01 | 0.99 | 1.00 ± 0.02 | +0.12 | **higher PDR, less energy per delivered packet** |
| Density 100–500, simultaneous | LAQR-E (ρ 0.95) | QLFR (base paper, as published) | +14.7 ± 1.5 | 0.94 ± 0.01 | 0.83 | 0.84 ± 0.04 | +0.79 | **better on both** |
| Density 100–500, simultaneous | LAQR-E (ρ 0.95) | QLFR + same retransmission | +0.6 ± 0.5 | 0.71 ± 0.01 | 0.73 | 1.23 ± 0.05 | +0.01 | **better on both** |
| Density 100–500, simultaneous | LAQR-E (ρ 0.95) | QLFR + same sparse beacons + same retransmission | -2.0 ± 0.7 | 0.94 ± 0.01 | 0.97 | 1.09 ± 0.02 | +0.06 | **worse** (lower PDR) |
| Density 100–500, simultaneous | LAQR-E (ρ 0.99) | QLFR (base paper, as published) | +16.8 ± 1.3 | 0.98 ± 0.01 | 0.85 | 0.80 ± 0.03 | +0.81 | **better on both** |
| Density 100–500, simultaneous | LAQR-E (ρ 0.99) | QLFR + same retransmission | +2.7 ± 0.4 | 0.74 ± 0.01 | 0.74 | 1.17 ± 0.05 | +0.02 | **better on both** |
| Density 100–500, simultaneous | LAQR-E (ρ 0.99) | QLFR + same sparse beacons + same retransmission | +0.0 ± 0.8 | 0.99 ± 0.01 | 0.99 | 1.04 ± 0.02 | +0.08 | same PDR, less energy |
| 1 source | LAQR-E (ρ 0.95) | QLFR (base paper, as published) | +5.6 ± 3.0 | 0.70 ± 0.02 | 0.66 | 1.29 ± 0.08 | +0.45 | **better on both** |
| 1 source | LAQR-E (ρ 0.95) | QLFR + same retransmission | +5.3 ± 3.0 | 0.65 ± 0.02 | 0.62 | 1.43 ± 0.04 | +0.34 | **better on both** |
| 1 source | LAQR-E (ρ 0.95) | QLFR + same sparse beacons + same retransmission | +5.8 ± 3.2 | 0.96 ± 0.02 | 0.90 | 1.05 ± 0.04 | +0.19 | **better on both** |
| 1 source | LAQR-E (ρ 0.99) | QLFR (base paper, as published) | +8.5 ± 2.4 | 0.74 ± 0.03 | 0.68 | 1.21 ± 0.09 | +0.50 | **better on both** |
| 1 source | LAQR-E (ρ 0.99) | QLFR + same retransmission | +8.2 ± 2.8 | 0.69 ± 0.02 | 0.63 | 1.34 ± 0.07 | +0.38 | **better on both** |
| 1 source | LAQR-E (ρ 0.99) | QLFR + same sparse beacons + same retransmission | +8.7 ± 3.1 | 1.01 ± 0.02 | 0.92 | 0.97 ± 0.02 | +0.21 | **higher PDR, less energy per delivered packet** |
| 2 sources | LAQR-E (ρ 0.95) | QLFR (base paper, as published) | +4.9 ± 1.3 | 0.80 ± 0.03 | 0.75 | 1.14 ± 0.07 | +0.63 | **better on both** |
| 2 sources | LAQR-E (ρ 0.95) | QLFR + same retransmission | +4.6 ± 1.8 | 0.72 ± 0.04 | 0.68 | 1.29 ± 0.07 | +0.48 | **better on both** |
| 2 sources | LAQR-E (ρ 0.95) | QLFR + same sparse beacons + same retransmission | +4.1 ± 1.4 | 1.00 ± 0.04 | 0.95 | 1.03 ± 0.05 | +0.18 | **higher PDR, less energy per delivered packet** |
| 2 sources | LAQR-E (ρ 0.99) | QLFR (base paper, as published) | +8.4 ± 2.4 | 0.86 ± 0.04 | 0.78 | 1.01 ± 0.06 | +0.60 | **better on both** |
| 2 sources | LAQR-E (ρ 0.99) | QLFR + same retransmission | +7.5 ± 1.4 | 0.77 ± 0.04 | 0.71 | 1.14 ± 0.07 | +0.45 | **better on both** |
| 2 sources | LAQR-E (ρ 0.99) | QLFR + same sparse beacons + same retransmission | +7.4 ± 1.1 | 1.07 ± 0.03 | 0.99 | 0.92 ± 0.06 | +0.14 | higher PDR, more energy |
| 5 sources | LAQR-E (ρ 0.95) | QLFR (base paper, as published) | +8.9 ± 2.5 | 0.91 ± 0.03 | 0.82 | 1.03 ± 0.07 | +0.60 | **better on both** |
| 5 sources | LAQR-E (ρ 0.95) | QLFR + same retransmission | +1.6 ± 2.2 | 0.72 ± 0.03 | 0.71 | 1.34 ± 0.10 | -0.09 | same PDR, less energy |
| 5 sources | LAQR-E (ρ 0.95) | QLFR + same sparse beacons + same retransmission | +1.1 ± 1.6 | 0.97 ± 0.03 | 0.96 | 1.07 ± 0.05 | +0.06 | same PDR, less energy |
| 5 sources | LAQR-E (ρ 0.99) | QLFR (base paper, as published) | +11.7 ± 3.0 | 0.96 ± 0.04 | 0.84 | 0.96 ± 0.07 | +0.70 | **better on both** |
| 5 sources | LAQR-E (ρ 0.99) | QLFR + same retransmission | +4.4 ± 1.6 | 0.75 ± 0.04 | 0.72 | 1.25 ± 0.09 | +0.01 | **better on both** |
| 5 sources | LAQR-E (ρ 0.99) | QLFR + same sparse beacons + same retransmission | +3.9 ± 1.5 | 1.02 ± 0.03 | 0.98 | 1.00 ± 0.04 | +0.16 | higher PDR, same energy |
| 10 sources | LAQR-E (ρ 0.95) | QLFR (base paper, as published) | +14.1 ± 1.6 | 1.07 ± 0.03 | 0.87 | 0.84 ± 0.07 | +1.21 | **higher PDR, less energy per delivered packet** |
| 10 sources | LAQR-E (ρ 0.95) | QLFR + same retransmission | -1.2 ± 2.0 | 0.74 ± 0.02 | 0.75 | 1.25 ± 0.07 | -0.49 | same PDR, less energy |
| 10 sources | LAQR-E (ρ 0.95) | QLFR + same sparse beacons + same retransmission | -0.2 ± 1.7 | 0.98 ± 0.02 | 0.99 | 1.05 ± 0.04 | +0.06 | no significant difference |
| 10 sources | LAQR-E (ρ 0.99) | QLFR (base paper, as published) | +16.0 ± 2.0 | 1.10 ± 0.03 | 0.87 | 0.84 ± 0.08 | +1.21 | **higher PDR, less energy per delivered packet** |
| 10 sources | LAQR-E (ρ 0.99) | QLFR + same retransmission | +0.7 ± 2.2 | 0.76 ± 0.02 | 0.75 | 1.24 ± 0.09 | -0.49 | same PDR, less energy |
| 10 sources | LAQR-E (ρ 0.99) | QLFR + same sparse beacons + same retransmission | +1.7 ± 1.4 | 1.01 ± 0.02 | 0.99 | 1.04 ± 0.05 | +0.06 | higher PDR, same energy |
| 1 m/s | LAQR-E (ρ 0.95) | QLFR (base paper, as published) | +9.2 ± 2.1 | 0.88 ± 0.02 | 0.79 | 1.03 ± 0.06 | +0.31 | **better on both** |
| 1 m/s | LAQR-E (ρ 0.95) | QLFR + same retransmission | +2.0 ± 1.8 | 0.71 ± 0.03 | 0.69 | 1.31 ± 0.08 | -0.33 | **better on both** |
| 1 m/s | LAQR-E (ρ 0.95) | QLFR + same sparse beacons + same retransmission | +2.1 ± 2.0 | 1.02 ± 0.04 | 1.00 | 1.03 ± 0.05 | +0.02 | higher PDR, same energy |
| 1 m/s | LAQR-E (ρ 0.99) | QLFR (base paper, as published) | +11.0 ± 3.0 | 0.93 ± 0.03 | 0.82 | 0.97 ± 0.05 | +0.40 | **better on both** |
| 1 m/s | LAQR-E (ρ 0.99) | QLFR + same retransmission | +3.8 ± 1.4 | 0.75 ± 0.04 | 0.72 | 1.23 ± 0.08 | -0.25 | **better on both** |
| 1 m/s | LAQR-E (ρ 0.99) | QLFR + same sparse beacons + same retransmission | +3.9 ± 1.8 | 1.08 ± 0.04 | 1.03 | 0.96 ± 0.04 | +0.11 | higher PDR, more energy |
| 5 m/s | LAQR-E (ρ 0.95) | QLFR (base paper, as published) | +3.7 ± 1.5 | 0.91 ± 0.03 | 0.87 | 1.04 ± 0.08 | +0.91 | **better on both** |
| 5 m/s | LAQR-E (ρ 0.95) | QLFR + same retransmission | -3.1 ± 0.9 | 0.74 ± 0.04 | 0.76 | 1.31 ± 0.10 | +0.33 | **worse** (lower PDR) |
| 5 m/s | LAQR-E (ρ 0.95) | QLFR + same sparse beacons + same retransmission | -2.2 ± 1.4 | 0.94 ± 0.02 | 0.96 | 1.12 ± 0.05 | -0.04 | **worse** (lower PDR) |
| 5 m/s | LAQR-E (ρ 0.99) | QLFR (base paper, as published) | +4.7 ± 2.4 | 0.95 ± 0.02 | 0.90 | 0.98 ± 0.06 | +0.96 | **better on both** |
| 5 m/s | LAQR-E (ρ 0.99) | QLFR + same retransmission | -2.0 ± 1.3 | 0.77 ± 0.03 | 0.79 | 1.24 ± 0.08 | +0.39 | **worse** (lower PDR) |
| 5 m/s | LAQR-E (ρ 0.99) | QLFR + same sparse beacons + same retransmission | -1.2 ± 2.6 | 0.98 ± 0.01 | 0.99 | 1.06 ± 0.05 | +0.02 | same PDR, less energy |

## Verdict counts

| Seed set | Ours | Against | Verdicts |
|---|---|---|---|
| k5_eval | LAQR-E (ρ 0.95) | QLFR (base paper, as published) | 7× **better on both**; 1× **higher PDR, less energy per delivered packet** |
| k5_eval | LAQR-E (ρ 0.95) | QLFR + same retransmission | 4× same PDR, less energy; 3× **better on both**; 1× **worse** (lower PDR) |
| k5_eval | LAQR-E (ρ 0.95) | QLFR + same sparse beacons + same retransmission | 3× same PDR, less energy; 1× **worse** (lower PDR); 1× **better on both**; 1× **higher PDR, less energy per delivered packet**; 1× no significant difference; 1× higher PDR, more energy |
| k5_eval | LAQR-E (ρ 0.99) | QLFR (base paper, as published) | 7× **better on both**; 1× **higher PDR, less energy per delivered packet** |
| k5_eval | LAQR-E (ρ 0.99) | QLFR + same retransmission | 6× **better on both**; 2× same PDR, less energy |
| k5_eval | LAQR-E (ρ 0.99) | QLFR + same sparse beacons + same retransmission | 3× **higher PDR, less energy per delivered packet**; 2× higher PDR, more energy; 2× no significant difference; 1× higher PDR, same energy |
| k5_fresh | LAQR-E (ρ 0.95) | QLFR (base paper, as published) | 7× **better on both**; 1× **higher PDR, less energy per delivered packet** |
| k5_fresh | LAQR-E (ρ 0.95) | QLFR + same retransmission | 5× **better on both**; 2× same PDR, less energy; 1× **worse** (lower PDR) |
| k5_fresh | LAQR-E (ρ 0.95) | QLFR + same sparse beacons + same retransmission | 2× same PDR, less energy; 2× **worse** (lower PDR); 1× **better on both**; 1× **higher PDR, less energy per delivered packet**; 1× no significant difference; 1× higher PDR, same energy |
| k5_fresh | LAQR-E (ρ 0.99) | QLFR (base paper, as published) | 7× **better on both**; 1× **higher PDR, less energy per delivered packet** |
| k5_fresh | LAQR-E (ρ 0.99) | QLFR + same retransmission | 6× **better on both**; 1× same PDR, less energy; 1× **worse** (lower PDR) |
| k5_fresh | LAQR-E (ρ 0.99) | QLFR + same sparse beacons + same retransmission | 2× **higher PDR, less energy per delivered packet**; 2× same PDR, less energy; 2× higher PDR, more energy; 2× higher PDR, same energy |
