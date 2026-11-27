# Space-time anypath (audibility gating with retry release): held-out evaluation

Gating = audibility-gated forwarding with retry release (`--gate=3 --gateRelease=1`), with retry suppression (`--retxSuppress=1`). Progress memory (`--progressMemory=1`): a candidate ignores a copy of a packet it has already heard from a node shallower than the copy's sender. QLFR-97 = QLFR with delivery target 0.97 and sparse beacons. Designs frozen on development seeds 101–103 (`ns3_gate_dev.csv`, `ns3_st_dev*.csv`, `ns3_pm_dev.csv`).
Absolute table: PDR / network energy (J). Ratios are ours / baseline. Mean ± 95% CI over 10 seeds.

## Measured fading (Rician K = 9), seeds 0–9

### All scenarios pooled

| Protocol | PDR | Energy (J) | J / delivered packet | First-node lifetime (s) | Forwarders / packet | Delay (s) |
|---|---|---|---|---|---|---|
| LAQR-ST2 (gating + 2 retries) | 0.900 | 3357 | 16.72 | 58042 | 17.2 | 3.92 |
| LAQR-ST (gating + 3 retries) | 0.941 | 3866 | 18.09 | 49708 | 20.6 | 4.35 |
| LAQR-E (1 retry) | 0.899 | 4174 | 20.57 | 47078 | – | 3.23 |
| LAQR + 3 retries, no gating | 0.967 | 5227 | 23.27 | 37086 | 38.3 | 3.90 |
| QLFR as published | 0.768 | 4227 | 24.65 | 52679 | – | 2.31 |
| QLFR-SR (1 retry) | 0.877 | 4144 | 21.07 | 46505 | – | 3.09 |
| QLFR-97-SR (1 retry) | 0.909 | 4476 | 22.00 | 42445 | 36.8 | 3.18 |
| QLFR-97 + gating + 3 retries | 0.943 | 4022 | 18.89 | 45231 | 23.6 | 4.20 |
| QLFR-97 + 3 retries, no gating | 0.951 | 5119 | 23.61 | 36061 | 39.5 | 3.75 |
| QLAR (2025) | 0.472 | 4376 | 42.72 | 44693 | – | 4.75 |

### Per scenario

| Scenario | LAQR-ST2 (gating + 2 retries) | LAQR-ST (gating + 3 retries) | LAQR-E (1 retry) | LAQR + 3 retries, no gating | QLFR as published | QLFR-SR (1 retry) | QLFR-97-SR (1 retry) | QLFR-97 + gating + 3 retries | QLFR-97 + 3 retries, no gating | QLAR (2025) |
|---|---|---|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | 0.905 / 3516 | 0.942 / 4027 | 0.898 / 4420 | 0.966 / 5525 | 0.773 / 4489 | 0.881 / 4351 | 0.908 / 4755 | 0.945 / 4206 | 0.953 / 5397 | 0.439 / 4348 |
| Density 100–500, simultaneous | 0.888 / 3433 | 0.936 / 3957 | 0.882 / 4298 | 0.964 / 5373 | 0.697 / 4227 | 0.869 / 4331 | 0.897 / 4643 | 0.938 / 4139 | 0.951 / 5236 | 0.433 / 4452 |
| 1 source | 0.920 / 1632 | 0.942 / 1686 | 0.952 / 1890 | 0.976 / 1881 | 0.898 / 2671 | 0.896 / 1968 | 0.948 / 2177 | 0.950 / 1804 | 0.948 / 2111 | 0.608 / 2849 |
| 2 sources | 0.933 / 2042 | 0.962 / 2165 | 0.959 / 2576 | 0.986 / 2634 | 0.893 / 3141 | 0.893 / 2501 | 0.961 / 2857 | 0.961 / 2346 | 0.963 / 2881 | 0.593 / 3250 |
| 5 sources | 0.928 / 3380 | 0.963 / 3886 | 0.933 / 4378 | 0.986 / 5378 | 0.837 / 4435 | 0.900 / 4300 | 0.929 / 4611 | 0.964 / 4041 | 0.966 / 5151 | 0.501 / 4489 |
| 10 sources | 0.842 / 5349 | 0.898 / 6655 | 0.804 / 6009 | 0.902 / 8741 | 0.614 / 5049 | 0.806 / 6108 | 0.806 / 6108 | 0.893 / 6662 | 0.902 / 8525 | 0.332 / 5989 |
| 1 m/s | 0.951 / 3226 | 0.982 / 3636 | 0.954 / 4057 | 0.991 / 5095 | 0.848 / 4277 | 0.898 / 3575 | 0.956 / 4193 | 0.966 / 3665 | 0.967 / 4532 | 0.759 / 5215 |
| 5 m/s | 0.870 / 3343 | 0.924 / 3903 | 0.887 / 4285 | 0.974 / 5419 | 0.839 / 4486 | 0.894 / 4449 | 0.919 / 4685 | 0.940 / 4108 | 0.956 / 5545 | 0.395 / 4215 |

