# Final comparison (randomised implicit-ACK timeout for every retransmitting protocol)

Ratios are ours / baseline; ΔPDR in points; lifetime = projected time until the most-drained node fails. Mean ± 95% CI over 10 seeds. Absolute table: PDR / energy (J) / delay (s).

## No fading, evaluation seeds 0–9

| Scenario | LAQR-E (ρ 0.95) | LAQR-E fading profile (ρ 0.995) | QLFR as published | QLFR+R | QLFR-SR (sparse beacons + retx) | QLAR (JMSE 2025) |
|---|---|---|---|---|---|---|
| Density 100–500, spread-out | 0.915 / 4819 / 2.82 | 0.930 / 5239 / 2.96 | 0.800 / 4663 / 2.00 | 0.880 / 4976 / 2.36 | 0.880 / 4387 / 2.66 | 0.472 / 3874 / 3.79 |
| Density 100–500, simultaneous | 0.888 / 4780 / 3.27 | 0.906 / 5130 / 3.35 | 0.703 / 4294 / 2.30 | 0.862 / 5522 / 3.15 | 0.864 / 4462 / 3.15 | 0.478 / 4073 / 4.55 |
| 1 source | 0.954 / 1651 / 1.16 | 0.984 / 1928 / 1.06 | 0.952 / 2314 / 0.74 | 0.948 / 2338 / 0.74 | 0.896 / 1893 / 1.01 | 0.608 / 2613 / 2.30 |
| 2 sources | 0.961 / 2367 / 1.44 | 0.993 / 2886 / 1.48 | 0.894 / 2864 / 0.95 | 0.931 / 2718 / 0.98 | 0.892 / 2386 / 1.32 | 0.590 / 2901 / 2.62 |
| 5 sources | 0.950 / 4753 / 2.76 | 0.965 / 5196 / 2.98 | 0.844 / 4617 / 2.07 | 0.896 / 4738 / 2.24 | 0.902 / 4139 / 2.54 | 0.538 / 4043 / 3.90 |
| 10 sources | 0.812 / 6652 / 4.96 | 0.825 / 6871 / 4.97 | 0.615 / 5186 / 2.80 | 0.791 / 7640 / 4.99 | 0.816 / 6687 / 4.84 | 0.361 / 5659 / 5.84 |
| 1 m/s | 0.972 / 4502 / 2.19 | 0.983 / 4978 / 2.39 | 0.860 / 4519 / 2.00 | 0.904 / 4262 / 1.95 | 0.898 / 3480 / 1.87 | 0.823 / 4797 / 3.89 |
| 5 m/s | 0.930 / 4722 / 3.11 | 0.950 / 5138 / 3.18 | 0.853 / 4655 / 2.11 | 0.899 / 4800 / 2.30 | 0.894 / 4566 / 2.99 | 0.444 / 3829 / 3.66 |

| Scenario | Ours | Against | ΔPDR | Energy | J/pkt | Lifetime | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | LAQR-E (ρ 0.95) | QLFR as published | +11.4 ± 1.0 | 1.03 ± 0.02 | 0.92 | 0.84 ± 0.02 | +0.82 | **higher PDR, less energy per delivered packet** |
| Density 100–500, spread-out | LAQR-E (ρ 0.95) | QLFR+R | +3.4 ± 0.4 | 0.97 ± 0.03 | 0.92 | 0.99 ± 0.03 | +0.46 | **better on both** |
| Density 100–500, spread-out | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | +3.4 ± 0.5 | 1.10 ± 0.02 | 1.05 | 0.94 ± 0.01 | +0.16 | higher PDR, more energy |
| Density 100–500, spread-out | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +44.2 ± 1.7 | 1.24 ± 0.02 | 0.63 | 0.79 ± 0.03 | -0.97 | **higher PDR, less energy per delivered packet** |
| Density 100–500, spread-out | LAQR-E fading profile (ρ 0.995) | QLFR as published | +12.9 ± 1.0 | 1.12 ± 0.01 | 0.98 | 0.78 ± 0.02 | +0.96 | **higher PDR, less energy per delivered packet** |
| Density 100–500, spread-out | LAQR-E fading profile (ρ 0.995) | QLFR+R | +4.9 ± 0.4 | 1.05 ± 0.03 | 0.99 | 0.92 ± 0.03 | +0.60 | higher PDR, more energy |
| Density 100–500, spread-out | LAQR-E fading profile (ρ 0.995) | QLFR-SR (sparse beacons + retx) | +4.9 ± 0.5 | 1.19 ± 0.02 | 1.12 | 0.87 ± 0.02 | +0.30 | higher PDR, more energy |
| Density 100–500, spread-out | LAQR-E fading profile (ρ 0.995) | QLAR (JMSE 2025) | +45.7 ± 1.4 | 1.35 ± 0.02 | 0.67 | 0.73 ± 0.04 | -0.83 | **higher PDR, less energy per delivered packet** |
| Density 100–500, simultaneous | LAQR-E (ρ 0.95) | QLFR as published | +18.5 ± 1.4 | 1.11 ± 0.02 | 0.92 | 0.76 ± 0.02 | +0.97 | **higher PDR, less energy per delivered packet** |
| Density 100–500, simultaneous | LAQR-E (ρ 0.95) | QLFR+R | +2.6 ± 0.7 | 0.87 ± 0.02 | 0.83 | 1.11 ± 0.04 | +0.12 | **better on both** |
| Density 100–500, simultaneous | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | +2.4 ± 0.6 | 1.07 ± 0.02 | 1.03 | 0.98 ± 0.02 | +0.12 | higher PDR, more energy |
| Density 100–500, simultaneous | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +41.0 ± 1.1 | 1.17 ± 0.03 | 0.61 | 0.89 ± 0.04 | -1.29 | **higher PDR, less energy per delivered packet** |
| Density 100–500, simultaneous | LAQR-E fading profile (ρ 0.995) | QLFR as published | +20.3 ± 1.3 | 1.19 ± 0.01 | 0.96 | 0.70 ± 0.01 | +1.06 | **higher PDR, less energy per delivered packet** |
| Density 100–500, simultaneous | LAQR-E fading profile (ρ 0.995) | QLFR+R | +4.4 ± 0.7 | 0.93 ± 0.02 | 0.88 | 1.03 ± 0.02 | +0.20 | **better on both** |
| Density 100–500, simultaneous | LAQR-E fading profile (ρ 0.995) | QLFR-SR (sparse beacons + retx) | +4.2 ± 0.6 | 1.15 ± 0.01 | 1.09 | 0.91 ± 0.02 | +0.21 | higher PDR, more energy |
| Density 100–500, simultaneous | LAQR-E fading profile (ρ 0.995) | QLAR (JMSE 2025) | +42.8 ± 1.2 | 1.26 ± 0.02 | 0.64 | 0.83 ± 0.03 | -1.20 | **higher PDR, less energy per delivered packet** |
| 1 source | LAQR-E (ρ 0.95) | QLFR as published | +0.2 ± 3.9 | 0.72 ± 0.05 | 0.72 | 1.28 ± 0.12 | +0.42 | same PDR, less energy |
| 1 source | LAQR-E (ρ 0.95) | QLFR+R | +0.6 ± 3.2 | 0.71 ± 0.05 | 0.71 | 1.29 ± 0.14 | +0.42 | same PDR, less energy |
| 1 source | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | +5.8 ± 3.1 | 0.88 ± 0.04 | 0.82 | 1.19 ± 0.08 | +0.15 | **better on both** |
| 1 source | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +34.6 ± 4.8 | 0.63 ± 0.01 | 0.40 | 1.42 ± 0.06 | -1.14 | **better on both** |
| 1 source | LAQR-E fading profile (ρ 0.995) | QLFR as published | +3.2 ± 2.7 | 0.84 ± 0.06 | 0.81 | 1.02 ± 0.10 | +0.33 | **better on both** |
| 1 source | LAQR-E fading profile (ρ 0.995) | QLFR+R | +3.6 ± 2.6 | 0.83 ± 0.07 | 0.80 | 1.03 ± 0.11 | +0.32 | **better on both** |
| 1 source | LAQR-E fading profile (ρ 0.995) | QLFR-SR (sparse beacons + retx) | +8.8 ± 1.5 | 1.02 ± 0.05 | 0.93 | 0.95 ± 0.07 | +0.05 | **higher PDR, less energy per delivered packet** |
| 1 source | LAQR-E fading profile (ρ 0.995) | QLAR (JMSE 2025) | +37.6 ± 5.0 | 0.74 ± 0.03 | 0.46 | 1.14 ± 0.10 | -1.24 | **better on both** |
| 2 sources | LAQR-E (ρ 0.95) | QLFR as published | +6.7 ± 1.4 | 0.83 ± 0.06 | 0.77 | 1.06 ± 0.10 | +0.49 | **better on both** |
| 2 sources | LAQR-E (ρ 0.95) | QLFR+R | +3.0 ± 2.6 | 0.88 ± 0.07 | 0.86 | 0.99 ± 0.12 | +0.46 | **better on both** |
| 2 sources | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | +6.9 ± 1.9 | 1.00 ± 0.06 | 0.92 | 1.02 ± 0.09 | +0.13 | **higher PDR, less energy per delivered packet** |
| 2 sources | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +37.1 ± 3.2 | 0.82 ± 0.04 | 0.50 | 1.04 ± 0.10 | -1.18 | **better on both** |
| 2 sources | LAQR-E fading profile (ρ 0.995) | QLFR as published | +9.9 ± 0.9 | 1.02 ± 0.07 | 0.91 | 0.83 ± 0.08 | +0.53 | **higher PDR, less energy per delivered packet** |
| 2 sources | LAQR-E fading profile (ρ 0.995) | QLFR+R | +6.2 ± 2.0 | 1.08 ± 0.10 | 1.01 | 0.78 ± 0.10 | +0.50 | higher PDR, same energy |
| 2 sources | LAQR-E fading profile (ρ 0.995) | QLFR-SR (sparse beacons + retx) | +10.1 ± 0.9 | 1.21 ± 0.06 | 1.09 | 0.80 ± 0.04 | +0.17 | higher PDR, more energy |
| 2 sources | LAQR-E fading profile (ρ 0.995) | QLAR (JMSE 2025) | +40.3 ± 3.1 | 1.00 ± 0.03 | 0.59 | 0.81 ± 0.07 | -1.13 | **higher PDR, less energy per delivered packet** |
| 5 sources | LAQR-E (ρ 0.95) | QLFR as published | +10.6 ± 2.0 | 1.03 ± 0.02 | 0.92 | 0.89 ± 0.04 | +0.69 | **higher PDR, less energy per delivered packet** |
| 5 sources | LAQR-E (ρ 0.95) | QLFR+R | +5.4 ± 1.2 | 1.01 ± 0.07 | 0.95 | 0.92 ± 0.09 | +0.52 | higher PDR, same energy |
| 5 sources | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | +4.7 ± 1.1 | 1.15 ± 0.04 | 1.09 | 0.88 ± 0.03 | +0.22 | higher PDR, more energy |
| 5 sources | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +41.1 ± 3.5 | 1.18 ± 0.04 | 0.67 | 0.86 ± 0.09 | -1.14 | **higher PDR, less energy per delivered packet** |
| 5 sources | LAQR-E fading profile (ρ 0.995) | QLFR as published | +12.1 ± 1.7 | 1.13 ± 0.02 | 0.98 | 0.79 ± 0.02 | +0.91 | higher PDR, more energy |
| 5 sources | LAQR-E fading profile (ρ 0.995) | QLFR+R | +6.9 ± 0.8 | 1.11 ± 0.08 | 1.03 | 0.82 ± 0.06 | +0.74 | higher PDR, more energy |
| 5 sources | LAQR-E fading profile (ρ 0.995) | QLFR-SR (sparse beacons + retx) | +6.2 ± 0.5 | 1.26 ± 0.05 | 1.18 | 0.79 ± 0.04 | +0.44 | higher PDR, more energy |
| 5 sources | LAQR-E fading profile (ρ 0.995) | QLAR (JMSE 2025) | +42.6 ± 3.2 | 1.29 ± 0.05 | 0.72 | 0.76 ± 0.08 | -0.92 | **higher PDR, less energy per delivered packet** |
| 10 sources | LAQR-E (ρ 0.95) | QLFR as published | +19.7 ± 1.6 | 1.28 ± 0.02 | 0.97 | 0.69 ± 0.03 | +2.16 | **higher PDR, less energy per delivered packet** |
| 10 sources | LAQR-E (ρ 0.95) | QLFR+R | +2.1 ± 1.2 | 0.87 ± 0.01 | 0.85 | 1.03 ± 0.05 | -0.03 | **better on both** |
| 10 sources | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | -0.4 ± 0.9 | 0.99 ± 0.01 | 1.00 | 1.01 ± 0.03 | +0.12 | no significant difference |
| 10 sources | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +45.1 ± 2.3 | 1.18 ± 0.03 | 0.52 | 0.82 ± 0.05 | -0.87 | **higher PDR, less energy per delivered packet** |
| 10 sources | LAQR-E fading profile (ρ 0.995) | QLFR as published | +21.1 ± 1.7 | 1.32 ± 0.02 | 0.99 | 0.66 ± 0.03 | +2.17 | higher PDR, more energy |
| 10 sources | LAQR-E fading profile (ρ 0.995) | QLFR+R | +3.4 ± 1.3 | 0.90 ± 0.01 | 0.86 | 0.99 ± 0.04 | -0.02 | **better on both** |
| 10 sources | LAQR-E fading profile (ρ 0.995) | QLFR-SR (sparse beacons + retx) | +0.9 ± 1.0 | 1.03 ± 0.01 | 1.02 | 0.97 ± 0.03 | +0.12 | no significant difference |
| 10 sources | LAQR-E fading profile (ρ 0.995) | QLAR (JMSE 2025) | +46.4 ± 2.7 | 1.21 ± 0.02 | 0.53 | 0.79 ± 0.05 | -0.87 | **higher PDR, less energy per delivered packet** |
| 1 m/s | LAQR-E (ρ 0.95) | QLFR as published | +11.2 ± 1.8 | 1.00 ± 0.05 | 0.88 | 0.88 ± 0.05 | +0.18 | **higher PDR, less energy per delivered packet** |
| 1 m/s | LAQR-E (ρ 0.95) | QLFR+R | +6.8 ± 1.0 | 1.08 ± 0.12 | 1.00 | 0.82 ± 0.10 | +0.24 | higher PDR, same energy |
| 1 m/s | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | +7.4 ± 1.2 | 1.30 ± 0.10 | 1.20 | 0.76 ± 0.06 | +0.32 | higher PDR, more energy |
| 1 m/s | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +14.9 ± 2.6 | 0.94 ± 0.06 | 0.80 | 1.26 ± 0.12 | -1.70 | **better on both** |
| 1 m/s | LAQR-E fading profile (ρ 0.995) | QLFR as published | +12.3 ± 1.7 | 1.10 ± 0.04 | 0.97 | 0.79 ± 0.03 | +0.39 | higher PDR, more energy |
| 1 m/s | LAQR-E fading profile (ρ 0.995) | QLFR+R | +7.9 ± 0.7 | 1.19 ± 0.13 | 1.09 | 0.73 ± 0.08 | +0.44 | higher PDR, more energy |
| 1 m/s | LAQR-E fading profile (ρ 0.995) | QLFR-SR (sparse beacons + retx) | +8.4 ± 0.8 | 1.44 ± 0.09 | 1.31 | 0.68 ± 0.04 | +0.52 | higher PDR, more energy |
| 1 m/s | LAQR-E fading profile (ρ 0.995) | QLAR (JMSE 2025) | +16.0 ± 2.3 | 1.04 ± 0.05 | 0.87 | 1.12 ± 0.10 | -1.50 | **higher PDR, less energy per delivered packet** |
| 5 m/s | LAQR-E (ρ 0.95) | QLFR as published | +7.8 ± 1.4 | 1.02 ± 0.03 | 0.93 | 0.92 ± 0.06 | +1.00 | **higher PDR, less energy per delivered packet** |
| 5 m/s | LAQR-E (ρ 0.95) | QLFR+R | +3.2 ± 0.8 | 0.99 ± 0.06 | 0.96 | 0.96 ± 0.07 | +0.81 | higher PDR, same energy |
| 5 m/s | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | +3.6 ± 1.1 | 1.04 ± 0.03 | 0.99 | 1.00 ± 0.06 | +0.12 | higher PDR, more energy |
| 5 m/s | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +48.6 ± 3.5 | 1.24 ± 0.05 | 0.59 | 0.76 ± 0.05 | -0.55 | **higher PDR, less energy per delivered packet** |
| 5 m/s | LAQR-E fading profile (ρ 0.995) | QLFR as published | +9.8 ± 1.9 | 1.10 ± 0.03 | 0.99 | 0.84 ± 0.04 | +1.07 | higher PDR, more energy |
| 5 m/s | LAQR-E fading profile (ρ 0.995) | QLFR+R | +5.2 ± 0.8 | 1.08 ± 0.06 | 1.02 | 0.87 ± 0.05 | +0.87 | higher PDR, more energy |
| 5 m/s | LAQR-E fading profile (ρ 0.995) | QLFR-SR (sparse beacons + retx) | +5.6 ± 1.0 | 1.13 ± 0.03 | 1.06 | 0.91 ± 0.04 | +0.18 | higher PDR, more energy |
| 5 m/s | LAQR-E fading profile (ρ 0.995) | QLAR (JMSE 2025) | +50.6 ± 3.0 | 1.34 ± 0.05 | 0.63 | 0.69 ± 0.03 | -0.48 | **higher PDR, less energy per delivered packet** |

