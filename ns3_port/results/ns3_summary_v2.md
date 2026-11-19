# Final comparison (randomised implicit-ACK timeout for every retransmitting protocol)

Ratios are ours / baseline; ΔPDR in points; lifetime = projected time until the most-drained node fails. Mean ± 95% CI over 10 seeds. Absolute table: PDR / energy (J) / delay (s).

## No fading, evaluation seeds 0–9

| Scenario | LAQR-E (ρ 0.95) | QLFR as published | QLFR+R | QLFR-SR (sparse beacons + retx) | QLAR (JMSE 2025) |
|---|---|---|---|---|---|
| Density 100–500, spread-out | 0.915 / 4819 / 2.82 | 0.800 / 4663 / 2.00 | 0.880 / 4976 / 2.36 | 0.880 / 4387 / 2.66 | 0.472 / 3874 / 3.79 |
| Density 100–500, simultaneous | 0.888 / 4780 / 3.27 | 0.703 / 4294 / 2.30 | 0.862 / 5522 / 3.15 | 0.864 / 4462 / 3.15 | 0.478 / 4073 / 4.55 |
| 1 source | 0.954 / 1651 / 1.16 | 0.952 / 2314 / 0.74 | 0.948 / 2338 / 0.74 | 0.896 / 1893 / 1.01 | 0.608 / 2613 / 2.30 |
| 2 sources | 0.961 / 2367 / 1.44 | 0.894 / 2864 / 0.95 | 0.931 / 2718 / 0.98 | 0.892 / 2386 / 1.32 | 0.590 / 2901 / 2.62 |
| 5 sources | 0.950 / 4753 / 2.76 | 0.844 / 4617 / 2.07 | 0.896 / 4738 / 2.24 | 0.902 / 4139 / 2.54 | 0.538 / 4043 / 3.90 |
| 10 sources | 0.812 / 6652 / 4.96 | 0.615 / 5186 / 2.80 | 0.791 / 7640 / 4.99 | 0.816 / 6687 / 4.84 | 0.361 / 5659 / 5.84 |
| 1 m/s | 0.972 / 4502 / 2.19 | 0.860 / 4519 / 2.00 | 0.904 / 4262 / 1.95 | 0.898 / 3480 / 1.87 | 0.823 / 4797 / 3.89 |
| 5 m/s | 0.930 / 4722 / 3.11 | 0.853 / 4655 / 2.11 | 0.899 / 4800 / 2.30 | 0.894 / 4566 / 2.99 | 0.444 / 3829 / 3.66 |