### Frontier

| Scenario | QLFR points covered by the LAQR frontier | LAQR points covered by the QLFR frontier | Largest LAQR margin at equal energy (points) |
|---|---|---|---|
| Density 100–500, spread-out | 4 of 5 comparable | 1 of 1 comparable | +16.9 |
| Density 100–500, simultaneous | 4 of 5 comparable | 1 of 1 comparable | +23.9 |
| 1 source | 1 of 1 comparable | 0 of 2 comparable | +1.3 |
| 2 sources | 2 of 2 comparable | 1 of 2 comparable | +6.9 |
| 5 sources | 4 of 5 comparable | 1 of 1 comparable | +12.6 |
| 10 sources | 3 of 4 comparable | 0 of 3 comparable | +3.7 |
| 1 m/s | 5 of 5 comparable | 1 of 2 comparable | +13.3 |
| 5 m/s | 3 of 4 comparable | 1 of 2 comparable | +8.5 |

### LAQR-ST (gating + 3 retries) vs LAQR-E (1 retry)

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | +4.4 ± 0.6 | 0.000 | 0.91 ± 0.01 | 0.87 | 1.02 ± 0.03 | +0.97 | **better on both** |
| Density 100–500, simultaneous | +5.4 ± 0.8 | 0.000 | 0.92 ± 0.01 | 0.87 | 1.02 ± 0.03 | +1.17 | **better on both** |
| 1 source | -1.0 ± 3.8 | 1.000 | 0.89 ± 0.02 | 0.90 | 1.14 ± 0.04 | +0.92 | same PDR, less energy |
| 2 sources | +0.3 ± 1.9 | 1.000 | 0.84 ± 0.02 | 0.84 | 1.23 ± 0.06 | +0.82 | same PDR, less energy |
| 5 sources | +3.0 ± 1.2 | 0.002 | 0.89 ± 0.02 | 0.86 | 1.11 ± 0.04 | +0.89 | **better on both** |
| 10 sources | +9.4 ± 1.5 | 0.000 | 1.11 ± 0.02 | 0.99 | 0.84 ± 0.04 | +2.43 | higher PDR, more energy |
| 1 m/s | +2.8 ± 1.4 | 0.008 | 0.90 ± 0.02 | 0.87 | 1.10 ± 0.05 | +0.66 | **better on both** |
| 5 m/s | +3.7 ± 2.5 | 0.024 | 0.91 ± 0.02 | 0.87 | 1.05 ± 0.03 | +1.52 | **better on both** |

### LAQR-ST (gating + 3 retries) vs QLFR-SR (1 retry)

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | +6.2 ± 0.4 | 0.000 | 0.93 ± 0.01 | 0.87 | 1.01 ± 0.03 | +1.10 | **better on both** |
| Density 100–500, simultaneous | +6.7 ± 0.9 | 0.000 | 0.91 ± 0.01 | 0.86 | 1.04 ± 0.04 | +1.31 | **better on both** |
| 1 source | +4.6 ± 4.2 | 0.036 | 0.86 ± 0.03 | 0.82 | 1.19 ± 0.08 | +1.21 | **better on both** |
| 2 sources | +6.9 ± 2.7 | 0.001 | 0.87 ± 0.01 | 0.80 | 1.20 ± 0.05 | +0.99 | **better on both** |
| 5 sources | +6.4 ± 0.9 | 0.000 | 0.90 ± 0.03 | 0.84 | 1.14 ± 0.06 | +0.94 | **better on both** |
| 10 sources | +9.2 ± 1.2 | 0.000 | 1.09 ± 0.02 | 0.98 | 0.88 ± 0.05 | +2.40 | higher PDR, more energy |
| 1 m/s | +8.4 ± 1.0 | 0.000 | 1.02 ± 0.04 | 0.93 | 0.96 ± 0.05 | +0.84 | **higher PDR, less energy per delivered packet** |
| 5 m/s | +3.0 ± 1.8 | 0.009 | 0.88 ± 0.02 | 0.85 | 1.16 ± 0.05 | +1.62 | **better on both** |

### LAQR-ST (gating + 3 retries) vs QLFR-97-SR (1 retry)

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | +3.4 ± 0.6 | 0.000 | 0.85 ± 0.02 | 0.82 | 1.10 ± 0.04 | +0.99 | **better on both** |
| Density 100–500, simultaneous | +3.8 ± 1.1 | 0.000 | 0.85 ± 0.01 | 0.83 | 1.11 ± 0.05 | +1.22 | **better on both** |
| 1 source | -0.6 ± 4.2 | 1.000 | 0.78 ± 0.02 | 0.78 | 1.35 ± 0.07 | +1.22 | same PDR, less energy |
| 2 sources | +0.1 ± 2.2 | 1.000 | 0.76 ± 0.02 | 0.76 | 1.41 ± 0.08 | +0.98 | same PDR, less energy |
| 5 sources | +3.4 ± 1.5 | 0.003 | 0.84 ± 0.03 | 0.81 | 1.23 ± 0.06 | +0.90 | **better on both** |
| 10 sources | +9.2 ± 1.2 | 0.000 | 1.09 ± 0.02 | 0.98 | 0.88 ± 0.05 | +2.40 | higher PDR, more energy |
| 1 m/s | +2.6 ± 1.2 | 0.003 | 0.87 ± 0.03 | 0.84 | 1.19 ± 0.08 | +0.66 | **better on both** |
| 5 m/s | +0.5 ± 2.4 | 1.000 | 0.83 ± 0.02 | 0.83 | 1.21 ± 0.06 | +1.53 | same PDR, less energy |