## No fading, fresh seeds 200–209

| Scenario | LAQR-E (ρ 0.95) | LAQR-E fading profile (ρ 0.995) | QLFR as published | QLFR+R | QLFR-SR (sparse beacons + retx) | QLAR (JMSE 2025) |
|---|---|---|---|---|---|---|
| Density 100–500, spread-out | 0.915 / 4815 / 2.82 | 0.928 / 5267 / 2.95 | 0.792 / 4670 / 1.99 | 0.877 / 5077 / 2.40 | 0.877 / 4348 / 2.63 | 0.477 / 3901 / 3.76 |
| Density 100–500, simultaneous | 0.895 / 4797 / 3.28 | 0.906 / 5154 / 3.33 | 0.695 / 4314 / 2.28 | 0.856 / 5660 / 3.17 | 0.863 / 4540 / 3.13 | 0.471 / 4079 / 4.60 |
| 1 source | 0.962 / 1664 / 1.21 | 0.992 / 1966 / 1.13 | 0.938 / 2380 / 0.73 | 0.938 / 2407 / 0.74 | 0.898 / 1867 / 1.02 | 0.596 / 2610 / 2.25 |
| 2 sources | 0.970 / 2451 / 1.48 | 0.996 / 2977 / 1.47 | 0.900 / 2864 / 0.92 | 0.945 / 2518 / 0.89 | 0.896 / 2525 / 1.40 | 0.593 / 2933 / 2.40 |
| 5 sources | 0.951 / 4783 / 2.82 | 0.966 / 5218 / 2.94 | 0.837 / 4652 / 2.17 | 0.900 / 5124 / 2.52 | 0.896 / 4152 / 2.60 | 0.546 / 4072 / 3.81 |
| 10 sources | 0.808 / 6708 / 4.77 | 0.823 / 6933 / 4.96 | 0.600 / 5149 / 2.73 | 0.779 / 7584 / 4.90 | 0.820 / 6792 / 4.89 | 0.377 / 5573 / 5.67 |
| 1 m/s | 0.969 / 4577 / 2.22 | 0.978 / 5050 / 2.47 | 0.856 / 4621 / 2.04 | 0.901 / 4398 / 2.04 | 0.895 / 3519 / 1.88 | 0.813 / 4780 / 3.63 |
| 5 m/s | 0.927 / 4795 / 3.24 | 0.944 / 5192 / 3.30 | 0.834 / 4644 / 2.19 | 0.897 / 5126 / 2.56 | 0.894 / 4684 / 3.14 | 0.444 / 3852 / 3.80 |