| Scenario | Ours | Against | ΔPDR | Energy | J/pkt | Lifetime | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | LAQR-E (ρ 0.95) | QLFR as published | +11.4 ± 1.0 | 1.03 ± 0.02 | 0.92 | 0.84 ± 0.02 | +0.82 | **higher PDR, less energy per delivered packet** |
| Density 100–500, spread-out | LAQR-E (ρ 0.95) | QLFR+R | +3.4 ± 0.4 | 0.97 ± 0.03 | 0.92 | 0.99 ± 0.03 | +0.46 | **better on both** |
| Density 100–500, spread-out | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | +3.4 ± 0.5 | 1.10 ± 0.02 | 1.05 | 0.94 ± 0.01 | +0.16 | higher PDR, more energy |
| Density 100–500, spread-out | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +44.2 ± 1.7 | 1.24 ± 0.02 | 0.63 | 0.79 ± 0.03 | -0.97 | **higher PDR, less energy per delivered packet** |
| Density 100–500, simultaneous | LAQR-E (ρ 0.95) | QLFR as published | +18.5 ± 1.4 | 1.11 ± 0.02 | 0.92 | 0.76 ± 0.02 | +0.97 | **higher PDR, less energy per delivered packet** |
| Density 100–500, simultaneous | LAQR-E (ρ 0.95) | QLFR+R | +2.6 ± 0.7 | 0.87 ± 0.02 | 0.83 | 1.11 ± 0.04 | +0.12 | **better on both** |
| Density 100–500, simultaneous | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | +2.4 ± 0.6 | 1.07 ± 0.02 | 1.03 | 0.98 ± 0.02 | +0.12 | higher PDR, more energy |
| Density 100–500, simultaneous | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +41.0 ± 1.1 | 1.17 ± 0.03 | 0.61 | 0.89 ± 0.04 | -1.29 | **higher PDR, less energy per delivered packet** |
| 1 source | LAQR-E (ρ 0.95) | QLFR as published | +0.2 ± 3.9 | 0.72 ± 0.05 | 0.72 | 1.28 ± 0.12 | +0.42 | same PDR, less energy |
| 1 source | LAQR-E (ρ 0.95) | QLFR+R | +0.6 ± 3.2 | 0.71 ± 0.05 | 0.71 | 1.29 ± 0.14 | +0.42 | same PDR, less energy |
| 1 source | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | +5.8 ± 3.1 | 0.88 ± 0.04 | 0.82 | 1.19 ± 0.08 | +0.15 | **better on both** |
| 1 source | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +34.6 ± 4.8 | 0.63 ± 0.01 | 0.40 | 1.42 ± 0.06 | -1.14 | **better on both** |
| 2 sources | LAQR-E (ρ 0.95) | QLFR as published | +6.7 ± 1.4 | 0.83 ± 0.06 | 0.77 | 1.06 ± 0.10 | +0.49 | **better on both** |
| 2 sources | LAQR-E (ρ 0.95) | QLFR+R | +3.0 ± 2.6 | 0.88 ± 0.07 | 0.86 | 0.99 ± 0.12 | +0.46 | **better on both** |
| 2 sources | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | +6.9 ± 1.9 | 1.00 ± 0.06 | 0.92 | 1.02 ± 0.09 | +0.13 | **higher PDR, less energy per delivered packet** |
| 2 sources | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +37.1 ± 3.2 | 0.82 ± 0.04 | 0.50 | 1.04 ± 0.10 | -1.18 | **better on both** |
| 5 sources | LAQR-E (ρ 0.95) | QLFR as published | +10.6 ± 2.0 | 1.03 ± 0.02 | 0.92 | 0.89 ± 0.04 | +0.69 | **higher PDR, less energy per delivered packet** |
| 5 sources | LAQR-E (ρ 0.95) | QLFR+R | +5.4 ± 1.2 | 1.01 ± 0.07 | 0.95 | 0.92 ± 0.09 | +0.52 | higher PDR, same energy |
| 5 sources | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | +4.7 ± 1.1 | 1.15 ± 0.04 | 1.09 | 0.88 ± 0.03 | +0.22 | higher PDR, more energy |
| 5 sources | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +41.1 ± 3.5 | 1.18 ± 0.04 | 0.67 | 0.86 ± 0.09 | -1.14 | **higher PDR, less energy per delivered packet** |
| 10 sources | LAQR-E (ρ 0.95) | QLFR as published | +19.7 ± 1.6 | 1.28 ± 0.02 | 0.97 | 0.69 ± 0.03 | +2.16 | **higher PDR, less energy per delivered packet** |
| 10 sources | LAQR-E (ρ 0.95) | QLFR+R | +2.1 ± 1.2 | 0.87 ± 0.01 | 0.85 | 1.03 ± 0.05 | -0.03 | **better on both** |
| 10 sources | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | -0.4 ± 0.9 | 0.99 ± 0.01 | 1.00 | 1.01 ± 0.03 | +0.12 | no significant difference |
| 10 sources | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +45.1 ± 2.3 | 1.18 ± 0.03 | 0.52 | 0.82 ± 0.05 | -0.87 | **higher PDR, less energy per delivered packet** |
| 1 m/s | LAQR-E (ρ 0.95) | QLFR as published | +11.2 ± 1.8 | 1.00 ± 0.05 | 0.88 | 0.88 ± 0.05 | +0.18 | **higher PDR, less energy per delivered packet** |
| 1 m/s | LAQR-E (ρ 0.95) | QLFR+R | +6.8 ± 1.0 | 1.08 ± 0.12 | 1.00 | 0.82 ± 0.10 | +0.24 | higher PDR, same energy |
| 1 m/s | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | +7.4 ± 1.2 | 1.30 ± 0.10 | 1.20 | 0.76 ± 0.06 | +0.32 | higher PDR, more energy |
| 1 m/s | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +14.9 ± 2.6 | 0.94 ± 0.06 | 0.80 | 1.26 ± 0.12 | -1.70 | **better on both** |
| 5 m/s | LAQR-E (ρ 0.95) | QLFR as published | +7.8 ± 1.4 | 1.02 ± 0.03 | 0.93 | 0.92 ± 0.06 | +1.00 | **higher PDR, less energy per delivered packet** |
| 5 m/s | LAQR-E (ρ 0.95) | QLFR+R | +3.2 ± 0.8 | 0.99 ± 0.06 | 0.96 | 0.96 ± 0.07 | +0.81 | higher PDR, same energy |
| 5 m/s | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | +3.6 ± 1.1 | 1.04 ± 0.03 | 0.99 | 1.00 ± 0.06 | +0.12 | higher PDR, more energy |
| 5 m/s | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +48.6 ± 3.5 | 1.24 ± 0.05 | 0.59 | 0.76 ± 0.05 | -0.55 | **higher PDR, less energy per delivered packet** |