### LAQR-ST (gating + 3 retries) vs QLFR-97 + 3 retries, no gating

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | -1.1 ± 0.4 | 0.001 | 0.75 ± 0.02 | 0.75 | 1.39 ± 0.06 | +0.55 | **worse** (lower PDR) |
| Density 100–500, simultaneous | -1.6 ± 0.8 | 0.011 | 0.76 ± 0.01 | 0.77 | 1.39 ± 0.03 | +0.71 | **worse** (lower PDR) |
| 1 source | -0.6 ± 3.7 | 1.000 | 0.80 ± 0.02 | 0.81 | 1.31 ± 0.04 | +1.22 | same PDR, less energy |
| 2 sources | -0.1 ± 2.1 | 1.000 | 0.75 ± 0.02 | 0.75 | 1.43 ± 0.09 | +0.85 | same PDR, less energy |
| 5 sources | -0.3 ± 1.1 | 1.000 | 0.76 ± 0.05 | 0.76 | 1.39 ± 0.10 | +0.58 | same PDR, less energy |
| 10 sources | -0.4 ± 1.5 | 1.000 | 0.78 ± 0.01 | 0.78 | 1.29 ± 0.07 | -0.89 | same PDR, less energy |
| 1 m/s | +1.4 ± 0.9 | 0.022 | 0.80 ± 0.04 | 0.79 | 1.27 ± 0.06 | +0.49 | **better on both** |
| 5 m/s | -3.2 ± 1.2 | 0.001 | 0.70 ± 0.02 | 0.73 | 1.53 ± 0.03 | +0.96 | **worse** (lower PDR) |

### LAQR-ST (gating + 3 retries) vs QLFR-97 + gating + 3 retries

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | -0.3 ± 0.6 | 1.000 | 0.96 ± 0.02 | 0.96 | 1.09 ± 0.02 | +0.05 | same PDR, less energy |
| Density 100–500, simultaneous | -0.2 ± 0.5 | 1.000 | 0.96 ± 0.01 | 0.96 | 1.10 ± 0.03 | +0.15 | same PDR, less energy |
| 1 source | -0.8 ± 2.9 | 1.000 | 0.93 ± 0.02 | 0.94 | 1.09 ± 0.03 | +0.53 | same PDR, less energy |
| 2 sources | +0.1 ± 2.7 | 1.000 | 0.92 ± 0.02 | 0.92 | 1.17 ± 0.07 | +0.24 | same PDR, less energy |
| 5 sources | -0.1 ± 1.1 | 1.000 | 0.96 ± 0.03 | 0.96 | 1.12 ± 0.04 | +0.04 | same PDR, less energy |
| 10 sources | +0.5 ± 1.4 | 1.000 | 1.00 ± 0.01 | 0.99 | 1.03 ± 0.04 | +0.13 | no significant difference |
| 1 m/s | +1.5 ± 0.7 | 0.007 | 0.99 ± 0.02 | 0.98 | 1.08 ± 0.04 | +0.31 | higher PDR, same energy |
| 5 m/s | -1.6 ± 1.9 | 0.679 | 0.95 ± 0.02 | 0.97 | 1.11 ± 0.04 | +0.16 | same PDR, less energy |

### LAQR-ST (gating + 3 retries) vs QLFR as published

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | +16.9 ± 0.8 | 0.000 | 0.90 ± 0.02 | 0.78 | 0.86 ± 0.03 | +1.91 | **better on both** |
| Density 100–500, simultaneous | +23.9 ± 1.1 | 0.000 | 0.94 ± 0.02 | 0.75 | 0.80 ± 0.03 | +2.10 | **better on both** |
| 1 source | +4.4 ± 4.3 | 0.046 | 0.63 ± 0.02 | 0.60 | 1.46 ± 0.06 | +1.58 | **better on both** |
| 2 sources | +6.9 ± 2.0 | 0.000 | 0.69 ± 0.02 | 0.64 | 1.34 ± 0.10 | +1.44 | **better on both** |
| 5 sources | +12.6 ± 1.0 | 0.000 | 0.88 ± 0.03 | 0.76 | 1.02 ± 0.06 | +1.67 | **better on both** |
| 10 sources | +28.3 ± 1.8 | 0.000 | 1.32 ± 0.04 | 0.90 | 0.62 ± 0.05 | +4.12 | **higher PDR, less energy per delivered packet** |
| 1 m/s | +13.3 ± 1.0 | 0.000 | 0.85 ± 0.02 | 0.73 | 1.01 ± 0.07 | +1.01 | **better on both** |
| 5 m/s | +8.5 ± 2.9 | 0.000 | 0.87 ± 0.02 | 0.79 | 1.05 ± 0.07 | +2.62 | **better on both** |