| Scenario | Ours | Against | ΔPDR | Energy | J/pkt | Lifetime | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | LAQR-E (ρ 0.95) | QLFR as published | +12.3 ± 1.0 | 1.03 ± 0.02 | 0.91 | 0.83 ± 0.03 | +0.83 | **higher PDR, less energy per delivered packet** |
| Density 100–500, spread-out | LAQR-E (ρ 0.95) | QLFR+R | +3.8 ± 1.0 | 0.95 ± 0.04 | 0.91 | 0.99 ± 0.03 | +0.42 | **better on both** |
| Density 100–500, spread-out | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | +3.8 ± 0.6 | 1.11 ± 0.02 | 1.05 | 0.94 ± 0.02 | +0.19 | higher PDR, more energy |
| Density 100–500, spread-out | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +43.7 ± 1.6 | 1.24 ± 0.03 | 0.63 | 0.79 ± 0.05 | -0.94 | **higher PDR, less energy per delivered packet** |
| Density 100–500, spread-out | LAQR-E fading profile (ρ 0.995) | QLFR as published | +13.6 ± 1.0 | 1.13 ± 0.02 | 0.98 | 0.76 ± 0.02 | +0.96 | higher PDR, more energy |
| Density 100–500, spread-out | LAQR-E fading profile (ρ 0.995) | QLFR+R | +5.1 ± 0.6 | 1.04 ± 0.04 | 0.98 | 0.91 ± 0.03 | +0.55 | higher PDR, same energy |
| Density 100–500, spread-out | LAQR-E fading profile (ρ 0.995) | QLFR-SR (sparse beacons + retx) | +5.1 ± 0.6 | 1.21 ± 0.02 | 1.13 | 0.86 ± 0.02 | +0.32 | higher PDR, more energy |
| Density 100–500, spread-out | LAQR-E fading profile (ρ 0.995) | QLAR (JMSE 2025) | +45.0 ± 1.9 | 1.35 ± 0.03 | 0.67 | 0.72 ± 0.05 | -0.81 | **higher PDR, less energy per delivered packet** |
| Density 100–500, simultaneous | LAQR-E (ρ 0.95) | QLFR as published | +20.0 ± 1.5 | 1.11 ± 0.01 | 0.90 | 0.73 ± 0.02 | +1.00 | **higher PDR, less energy per delivered packet** |
| Density 100–500, simultaneous | LAQR-E (ρ 0.95) | QLFR+R | +3.8 ± 1.0 | 0.85 ± 0.02 | 0.81 | 1.09 ± 0.02 | +0.10 | **better on both** |
| Density 100–500, simultaneous | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | +3.1 ± 0.5 | 1.06 ± 0.01 | 1.01 | 0.98 ± 0.02 | +0.15 | higher PDR, more energy |
| Density 100–500, simultaneous | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +42.3 ± 1.5 | 1.18 ± 0.02 | 0.61 | 0.86 ± 0.05 | -1.32 | **higher PDR, less energy per delivered packet** |
| Density 100–500, simultaneous | LAQR-E fading profile (ρ 0.995) | QLFR as published | +21.1 ± 1.6 | 1.19 ± 0.01 | 0.96 | 0.68 ± 0.01 | +1.05 | **higher PDR, less energy per delivered packet** |
| Density 100–500, simultaneous | LAQR-E fading profile (ρ 0.995) | QLFR+R | +4.9 ± 0.8 | 0.91 ± 0.02 | 0.86 | 1.02 ± 0.02 | +0.16 | **better on both** |
| Density 100–500, simultaneous | LAQR-E fading profile (ρ 0.995) | QLFR-SR (sparse beacons + retx) | +4.2 ± 0.6 | 1.14 ± 0.01 | 1.07 | 0.91 ± 0.02 | +0.20 | higher PDR, more energy |
| Density 100–500, simultaneous | LAQR-E fading profile (ρ 0.995) | QLAR (JMSE 2025) | +43.4 ± 1.6 | 1.26 ± 0.03 | 0.65 | 0.80 ± 0.04 | -1.27 | **higher PDR, less energy per delivered packet** |
| 1 source | LAQR-E (ρ 0.95) | QLFR as published | +2.4 ± 2.1 | 0.71 ± 0.05 | 0.69 | 1.29 ± 0.16 | +0.48 | **better on both** |
| 1 source | LAQR-E (ρ 0.95) | QLFR+R | +2.4 ± 2.0 | 0.70 ± 0.05 | 0.68 | 1.32 ± 0.19 | +0.46 | **better on both** |
| 1 source | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | +6.4 ± 1.5 | 0.89 ± 0.03 | 0.83 | 1.15 ± 0.06 | +0.19 | **better on both** |
| 1 source | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +36.6 ± 5.2 | 0.64 ± 0.01 | 0.40 | 1.39 ± 0.08 | -1.04 | **better on both** |
| 1 source | LAQR-E fading profile (ρ 0.995) | QLFR as published | +5.4 ± 2.4 | 0.83 ± 0.06 | 0.79 | 1.03 ± 0.15 | +0.40 | **better on both** |
| 1 source | LAQR-E fading profile (ρ 0.995) | QLFR+R | +5.4 ± 2.1 | 0.83 ± 0.07 | 0.78 | 1.05 ± 0.18 | +0.39 | **better on both** |
| 1 source | LAQR-E fading profile (ρ 0.995) | QLFR-SR (sparse beacons + retx) | +9.4 ± 1.5 | 1.05 ± 0.03 | 0.96 | 0.91 ± 0.04 | +0.11 | **higher PDR, less energy per delivered packet** |
| 1 source | LAQR-E fading profile (ρ 0.995) | QLAR (JMSE 2025) | +39.6 ± 4.9 | 0.75 ± 0.02 | 0.45 | 1.10 ± 0.06 | -1.12 | **better on both** |
| 2 sources | LAQR-E (ρ 0.95) | QLFR as published | +7.0 ± 2.0 | 0.86 ± 0.06 | 0.80 | 0.99 ± 0.09 | +0.55 | **better on both** |
| 2 sources | LAQR-E (ρ 0.95) | QLFR+R | +2.5 ± 2.8 | 0.98 ± 0.06 | 0.95 | 0.85 ± 0.08 | +0.58 | no significant difference |
| 2 sources | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | +7.4 ± 1.2 | 0.97 ± 0.04 | 0.90 | 1.03 ± 0.06 | +0.07 | **higher PDR, less energy per delivered packet** |
| 2 sources | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +37.7 ± 4.9 | 0.84 ± 0.03 | 0.51 | 1.04 ± 0.09 | -0.93 | **better on both** |
| 2 sources | LAQR-E fading profile (ρ 0.995) | QLFR as published | +9.6 ± 1.1 | 1.05 ± 0.08 | 0.95 | 0.78 ± 0.08 | +0.55 | higher PDR, same energy |
| 2 sources | LAQR-E fading profile (ρ 0.995) | QLFR+R | +5.1 ± 2.0 | 1.19 ± 0.07 | 1.13 | 0.67 ± 0.05 | +0.58 | higher PDR, more energy |
| 2 sources | LAQR-E fading profile (ρ 0.995) | QLFR-SR (sparse beacons + retx) | +10.0 ± 0.9 | 1.18 ± 0.04 | 1.06 | 0.81 ± 0.04 | +0.07 | higher PDR, more energy |
| 2 sources | LAQR-E fading profile (ρ 0.995) | QLAR (JMSE 2025) | +40.3 ± 4.8 | 1.02 ± 0.03 | 0.60 | 0.82 ± 0.09 | -0.93 | **higher PDR, less energy per delivered packet** |
| 5 sources | LAQR-E (ρ 0.95) | QLFR as published | +11.4 ± 2.2 | 1.03 ± 0.03 | 0.91 | 0.86 ± 0.06 | +0.65 | **higher PDR, less energy per delivered packet** |
| 5 sources | LAQR-E (ρ 0.95) | QLFR+R | +5.1 ± 1.0 | 0.94 ± 0.05 | 0.89 | 0.97 ± 0.08 | +0.30 | **better on both** |
| 5 sources | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | +5.4 ± 1.4 | 1.15 ± 0.04 | 1.09 | 0.86 ± 0.04 | +0.22 | higher PDR, more energy |
| 5 sources | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +40.4 ± 2.6 | 1.18 ± 0.04 | 0.68 | 0.75 ± 0.07 | -0.98 | **higher PDR, less energy per delivered packet** |
| 5 sources | LAQR-E fading profile (ρ 0.995) | QLFR as published | +12.9 ± 2.2 | 1.12 ± 0.04 | 0.97 | 0.78 ± 0.05 | +0.77 | higher PDR, more energy |
| 5 sources | LAQR-E fading profile (ρ 0.995) | QLFR+R | +6.6 ± 1.2 | 1.02 ± 0.06 | 0.95 | 0.89 ± 0.07 | +0.42 | higher PDR, same energy |
| 5 sources | LAQR-E fading profile (ρ 0.995) | QLFR-SR (sparse beacons + retx) | +7.0 ± 1.2 | 1.26 ± 0.05 | 1.17 | 0.79 ± 0.04 | +0.35 | higher PDR, more energy |
| 5 sources | LAQR-E fading profile (ρ 0.995) | QLAR (JMSE 2025) | +42.0 ± 3.5 | 1.28 ± 0.06 | 0.73 | 0.68 ± 0.07 | -0.86 | **higher PDR, less energy per delivered packet** |
| 10 sources | LAQR-E (ρ 0.95) | QLFR as published | +20.8 ± 1.8 | 1.30 ± 0.02 | 0.97 | 0.69 ± 0.05 | +2.04 | higher PDR, more energy |
| 10 sources | LAQR-E (ρ 0.95) | QLFR+R | +2.9 ± 2.1 | 0.88 ± 0.01 | 0.85 | 1.03 ± 0.06 | -0.13 | **better on both** |
| 10 sources | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | -1.2 ± 1.1 | 0.99 ± 0.01 | 1.00 | 1.04 ± 0.03 | -0.12 | **worse** (lower PDR) |
| 10 sources | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +43.1 ± 3.1 | 1.20 ± 0.03 | 0.56 | 0.78 ± 0.04 | -0.90 | **higher PDR, less energy per delivered packet** |
| 10 sources | LAQR-E fading profile (ρ 0.995) | QLFR as published | +22.3 ± 2.1 | 1.35 ± 0.03 | 0.98 | 0.66 ± 0.04 | +2.23 | higher PDR, more energy |
| 10 sources | LAQR-E fading profile (ρ 0.995) | QLFR+R | +4.4 ± 2.3 | 0.91 ± 0.02 | 0.86 | 0.98 ± 0.05 | +0.06 | **better on both** |
| 10 sources | LAQR-E fading profile (ρ 0.995) | QLFR-SR (sparse beacons + retx) | +0.3 ± 1.2 | 1.02 ± 0.01 | 1.02 | 1.00 ± 0.03 | +0.07 | no significant difference |
| 10 sources | LAQR-E fading profile (ρ 0.995) | QLAR (JMSE 2025) | +44.6 ± 3.2 | 1.25 ± 0.03 | 0.57 | 0.75 ± 0.04 | -0.71 | **higher PDR, less energy per delivered packet** |
| 1 m/s | LAQR-E (ρ 0.95) | QLFR as published | +11.3 ± 1.6 | 0.99 ± 0.05 | 0.88 | 0.88 ± 0.06 | +0.18 | **higher PDR, less energy per delivered packet** |
| 1 m/s | LAQR-E (ρ 0.95) | QLFR+R | +6.8 ± 0.6 | 1.05 ± 0.08 | 0.98 | 0.83 ± 0.10 | +0.18 | higher PDR, same energy |
| 1 m/s | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | +7.4 ± 0.7 | 1.31 ± 0.07 | 1.21 | 0.73 ± 0.03 | +0.34 | higher PDR, more energy |
| 1 m/s | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +15.6 ± 1.9 | 0.96 ± 0.06 | 0.81 | 1.12 ± 0.15 | -1.41 | **higher PDR, less energy per delivered packet** |
| 1 m/s | LAQR-E fading profile (ρ 0.995) | QLFR as published | +12.1 ± 1.3 | 1.09 ± 0.04 | 0.96 | 0.79 ± 0.04 | +0.43 | **higher PDR, less energy per delivered packet** |
| 1 m/s | LAQR-E fading profile (ρ 0.995) | QLFR+R | +7.6 ± 0.8 | 1.16 ± 0.09 | 1.07 | 0.74 ± 0.10 | +0.44 | higher PDR, more energy |
| 1 m/s | LAQR-E fading profile (ρ 0.995) | QLFR-SR (sparse beacons + retx) | +8.2 ± 0.7 | 1.44 ± 0.08 | 1.32 | 0.66 ± 0.04 | +0.60 | higher PDR, more energy |
| 1 m/s | LAQR-E fading profile (ρ 0.995) | QLAR (JMSE 2025) | +16.4 ± 2.3 | 1.06 ± 0.06 | 0.88 | 1.01 ± 0.13 | -1.15 | **higher PDR, less energy per delivered packet** |
| 5 m/s | LAQR-E (ρ 0.95) | QLFR as published | +9.3 ± 1.9 | 1.03 ± 0.02 | 0.93 | 0.90 ± 0.05 | +1.05 | **higher PDR, less energy per delivered packet** |
| 5 m/s | LAQR-E (ρ 0.95) | QLFR+R | +3.0 ± 1.5 | 0.95 ± 0.09 | 0.92 | 1.00 ± 0.08 | +0.68 | **higher PDR, less energy per delivered packet** |
| 5 m/s | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | +3.3 ± 1.6 | 1.03 ± 0.03 | 0.99 | 0.99 ± 0.05 | +0.10 | higher PDR, same energy |
| 5 m/s | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +48.3 ± 3.6 | 1.25 ± 0.05 | 0.60 | 0.72 ± 0.05 | -0.57 | **higher PDR, less energy per delivered packet** |
| 5 m/s | LAQR-E fading profile (ρ 0.995) | QLFR as published | +11.0 ± 2.0 | 1.12 ± 0.02 | 0.99 | 0.81 ± 0.05 | +1.11 | higher PDR, more energy |
| 5 m/s | LAQR-E fading profile (ρ 0.995) | QLFR+R | +4.7 ± 1.3 | 1.03 ± 0.09 | 0.97 | 0.90 ± 0.08 | +0.75 | higher PDR, same energy |
| 5 m/s | LAQR-E fading profile (ρ 0.995) | QLFR-SR (sparse beacons + retx) | +5.0 ± 1.1 | 1.11 ± 0.03 | 1.05 | 0.89 ± 0.04 | +0.17 | higher PDR, more energy |
| 5 m/s | LAQR-E fading profile (ρ 0.995) | QLAR (JMSE 2025) | +50.0 ± 3.6 | 1.35 ± 0.06 | 0.63 | 0.64 ± 0.05 | -0.50 | **higher PDR, less energy per delivered packet** |