## No fading, fresh seeds 200–209

| Scenario | LAQR-E (ρ 0.95) | QLFR as published | QLFR+R | QLFR-SR (sparse beacons + retx) | QLAR (JMSE 2025) |
|---|---|---|---|---|---|
| Density 100–500, spread-out | 0.915 / 4815 / 2.82 | 0.792 / 4670 / 1.99 | 0.877 / 5077 / 2.40 | 0.877 / 4348 / 2.63 | 0.477 / 3817 / 3.75 |
| Density 100–500, simultaneous | 0.895 / 4797 / 3.28 | 0.695 / 4314 / 2.28 | 0.856 / 5660 / 3.17 | 0.863 / 4540 / 3.13 | 0.472 / 3990 / 4.59 |
| 1 source | 0.962 / 1664 / 1.21 | 0.938 / 2380 / 0.73 | 0.938 / 2407 / 0.74 | 0.898 / 1867 / 1.02 | 0.596 / 2610 / 2.25 |
| 2 sources | 0.970 / 2451 / 1.48 | 0.900 / 2864 / 0.92 | 0.945 / 2518 / 0.89 | 0.896 / 2525 / 1.40 | 0.593 / 2933 / 2.40 |
| 5 sources | 0.951 / 4783 / 2.82 | 0.837 / 4652 / 2.17 | 0.900 / 5124 / 2.52 | 0.896 / 4152 / 2.60 | 0.546 / 4072 / 3.81 |
| 10 sources | 0.808 / 6708 / 4.77 | 0.600 / 5149 / 2.73 | 0.779 / 7584 / 4.90 | 0.820 / 6792 / 4.89 | 0.377 / 5573 / 5.67 |
| 1 m/s | 0.969 / 4577 / 2.22 | 0.856 / 4621 / 2.04 | 0.901 / 4398 / 2.04 | 0.895 / 3519 / 1.88 | 0.813 / 4780 / 3.63 |
| 5 m/s | 0.927 / 4795 / 3.24 | 0.834 / 4644 / 2.19 | 0.897 / 5126 / 2.56 | 0.894 / 4684 / 3.14 | 0.444 / 3852 / 3.80 |