### LAQR-ST (gating + 3 retries) vs QLAR (2025)

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | +50.4 ± 0.9 | 0.000 | 0.93 ± 0.02 | 0.44 | 0.97 ± 0.04 | -0.41 | **better on both** |
| Density 100–500, simultaneous | +50.2 ± 1.4 | 0.000 | 0.89 ± 0.02 | 0.42 | 1.05 ± 0.03 | -0.55 | **better on both** |
| 1 source | +33.4 ± 6.7 | 0.000 | 0.59 ± 0.01 | 0.38 | 1.57 ± 0.09 | -0.30 | **better on both** |
| 2 sources | +36.9 ± 2.8 | 0.000 | 0.67 ± 0.02 | 0.41 | 1.38 ± 0.13 | -0.50 | **better on both** |
| 5 sources | +46.2 ± 4.0 | 0.000 | 0.87 ± 0.05 | 0.45 | 1.07 ± 0.08 | -0.73 | **better on both** |
| 10 sources | +56.5 ± 1.7 | 0.000 | 1.11 ± 0.03 | 0.41 | 0.83 ± 0.06 | +0.79 | **higher PDR, less energy per delivered packet** |
| 1 m/s | +22.2 ± 2.3 | 0.000 | 0.70 ± 0.03 | 0.54 | 1.52 ± 0.20 | -1.14 | **better on both** |
| 5 m/s | +52.9 ± 1.7 | 0.000 | 0.93 ± 0.04 | 0.40 | 1.03 ± 0.05 | +0.33 | **better on both** |

### LAQR-ST (gating + 3 retries) vs LAQR + 3 retries, no gating

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | -2.4 ± 0.5 | 0.000 | 0.73 ± 0.01 | 0.75 | 1.40 ± 0.05 | +0.45 | **worse** (lower PDR) |
| Density 100–500, simultaneous | -2.9 ± 0.8 | 0.000 | 0.74 ± 0.01 | 0.76 | 1.40 ± 0.04 | +0.58 | **worse** (lower PDR) |
| 1 source | -3.4 ± 2.2 | 0.030 | 0.90 ± 0.02 | 0.93 | 1.12 ± 0.03 | +0.91 | **worse** (lower PDR) |
| 2 sources | -2.4 ± 2.3 | 0.131 | 0.82 ± 0.02 | 0.84 | 1.25 ± 0.06 | +0.75 | **worse** (lower PDR) (not significant after Holm) |
| 5 sources | -2.2 ± 0.9 | 0.002 | 0.72 ± 0.03 | 0.74 | 1.44 ± 0.06 | +0.49 | **worse** (lower PDR) |
| 10 sources | -0.4 ± 1.2 | 0.505 | 0.76 ± 0.01 | 0.77 | 1.34 ± 0.07 | -1.27 | same PDR, less energy |
| 1 m/s | -1.0 ± 1.0 | 0.131 | 0.71 ± 0.02 | 0.72 | 1.46 ± 0.07 | +0.27 | same PDR, less energy |
| 5 m/s | -5.0 ± 1.5 | 0.000 | 0.72 ± 0.02 | 0.76 | 1.44 ± 0.07 | +0.94 | **worse** (lower PDR) |

### QLFR-97 + gating + 3 retries vs QLFR-97 + 3 retries, no gating

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | -0.8 ± 0.4 | 0.014 | 0.78 ± 0.01 | 0.79 | 1.27 ± 0.04 | +0.50 | **worse** (lower PDR) |
| Density 100–500, simultaneous | -1.3 ± 0.7 | 0.018 | 0.79 ± 0.01 | 0.80 | 1.27 ± 0.04 | +0.56 | **worse** (lower PDR) |
| 1 source | +0.2 ± 1.3 | 1.000 | 0.86 ± 0.02 | 0.85 | 1.20 ± 0.03 | +0.69 | same PDR, less energy |
| 2 sources | -0.2 ± 0.9 | 1.000 | 0.82 ± 0.03 | 0.82 | 1.23 ± 0.07 | +0.61 | same PDR, less energy |
| 5 sources | -0.2 ± 0.6 | 1.000 | 0.79 ± 0.03 | 0.79 | 1.25 ± 0.08 | +0.54 | same PDR, less energy |
| 10 sources | -0.9 ± 0.9 | 0.238 | 0.78 ± 0.01 | 0.79 | 1.25 ± 0.05 | -1.01 | **worse** (lower PDR) (not significant after Holm) |
| 1 m/s | -0.1 ± 0.3 | 1.000 | 0.81 ± 0.03 | 0.81 | 1.18 ± 0.07 | +0.18 | same PDR, less energy |
| 5 m/s | -1.6 ± 1.2 | 0.093 | 0.74 ± 0.02 | 0.75 | 1.38 ± 0.04 | +0.81 | **worse** (lower PDR) (not significant after Holm) |