## Rician K = 5, seeds 0–9

| Scenario | LAQR-E (ρ 0.95) | LAQR-E fading profile (ρ 0.995) | QLFR as published | QLFR+R | QLFR-SR (sparse beacons + retx) | QLAR (JMSE 2025) |
|---|---|---|---|---|---|---|
| Density 100–500, spread-out | 0.892 / 4278 / 3.24 | 0.921 / 4675 / 3.30 | 0.762 / 4467 / 2.34 | 0.864 / 5472 / 3.02 | 0.884 / 4321 / 3.16 | 0.433 / 4558 / 4.92 |
| Density 100–500, simultaneous | 0.872 / 4177 / 3.42 | 0.902 / 4538 / 3.43 | 0.698 / 4235 / 2.53 | 0.856 / 5553 / 3.35 | 0.872 / 4288 / 3.33 | 0.433 / 4639 / 5.41 |
| 1 source | 0.938 / 1875 / 2.09 | 0.992 / 2126 / 1.85 | 0.884 / 2720 / 1.42 | 0.894 / 2901 / 1.54 | 0.896 / 1986 / 1.82 | 0.608 / 2950 / 3.52 |
| 2 sources | 0.953 / 2543 / 2.35 | 0.994 / 2865 / 2.17 | 0.895 / 3185 / 1.68 | 0.896 / 3548 / 1.91 | 0.892 / 2570 / 2.11 | 0.567 / 3358 / 3.91 |
| 5 sources | 0.917 / 4167 / 3.16 | 0.951 / 4546 / 3.23 | 0.826 / 4366 / 2.37 | 0.890 / 5376 / 2.96 | 0.898 / 4092 / 3.10 | 0.508 / 4741 / 5.09 |
| 10 sources | 0.799 / 5785 / 4.55 | 0.820 / 6021 / 4.61 | 0.621 / 4988 / 3.00 | 0.820 / 7595 / 4.96 | 0.806 / 5863 / 4.49 | 0.320 / 6077 / 6.50 |
| 1 m/s | 0.948 / 3899 / 2.78 | 0.968 / 4196 / 2.88 | 0.834 / 4208 / 2.37 | 0.895 / 5071 / 2.89 | 0.896 / 3577 / 2.64 | 0.735 / 5384 / 4.77 |
| 5 m/s | 0.887 / 4239 / 3.53 | 0.918 / 4611 / 3.52 | 0.823 / 4416 / 2.37 | 0.891 / 5462 / 2.99 | 0.892 / 4419 / 3.47 | 0.405 / 4457 / 4.91 |

| Scenario | Ours | Against | ΔPDR | Energy | J/pkt | Lifetime | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | LAQR-E (ρ 0.95) | QLFR as published | +13.0 ± 1.0 | 0.96 ± 0.01 | 0.87 | 0.86 ± 0.02 | +0.90 | **better on both** |
| Density 100–500, spread-out | LAQR-E (ρ 0.95) | QLFR+R | +2.8 ± 0.6 | 0.78 ± 0.01 | 0.77 | 1.17 ± 0.02 | +0.22 | **better on both** |
| Density 100–500, spread-out | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | +0.8 ± 0.9 | 0.99 ± 0.01 | 0.98 | 1.03 ± 0.03 | +0.07 | same PDR, less energy |
| Density 100–500, spread-out | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +45.9 ± 1.4 | 0.94 ± 0.01 | 0.47 | 1.03 ± 0.05 | -1.68 | **better on both** |
| Density 100–500, spread-out | LAQR-E fading profile (ρ 0.995) | QLFR as published | +15.9 ± 1.3 | 1.05 ± 0.01 | 0.91 | 0.77 ± 0.02 | +0.96 | **higher PDR, less energy per delivered packet** |
| Density 100–500, spread-out | LAQR-E fading profile (ρ 0.995) | QLFR+R | +5.7 ± 0.9 | 0.85 ± 0.01 | 0.81 | 1.06 ± 0.02 | +0.28 | **better on both** |
| Density 100–500, spread-out | LAQR-E fading profile (ρ 0.995) | QLFR-SR (sparse beacons + retx) | +3.7 ± 0.4 | 1.08 ± 0.01 | 1.03 | 0.93 ± 0.02 | +0.14 | higher PDR, more energy |
| Density 100–500, spread-out | LAQR-E fading profile (ρ 0.995) | QLAR (JMSE 2025) | +48.8 ± 1.1 | 1.03 ± 0.02 | 0.50 | 0.93 ± 0.05 | -1.62 | **higher PDR, less energy per delivered packet** |
| Density 100–500, simultaneous | LAQR-E (ρ 0.95) | QLFR as published | +17.4 ± 1.9 | 0.99 ± 0.01 | 0.85 | 0.80 ± 0.01 | +0.89 | **better on both** |
| Density 100–500, simultaneous | LAQR-E (ρ 0.95) | QLFR+R | +1.6 ± 1.0 | 0.75 ± 0.01 | 0.75 | 1.20 ± 0.03 | +0.06 | **better on both** |
| Density 100–500, simultaneous | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | -0.0 ± 0.7 | 0.97 ± 0.02 | 0.98 | 1.04 ± 0.03 | +0.08 | same PDR, less energy |
| Density 100–500, simultaneous | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +43.9 ± 1.4 | 0.90 ± 0.02 | 0.46 | 1.09 ± 0.04 | -2.00 | **better on both** |
| Density 100–500, simultaneous | LAQR-E fading profile (ρ 0.995) | QLFR as published | +20.5 ± 1.5 | 1.07 ± 0.01 | 0.89 | 0.74 ± 0.02 | +0.91 | **higher PDR, less energy per delivered packet** |
| Density 100–500, simultaneous | LAQR-E fading profile (ρ 0.995) | QLFR+R | +4.6 ± 0.9 | 0.82 ± 0.01 | 0.79 | 1.10 ± 0.04 | +0.08 | **better on both** |
| Density 100–500, simultaneous | LAQR-E fading profile (ρ 0.995) | QLFR-SR (sparse beacons + retx) | +3.0 ± 0.8 | 1.06 ± 0.02 | 1.02 | 0.95 ± 0.02 | +0.10 | higher PDR, more energy |
| Density 100–500, simultaneous | LAQR-E fading profile (ρ 0.995) | QLAR (JMSE 2025) | +46.9 ± 1.1 | 0.98 ± 0.02 | 0.49 | 1.00 ± 0.05 | -1.98 | **better on both** |
| 1 source | LAQR-E (ρ 0.95) | QLFR as published | +5.4 ± 1.5 | 0.69 ± 0.02 | 0.65 | 1.32 ± 0.07 | +0.67 | **better on both** |
| 1 source | LAQR-E (ρ 0.95) | QLFR+R | +4.4 ± 3.1 | 0.65 ± 0.03 | 0.62 | 1.44 ± 0.09 | +0.54 | **better on both** |
| 1 source | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | +4.2 ± 3.3 | 0.95 ± 0.02 | 0.90 | 1.04 ± 0.05 | +0.27 | **better on both** |
| 1 source | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +33.0 ± 5.4 | 0.64 ± 0.01 | 0.41 | 1.41 ± 0.07 | -1.43 | **better on both** |
| 1 source | LAQR-E fading profile (ρ 0.995) | QLFR as published | +10.8 ± 1.0 | 0.78 ± 0.02 | 0.70 | 1.16 ± 0.06 | +0.43 | **better on both** |
| 1 source | LAQR-E fading profile (ρ 0.995) | QLFR+R | +9.8 ± 1.4 | 0.73 ± 0.03 | 0.66 | 1.26 ± 0.07 | +0.31 | **better on both** |
| 1 source | LAQR-E fading profile (ρ 0.995) | QLFR-SR (sparse beacons + retx) | +9.6 ± 1.3 | 1.07 ± 0.02 | 0.97 | 0.92 ± 0.02 | +0.03 | **higher PDR, less energy per delivered packet** |
| 1 source | LAQR-E fading profile (ρ 0.995) | QLAR (JMSE 2025) | +38.4 ± 5.7 | 0.72 ± 0.02 | 0.44 | 1.24 ± 0.09 | -1.67 | **better on both** |
| 2 sources | LAQR-E (ρ 0.95) | QLFR as published | +5.8 ± 1.7 | 0.80 ± 0.03 | 0.75 | 1.13 ± 0.10 | +0.67 | **better on both** |
| 2 sources | LAQR-E (ρ 0.95) | QLFR+R | +5.7 ± 1.7 | 0.72 ± 0.03 | 0.68 | 1.30 ± 0.12 | +0.44 | **better on both** |
| 2 sources | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | +6.1 ± 1.6 | 0.99 ± 0.05 | 0.93 | 1.00 ± 0.07 | +0.24 | **higher PDR, less energy per delivered packet** |
| 2 sources | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +38.6 ± 5.2 | 0.76 ± 0.03 | 0.45 | 1.16 ± 0.12 | -1.56 | **better on both** |
| 2 sources | LAQR-E fading profile (ρ 0.995) | QLFR as published | +9.9 ± 1.2 | 0.90 ± 0.03 | 0.81 | 0.98 ± 0.07 | +0.49 | **better on both** |
| 2 sources | LAQR-E fading profile (ρ 0.995) | QLFR+R | +9.8 ± 0.7 | 0.81 ± 0.04 | 0.73 | 1.12 ± 0.07 | +0.26 | **better on both** |
| 2 sources | LAQR-E fading profile (ρ 0.995) | QLFR-SR (sparse beacons + retx) | +10.2 ± 1.1 | 1.12 ± 0.04 | 1.00 | 0.86 ± 0.04 | +0.06 | higher PDR, more energy |
| 2 sources | LAQR-E fading profile (ρ 0.995) | QLAR (JMSE 2025) | +42.7 ± 4.6 | 0.85 ± 0.03 | 0.49 | 0.99 ± 0.07 | -1.74 | **better on both** |
| 5 sources | LAQR-E (ρ 0.95) | QLFR as published | +9.1 ± 1.4 | 0.95 ± 0.02 | 0.86 | 0.94 ± 0.04 | +0.79 | **better on both** |
| 5 sources | LAQR-E (ρ 0.95) | QLFR+R | +2.7 ± 1.4 | 0.78 ± 0.04 | 0.75 | 1.19 ± 0.05 | +0.20 | **better on both** |
| 5 sources | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | +1.9 ± 1.4 | 1.02 ± 0.04 | 1.00 | 0.99 ± 0.05 | +0.07 | higher PDR, same energy |
| 5 sources | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +40.8 ± 3.0 | 0.88 ± 0.03 | 0.49 | 1.07 ± 0.05 | -1.92 | **better on both** |
| 5 sources | LAQR-E fading profile (ρ 0.995) | QLFR as published | +12.5 ± 2.2 | 1.04 ± 0.02 | 0.91 | 0.84 ± 0.03 | +0.85 | **higher PDR, less energy per delivered packet** |
| 5 sources | LAQR-E fading profile (ρ 0.995) | QLFR+R | +6.1 ± 2.1 | 0.85 ± 0.03 | 0.79 | 1.07 ± 0.04 | +0.26 | **better on both** |
| 5 sources | LAQR-E fading profile (ρ 0.995) | QLFR-SR (sparse beacons + retx) | +5.3 ± 1.7 | 1.11 ± 0.06 | 1.05 | 0.90 ± 0.06 | +0.13 | higher PDR, more energy |
| 5 sources | LAQR-E fading profile (ρ 0.995) | QLAR (JMSE 2025) | +44.2 ± 3.3 | 0.96 ± 0.04 | 0.51 | 0.97 ± 0.06 | -1.86 | **better on both** |
| 10 sources | LAQR-E (ρ 0.95) | QLFR as published | +17.8 ± 2.4 | 1.16 ± 0.02 | 0.90 | 0.76 ± 0.04 | +1.55 | **higher PDR, less energy per delivered packet** |
| 10 sources | LAQR-E (ρ 0.95) | QLFR+R | -2.1 ± 2.0 | 0.76 ± 0.01 | 0.78 | 1.20 ± 0.05 | -0.41 | **worse** (lower PDR) |
| 10 sources | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | -0.7 ± 1.9 | 0.99 ± 0.02 | 1.00 | 1.05 ± 0.03 | +0.05 | no significant difference |
| 10 sources | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +47.9 ± 2.7 | 0.95 ± 0.02 | 0.38 | 1.04 ± 0.06 | -1.96 | **better on both** |
| 10 sources | LAQR-E fading profile (ρ 0.995) | QLFR as published | +19.9 ± 1.7 | 1.21 ± 0.02 | 0.91 | 0.70 ± 0.02 | +1.61 | **higher PDR, less energy per delivered packet** |
| 10 sources | LAQR-E fading profile (ρ 0.995) | QLFR+R | -0.0 ± 0.8 | 0.79 ± 0.01 | 0.79 | 1.11 ± 0.04 | -0.35 | same PDR, less energy |
| 10 sources | LAQR-E fading profile (ρ 0.995) | QLFR-SR (sparse beacons + retx) | +1.4 ± 1.7 | 1.03 ± 0.01 | 1.01 | 0.97 ± 0.03 | +0.12 | no significant difference |
| 10 sources | LAQR-E fading profile (ρ 0.995) | QLAR (JMSE 2025) | +50.0 ± 1.8 | 0.99 ± 0.02 | 0.39 | 0.96 ± 0.05 | -1.90 | **higher PDR, less energy per delivered packet** |
| 1 m/s | LAQR-E (ρ 0.95) | QLFR as published | +11.4 ± 1.3 | 0.93 ± 0.02 | 0.82 | 0.94 ± 0.04 | +0.40 | **better on both** |
| 1 m/s | LAQR-E (ρ 0.95) | QLFR+R | +5.4 ± 0.9 | 0.77 ± 0.03 | 0.73 | 1.16 ± 0.06 | -0.12 | **better on both** |
| 1 m/s | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | +5.2 ± 1.1 | 1.09 ± 0.04 | 1.03 | 0.91 ± 0.05 | +0.13 | higher PDR, more energy |
| 1 m/s | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +21.3 ± 2.1 | 0.73 ± 0.03 | 0.56 | 1.46 ± 0.15 | -2.00 | **better on both** |
| 1 m/s | LAQR-E fading profile (ρ 0.995) | QLFR as published | +13.4 ± 1.6 | 1.00 ± 0.02 | 0.86 | 0.86 ± 0.04 | +0.50 | **higher PDR, less energy per delivered packet** |
| 1 m/s | LAQR-E fading profile (ρ 0.995) | QLFR+R | +7.3 ± 1.2 | 0.83 ± 0.03 | 0.77 | 1.06 ± 0.06 | -0.02 | **better on both** |
| 1 m/s | LAQR-E fading profile (ρ 0.995) | QLFR-SR (sparse beacons + retx) | +7.2 ± 1.4 | 1.17 ± 0.03 | 1.09 | 0.83 ± 0.03 | +0.23 | higher PDR, more energy |
| 1 m/s | LAQR-E fading profile (ρ 0.995) | QLAR (JMSE 2025) | +23.3 ± 2.5 | 0.78 ± 0.03 | 0.59 | 1.34 ± 0.15 | -1.90 | **better on both** |
| 5 m/s | LAQR-E (ρ 0.95) | QLFR as published | +6.4 ± 2.5 | 0.96 ± 0.02 | 0.89 | 0.99 ± 0.06 | +1.16 | **better on both** |
| 5 m/s | LAQR-E (ρ 0.95) | QLFR+R | -0.4 ± 2.0 | 0.78 ± 0.03 | 0.78 | 1.24 ± 0.07 | +0.54 | same PDR, less energy |
| 5 m/s | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | -0.5 ± 1.7 | 0.96 ± 0.02 | 0.97 | 1.09 ± 0.03 | +0.06 | same PDR, less energy |
| 5 m/s | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +48.2 ± 2.5 | 0.95 ± 0.02 | 0.43 | 1.03 ± 0.07 | -1.39 | **better on both** |
| 5 m/s | LAQR-E fading profile (ρ 0.995) | QLFR as published | +9.6 ± 2.0 | 1.04 ± 0.02 | 0.94 | 0.88 ± 0.04 | +1.16 | **higher PDR, less energy per delivered packet** |
| 5 m/s | LAQR-E fading profile (ρ 0.995) | QLFR+R | +2.8 ± 1.6 | 0.85 ± 0.03 | 0.82 | 1.10 ± 0.05 | +0.53 | **better on both** |
| 5 m/s | LAQR-E fading profile (ρ 0.995) | QLFR-SR (sparse beacons + retx) | +2.6 ± 1.3 | 1.04 ± 0.01 | 1.01 | 0.97 ± 0.03 | +0.06 | higher PDR, more energy |
| 5 m/s | LAQR-E fading profile (ρ 0.995) | QLAR (JMSE 2025) | +51.4 ± 1.8 | 1.04 ± 0.03 | 0.46 | 0.92 ± 0.07 | -1.39 | **higher PDR, less energy per delivered packet** |