| Scenario | Ours | Against | ΔPDR | Energy | J/pkt | Lifetime | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | LAQR-E (ρ 0.95) | QLFR as published | +12.3 ± 1.0 | 1.03 ± 0.02 | 0.91 | 0.83 ± 0.03 | +0.83 | **higher PDR, less energy per delivered packet** |
| Density 100–500, spread-out | LAQR-E (ρ 0.95) | QLFR+R | +3.8 ± 1.0 | 0.95 ± 0.04 | 0.91 | 0.99 ± 0.03 | +0.42 | **better on both** |
| Density 100–500, spread-out | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | +3.8 ± 0.6 | 1.11 ± 0.02 | 1.05 | 0.94 ± 0.02 | +0.19 | higher PDR, more energy |
| Density 100–500, spread-out | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +43.6 ± 1.7 | 1.30 ± 0.13 | 0.67 | 0.79 ± 0.05 | -0.92 | **higher PDR, less energy per delivered packet** |
| Density 100–500, simultaneous | LAQR-E (ρ 0.95) | QLFR as published | +20.0 ± 1.5 | 1.11 ± 0.01 | 0.90 | 0.73 ± 0.02 | +1.00 | **higher PDR, less energy per delivered packet** |
| Density 100–500, simultaneous | LAQR-E (ρ 0.95) | QLFR+R | +3.8 ± 1.0 | 0.85 ± 0.02 | 0.81 | 1.09 ± 0.02 | +0.10 | **better on both** |
| Density 100–500, simultaneous | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | +3.1 ± 0.5 | 1.06 ± 0.01 | 1.01 | 0.98 ± 0.02 | +0.15 | higher PDR, more energy |
| Density 100–500, simultaneous | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +42.3 ± 1.5 | 1.24 ± 0.14 | 0.65 | 0.86 ± 0.05 | -1.30 | **higher PDR, less energy per delivered packet** |
| 1 source | LAQR-E (ρ 0.95) | QLFR as published | +2.4 ± 2.1 | 0.71 ± 0.05 | 0.69 | 1.29 ± 0.16 | +0.48 | **better on both** |
| 1 source | LAQR-E (ρ 0.95) | QLFR+R | +2.4 ± 2.0 | 0.70 ± 0.05 | 0.68 | 1.32 ± 0.19 | +0.46 | **better on both** |
| 1 source | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | +6.4 ± 1.5 | 0.89 ± 0.03 | 0.83 | 1.15 ± 0.06 | +0.19 | **better on both** |
| 1 source | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +36.6 ± 5.2 | 0.64 ± 0.01 | 0.40 | 1.39 ± 0.08 | -1.04 | **better on both** |
| 2 sources | LAQR-E (ρ 0.95) | QLFR as published | +7.0 ± 2.0 | 0.86 ± 0.06 | 0.80 | 0.99 ± 0.09 | +0.55 | **better on both** |
| 2 sources | LAQR-E (ρ 0.95) | QLFR+R | +2.5 ± 2.8 | 0.98 ± 0.06 | 0.95 | 0.85 ± 0.08 | +0.58 | no significant difference |
| 2 sources | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | +7.4 ± 1.2 | 0.97 ± 0.04 | 0.90 | 1.03 ± 0.06 | +0.07 | **higher PDR, less energy per delivered packet** |
| 2 sources | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +37.7 ± 4.9 | 0.84 ± 0.03 | 0.51 | 1.04 ± 0.09 | -0.93 | **better on both** |
| 5 sources | LAQR-E (ρ 0.95) | QLFR as published | +11.4 ± 2.2 | 1.03 ± 0.03 | 0.91 | 0.86 ± 0.06 | +0.65 | **higher PDR, less energy per delivered packet** |
| 5 sources | LAQR-E (ρ 0.95) | QLFR+R | +5.1 ± 1.0 | 0.94 ± 0.05 | 0.89 | 0.97 ± 0.08 | +0.30 | **better on both** |
| 5 sources | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | +5.4 ± 1.4 | 1.15 ± 0.04 | 1.09 | 0.86 ± 0.04 | +0.22 | higher PDR, more energy |
| 5 sources | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +40.4 ± 2.6 | 1.18 ± 0.04 | 0.68 | 0.75 ± 0.07 | -0.98 | **higher PDR, less energy per delivered packet** |
| 10 sources | LAQR-E (ρ 0.95) | QLFR as published | +20.8 ± 1.8 | 1.30 ± 0.02 | 0.97 | 0.69 ± 0.05 | +2.04 | higher PDR, more energy |
| 10 sources | LAQR-E (ρ 0.95) | QLFR+R | +2.9 ± 2.1 | 0.88 ± 0.01 | 0.85 | 1.03 ± 0.06 | -0.13 | **better on both** |
| 10 sources | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | -1.2 ± 1.1 | 0.99 ± 0.01 | 1.00 | 1.04 ± 0.03 | -0.12 | **worse** (lower PDR) |
| 10 sources | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +43.1 ± 3.1 | 1.20 ± 0.03 | 0.56 | 0.78 ± 0.04 | -0.90 | **higher PDR, less energy per delivered packet** |
| 1 m/s | LAQR-E (ρ 0.95) | QLFR as published | +11.3 ± 1.6 | 0.99 ± 0.05 | 0.88 | 0.88 ± 0.06 | +0.18 | **higher PDR, less energy per delivered packet** |
| 1 m/s | LAQR-E (ρ 0.95) | QLFR+R | +6.8 ± 0.6 | 1.05 ± 0.08 | 0.98 | 0.83 ± 0.10 | +0.18 | higher PDR, same energy |
| 1 m/s | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | +7.4 ± 0.7 | 1.31 ± 0.07 | 1.21 | 0.73 ± 0.03 | +0.34 | higher PDR, more energy |
| 1 m/s | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +15.6 ± 1.9 | 0.96 ± 0.06 | 0.81 | 1.12 ± 0.15 | -1.41 | **higher PDR, less energy per delivered packet** |
| 5 m/s | LAQR-E (ρ 0.95) | QLFR as published | +9.3 ± 1.9 | 1.03 ± 0.02 | 0.93 | 0.90 ± 0.05 | +1.05 | **higher PDR, less energy per delivered packet** |
| 5 m/s | LAQR-E (ρ 0.95) | QLFR+R | +3.0 ± 1.5 | 0.95 ± 0.09 | 0.92 | 1.00 ± 0.08 | +0.68 | **higher PDR, less energy per delivered packet** |
| 5 m/s | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | +3.3 ± 1.6 | 1.03 ± 0.03 | 0.99 | 0.99 ± 0.05 | +0.10 | higher PDR, same energy |
| 5 m/s | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +48.3 ± 3.6 | 1.25 ± 0.05 | 0.60 | 0.72 ± 0.05 | -0.57 | **higher PDR, less energy per delivered packet** |