## No fading, seeds 0–9

### All scenarios pooled

| Protocol | PDR | Energy (J) | J / delivered packet | First-node lifetime (s) | Forwarders / packet | Delay (s) |
|---|---|---|---|---|---|---|
| LAQR-ST2 (gating + 2 retries) | 0.936 | 3474 | 16.23 | 56652 | 21.2 | 2.72 |
| LAQR-ST (gating + 3 retries) | 0.946 | 3802 | 17.30 | 51772 | 23.3 | 2.94 |
| LAQR-E (1 retry) | 0.912 | 4540 | 21.34 | 45318 | – | 2.88 |
| LAQR + 3 retries, no gating | 0.960 | 5591 | 24.39 | 37212 | 46.5 | 3.59 |
| QLFR as published | 0.783 | 4309 | 24.24 | 51370 | – | 2.01 |
| QLFR-SR (1 retry) | 0.876 | 4212 | 21.17 | 45977 | – | 2.72 |
| QLFR-97-SR (1 retry) | 0.917 | 4838 | 23.17 | 39924 | 45.7 | 2.92 |
| QLFR-97 + gating + 3 retries | 0.943 | 4024 | 18.53 | 45514 | 27.4 | 2.94 |
| QLFR-97 + 3 retries, no gating | 0.946 | 5484 | 25.23 | 33870 | 48.8 | 3.52 |
| QLAR (2025) | 0.507 | 3974 | 36.92 | 48979 | – | 3.99 |

### Per scenario

| Scenario | LAQR-ST2 (gating + 2 retries) | LAQR-ST (gating + 3 retries) | LAQR-E (1 retry) | LAQR + 3 retries, no gating | QLFR as published | QLFR-SR (1 retry) | QLFR-97-SR (1 retry) | QLFR-97 + gating + 3 retries | QLFR-97 + 3 retries, no gating | QLAR (2025) |
|---|---|---|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | 0.934 / 3537 | 0.944 / 3831 | 0.915 / 4819 | 0.961 / 5869 | 0.800 / 4663 | 0.880 / 4387 | 0.919 / 5163 | 0.941 / 4120 | 0.949 / 5702 | 0.472 / 3874 |
| Density 100–500, simultaneous | 0.923 / 3695 | 0.940 / 4025 | 0.888 / 4780 | 0.954 / 5995 | 0.703 / 4294 | 0.864 / 4462 | 0.901 / 5044 | 0.938 / 4230 | 0.942 / 5796 | 0.478 / 4073 |
| 1 source | 0.950 / 1536 | 0.934 / 1541 | 0.954 / 1651 | 0.968 / 1621 | 0.952 / 2314 | 0.896 / 1893 | 0.954 / 2122 | 0.948 / 1679 | 0.956 / 2147 | 0.608 / 2613 |
| 2 sources | 0.960 / 1888 | 0.960 / 1895 | 0.961 / 2367 | 0.986 / 2297 | 0.894 / 2864 | 0.892 / 2386 | 0.965 / 2838 | 0.956 / 2134 | 0.959 / 2963 | 0.590 / 2901 |
| 5 sources | 0.968 / 3412 | 0.977 / 3698 | 0.950 / 4753 | 0.988 / 5926 | 0.844 / 4617 | 0.902 / 4139 | 0.955 / 5071 | 0.966 / 3999 | 0.969 / 5779 | 0.538 / 4043 |
| 10 sources | 0.892 / 6068 | 0.911 / 7431 | 0.812 / 6652 | 0.873 / 8812 | 0.615 / 5186 | 0.816 / 6687 | 0.816 / 6687 | 0.910 / 7297 | 0.867 / 8646 | 0.361 / 5659 |
| 1 m/s | 0.988 / 3218 | 0.989 / 3364 | 0.972 / 4502 | 0.994 / 5834 | 0.860 / 4519 | 0.898 / 3480 | 0.963 / 4579 | 0.965 / 3472 | 0.964 / 4784 | 0.823 / 4797 |
| 5 m/s | 0.936 / 3295 | 0.950 / 3616 | 0.930 / 4722 | 0.982 / 5651 | 0.853 / 4655 | 0.894 / 4566 | 0.929 / 5084 | 0.948 / 4054 | 0.965 / 5940 | 0.444 / 3829 |

### Frontier