## Measured-channel fading, Rician K = 9 (lowest measured), seeds 0–9

| Scenario | LAQR-E (ρ 0.95) | LAQR-E fading profile (ρ 0.995) | QLFR as published | QLFR+R | QLFR-SR (sparse beacons + retx) | QLAR (JMSE 2025) |
|---|---|---|---|---|---|---|
| Density 100–500, spread-out | 0.898 / 4420 / 3.24 | 0.920 / 4783 / 3.25 | 0.773 / 4489 / 2.29 | 0.863 / 5375 / 2.98 | 0.881 / 4351 / 3.10 | 0.439 / 4348 / 4.62 |
| Density 100–500, simultaneous | 0.882 / 4298 / 3.45 | 0.902 / 4667 / 3.47 | 0.697 / 4227 / 2.52 | 0.854 / 5549 / 3.35 | 0.869 / 4331 / 3.32 | 0.433 / 4452 / 5.18 |
| 1 source | 0.952 / 1890 / 1.98 | 0.990 / 2130 / 1.73 | 0.898 / 2671 / 1.32 | 0.896 / 2795 / 1.42 | 0.896 / 1968 / 1.69 | 0.608 / 2849 / 3.21 |
| 2 sources | 0.959 / 2576 / 2.17 | 0.994 / 2903 / 2.06 | 0.893 / 3141 / 1.54 | 0.898 / 3437 / 1.72 | 0.893 / 2501 / 2.00 | 0.593 / 3250 / 3.49 |
| 5 sources | 0.933 / 4378 / 3.15 | 0.955 / 4708 / 3.18 | 0.837 / 4435 / 2.37 | 0.890 / 5225 / 2.92 | 0.900 / 4300 / 3.10 | 0.501 / 4489 / 4.77 |
| 10 sources | 0.804 / 6009 / 4.70 | 0.813 / 6211 / 4.73 | 0.614 / 5049 / 3.01 | 0.804 / 7561 / 5.09 | 0.806 / 6108 / 4.73 | 0.332 / 5989 / 6.34 |
| 1 m/s | 0.954 / 4057 / 2.71 | 0.971 / 4347 / 2.79 | 0.848 / 4277 / 2.36 | 0.896 / 5045 / 2.83 | 0.898 / 3575 / 2.53 | 0.759 / 5215 / 4.51 |
| 5 m/s | 0.887 / 4285 / 3.47 | 0.922 / 4721 / 3.57 | 0.839 / 4486 / 2.37 | 0.894 / 5449 / 2.94 | 0.894 / 4449 / 3.37 | 0.395 / 4215 / 4.66 |