## Rician K = 5, seeds 0–9

| Scenario | QLFR as published |
|---|---|
| Density 100–500, spread-out | 0.762 / 4467 / 2.34 |
| Density 100–500, simultaneous | 0.698 / 4235 / 2.53 |
| 1 source | 0.884 / 2720 / 1.42 |
| 2 sources | 0.895 / 3185 / 1.68 |
| 5 sources | 0.826 / 4366 / 2.37 |
| 10 sources | 0.621 / 4988 / 3.00 |
| 1 m/s | 0.834 / 4208 / 2.37 |
| 5 m/s | 0.823 / 4416 / 2.37 |

| Scenario | Ours | Against | ΔPDR | Energy | J/pkt | Lifetime | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|---|

## Rayleigh, seeds 0–9

| Scenario | QLFR as published |
|---|---|
| Density 100–500, spread-out | 0.696 / 4150 / 2.32 |
| Density 100–500, simultaneous | 0.655 / 4031 / 2.42 |
| 1 source | 0.886 / 2791 / 1.88 |
| 2 sources | 0.883 / 3187 / 2.03 |
| 5 sources | 0.763 / 4027 / 2.37 |
| 10 sources | 0.601 / 4687 / 2.79 |
| 1 m/s | 0.769 / 3868 / 2.37 |
| 5 m/s | 0.766 / 4111 / 2.40 |

| Scenario | Ours | Against | ΔPDR | Energy | J/pkt | Lifetime | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|---|

## Verdict counts

| Seed set | Ours | Against | Verdicts |
|---|---|---|---|
| eval | LAQR-E (ρ 0.95) | QLFR as published | 6× **higher PDR, less energy per delivered packet**; 1× same PDR, less energy; 1× **better on both** |
| eval | LAQR-E (ρ 0.95) | QLFR+R | 4× **better on both**; 3× higher PDR, same energy; 1× same PDR, less energy |
| eval | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | 5× higher PDR, more energy; 1× **better on both**; 1× **higher PDR, less energy per delivered packet**; 1× no significant difference |
| eval | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | 5× **higher PDR, less energy per delivered packet**; 3× **better on both** |
| fresh | LAQR-E (ρ 0.95) | QLFR as published | 5× **higher PDR, less energy per delivered packet**; 2× **better on both**; 1× higher PDR, more energy |
| fresh | LAQR-E (ρ 0.95) | QLFR+R | 5× **better on both**; 1× no significant difference; 1× higher PDR, same energy; 1× **higher PDR, less energy per delivered packet** |
| fresh | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | 4× higher PDR, more energy; 1× **better on both**; 1× **higher PDR, less energy per delivered packet**; 1× **worse** (lower PDR); 1× higher PDR, same energy |
| fresh | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | 6× **higher PDR, less energy per delivered packet**; 2× **better on both** |