| Scenario | QLFR points covered by the LAQR frontier | LAQR points covered by the QLFR frontier | Largest LAQR margin at equal energy (points) |
|---|---|---|---|
| Density 100–500, spread-out | 5 of 5 comparable | 1 of 1 comparable | +14.4 |
| Density 100–500, simultaneous | 5 of 5 comparable | 1 of 1 comparable | +23.6 |
| 1 source | 0 of 0 comparable | 0 of 0 comparable | +nan |
| 2 sources | 1 of 1 comparable | 0 of 2 comparable | +1.9 |
| 5 sources | 5 of 5 comparable | 1 of 1 comparable | +13.4 |
| 10 sources | 3 of 4 comparable | 0 of 3 comparable | +7.6 |
| 1 m/s | 5 of 5 comparable | 0 of 1 comparable | +12.9 |
| 5 m/s | 4 of 4 comparable | 1 of 2 comparable | +9.8 |

### LAQR-ST (gating + 3 retries) vs LAQR-E (1 retry)

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | +3.0 ± 0.6 | 0.000 | 0.80 ± 0.01 | 0.77 | 1.15 ± 0.03 | -0.16 | **better on both** |
| Density 100–500, simultaneous | +5.1 ± 0.6 | 0.000 | 0.84 ± 0.01 | 0.81 | 1.06 ± 0.03 | +0.12 | **better on both** |
| 1 source | -2.0 ± 3.2 | 0.391 | 0.93 ± 0.01 | 0.96 | 1.12 ± 0.02 | +0.14 | same PDR, less energy |
| 2 sources | -0.1 ± 2.2 | 0.920 | 0.80 ± 0.02 | 0.80 | 1.35 ± 0.05 | +0.09 | same PDR, less energy |
| 5 sources | +2.8 ± 1.1 | 0.002 | 0.78 ± 0.02 | 0.76 | 1.23 ± 0.05 | -0.30 | **better on both** |
| 10 sources | +9.9 ± 1.1 | 0.000 | 1.12 ± 0.03 | 1.00 | 0.80 ± 0.04 | +1.76 | higher PDR, more energy |
| 1 m/s | +1.7 ± 1.0 | 0.014 | 0.75 ± 0.02 | 0.73 | 1.28 ± 0.05 | -0.43 | **better on both** |
| 5 m/s | +2.0 ± 1.4 | 0.032 | 0.77 ± 0.02 | 0.75 | 1.27 ± 0.06 | -0.03 | **better on both** |

### LAQR-ST (gating + 3 retries) vs QLFR-SR (1 retry)

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | +6.4 ± 0.7 | 0.000 | 0.87 ± 0.02 | 0.81 | 1.08 ± 0.04 | +0.01 | **better on both** |
| Density 100–500, simultaneous | +7.6 ± 0.7 | 0.000 | 0.90 ± 0.02 | 0.83 | 1.04 ± 0.04 | +0.24 | **better on both** |
| 1 source | +3.8 ± 5.6 | 0.161 | 0.82 ± 0.04 | 0.79 | 1.33 ± 0.10 | +0.29 | same PDR, less energy |
| 2 sources | +6.8 ± 2.0 | 0.000 | 0.80 ± 0.05 | 0.74 | 1.38 ± 0.12 | +0.21 | **better on both** |
| 5 sources | +7.5 ± 1.0 | 0.000 | 0.90 ± 0.03 | 0.83 | 1.09 ± 0.07 | -0.08 | **better on both** |
| 10 sources | +9.5 ± 1.3 | 0.000 | 1.11 ± 0.03 | 1.00 | 0.80 ± 0.05 | +1.88 | higher PDR, more energy |
| 1 m/s | +9.1 ± 0.5 | 0.000 | 0.97 ± 0.07 | 0.88 | 0.98 ± 0.10 | -0.11 | **higher PDR, less energy per delivered packet** |
| 5 m/s | +5.6 ± 1.7 | 0.000 | 0.79 ± 0.03 | 0.75 | 1.27 ± 0.08 | +0.09 | **better on both** |

### LAQR-ST (gating + 3 retries) vs QLFR-97-SR (1 retry)

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | +2.5 ± 0.8 | 0.000 | 0.74 ± 0.01 | 0.72 | 1.24 ± 0.04 | -0.26 | **better on both** |
| Density 100–500, simultaneous | +3.9 ± 0.9 | 0.000 | 0.80 ± 0.01 | 0.78 | 1.14 ± 0.04 | +0.08 | **better on both** |
| 1 source | -2.0 ± 5.3 | 0.825 | 0.73 ± 0.02 | 0.75 | 1.54 ± 0.06 | +0.28 | same PDR, less energy |
| 2 sources | -0.5 ± 1.8 | 0.825 | 0.67 ± 0.02 | 0.67 | 1.70 ± 0.11 | +0.16 | same PDR, less energy |
| 5 sources | +2.2 ± 1.1 | 0.006 | 0.73 ± 0.02 | 0.71 | 1.35 ± 0.09 | -0.43 | **better on both** |
| 10 sources | +9.5 ± 1.3 | 0.000 | 1.11 ± 0.03 | 1.00 | 0.80 ± 0.05 | +1.88 | higher PDR, more energy |
| 1 m/s | +2.6 ± 0.7 | 0.000 | 0.74 ± 0.04 | 0.72 | 1.32 ± 0.12 | -0.49 | **better on both** |
| 5 m/s | +2.1 ± 1.1 | 0.006 | 0.71 ± 0.02 | 0.70 | 1.42 ± 0.06 | -0.11 | **better on both** |