| Scenario | Ours | Against | ΔPDR | Energy | J/pkt | Lifetime | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | LAQR-E (ρ 0.95) | QLFR as published | +12.5 ± 1.0 | 0.98 ± 0.01 | 0.89 | 0.84 ± 0.02 | +0.95 | **better on both** |
| Density 100–500, spread-out | LAQR-E (ρ 0.95) | QLFR+R | +3.5 ± 0.7 | 0.82 ± 0.01 | 0.80 | 1.12 ± 0.04 | +0.26 | **better on both** |
| Density 100–500, spread-out | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | +1.8 ± 0.7 | 1.02 ± 0.02 | 0.99 | 1.00 ± 0.01 | +0.13 | higher PDR, same energy |
| Density 100–500, spread-out | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +46.0 ± 1.2 | 1.02 ± 0.02 | 0.51 | 0.95 ± 0.04 | -1.38 | **higher PDR, less energy per delivered packet** |
| Density 100–500, spread-out | LAQR-E fading profile (ρ 0.995) | QLFR as published | +14.6 ± 0.8 | 1.07 ± 0.01 | 0.93 | 0.77 ± 0.02 | +0.96 | **higher PDR, less energy per delivered packet** |
| Density 100–500, spread-out | LAQR-E fading profile (ρ 0.995) | QLFR+R | +5.6 ± 0.8 | 0.89 ± 0.01 | 0.84 | 1.03 ± 0.04 | +0.27 | **better on both** |
| Density 100–500, spread-out | LAQR-E fading profile (ρ 0.995) | QLFR-SR (sparse beacons + retx) | +3.9 ± 0.8 | 1.10 ± 0.02 | 1.04 | 0.92 ± 0.02 | +0.15 | higher PDR, more energy |
| Density 100–500, spread-out | LAQR-E fading profile (ρ 0.995) | QLAR (JMSE 2025) | +48.1 ± 1.3 | 1.10 ± 0.02 | 0.53 | 0.87 ± 0.05 | -1.37 | **higher PDR, less energy per delivered packet** |
| Density 100–500, simultaneous | LAQR-E (ρ 0.95) | QLFR as published | +18.5 ± 1.0 | 1.02 ± 0.01 | 0.86 | 0.79 ± 0.02 | +0.93 | **higher PDR, less energy per delivered packet** |
| Density 100–500, simultaneous | LAQR-E (ρ 0.95) | QLFR+R | +2.7 ± 0.8 | 0.77 ± 0.01 | 0.76 | 1.17 ± 0.03 | +0.11 | **better on both** |
| Density 100–500, simultaneous | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | +1.3 ± 0.6 | 0.99 ± 0.01 | 0.98 | 1.02 ± 0.02 | +0.14 | **higher PDR, less energy per delivered packet** |
| Density 100–500, simultaneous | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +44.8 ± 1.4 | 0.97 ± 0.01 | 0.48 | 1.04 ± 0.04 | -1.72 | **better on both** |
| Density 100–500, simultaneous | LAQR-E fading profile (ρ 0.995) | QLFR as published | +20.5 ± 1.1 | 1.10 ± 0.01 | 0.90 | 0.72 ± 0.02 | +0.95 | **higher PDR, less energy per delivered packet** |
| Density 100–500, simultaneous | LAQR-E fading profile (ρ 0.995) | QLFR+R | +4.7 ± 1.1 | 0.84 ± 0.02 | 0.80 | 1.08 ± 0.03 | +0.13 | **better on both** |
| Density 100–500, simultaneous | LAQR-E fading profile (ρ 0.995) | QLFR-SR (sparse beacons + retx) | +3.3 ± 0.6 | 1.08 ± 0.02 | 1.03 | 0.94 ± 0.02 | +0.16 | higher PDR, more energy |
| Density 100–500, simultaneous | LAQR-E fading profile (ρ 0.995) | QLAR (JMSE 2025) | +46.9 ± 1.6 | 1.05 ± 0.02 | 0.51 | 0.96 ± 0.04 | -1.70 | **higher PDR, less energy per delivered packet** |
| 1 source | LAQR-E (ρ 0.95) | QLFR as published | +5.4 ± 3.0 | 0.71 ± 0.03 | 0.67 | 1.28 ± 0.05 | +0.66 | **better on both** |
| 1 source | LAQR-E (ρ 0.95) | QLFR+R | +5.6 ± 2.7 | 0.68 ± 0.02 | 0.64 | 1.37 ± 0.05 | +0.56 | **better on both** |
| 1 source | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | +5.6 ± 3.1 | 0.96 ± 0.03 | 0.91 | 1.05 ± 0.07 | +0.29 | **better on both** |
| 1 source | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +34.4 ± 7.7 | 0.66 ± 0.02 | 0.42 | 1.38 ± 0.10 | -1.22 | **better on both** |
| 1 source | LAQR-E fading profile (ρ 0.995) | QLFR as published | +9.2 ± 1.2 | 0.80 ± 0.03 | 0.72 | 1.09 ± 0.05 | +0.41 | **better on both** |
| 1 source | LAQR-E fading profile (ρ 0.995) | QLFR+R | +9.4 ± 1.2 | 0.76 ± 0.03 | 0.69 | 1.16 ± 0.08 | +0.32 | **better on both** |
| 1 source | LAQR-E fading profile (ρ 0.995) | QLFR-SR (sparse beacons + retx) | +9.4 ± 1.0 | 1.08 ± 0.03 | 0.98 | 0.89 ± 0.04 | +0.04 | higher PDR, more energy |
| 1 source | LAQR-E fading profile (ρ 0.995) | QLAR (JMSE 2025) | +38.2 ± 6.6 | 0.75 ± 0.02 | 0.46 | 1.17 ± 0.07 | -1.47 | **better on both** |
| 2 sources | LAQR-E (ρ 0.95) | QLFR as published | +6.6 ± 1.1 | 0.82 ± 0.03 | 0.76 | 1.09 ± 0.06 | +0.63 | **better on both** |
| 2 sources | LAQR-E (ρ 0.95) | QLFR+R | +6.1 ± 1.8 | 0.75 ± 0.03 | 0.70 | 1.25 ± 0.08 | +0.45 | **better on both** |
| 2 sources | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | +6.6 ± 1.6 | 1.03 ± 0.02 | 0.96 | 0.98 ± 0.04 | +0.17 | **higher PDR, less energy per delivered packet** |
| 2 sources | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +36.6 ± 2.4 | 0.79 ± 0.02 | 0.49 | 1.12 ± 0.09 | -1.32 | **better on both** |
| 2 sources | LAQR-E fading profile (ρ 0.995) | QLFR as published | +10.1 ± 1.1 | 0.93 ± 0.03 | 0.83 | 0.93 ± 0.05 | +0.52 | **better on both** |
| 2 sources | LAQR-E fading profile (ρ 0.995) | QLFR+R | +9.6 ± 0.8 | 0.85 ± 0.03 | 0.76 | 1.07 ± 0.05 | +0.35 | **better on both** |
| 2 sources | LAQR-E fading profile (ρ 0.995) | QLFR-SR (sparse beacons + retx) | +10.1 ± 1.2 | 1.16 ± 0.02 | 1.04 | 0.84 ± 0.03 | +0.06 | higher PDR, more energy |
| 2 sources | LAQR-E fading profile (ρ 0.995) | QLAR (JMSE 2025) | +40.1 ± 2.6 | 0.89 ± 0.02 | 0.53 | 0.96 ± 0.07 | -1.42 | **better on both** |
| 5 sources | LAQR-E (ρ 0.95) | QLFR as published | +9.6 ± 1.3 | 0.99 ± 0.02 | 0.89 | 0.92 ± 0.05 | +0.79 | **higher PDR, less energy per delivered packet** |
| 5 sources | LAQR-E (ρ 0.95) | QLFR+R | +4.2 ± 1.1 | 0.84 ± 0.04 | 0.80 | 1.11 ± 0.08 | +0.23 | **better on both** |
| 5 sources | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | +3.3 ± 0.9 | 1.02 ± 0.03 | 0.98 | 1.03 ± 0.04 | +0.06 | higher PDR, same energy |
| 5 sources | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +43.2 ± 2.9 | 0.98 ± 0.04 | 0.52 | 0.97 ± 0.07 | -1.62 | **higher PDR, less energy per delivered packet** |
| 5 sources | LAQR-E fading profile (ρ 0.995) | QLFR as published | +11.8 ± 1.4 | 1.06 ± 0.02 | 0.93 | 0.83 ± 0.03 | +0.81 | **higher PDR, less energy per delivered packet** |
| 5 sources | LAQR-E fading profile (ρ 0.995) | QLFR+R | +6.5 ± 0.9 | 0.90 ± 0.04 | 0.84 | 1.00 ± 0.05 | +0.26 | **better on both** |
| 5 sources | LAQR-E fading profile (ρ 0.995) | QLFR-SR (sparse beacons + retx) | +5.6 ± 0.8 | 1.10 ± 0.05 | 1.03 | 0.93 ± 0.05 | +0.08 | higher PDR, more energy |
| 5 sources | LAQR-E fading profile (ρ 0.995) | QLAR (JMSE 2025) | +45.4 ± 3.8 | 1.05 ± 0.04 | 0.55 | 0.88 ± 0.05 | -1.59 | **higher PDR, less energy per delivered packet** |
| 10 sources | LAQR-E (ρ 0.95) | QLFR as published | +19.0 ± 1.4 | 1.19 ± 0.02 | 0.91 | 0.74 ± 0.04 | +1.69 | **higher PDR, less energy per delivered packet** |
| 10 sources | LAQR-E (ρ 0.95) | QLFR+R | +0.0 ± 1.6 | 0.79 ± 0.02 | 0.79 | 1.16 ± 0.06 | -0.39 | same PDR, less energy |
| 10 sources | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | -0.1 ± 1.2 | 0.98 ± 0.01 | 0.99 | 1.06 ± 0.03 | -0.03 | same PDR, less energy |
| 10 sources | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +47.2 ± 1.1 | 1.00 ± 0.02 | 0.42 | 0.99 ± 0.05 | -1.64 | **higher PDR, less energy per delivered packet** |
| 10 sources | LAQR-E fading profile (ρ 0.995) | QLFR as published | +19.8 ± 1.5 | 1.23 ± 0.02 | 0.93 | 0.69 ± 0.03 | +1.72 | **higher PDR, less energy per delivered packet** |
| 10 sources | LAQR-E fading profile (ρ 0.995) | QLFR+R | +0.9 ± 1.4 | 0.82 ± 0.01 | 0.81 | 1.08 ± 0.04 | -0.36 | same PDR, less energy |
| 10 sources | LAQR-E fading profile (ρ 0.995) | QLFR-SR (sparse beacons + retx) | +0.7 ± 1.2 | 1.02 ± 0.01 | 1.01 | 0.99 ± 0.04 | -0.00 | no significant difference |
| 10 sources | LAQR-E fading profile (ρ 0.995) | QLAR (JMSE 2025) | +48.0 ± 1.3 | 1.04 ± 0.02 | 0.42 | 0.93 ± 0.05 | -1.61 | **higher PDR, less energy per delivered packet** |
| 1 m/s | LAQR-E (ρ 0.95) | QLFR as published | +10.6 ± 1.6 | 0.95 ± 0.02 | 0.84 | 0.91 ± 0.03 | +0.36 | **better on both** |
| 1 m/s | LAQR-E (ρ 0.95) | QLFR+R | +5.8 ± 1.0 | 0.81 ± 0.03 | 0.76 | 1.10 ± 0.04 | -0.12 | **better on both** |
| 1 m/s | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | +5.6 ± 0.8 | 1.14 ± 0.04 | 1.07 | 0.88 ± 0.04 | +0.18 | higher PDR, more energy |
| 1 m/s | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +19.5 ± 2.6 | 0.78 ± 0.03 | 0.62 | 1.38 ± 0.15 | -1.79 | **better on both** |
| 1 m/s | LAQR-E fading profile (ρ 0.995) | QLFR as published | +12.2 ± 1.0 | 1.02 ± 0.02 | 0.89 | 0.84 ± 0.04 | +0.44 | **higher PDR, less energy per delivered packet** |
| 1 m/s | LAQR-E fading profile (ρ 0.995) | QLFR+R | +7.4 ± 0.8 | 0.86 ± 0.04 | 0.80 | 1.01 ± 0.03 | -0.04 | **better on both** |
| 1 m/s | LAQR-E fading profile (ρ 0.995) | QLFR-SR (sparse beacons + retx) | +7.3 ± 1.2 | 1.22 ± 0.05 | 1.13 | 0.81 ± 0.04 | +0.26 | higher PDR, more energy |
| 1 m/s | LAQR-E fading profile (ρ 0.995) | QLAR (JMSE 2025) | +21.2 ± 1.9 | 0.84 ± 0.03 | 0.65 | 1.27 ± 0.15 | -1.72 | **better on both** |
| 5 m/s | LAQR-E (ρ 0.95) | QLFR as published | +4.8 ± 2.5 | 0.96 ± 0.02 | 0.90 | 1.00 ± 0.06 | +1.10 | **better on both** |
| 5 m/s | LAQR-E (ρ 0.95) | QLFR+R | -0.6 ± 1.8 | 0.79 ± 0.03 | 0.79 | 1.23 ± 0.07 | +0.53 | same PDR, less energy |
| 5 m/s | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | -0.7 ± 1.5 | 0.96 ± 0.03 | 0.97 | 1.11 ± 0.04 | +0.09 | same PDR, less energy |
| 5 m/s | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +49.2 ± 1.2 | 1.02 ± 0.03 | 0.45 | 0.98 ± 0.04 | -1.19 | **higher PDR, less energy per delivered packet** |
| 5 m/s | LAQR-E fading profile (ρ 0.995) | QLFR as published | +8.3 ± 1.7 | 1.05 ± 0.03 | 0.96 | 0.87 ± 0.04 | +1.20 | **higher PDR, less energy per delivered packet** |
| 5 m/s | LAQR-E fading profile (ρ 0.995) | QLFR+R | +2.8 ± 1.9 | 0.87 ± 0.04 | 0.84 | 1.08 ± 0.05 | +0.63 | **better on both** |
| 5 m/s | LAQR-E fading profile (ρ 0.995) | QLFR-SR (sparse beacons + retx) | +2.8 ± 1.5 | 1.06 ± 0.03 | 1.03 | 0.97 ± 0.03 | +0.19 | higher PDR, more energy |
| 5 m/s | LAQR-E fading profile (ρ 0.995) | QLAR (JMSE 2025) | +52.7 ± 1.9 | 1.12 ± 0.04 | 0.48 | 0.86 ± 0.05 | -1.09 | **higher PDR, less energy per delivered packet** |

## Rayleigh, seeds 0–9