### LAQR-ST (gating + 3 retries) vs QLFR-97 + 3 retries, no gating

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | -0.4 ± 0.6 | 0.590 | 0.67 ± 0.02 | 0.67 | 1.51 ± 0.06 | -0.64 | same PDR, less energy |
| Density 100–500, simultaneous | -0.2 ± 0.7 | 1.000 | 0.70 ± 0.02 | 0.70 | 1.45 ± 0.06 | -0.46 | same PDR, less energy |
| 1 source | -2.2 ± 6.1 | 1.000 | 0.72 ± 0.02 | 0.74 | 1.55 ± 0.07 | +0.24 | same PDR, less energy |
| 2 sources | +0.1 ± 1.5 | 1.000 | 0.64 ± 0.02 | 0.64 | 1.82 ± 0.13 | +0.06 | same PDR, less energy |
| 5 sources | +0.8 ± 1.0 | 0.418 | 0.64 ± 0.03 | 0.64 | 1.62 ± 0.09 | -0.78 | same PDR, less energy |
| 10 sources | +4.4 ± 1.3 | 0.000 | 0.86 ± 0.02 | 0.82 | 1.12 ± 0.06 | -2.04 | **better on both** |
| 1 m/s | +2.6 ± 0.7 | 0.000 | 0.71 ± 0.07 | 0.70 | 1.41 ± 0.17 | -0.58 | **better on both** |
| 5 m/s | -1.5 ± 1.3 | 0.209 | 0.61 ± 0.03 | 0.62 | 1.78 ± 0.09 | -0.60 | **worse** (lower PDR) (not significant after Holm) |

### LAQR-ST (gating + 3 retries) vs QLFR-97 + gating + 3 retries

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | +0.3 ± 0.7 | 1.000 | 0.93 ± 0.02 | 0.92 | 1.12 ± 0.03 | -0.05 | same PDR, less energy |
| Density 100–500, simultaneous | +0.2 ± 0.5 | 1.000 | 0.95 ± 0.02 | 0.95 | 1.09 ± 0.03 | +0.01 | same PDR, less energy |
| 1 source | -1.4 ± 4.8 | 1.000 | 0.92 ± 0.02 | 0.94 | 1.17 ± 0.04 | +0.20 | same PDR, less energy |
| 2 sources | +0.4 ± 1.6 | 1.000 | 0.89 ± 0.02 | 0.89 | 1.28 ± 0.07 | +0.14 | same PDR, less energy |
| 5 sources | +1.1 ± 1.0 | 0.242 | 0.93 ± 0.02 | 0.92 | 1.16 ± 0.06 | -0.13 | **better on both** |
| 10 sources | +0.1 ± 1.1 | 1.000 | 1.02 ± 0.02 | 1.02 | 1.00 ± 0.04 | +0.16 | no significant difference |
| 1 m/s | +2.4 ± 0.6 | 0.000 | 0.97 ± 0.04 | 0.95 | 1.09 ± 0.08 | -0.01 | **higher PDR, less energy per delivered packet** |
| 5 m/s | +0.2 ± 1.5 | 1.000 | 0.89 ± 0.03 | 0.89 | 1.22 ± 0.06 | -0.11 | same PDR, less energy |

### LAQR-ST (gating + 3 retries) vs QLFR as published

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | +14.4 ± 1.1 | 0.000 | 0.82 ± 0.02 | 0.71 | 0.96 ± 0.04 | +0.67 | **better on both** |
| Density 100–500, simultaneous | +23.6 ± 1.5 | 0.000 | 0.94 ± 0.02 | 0.74 | 0.80 ± 0.03 | +1.09 | **better on both** |
| 1 source | -1.8 ± 5.5 | 0.478 | 0.67 ± 0.04 | 0.69 | 1.42 ± 0.13 | +0.56 | same PDR, less energy |
| 2 sources | +6.6 ± 2.3 | 0.000 | 0.67 ± 0.04 | 0.62 | 1.43 ± 0.15 | +0.58 | **better on both** |
| 5 sources | +13.4 ± 2.0 | 0.000 | 0.80 ± 0.02 | 0.69 | 1.09 ± 0.07 | +0.39 | **better on both** |
| 10 sources | +29.6 ± 1.8 | 0.000 | 1.43 ± 0.04 | 0.97 | 0.55 ± 0.04 | +3.93 | higher PDR, more energy |
| 1 m/s | +12.9 ± 1.7 | 0.000 | 0.75 ± 0.03 | 0.65 | 1.14 ± 0.10 | -0.25 | **better on both** |
| 5 m/s | +9.8 ± 2.1 | 0.000 | 0.78 ± 0.03 | 0.70 | 1.17 ± 0.08 | +0.97 | **better on both** |

### LAQR-ST (gating + 3 retries) vs QLAR (2025)

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | +47.2 ± 1.7 | 0.000 | 0.99 ± 0.03 | 0.49 | 0.91 ± 0.04 | -1.13 | **higher PDR, less energy per delivered packet** |
| Density 100–500, simultaneous | +46.2 ± 1.0 | 0.000 | 0.99 ± 0.02 | 0.50 | 0.94 ± 0.02 | -1.17 | **higher PDR, less energy per delivered packet** |
| 1 source | +32.6 ± 5.4 | 0.000 | 0.59 ± 0.01 | 0.38 | 1.59 ± 0.08 | -1.00 | **better on both** |
| 2 sources | +37.0 ± 3.1 | 0.000 | 0.65 ± 0.02 | 0.40 | 1.40 ± 0.15 | -1.09 | **better on both** |
| 5 sources | +43.9 ± 3.3 | 0.000 | 0.92 ± 0.04 | 0.50 | 1.06 ± 0.13 | -1.44 | **better on both** |
| 10 sources | +55.0 ± 2.5 | 0.000 | 1.31 ± 0.04 | 0.52 | 0.66 ± 0.06 | +0.89 | **higher PDR, less energy per delivered packet** |
| 1 m/s | +16.6 ± 2.3 | 0.000 | 0.70 ± 0.04 | 0.59 | 1.61 ± 0.17 | -2.14 | **better on both** |
| 5 m/s | +50.6 ± 3.0 | 0.000 | 0.95 ± 0.03 | 0.44 | 0.96 ± 0.06 | -0.58 | **better on both** |

### LAQR-ST (gating + 3 retries) vs LAQR + 3 retries, no gating

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | -1.6 ± 0.5 | 0.000 | 0.65 ± 0.01 | 0.66 | 1.51 ± 0.05 | -0.67 | **worse** (lower PDR) |
| Density 100–500, simultaneous | -1.4 ± 0.5 | 0.001 | 0.67 ± 0.01 | 0.69 | 1.46 ± 0.06 | -0.53 | **worse** (lower PDR) |
| 1 source | -3.4 ± 3.0 | 0.031 | 0.95 ± 0.01 | 0.99 | 1.07 ± 0.03 | +0.07 | **worse** (lower PDR) |
| 2 sources | -2.6 ± 1.7 | 0.021 | 0.83 ± 0.02 | 0.85 | 1.32 ± 0.07 | +0.08 | **worse** (lower PDR) |
| 5 sources | -1.1 ± 0.6 | 0.005 | 0.62 ± 0.02 | 0.63 | 1.63 ± 0.08 | -0.81 | **worse** (lower PDR) |
| 10 sources | +3.8 ± 1.5 | 0.001 | 0.84 ± 0.02 | 0.81 | 1.12 ± 0.06 | -2.31 | **better on both** |
| 1 m/s | -0.5 ± 0.4 | 0.027 | 0.58 ± 0.03 | 0.58 | 1.73 ± 0.06 | -0.89 | **worse** (lower PDR) |
| 5 m/s | -3.1 ± 0.9 | 0.000 | 0.64 ± 0.02 | 0.66 | 1.67 ± 0.07 | -0.49 | **worse** (lower PDR) |

### QLFR-97 + gating + 3 retries vs QLFR-97 + 3 retries, no gating

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | -0.7 ± 0.5 | 0.043 | 0.72 ± 0.01 | 0.73 | 1.35 ± 0.04 | -0.59 | **worse** (lower PDR) |
| Density 100–500, simultaneous | -0.4 ± 0.4 | 0.177 | 0.73 ± 0.02 | 0.73 | 1.33 ± 0.04 | -0.46 | **worse** (lower PDR) (not significant after Holm) |
| 1 source | -0.8 ± 1.5 | 0.808 | 0.78 ± 0.02 | 0.79 | 1.32 ± 0.04 | +0.04 | same PDR, less energy |
| 2 sources | -0.3 ± 0.8 | 0.808 | 0.72 ± 0.02 | 0.72 | 1.42 ± 0.06 | -0.08 | same PDR, less energy |
| 5 sources | -0.2 ± 0.4 | 0.671 | 0.69 ± 0.04 | 0.70 | 1.40 ± 0.11 | -0.65 | same PDR, less energy |
| 10 sources | +4.3 ± 1.5 | 0.001 | 0.84 ± 0.02 | 0.80 | 1.12 ± 0.07 | -2.20 | **better on both** |
| 1 m/s | +0.2 ± 0.6 | 0.808 | 0.74 ± 0.08 | 0.74 | 1.31 ± 0.14 | -0.58 | same PDR, less energy |
| 5 m/s | -1.7 ± 0.6 | 0.001 | 0.68 ± 0.02 | 0.70 | 1.47 ± 0.09 | -0.49 | **worse** (lower PDR) |