| Scenario | LAQR-E (ρ 0.95) | LAQR-E fading profile (ρ 0.995) | QLFR as published | QLFR+R | QLFR-SR (sparse beacons + retx) | QLAR (JMSE 2025) |
|---|---|---|---|---|---|---|
| Density 100–500, spread-out | 0.832 / 3668 / 3.28 | 0.876 / 4028 / 3.33 | 0.696 / 4150 / 2.32 | 0.861 / 5581 / 3.16 | 0.866 / 4020 / 3.25 | 0.396 / 5084 / 5.54 |
| Density 100–500, simultaneous | 0.812 / 3591 / 3.43 | 0.865 / 3947 / 3.45 | 0.655 / 4031 / 2.42 | 0.850 / 5640 / 3.27 | 0.845 / 3912 / 3.29 | 0.396 / 5150 / 5.81 |
| 1 source | 0.876 / 1832 / 2.70 | 0.964 / 2046 / 2.49 | 0.886 / 2791 / 1.88 | 0.894 / 3045 / 2.05 | 0.894 / 1994 / 2.29 | 0.534 / 3283 / 4.67 |
| 2 sources | 0.895 / 2356 / 2.77 | 0.961 / 2600 / 2.64 | 0.883 / 3187 / 2.03 | 0.891 / 3688 / 2.27 | 0.897 / 2559 / 2.52 | 0.526 / 3787 / 4.78 |
| 5 sources | 0.844 / 3546 / 3.19 | 0.888 / 3874 / 3.22 | 0.763 / 4027 / 2.37 | 0.890 / 5421 / 3.05 | 0.880 / 3856 / 3.16 | 0.461 / 5146 / 5.65 |
| 10 sources | 0.758 / 4819 / 3.94 | 0.770 / 5088 / 3.97 | 0.601 / 4687 / 2.79 | 0.815 / 7381 / 4.35 | 0.754 / 4965 / 3.89 | 0.313 / 6500 / 6.68 |
| 1 m/s | 0.868 / 3371 / 3.02 | 0.912 / 3625 / 3.09 | 0.769 / 3868 / 2.37 | 0.893 / 5146 / 3.03 | 0.889 / 3554 / 3.00 | 0.654 / 5771 / 5.43 |
| 5 m/s | 0.812 / 3675 / 3.38 | 0.858 / 4041 / 3.44 | 0.766 / 4111 / 2.40 | 0.897 / 5547 / 2.99 | 0.855 / 4050 / 3.46 | 0.364 / 4821 / 5.50 |

| Scenario | Ours | Against | ΔPDR | Energy | J/pkt | Lifetime | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | LAQR-E (ρ 0.95) | QLFR as published | +13.7 ± 1.4 | 0.88 ± 0.01 | 0.80 | 0.90 ± 0.02 | +0.95 | **better on both** |
| Density 100–500, spread-out | LAQR-E (ρ 0.95) | QLFR+R | -2.8 ± 1.5 | 0.66 ± 0.01 | 0.71 | 1.36 ± 0.05 | +0.12 | **worse** (lower PDR) |
| Density 100–500, spread-out | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | -3.3 ± 0.9 | 0.91 ± 0.01 | 0.96 | 1.12 ± 0.02 | +0.03 | **worse** (lower PDR) |
| Density 100–500, spread-out | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +43.6 ± 1.3 | 0.72 ± 0.01 | 0.37 | 1.34 ± 0.05 | -2.26 | **better on both** |
| Density 100–500, spread-out | LAQR-E fading profile (ρ 0.995) | QLFR as published | +18.0 ± 1.2 | 0.97 ± 0.01 | 0.83 | 0.81 ± 0.02 | +1.01 | **better on both** |
| Density 100–500, spread-out | LAQR-E fading profile (ρ 0.995) | QLFR+R | +1.5 ± 1.1 | 0.72 ± 0.01 | 0.73 | 1.23 ± 0.04 | +0.17 | **better on both** |
| Density 100–500, spread-out | LAQR-E fading profile (ρ 0.995) | QLFR-SR (sparse beacons + retx) | +1.0 ± 0.8 | 1.00 ± 0.01 | 0.99 | 1.01 ± 0.02 | +0.08 | higher PDR, same energy |
| Density 100–500, spread-out | LAQR-E fading profile (ρ 0.995) | QLAR (JMSE 2025) | +48.0 ± 1.3 | 0.79 ± 0.01 | 0.38 | 1.21 ± 0.03 | -2.21 | **better on both** |
| Density 100–500, simultaneous | LAQR-E (ρ 0.95) | QLFR as published | +15.7 ± 1.6 | 0.89 ± 0.01 | 0.79 | 0.87 ± 0.02 | +1.00 | **better on both** |
| Density 100–500, simultaneous | LAQR-E (ρ 0.95) | QLFR+R | -3.8 ± 0.6 | 0.64 ± 0.01 | 0.70 | 1.40 ± 0.02 | +0.16 | **worse** (lower PDR) |
| Density 100–500, simultaneous | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | -3.3 ± 1.2 | 0.92 ± 0.01 | 0.97 | 1.12 ± 0.02 | +0.13 | **worse** (lower PDR) |
| Density 100–500, simultaneous | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +41.6 ± 1.1 | 0.70 ± 0.01 | 0.37 | 1.39 ± 0.04 | -2.38 | **better on both** |
| Density 100–500, simultaneous | LAQR-E fading profile (ρ 0.995) | QLFR as published | +21.0 ± 1.2 | 0.98 ± 0.01 | 0.81 | 0.78 ± 0.01 | +1.03 | **better on both** |
| Density 100–500, simultaneous | LAQR-E fading profile (ρ 0.995) | QLFR+R | +1.5 ± 0.8 | 0.70 ± 0.01 | 0.71 | 1.26 ± 0.02 | +0.19 | **better on both** |
| Density 100–500, simultaneous | LAQR-E fading profile (ρ 0.995) | QLFR-SR (sparse beacons + retx) | +2.0 ± 0.9 | 1.01 ± 0.01 | 0.99 | 1.01 ± 0.01 | +0.16 | **higher PDR, less energy per delivered packet** |
| Density 100–500, simultaneous | LAQR-E fading profile (ρ 0.995) | QLAR (JMSE 2025) | +46.9 ± 0.9 | 0.77 ± 0.01 | 0.38 | 1.25 ± 0.04 | -2.35 | **better on both** |
| 1 source | LAQR-E (ρ 0.95) | QLFR as published | -1.0 ± 3.9 | 0.66 ± 0.01 | 0.67 | 1.41 ± 0.07 | +0.82 | same PDR, less energy |
| 1 source | LAQR-E (ρ 0.95) | QLFR+R | -1.8 ± 4.6 | 0.60 ± 0.02 | 0.62 | 1.56 ± 0.07 | +0.65 | same PDR, less energy |
| 1 source | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | -1.8 ± 4.1 | 0.92 ± 0.03 | 0.94 | 1.06 ± 0.03 | +0.40 | same PDR, less energy |
| 1 source | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +34.2 ± 5.9 | 0.56 ± 0.01 | 0.34 | 1.68 ± 0.06 | -1.97 | **better on both** |
| 1 source | LAQR-E fading profile (ρ 0.995) | QLFR as published | +7.8 ± 2.1 | 0.73 ± 0.02 | 0.67 | 1.25 ± 0.07 | +0.62 | **better on both** |
| 1 source | LAQR-E fading profile (ρ 0.995) | QLFR+R | +7.0 ± 2.2 | 0.67 ± 0.02 | 0.62 | 1.39 ± 0.07 | +0.45 | **better on both** |
| 1 source | LAQR-E fading profile (ρ 0.995) | QLFR-SR (sparse beacons + retx) | +7.0 ± 2.1 | 1.03 ± 0.03 | 0.95 | 0.95 ± 0.04 | +0.20 | **higher PDR, less energy per delivered packet** |
| 1 source | LAQR-E fading profile (ρ 0.995) | QLAR (JMSE 2025) | +43.0 ± 4.3 | 0.62 ± 0.02 | 0.34 | 1.50 ± 0.07 | -2.17 | **better on both** |
| 2 sources | LAQR-E (ρ 0.95) | QLFR as published | +1.2 ± 1.9 | 0.74 ± 0.02 | 0.73 | 1.27 ± 0.08 | +0.74 | same PDR, less energy |
| 2 sources | LAQR-E (ρ 0.95) | QLFR+R | +0.4 ± 2.1 | 0.64 ± 0.02 | 0.64 | 1.52 ± 0.09 | +0.50 | same PDR, less energy |
| 2 sources | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | -0.2 ± 2.1 | 0.92 ± 0.02 | 0.92 | 1.14 ± 0.04 | +0.25 | same PDR, less energy |
| 2 sources | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +36.9 ± 4.1 | 0.62 ± 0.02 | 0.37 | 1.53 ± 0.10 | -2.01 | **better on both** |
| 2 sources | LAQR-E fading profile (ρ 0.995) | QLFR as published | +7.8 ± 1.5 | 0.82 ± 0.02 | 0.75 | 1.08 ± 0.06 | +0.62 | **better on both** |
| 2 sources | LAQR-E fading profile (ρ 0.995) | QLFR+R | +7.0 ± 1.2 | 0.71 ± 0.02 | 0.65 | 1.30 ± 0.08 | +0.38 | **better on both** |
| 2 sources | LAQR-E fading profile (ρ 0.995) | QLFR-SR (sparse beacons + retx) | +6.4 ± 1.2 | 1.02 ± 0.02 | 0.95 | 0.97 ± 0.03 | +0.12 | **higher PDR, less energy per delivered packet** |
| 2 sources | LAQR-E fading profile (ρ 0.995) | QLAR (JMSE 2025) | +43.5 ± 4.1 | 0.69 ± 0.02 | 0.38 | 1.30 ± 0.07 | -2.14 | **better on both** |
| 5 sources | LAQR-E (ρ 0.95) | QLFR as published | +8.1 ± 2.6 | 0.88 ± 0.02 | 0.80 | 1.06 ± 0.05 | +0.82 | **better on both** |
| 5 sources | LAQR-E (ρ 0.95) | QLFR+R | -4.6 ± 2.0 | 0.66 ± 0.03 | 0.69 | 1.47 ± 0.07 | +0.13 | **worse** (lower PDR) |
| 5 sources | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | -3.6 ± 2.1 | 0.92 ± 0.02 | 0.96 | 1.16 ± 0.04 | +0.03 | **worse** (lower PDR) |
| 5 sources | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +38.3 ± 3.4 | 0.69 ± 0.02 | 0.38 | 1.44 ± 0.08 | -2.46 | **better on both** |
| 5 sources | LAQR-E fading profile (ρ 0.995) | QLFR as published | +12.6 ± 2.0 | 0.96 ± 0.02 | 0.83 | 0.92 ± 0.05 | +0.85 | **better on both** |
| 5 sources | LAQR-E fading profile (ρ 0.995) | QLFR+R | -0.2 ± 1.5 | 0.72 ± 0.03 | 0.72 | 1.28 ± 0.07 | +0.17 | same PDR, less energy |
| 5 sources | LAQR-E fading profile (ρ 0.995) | QLFR-SR (sparse beacons + retx) | +0.8 ± 1.7 | 1.01 ± 0.02 | 1.00 | 1.02 ± 0.03 | +0.06 | no significant difference |
| 5 sources | LAQR-E fading profile (ρ 0.995) | QLAR (JMSE 2025) | +42.7 ± 3.4 | 0.75 ± 0.02 | 0.39 | 1.26 ± 0.08 | -2.43 | **better on both** |
| 10 sources | LAQR-E (ρ 0.95) | QLFR as published | +15.7 ± 1.4 | 1.03 ± 0.01 | 0.82 | 0.88 ± 0.06 | +1.15 | **higher PDR, less energy per delivered packet** |
| 10 sources | LAQR-E (ρ 0.95) | QLFR+R | -5.7 ± 1.5 | 0.65 ± 0.01 | 0.70 | 1.44 ± 0.05 | -0.41 | **worse** (lower PDR) |
| 10 sources | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | +0.4 ± 1.4 | 0.97 ± 0.02 | 0.97 | 1.09 ± 0.05 | +0.05 | same PDR, less energy |
| 10 sources | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +44.5 ± 2.0 | 0.74 ± 0.02 | 0.31 | 1.39 ± 0.08 | -2.74 | **better on both** |
| 10 sources | LAQR-E fading profile (ρ 0.995) | QLFR as published | +16.9 ± 1.8 | 1.09 ± 0.02 | 0.85 | 0.80 ± 0.04 | +1.18 | **higher PDR, less energy per delivered packet** |
| 10 sources | LAQR-E fading profile (ρ 0.995) | QLFR+R | -4.5 ± 1.9 | 0.69 ± 0.01 | 0.73 | 1.31 ± 0.03 | -0.38 | **worse** (lower PDR) |
| 10 sources | LAQR-E fading profile (ρ 0.995) | QLFR-SR (sparse beacons + retx) | +1.6 ± 1.5 | 1.02 ± 0.01 | 1.00 | 0.99 ± 0.02 | +0.08 | higher PDR, more energy |
| 10 sources | LAQR-E fading profile (ρ 0.995) | QLAR (JMSE 2025) | +45.7 ± 2.1 | 0.78 ± 0.02 | 0.32 | 1.26 ± 0.06 | -2.71 | **better on both** |
| 1 m/s | LAQR-E (ρ 0.95) | QLFR as published | +9.9 ± 1.5 | 0.87 ± 0.02 | 0.77 | 1.06 ± 0.06 | +0.66 | **better on both** |
| 1 m/s | LAQR-E (ρ 0.95) | QLFR+R | -2.6 ± 1.7 | 0.66 ± 0.01 | 0.68 | 1.48 ± 0.04 | -0.01 | **worse** (lower PDR) |
| 1 m/s | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | -2.1 ± 2.0 | 0.95 ± 0.01 | 0.97 | 1.14 ± 0.02 | +0.02 | **worse** (lower PDR) |
| 1 m/s | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +21.3 ± 3.3 | 0.59 ± 0.03 | 0.44 | 1.71 ± 0.12 | -2.40 | **better on both** |
| 1 m/s | LAQR-E fading profile (ρ 0.995) | QLFR as published | +14.3 ± 2.7 | 0.94 ± 0.02 | 0.79 | 0.92 ± 0.06 | +0.72 | **better on both** |
| 1 m/s | LAQR-E fading profile (ρ 0.995) | QLFR+R | +1.8 ± 1.3 | 0.71 ± 0.02 | 0.69 | 1.29 ± 0.04 | +0.05 | **better on both** |
| 1 m/s | LAQR-E fading profile (ρ 0.995) | QLFR-SR (sparse beacons + retx) | +2.3 ± 1.3 | 1.02 ± 0.02 | 0.99 | 1.00 ± 0.03 | +0.08 | higher PDR, more energy |
| 1 m/s | LAQR-E fading profile (ρ 0.995) | QLAR (JMSE 2025) | +25.7 ± 3.2 | 0.63 ± 0.03 | 0.45 | 1.50 ± 0.11 | -2.34 | **better on both** |
| 5 m/s | LAQR-E (ρ 0.95) | QLFR as published | +4.6 ± 2.8 | 0.89 ± 0.02 | 0.84 | 1.06 ± 0.04 | +0.98 | **better on both** |
| 5 m/s | LAQR-E (ρ 0.95) | QLFR+R | -8.6 ± 2.0 | 0.66 ± 0.02 | 0.73 | 1.48 ± 0.07 | +0.39 | **worse** (lower PDR) |
| 5 m/s | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | -4.3 ± 2.5 | 0.91 ± 0.02 | 0.96 | 1.17 ± 0.03 | -0.09 | **worse** (lower PDR) |
| 5 m/s | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | +44.8 ± 2.8 | 0.76 ± 0.02 | 0.34 | 1.37 ± 0.05 | -2.12 | **better on both** |
| 5 m/s | LAQR-E fading profile (ρ 0.995) | QLFR as published | +9.2 ± 2.0 | 0.98 ± 0.01 | 0.88 | 0.91 ± 0.04 | +1.04 | **better on both** |
| 5 m/s | LAQR-E fading profile (ρ 0.995) | QLFR+R | -3.9 ± 1.8 | 0.73 ± 0.02 | 0.76 | 1.27 ± 0.07 | +0.45 | **worse** (lower PDR) |
| 5 m/s | LAQR-E fading profile (ρ 0.995) | QLFR-SR (sparse beacons + retx) | +0.3 ± 2.5 | 1.00 ± 0.02 | 0.99 | 1.00 ± 0.03 | -0.03 | no significant difference |
| 5 m/s | LAQR-E fading profile (ρ 0.995) | QLAR (JMSE 2025) | +49.4 ± 2.7 | 0.84 ± 0.01 | 0.36 | 1.17 ± 0.05 | -2.06 | **better on both** |

## Verdict counts

| Seed set | Ours | Against | Verdicts |
|---|---|---|---|
| eval | LAQR-E (ρ 0.95) | QLFR as published | 6× **higher PDR, less energy per delivered packet**; 1× same PDR, less energy; 1× **better on both** |
| eval | LAQR-E (ρ 0.95) | QLFR+R | 4× **better on both**; 3× higher PDR, same energy; 1× same PDR, less energy |
| eval | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | 5× higher PDR, more energy; 1× **better on both**; 1× **higher PDR, less energy per delivered packet**; 1× no significant difference |
| eval | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | 5× **higher PDR, less energy per delivered packet**; 3× **better on both** |
| eval | LAQR-E fading profile (ρ 0.995) | QLFR as published | 4× higher PDR, more energy; 3× **higher PDR, less energy per delivered packet**; 1× **better on both** |
| eval | LAQR-E fading profile (ρ 0.995) | QLFR+R | 4× higher PDR, more energy; 3× **better on both**; 1× higher PDR, same energy |
| eval | LAQR-E fading profile (ρ 0.995) | QLFR-SR (sparse beacons + retx) | 6× higher PDR, more energy; 1× **higher PDR, less energy per delivered packet**; 1× no significant difference |
| eval | LAQR-E fading profile (ρ 0.995) | QLAR (JMSE 2025) | 7× **higher PDR, less energy per delivered packet**; 1× **better on both** |
| fresh | LAQR-E (ρ 0.95) | QLFR as published | 5× **higher PDR, less energy per delivered packet**; 2× **better on both**; 1× higher PDR, more energy |
| fresh | LAQR-E (ρ 0.95) | QLFR+R | 5× **better on both**; 1× no significant difference; 1× higher PDR, same energy; 1× **higher PDR, less energy per delivered packet** |
| fresh | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | 4× higher PDR, more energy; 1× **better on both**; 1× **higher PDR, less energy per delivered packet**; 1× **worse** (lower PDR); 1× higher PDR, same energy |
| fresh | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | 6× **higher PDR, less energy per delivered packet**; 2× **better on both** |
| fresh | LAQR-E fading profile (ρ 0.995) | QLFR as published | 4× higher PDR, more energy; 2× **higher PDR, less energy per delivered packet**; 1× **better on both**; 1× higher PDR, same energy |
| fresh | LAQR-E fading profile (ρ 0.995) | QLFR+R | 3× higher PDR, same energy; 3× **better on both**; 2× higher PDR, more energy |
| fresh | LAQR-E fading profile (ρ 0.995) | QLFR-SR (sparse beacons + retx) | 6× higher PDR, more energy; 1× **higher PDR, less energy per delivered packet**; 1× no significant difference |
| fresh | LAQR-E fading profile (ρ 0.995) | QLAR (JMSE 2025) | 7× **higher PDR, less energy per delivered packet**; 1× **better on both** |
| k5_eval | LAQR-E (ρ 0.95) | QLFR as published | 7× **better on both**; 1× **higher PDR, less energy per delivered packet** |
| k5_eval | LAQR-E (ρ 0.95) | QLFR+R | 6× **better on both**; 1× **worse** (lower PDR); 1× same PDR, less energy |
| k5_eval | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | 3× same PDR, less energy; 1× **better on both**; 1× **higher PDR, less energy per delivered packet**; 1× higher PDR, same energy; 1× no significant difference; 1× higher PDR, more energy |
| k5_eval | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | 8× **better on both** |
| k5_eval | LAQR-E fading profile (ρ 0.995) | QLFR as published | 6× **higher PDR, less energy per delivered packet**; 2× **better on both** |
| k5_eval | LAQR-E fading profile (ρ 0.995) | QLFR+R | 7× **better on both**; 1× same PDR, less energy |
| k5_eval | LAQR-E fading profile (ρ 0.995) | QLFR-SR (sparse beacons + retx) | 6× higher PDR, more energy; 1× **higher PDR, less energy per delivered packet**; 1× no significant difference |
| k5_eval | LAQR-E fading profile (ρ 0.995) | QLAR (JMSE 2025) | 5× **better on both**; 3× **higher PDR, less energy per delivered packet** |
| kmeas9_eval | LAQR-E (ρ 0.95) | QLFR as published | 5× **better on both**; 3× **higher PDR, less energy per delivered packet** |
| kmeas9_eval | LAQR-E (ρ 0.95) | QLFR+R | 6× **better on both**; 2× same PDR, less energy |
| kmeas9_eval | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | 2× higher PDR, same energy; 2× **higher PDR, less energy per delivered packet**; 2× same PDR, less energy; 1× **better on both**; 1× higher PDR, more energy |
| kmeas9_eval | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | 4× **higher PDR, less energy per delivered packet**; 4× **better on both** |
| kmeas9_eval | LAQR-E fading profile (ρ 0.995) | QLFR as published | 6× **higher PDR, less energy per delivered packet**; 2× **better on both** |
| kmeas9_eval | LAQR-E fading profile (ρ 0.995) | QLFR+R | 7× **better on both**; 1× same PDR, less energy |
| kmeas9_eval | LAQR-E fading profile (ρ 0.995) | QLFR-SR (sparse beacons + retx) | 7× higher PDR, more energy; 1× no significant difference |
| kmeas9_eval | LAQR-E fading profile (ρ 0.995) | QLAR (JMSE 2025) | 5× **higher PDR, less energy per delivered packet**; 3× **better on both** |
| k0_eval | LAQR-E (ρ 0.95) | QLFR as published | 5× **better on both**; 2× same PDR, less energy; 1× **higher PDR, less energy per delivered packet** |
| k0_eval | LAQR-E (ρ 0.95) | QLFR+R | 6× **worse** (lower PDR); 2× same PDR, less energy |
| k0_eval | LAQR-E (ρ 0.95) | QLFR-SR (sparse beacons + retx) | 5× **worse** (lower PDR); 3× same PDR, less energy |
| k0_eval | LAQR-E (ρ 0.95) | QLAR (JMSE 2025) | 8× **better on both** |
| k0_eval | LAQR-E fading profile (ρ 0.995) | QLFR as published | 7× **better on both**; 1× **higher PDR, less energy per delivered packet** |
| k0_eval | LAQR-E fading profile (ρ 0.995) | QLFR+R | 5× **better on both**; 2× **worse** (lower PDR); 1× same PDR, less energy |
| k0_eval | LAQR-E fading profile (ρ 0.995) | QLFR-SR (sparse beacons + retx) | 3× **higher PDR, less energy per delivered packet**; 2× no significant difference; 2× higher PDR, more energy; 1× higher PDR, same energy |
| k0_eval | LAQR-E fading profile (ρ 0.995) | QLAR (JMSE 2025) | 8× **better on both** |
