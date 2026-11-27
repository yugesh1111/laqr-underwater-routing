# Progress memory (and audibility gating): held-out evaluation

Gating = audibility-gated forwarding with retry release (`--gate=3 --gateRelease=1`), with retry suppression (`--retxSuppress=1`). Progress memory (`--progressMemory=1`): a candidate ignores a copy of a packet it has already heard from a node shallower than the copy's sender. QLFR-97 = QLFR with delivery target 0.97 and sparse beacons. Designs frozen on development seeds 101–103 (`ns3_gate_dev.csv`, `ns3_st_dev*.csv`, `ns3_pm_dev.csv`).
Absolute table: PDR / network energy (J). Ratios are ours / baseline. Mean ± 95% CI over 10 seeds.

## Measured fading (Rician K = 9), seeds 0–9

### All scenarios pooled

| Protocol | PDR | Energy (J) | J / delivered packet | First-node lifetime (s) | Forwarders / packet | Delay (s) |
|---|---|---|---|---|---|---|
| LAQR-ST2 (gating + 2 retries) | 0.900 | 3357 | 16.72 | 58042 | 17.2 | 3.92 |
| LAQR-ST (gating + 3 retries) | 0.941 | 3866 | 18.09 | 49708 | 20.6 | 4.35 |
| LAQR-E (1 retry) | 0.899 | 4174 | 20.57 | 47078 | – | 3.23 |
| LAQR + 2 retries + progress memory | 0.945 | 4029 | 18.72 | 51834 | 23.4 | 3.33 |
| LAQR + 3 retries + progress memory | 0.963 | 4846 | 21.77 | 42178 | 28.0 | 3.78 |
| LAQR + 3 retries, no gating | 0.967 | 5227 | 23.27 | 37086 | 38.3 | 3.90 |
| QLFR as published | 0.768 | 4227 | 24.65 | 52679 | – | 2.31 |
| QLFR-SR (1 retry) | 0.877 | 4144 | 21.07 | 46505 | – | 3.09 |
| QLFR-97-SR (1 retry) | 0.909 | 4476 | 22.00 | 42445 | 36.8 | 3.18 |
| QLFR-97 + gating + 3 retries | 0.943 | 4022 | 18.89 | 45231 | 23.6 | 4.20 |
| QLFR-97 + 3 retries + progress memory | 0.951 | 4684 | 21.54 | 42619 | 28.1 | 3.57 |
| QLFR-97 + 3 retries, no gating | 0.951 | 5119 | 23.61 | 36061 | 39.5 | 3.75 |
| QLAR (2025) | 0.472 | 4376 | 42.72 | 44693 | – | 4.75 |

### Per scenario

| Scenario | LAQR-ST2 (gating + 2 retries) | LAQR-ST (gating + 3 retries) | LAQR-E (1 retry) | LAQR + 2 retries + progress memory | LAQR + 3 retries + progress memory | LAQR + 3 retries, no gating | QLFR as published | QLFR-SR (1 retry) | QLFR-97-SR (1 retry) | QLFR-97 + gating + 3 retries | QLFR-97 + 3 retries + progress memory | QLFR-97 + 3 retries, no gating | QLAR (2025) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | 0.905 / 3516 | 0.942 / 4027 | 0.898 / 4420 | 0.944 / 4185 | 0.964 / 5084 | 0.966 / 5525 | 0.773 / 4489 | 0.881 / 4351 | 0.908 / 4755 | 0.945 / 4206 | 0.950 / 4906 | 0.953 / 5397 | 0.439 / 4348 |
| Density 100–500, simultaneous | 0.888 / 3433 | 0.936 / 3957 | 0.882 / 4298 | 0.933 / 4133 | 0.956 / 4941 | 0.964 / 5373 | 0.697 / 4227 | 0.869 / 4331 | 0.897 / 4643 | 0.938 / 4139 | 0.950 / 4792 | 0.951 / 5236 | 0.433 / 4452 |
| 1 source | 0.920 / 1632 | 0.942 / 1686 | 0.952 / 1890 | 0.962 / 1783 | 0.970 / 1869 | 0.976 / 1881 | 0.898 / 2671 | 0.896 / 1968 | 0.948 / 2177 | 0.950 / 1804 | 0.952 / 1921 | 0.948 / 2111 | 0.608 / 2849 |
| 2 sources | 0.933 / 2042 | 0.962 / 2165 | 0.959 / 2576 | 0.974 / 2343 | 0.983 / 2535 | 0.986 / 2634 | 0.893 / 3141 | 0.893 / 2501 | 0.961 / 2857 | 0.961 / 2346 | 0.965 / 2608 | 0.963 / 2881 | 0.593 / 3250 |
| 5 sources | 0.928 / 3380 | 0.963 / 3886 | 0.933 / 4378 | 0.971 / 4054 | 0.986 / 4991 | 0.986 / 5378 | 0.837 / 4435 | 0.900 / 4300 | 0.929 / 4611 | 0.964 / 4041 | 0.966 / 4744 | 0.966 / 5151 | 0.501 / 4489 |
| 10 sources | 0.842 / 5349 | 0.898 / 6655 | 0.804 / 6009 | 0.903 / 6715 | 0.916 / 8267 | 0.902 / 8741 | 0.614 / 5049 | 0.806 / 6108 | 0.806 / 6108 | 0.893 / 6662 | 0.914 / 8040 | 0.902 / 8525 | 0.332 / 5989 |
| 1 m/s | 0.951 / 3226 | 0.982 / 3636 | 0.954 / 4057 | 0.984 / 3954 | 0.993 / 4842 | 0.991 / 5095 | 0.848 / 4277 | 0.898 / 3575 | 0.956 / 4193 | 0.966 / 3665 | 0.964 / 4256 | 0.967 / 4532 | 0.759 / 5215 |
| 5 m/s | 0.870 / 3343 | 0.924 / 3903 | 0.887 / 4285 | 0.952 / 4020 | 0.966 / 4909 | 0.974 / 5419 | 0.839 / 4486 | 0.894 / 4449 | 0.919 / 4685 | 0.940 / 4108 | 0.955 / 4886 | 0.956 / 5545 | 0.395 / 4215 |

### Frontier

| Scenario | QLFR points covered by the LAQR frontier | LAQR points covered by the QLFR frontier | Largest LAQR margin at equal energy (points) |
|---|---|---|---|
| Density 100–500, spread-out | 4 of 6 comparable | 1 of 2 comparable | +17.0 |
| Density 100–500, simultaneous | 4 of 6 comparable | 1 of 2 comparable | +23.9 |
| 1 source | 1 of 1 comparable | 0 of 3 comparable | +1.4 |
| 2 sources | 3 of 3 comparable | 1 of 3 comparable | +8.8 |
| 5 sources | 6 of 6 comparable | 1 of 3 comparable | +13.4 |
| 10 sources | 4 of 5 comparable | 0 of 5 comparable | +3.7 |
| 1 m/s | 6 of 6 comparable | 1 of 3 comparable | +13.6 |
| 5 m/s | 5 of 5 comparable | 1 of 3 comparable | +11.3 |

### LAQR + 3 retries + progress memory vs LAQR + 3 retries, no gating

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | -0.3 ± 0.7 | 1.000 | 0.92 ± 0.01 | 0.92 | 1.18 ± 0.02 | -0.12 | same PDR, less energy |
| Density 100–500, simultaneous | -0.8 ± 0.5 | 0.030 | 0.92 ± 0.01 | 0.92 | 1.17 ± 0.02 | -0.05 | **worse** (lower PDR) |
| 1 source | -0.6 ± 1.5 | 1.000 | 0.99 ± 0.02 | 1.00 | 1.05 ± 0.05 | +0.07 | no significant difference |
| 2 sources | -0.3 ± 1.2 | 1.000 | 0.96 ± 0.02 | 0.97 | 1.10 ± 0.05 | -0.02 | same PDR, less energy |
| 5 sources | +0.0 ± 0.6 | 1.000 | 0.93 ± 0.02 | 0.93 | 1.14 ± 0.05 | -0.13 | same PDR, less energy |
| 10 sources | +1.4 ± 1.2 | 0.159 | 0.95 ± 0.01 | 0.93 | 1.07 ± 0.04 | -0.77 | **better on both** |
| 1 m/s | +0.2 ± 0.5 | 1.000 | 0.95 ± 0.03 | 0.95 | 1.17 ± 0.07 | -0.11 | same PDR, less energy |
| 5 m/s | -0.8 ± 0.8 | 0.361 | 0.91 ± 0.02 | 0.91 | 1.17 ± 0.05 | -0.12 | same PDR, less energy |

### QLFR-97 + 3 retries + progress memory vs QLFR-97 + 3 retries, no gating

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | -0.3 ± 0.3 | 0.556 | 0.91 ± 0.02 | 0.91 | 1.18 ± 0.05 | -0.20 | same PDR, less energy |
| Density 100–500, simultaneous | -0.2 ± 0.6 | 1.000 | 0.92 ± 0.02 | 0.92 | 1.18 ± 0.03 | -0.11 | same PDR, less energy |
| 1 source | +0.4 ± 1.1 | 1.000 | 0.91 ± 0.03 | 0.91 | 1.20 ± 0.03 | -0.04 | same PDR, less energy |
| 2 sources | +0.2 ± 0.5 | 1.000 | 0.91 ± 0.03 | 0.90 | 1.22 ± 0.04 | -0.07 | same PDR, less energy |
| 5 sources | +0.0 ± 0.5 | 1.000 | 0.92 ± 0.05 | 0.92 | 1.17 ± 0.08 | -0.18 | same PDR, less energy |
| 10 sources | +1.2 ± 0.9 | 0.107 | 0.94 ± 0.01 | 0.93 | 1.04 ± 0.03 | -0.81 | **better on both** |
| 1 m/s | -0.3 ± 0.5 | 1.000 | 0.94 ± 0.04 | 0.94 | 1.17 ± 0.08 | -0.06 | same PDR, less energy |
| 5 m/s | -0.1 ± 1.1 | 1.000 | 0.88 ± 0.03 | 0.88 | 1.22 ± 0.04 | -0.19 | same PDR, less energy |

### LAQR + 3 retries + progress memory vs LAQR-E (1 retry)

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | +6.5 ± 0.8 | 0.000 | 1.15 ± 0.01 | 1.08 | 0.86 ± 0.02 | +0.40 | higher PDR, more energy |
| Density 100–500, simultaneous | +7.4 ± 0.8 | 0.000 | 1.15 ± 0.01 | 1.06 | 0.85 ± 0.01 | +0.55 | higher PDR, more energy |
| 1 source | +1.8 ± 2.3 | 0.108 | 0.99 ± 0.02 | 0.97 | 1.07 ± 0.04 | +0.09 | no significant difference |
| 2 sources | +2.4 ± 1.7 | 0.019 | 0.98 ± 0.03 | 0.96 | 1.07 ± 0.05 | +0.05 | **higher PDR, less energy per delivered packet** |
| 5 sources | +5.3 ± 1.0 | 0.000 | 1.14 ± 0.03 | 1.08 | 0.87 ± 0.03 | +0.27 | higher PDR, more energy |
| 10 sources | +11.2 ± 1.3 | 0.000 | 1.38 ± 0.02 | 1.21 | 0.67 ± 0.04 | +2.93 | higher PDR, more energy |
| 1 m/s | +3.9 ± 0.8 | 0.000 | 1.19 ± 0.02 | 1.15 | 0.87 ± 0.02 | +0.27 | higher PDR, more energy |
| 5 m/s | +7.9 ± 2.0 | 0.000 | 1.15 ± 0.03 | 1.05 | 0.86 ± 0.04 | +0.46 | higher PDR, more energy |

### LAQR + 3 retries + progress memory vs QLFR-97-SR (1 retry)

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | +5.6 ± 0.5 | 0.000 | 1.07 ± 0.01 | 1.01 | 0.93 ± 0.01 | +0.42 | higher PDR, more energy |
| Density 100–500, simultaneous | +5.8 ± 1.0 | 0.000 | 1.06 ± 0.01 | 1.01 | 0.93 ± 0.02 | +0.59 | higher PDR, more energy |
| 1 source | +2.2 ± 2.9 | 0.120 | 0.86 ± 0.02 | 0.84 | 1.26 ± 0.07 | +0.39 | same PDR, less energy |
| 2 sources | +2.2 ± 1.1 | 0.002 | 0.89 ± 0.03 | 0.87 | 1.24 ± 0.06 | +0.22 | **better on both** |
| 5 sources | +5.7 ± 1.3 | 0.000 | 1.08 ± 0.02 | 1.02 | 0.97 ± 0.04 | +0.28 | higher PDR, more energy |
| 10 sources | +11.0 ± 1.2 | 0.000 | 1.35 ± 0.03 | 1.19 | 0.71 ± 0.04 | +2.90 | higher PDR, more energy |
| 1 m/s | +3.7 ± 0.9 | 0.000 | 1.15 ± 0.03 | 1.11 | 0.95 ± 0.05 | +0.27 | higher PDR, more energy |
| 5 m/s | +4.7 ± 1.7 | 0.001 | 1.05 ± 0.02 | 1.00 | 0.99 ± 0.06 | +0.46 | higher PDR, more energy |

### LAQR + 3 retries + progress memory vs QLFR-97 + 3 retries + progress memory

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | +1.3 ± 0.5 | 0.001 | 1.04 ± 0.02 | 1.02 | 1.00 ± 0.03 | +0.19 | higher PDR, more energy |
| Density 100–500, simultaneous | +0.6 ± 0.4 | 0.034 | 1.03 ± 0.01 | 1.02 | 0.99 ± 0.02 | +0.20 | higher PDR, more energy |
| 1 source | +1.8 ± 2.6 | 0.293 | 0.97 ± 0.03 | 0.96 | 1.02 ± 0.04 | +0.42 | no significant difference |
| 2 sources | +1.8 ± 0.7 | 0.002 | 0.97 ± 0.03 | 0.96 | 1.03 ± 0.05 | +0.16 | **higher PDR, less energy per delivered packet** |
| 5 sources | +2.0 ± 0.4 | 0.000 | 1.05 ± 0.02 | 1.03 | 0.94 ± 0.03 | +0.14 | higher PDR, more energy |
| 10 sources | +0.2 ± 1.0 | 0.736 | 1.03 ± 0.01 | 1.03 | 0.99 ± 0.04 | +0.42 | no significant difference |
| 1 m/s | +2.9 ± 0.8 | 0.000 | 1.14 ± 0.05 | 1.11 | 0.87 ± 0.06 | +0.16 | higher PDR, more energy |
| 5 m/s | +1.1 ± 0.9 | 0.052 | 1.00 ± 0.02 | 0.99 | 1.02 ± 0.04 | +0.09 | higher PDR, same energy (not significant after Holm) |

### LAQR + 3 retries + progress memory vs QLFR as published

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | +19.0 ± 0.7 | 0.000 | 1.13 ± 0.02 | 0.95 | 0.72 ± 0.02 | +1.35 | **higher PDR, less energy per delivered packet** |
| Density 100–500, simultaneous | +25.9 ± 1.3 | 0.000 | 1.17 ± 0.02 | 0.91 | 0.67 ± 0.02 | +1.48 | **higher PDR, less energy per delivered packet** |
| 1 source | +7.2 ± 2.7 | 0.000 | 0.70 ± 0.02 | 0.65 | 1.37 ± 0.07 | +0.74 | **better on both** |
| 2 sources | +9.0 ± 1.4 | 0.000 | 0.81 ± 0.03 | 0.73 | 1.17 ± 0.05 | +0.68 | **better on both** |
| 5 sources | +14.9 ± 1.2 | 0.000 | 1.13 ± 0.03 | 0.96 | 0.80 ± 0.04 | +1.06 | **higher PDR, less energy per delivered packet** |
| 10 sources | +30.1 ± 1.6 | 0.000 | 1.64 ± 0.03 | 1.10 | 0.49 ± 0.03 | +4.62 | higher PDR, more energy |
| 1 m/s | +14.5 ± 1.1 | 0.000 | 1.13 ± 0.04 | 0.97 | 0.80 ± 0.03 | +0.63 | **higher PDR, less energy per delivered packet** |
| 5 m/s | +12.7 ± 1.7 | 0.000 | 1.10 ± 0.04 | 0.95 | 0.85 ± 0.06 | +1.55 | **higher PDR, less energy per delivered packet** |

### LAQR + 3 retries + progress memory vs QLAR (2025)

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | +52.5 ± 1.3 | 0.000 | 1.17 ± 0.02 | 0.54 | 0.82 ± 0.04 | -0.98 | **higher PDR, less energy per delivered packet** |
| Density 100–500, simultaneous | +52.2 ± 1.1 | 0.000 | 1.11 ± 0.02 | 0.52 | 0.88 ± 0.03 | -1.18 | **higher PDR, less energy per delivered packet** |
| 1 source | +36.2 ± 6.8 | 0.000 | 0.66 ± 0.02 | 0.41 | 1.47 ± 0.08 | -1.14 | **better on both** |
| 2 sources | +39.0 ± 2.6 | 0.000 | 0.78 ± 0.03 | 0.47 | 1.20 ± 0.07 | -1.27 | **better on both** |
| 5 sources | +48.5 ± 3.6 | 0.000 | 1.11 ± 0.04 | 0.56 | 0.84 ± 0.05 | -1.35 | **higher PDR, less energy per delivered packet** |
| 10 sources | +58.3 ± 1.4 | 0.000 | 1.38 ± 0.03 | 0.50 | 0.66 ± 0.04 | +1.29 | **higher PDR, less energy per delivered packet** |
| 1 m/s | +23.4 ± 2.5 | 0.000 | 0.93 ± 0.05 | 0.71 | 1.20 ± 0.13 | -1.53 | **better on both** |
| 5 m/s | +57.1 ± 1.8 | 0.000 | 1.17 ± 0.05 | 0.48 | 0.84 ± 0.06 | -0.74 | **higher PDR, less energy per delivered packet** |

### LAQR + 2 retries + progress memory vs LAQR-E (1 retry)

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | +4.5 ± 0.7 | 0.000 | 0.95 ± 0.01 | 0.90 | 1.10 ± 0.01 | -0.01 | **better on both** |
| Density 100–500, simultaneous | +5.1 ± 0.9 | 0.000 | 0.96 ± 0.01 | 0.91 | 1.07 ± 0.01 | +0.17 | **better on both** |
| 1 source | +1.0 ± 2.7 | 0.427 | 0.94 ± 0.02 | 0.93 | 1.13 ± 0.05 | +0.13 | same PDR, less energy |
| 2 sources | +1.5 ± 1.9 | 0.201 | 0.91 ± 0.02 | 0.90 | 1.20 ± 0.06 | +0.03 | same PDR, less energy |
| 5 sources | +3.8 ± 1.1 | 0.000 | 0.93 ± 0.02 | 0.89 | 1.17 ± 0.04 | -0.07 | **better on both** |
| 10 sources | +9.9 ± 1.2 | 0.000 | 1.12 ± 0.02 | 1.00 | 0.89 ± 0.03 | +0.69 | higher PDR, more energy |
| 1 m/s | +3.0 ± 1.1 | 0.000 | 0.98 ± 0.02 | 0.95 | 1.15 ± 0.04 | -0.02 | **better on both** |
| 5 m/s | +6.5 ± 2.3 | 0.000 | 0.94 ± 0.02 | 0.87 | 1.09 ± 0.04 | +0.09 | **better on both** |

### LAQR + 2 retries + progress memory vs QLFR-97-SR (1 retry)

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | +3.6 ± 0.6 | 0.000 | 0.88 ± 0.01 | 0.85 | 1.19 ± 0.03 | +0.01 | **better on both** |
| Density 100–500, simultaneous | +3.6 ± 0.9 | 0.000 | 0.89 ± 0.01 | 0.86 | 1.17 ± 0.03 | +0.21 | **better on both** |
| 1 source | +1.4 ± 2.0 | 0.243 | 0.82 ± 0.02 | 0.81 | 1.33 ± 0.05 | +0.43 | same PDR, less energy |
| 2 sources | +1.3 ± 1.7 | 0.243 | 0.82 ± 0.02 | 0.81 | 1.38 ± 0.08 | +0.19 | same PDR, less energy |
| 5 sources | +4.2 ± 1.5 | 0.001 | 0.88 ± 0.02 | 0.84 | 1.30 ± 0.07 | -0.06 | **better on both** |
| 10 sources | +9.7 ± 1.0 | 0.000 | 1.10 ± 0.02 | 0.98 | 0.94 ± 0.03 | +0.66 | **higher PDR, less energy per delivered packet** |
| 1 m/s | +2.8 ± 0.9 | 0.000 | 0.94 ± 0.03 | 0.92 | 1.25 ± 0.05 | -0.02 | **better on both** |
| 5 m/s | +3.3 ± 2.1 | 0.018 | 0.86 ± 0.02 | 0.83 | 1.26 ± 0.07 | +0.09 | **better on both** |

### LAQR + 2 retries + progress memory vs LAQR-ST (gating + 3 retries)

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | +0.1 ± 0.5 | 1.000 | 1.04 ± 0.01 | 1.03 | 1.08 ± 0.03 | -0.98 | no significant difference |
| Density 100–500, simultaneous | -0.3 ± 1.0 | 1.000 | 1.04 ± 0.01 | 1.04 | 1.06 ± 0.03 | -1.01 | no significant difference |
| 1 source | +2.0 ± 4.0 | 1.000 | 1.06 ± 0.02 | 1.04 | 0.99 ± 0.03 | -0.79 | no significant difference |
| 2 sources | +1.2 ± 2.5 | 1.000 | 1.08 ± 0.03 | 1.07 | 0.98 ± 0.04 | -0.79 | no significant difference |
| 5 sources | +0.8 ± 0.7 | 0.265 | 1.04 ± 0.03 | 1.04 | 1.06 ± 0.04 | -0.96 | higher PDR, more energy (not significant after Holm) |
| 10 sources | +0.5 ± 1.3 | 1.000 | 1.01 ± 0.01 | 1.00 | 1.07 ± 0.04 | -1.74 | no significant difference |
| 1 m/s | +0.2 ± 0.9 | 1.000 | 1.09 ± 0.04 | 1.09 | 1.05 ± 0.04 | -0.68 | no significant difference |
| 5 m/s | +2.8 ± 1.8 | 0.055 | 1.03 ± 0.02 | 1.00 | 1.04 ± 0.04 | -1.44 | higher PDR, more energy (not significant after Holm) |

## No fading, seeds 0–9

### All scenarios pooled

| Protocol | PDR | Energy (J) | J / delivered packet | First-node lifetime (s) | Forwarders / packet | Delay (s) |
|---|---|---|---|---|---|---|
| LAQR-ST2 (gating + 2 retries) | 0.936 | 3474 | 16.23 | 56652 | 21.2 | 2.72 |
| LAQR-ST (gating + 3 retries) | 0.946 | 3802 | 17.30 | 51772 | 23.3 | 2.94 |
| LAQR-E (1 retry) | 0.912 | 4540 | 21.34 | 45318 | – | 2.88 |
| LAQR + 2 retries + progress memory | 0.952 | 4354 | 19.52 | 49657 | 29.1 | 2.83 |
| LAQR + 3 retries + progress memory | 0.957 | 5237 | 23.04 | 41131 | 34.8 | 3.36 |
| LAQR + 3 retries, no gating | 0.960 | 5591 | 24.39 | 37212 | 46.5 | 3.59 |
| QLFR as published | 0.783 | 4309 | 24.24 | 51370 | – | 2.01 |
| QLFR-SR (1 retry) | 0.876 | 4212 | 21.17 | 45977 | – | 2.72 |
| QLFR-97-SR (1 retry) | 0.917 | 4838 | 23.17 | 39924 | 45.7 | 2.92 |
| QLFR-97 + gating + 3 retries | 0.943 | 4024 | 18.53 | 45514 | 27.4 | 2.94 |
| QLFR-97 + 3 retries + progress memory | 0.942 | 4976 | 22.77 | 41134 | 34.2 | 3.20 |
| QLFR-97 + 3 retries, no gating | 0.946 | 5484 | 25.23 | 33870 | 48.8 | 3.52 |
| QLAR (2025) | 0.507 | 3974 | 36.92 | 48979 | – | 3.99 |

### Per scenario

| Scenario | LAQR-ST2 (gating + 2 retries) | LAQR-ST (gating + 3 retries) | LAQR-E (1 retry) | LAQR + 2 retries + progress memory | LAQR + 3 retries + progress memory | LAQR + 3 retries, no gating | QLFR as published | QLFR-SR (1 retry) | QLFR-97-SR (1 retry) | QLFR-97 + gating + 3 retries | QLFR-97 + 3 retries + progress memory | QLFR-97 + 3 retries, no gating | QLAR (2025) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | 0.934 / 3537 | 0.944 / 3831 | 0.915 / 4819 | 0.947 / 4519 | 0.954 / 5505 | 0.961 / 5869 | 0.800 / 4663 | 0.880 / 4387 | 0.919 / 5163 | 0.941 / 4120 | 0.940 / 5175 | 0.949 / 5702 | 0.472 / 3874 |
| Density 100–500, simultaneous | 0.923 / 3695 | 0.940 / 4025 | 0.888 / 4780 | 0.938 / 4522 | 0.950 / 5449 | 0.954 / 5995 | 0.703 / 4294 | 0.864 / 4462 | 0.901 / 5044 | 0.938 / 4230 | 0.936 / 5202 | 0.942 / 5796 | 0.478 / 4073 |
| 1 source | 0.950 / 1536 | 0.934 / 1541 | 0.954 / 1651 | 0.966 / 1612 | 0.964 / 1646 | 0.968 / 1621 | 0.952 / 2314 | 0.896 / 1893 | 0.954 / 2122 | 0.948 / 1679 | 0.954 / 1903 | 0.956 / 2147 | 0.608 / 2613 |
| 2 sources | 0.960 / 1888 | 0.960 / 1895 | 0.961 / 2367 | 0.984 / 2151 | 0.983 / 2306 | 0.986 / 2297 | 0.894 / 2864 | 0.892 / 2386 | 0.965 / 2838 | 0.956 / 2134 | 0.964 / 2541 | 0.959 / 2963 | 0.590 / 2901 |
| 5 sources | 0.968 / 3412 | 0.977 / 3698 | 0.950 / 4753 | 0.986 / 4481 | 0.988 / 5588 | 0.988 / 5926 | 0.844 / 4617 | 0.902 / 4139 | 0.955 / 5071 | 0.966 / 3999 | 0.963 / 5119 | 0.969 / 5779 | 0.538 / 4043 |
| 10 sources | 0.892 / 6068 | 0.911 / 7431 | 0.812 / 6652 | 0.910 / 7467 | 0.882 / 8562 | 0.873 / 8812 | 0.615 / 5186 | 0.816 / 6687 | 0.816 / 6687 | 0.910 / 7297 | 0.885 / 8316 | 0.867 / 8646 | 0.361 / 5659 |
| 1 m/s | 0.988 / 3218 | 0.989 / 3364 | 0.972 / 4502 | 0.994 / 4436 | 0.994 / 5727 | 0.994 / 5834 | 0.860 / 4519 | 0.898 / 3480 | 0.963 / 4579 | 0.965 / 3472 | 0.965 / 4728 | 0.964 / 4784 | 0.823 / 4797 |
| 5 m/s | 0.936 / 3295 | 0.950 / 3616 | 0.930 / 4722 | 0.969 / 4315 | 0.973 / 5200 | 0.982 / 5651 | 0.853 / 4655 | 0.894 / 4566 | 0.929 / 5084 | 0.948 / 4054 | 0.956 / 5120 | 0.965 / 5940 | 0.444 / 3829 |

### Frontier

| Scenario | QLFR points covered by the LAQR frontier | LAQR points covered by the QLFR frontier | Largest LAQR margin at equal energy (points) |
|---|---|---|---|
| Density 100–500, spread-out | 6 of 6 comparable | 1 of 3 comparable | +14.7 |
| Density 100–500, simultaneous | 6 of 6 comparable | 1 of 3 comparable | +23.6 |
| 1 source | 0 of 0 comparable | 0 of 0 comparable | +nan |
| 2 sources | 1 of 1 comparable | 0 of 4 comparable | +2.6 |
| 5 sources | 6 of 6 comparable | 1 of 3 comparable | +14.2 |
| 10 sources | 4 of 5 comparable | 2 of 5 comparable | +7.6 |
| 1 m/s | 6 of 6 comparable | 0 of 2 comparable | +13.4 |
| 5 m/s | 5 of 5 comparable | 1 of 4 comparable | +11.6 |

### LAQR + 3 retries + progress memory vs LAQR + 3 retries, no gating

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | -0.6 ± 0.3 | 0.016 | 0.94 ± 0.01 | 0.94 | 1.14 ± 0.02 | -0.25 | **worse** (lower PDR) |
| Density 100–500, simultaneous | -0.4 ± 0.4 | 0.525 | 0.91 ± 0.01 | 0.91 | 1.16 ± 0.02 | -0.22 | same PDR, less energy |
| 1 source | -0.4 ± 1.1 | 1.000 | 1.01 ± 0.02 | 1.02 | 1.00 ± 0.03 | +0.02 | no significant difference |
| 2 sources | -0.3 ± 1.1 | 1.000 | 1.01 ± 0.06 | 1.01 | 1.10 ± 0.09 | +0.02 | no significant difference |
| 5 sources | -0.1 ± 0.5 | 1.000 | 0.94 ± 0.03 | 0.94 | 1.12 ± 0.04 | -0.29 | same PDR, less energy |
| 10 sources | +1.0 ± 1.6 | 1.000 | 0.97 ± 0.01 | 0.96 | 1.05 ± 0.03 | -0.75 | same PDR, less energy |
| 1 m/s | -0.0 ± 0.5 | 1.000 | 0.98 ± 0.03 | 0.98 | 1.09 ± 0.05 | -0.09 | no significant difference |
| 5 m/s | -0.9 ± 0.6 | 0.090 | 0.92 ± 0.02 | 0.93 | 1.18 ± 0.02 | -0.27 | **worse** (lower PDR) (not significant after Holm) |

### QLFR-97 + 3 retries + progress memory vs QLFR-97 + 3 retries, no gating

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | -0.8 ± 0.4 | 0.014 | 0.91 ± 0.03 | 0.91 | 1.20 ± 0.03 | -0.34 | **worse** (lower PDR) |
| Density 100–500, simultaneous | -0.6 ± 0.4 | 0.101 | 0.90 ± 0.02 | 0.90 | 1.19 ± 0.04 | -0.28 | **worse** (lower PDR) (not significant after Holm) |
| 1 source | -0.2 ± 0.8 | 1.000 | 0.89 ± 0.02 | 0.89 | 1.25 ± 0.06 | -0.05 | same PDR, less energy |
| 2 sources | +0.5 ± 0.6 | 0.287 | 0.86 ± 0.01 | 0.85 | 1.34 ± 0.06 | -0.14 | same PDR, less energy |
| 5 sources | -0.6 ± 0.6 | 0.228 | 0.89 ± 0.04 | 0.89 | 1.24 ± 0.09 | -0.42 | same PDR, less energy |
| 10 sources | +1.9 ± 1.5 | 0.101 | 0.96 ± 0.01 | 0.94 | 1.07 ± 0.04 | -0.79 | **better on both** |
| 1 m/s | +0.2 ± 0.6 | 1.000 | 1.00 ± 0.14 | 1.00 | 1.14 ± 0.20 | -0.12 | no significant difference |
| 5 m/s | -0.9 ± 0.4 | 0.009 | 0.86 ± 0.04 | 0.87 | 1.26 ± 0.06 | -0.49 | **worse** (lower PDR) |

### LAQR + 3 retries + progress memory vs LAQR-E (1 retry)

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | +4.0 ± 0.5 | 0.000 | 1.14 ± 0.01 | 1.10 | 0.87 ± 0.02 | +0.27 | higher PDR, more energy |
| Density 100–500, simultaneous | +6.2 ± 0.6 | 0.000 | 1.14 ± 0.01 | 1.07 | 0.84 ± 0.02 | +0.42 | higher PDR, more energy |
| 1 source | +1.0 ± 1.2 | 0.096 | 1.00 ± 0.01 | 0.99 | 1.05 ± 0.03 | +0.09 | no significant difference |
| 2 sources | +2.2 ± 1.1 | 0.002 | 0.97 ± 0.05 | 0.95 | 1.13 ± 0.07 | +0.02 | higher PDR, same energy |
| 5 sources | +3.8 ± 1.0 | 0.000 | 1.18 ± 0.04 | 1.13 | 0.85 ± 0.04 | +0.22 | higher PDR, more energy |
| 10 sources | +7.0 ± 1.3 | 0.000 | 1.29 ± 0.02 | 1.19 | 0.75 ± 0.03 | +3.31 | higher PDR, more energy |
| 1 m/s | +2.2 ± 1.0 | 0.002 | 1.27 ± 0.03 | 1.24 | 0.81 ± 0.02 | +0.37 | higher PDR, more energy |
| 5 m/s | +4.2 ± 1.2 | 0.000 | 1.10 ± 0.02 | 1.05 | 0.90 ± 0.03 | +0.19 | higher PDR, more energy |

### LAQR + 3 retries + progress memory vs QLFR-97-SR (1 retry)

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | +3.6 ± 0.6 | 0.000 | 1.07 ± 0.02 | 1.03 | 0.94 ± 0.02 | +0.16 | higher PDR, more energy |
| Density 100–500, simultaneous | +4.9 ± 0.8 | 0.000 | 1.08 ± 0.01 | 1.03 | 0.90 ± 0.02 | +0.39 | higher PDR, more energy |
| 1 source | +1.0 ± 2.5 | 0.381 | 0.78 ± 0.02 | 0.77 | 1.45 ± 0.09 | +0.23 | same PDR, less energy |
| 2 sources | +1.8 ± 1.5 | 0.053 | 0.81 ± 0.05 | 0.80 | 1.41 ± 0.11 | +0.09 | **better on both** |
| 5 sources | +3.3 ± 0.9 | 0.000 | 1.10 ± 0.05 | 1.07 | 0.94 ± 0.07 | +0.09 | higher PDR, more energy |
| 10 sources | +6.6 ± 1.1 | 0.000 | 1.28 ± 0.01 | 1.18 | 0.75 ± 0.02 | +3.43 | higher PDR, more energy |
| 1 m/s | +3.1 ± 0.8 | 0.000 | 1.26 ± 0.08 | 1.22 | 0.83 ± 0.06 | +0.31 | higher PDR, more energy |
| 5 m/s | +4.4 ± 1.4 | 0.000 | 1.02 ± 0.03 | 0.98 | 1.00 ± 0.04 | +0.11 | higher PDR, same energy |

### LAQR + 3 retries + progress memory vs QLFR-97 + 3 retries + progress memory

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | +1.4 ± 0.3 | 0.000 | 1.07 ± 0.04 | 1.04 | 0.95 ± 0.02 | +0.12 | higher PDR, more energy |
| Density 100–500, simultaneous | +1.4 ± 0.5 | 0.001 | 1.05 ± 0.03 | 1.03 | 0.97 ± 0.03 | +0.13 | higher PDR, more energy |
| 1 source | +1.0 ± 3.4 | 1.000 | 0.86 ± 0.02 | 0.86 | 1.16 ± 0.04 | +0.25 | same PDR, less energy |
| 2 sources | +1.9 ± 1.1 | 0.013 | 0.91 ± 0.04 | 0.89 | 1.13 ± 0.09 | +0.13 | **better on both** |
| 5 sources | +2.5 ± 0.9 | 0.001 | 1.09 ± 0.05 | 1.07 | 0.91 ± 0.06 | +0.16 | higher PDR, more energy |
| 10 sources | -0.3 ± 1.5 | 1.000 | 1.03 ± 0.02 | 1.03 | 0.99 ± 0.02 | +0.30 | no significant difference |
| 1 m/s | +2.9 ± 0.6 | 0.000 | 1.24 ± 0.15 | 1.20 | 0.81 ± 0.12 | +0.34 | higher PDR, more energy |
| 5 m/s | +1.6 ± 0.9 | 0.010 | 1.02 ± 0.03 | 1.00 | 1.00 ± 0.03 | +0.12 | higher PDR, same energy |

### LAQR + 3 retries + progress memory vs QLFR as published

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | +15.4 ± 0.9 | 0.000 | 1.18 ± 0.03 | 1.01 | 0.73 ± 0.02 | +1.09 | higher PDR, more energy |
| Density 100–500, simultaneous | +24.7 ± 1.4 | 0.000 | 1.27 ± 0.02 | 0.98 | 0.64 ± 0.02 | +1.39 | **higher PDR, less energy per delivered packet** |
| 1 source | +1.2 ± 3.5 | 0.460 | 0.72 ± 0.05 | 0.71 | 1.33 ± 0.12 | +0.51 | same PDR, less energy |
| 2 sources | +8.9 ± 1.3 | 0.000 | 0.81 ± 0.06 | 0.74 | 1.19 ± 0.15 | +0.51 | **better on both** |
| 5 sources | +14.4 ± 2.0 | 0.000 | 1.21 ± 0.05 | 1.03 | 0.76 ± 0.06 | +0.91 | higher PDR, more energy |
| 10 sources | +26.8 ± 1.6 | 0.000 | 1.65 ± 0.02 | 1.15 | 0.51 ± 0.02 | +5.48 | higher PDR, more energy |
| 1 m/s | +13.4 ± 1.7 | 0.000 | 1.27 ± 0.06 | 1.10 | 0.71 ± 0.05 | +0.55 | higher PDR, more energy |
| 5 m/s | +12.0 ± 1.9 | 0.000 | 1.12 ± 0.04 | 0.98 | 0.83 ± 0.05 | +1.20 | higher PDR, more energy |

### LAQR + 3 retries + progress memory vs QLAR (2025)

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | +48.2 ± 1.5 | 0.000 | 1.42 ± 0.04 | 0.69 | 0.69 ± 0.04 | -0.70 | **higher PDR, less energy per delivered packet** |
| Density 100–500, simultaneous | +47.2 ± 1.2 | 0.000 | 1.34 ± 0.03 | 0.66 | 0.75 ± 0.03 | -0.86 | **higher PDR, less energy per delivered packet** |
| 1 source | +35.6 ± 4.9 | 0.000 | 0.63 ± 0.02 | 0.40 | 1.49 ± 0.08 | -1.05 | **better on both** |
| 2 sources | +39.3 ± 2.6 | 0.000 | 0.80 ± 0.05 | 0.48 | 1.16 ± 0.07 | -1.15 | **better on both** |
| 5 sources | +44.9 ± 3.5 | 0.000 | 1.39 ± 0.07 | 0.75 | 0.73 ± 0.09 | -0.92 | **higher PDR, less energy per delivered packet** |
| 10 sources | +52.1 ± 2.9 | 0.000 | 1.51 ± 0.02 | 0.62 | 0.61 ± 0.04 | +2.44 | **higher PDR, less energy per delivered packet** |
| 1 m/s | +17.1 ± 2.2 | 0.000 | 1.20 ± 0.06 | 0.99 | 1.02 ± 0.11 | -1.34 | higher PDR, more energy |
| 5 m/s | +52.9 ± 2.7 | 0.000 | 1.36 ± 0.06 | 0.62 | 0.68 ± 0.05 | -0.35 | **higher PDR, less energy per delivered packet** |

### LAQR + 2 retries + progress memory vs LAQR-E (1 retry)

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | +3.3 ± 0.7 | 0.000 | 0.94 ± 0.01 | 0.90 | 1.11 ± 0.01 | -0.16 | **better on both** |
| Density 100–500, simultaneous | +5.0 ± 0.6 | 0.000 | 0.95 ± 0.01 | 0.90 | 1.07 ± 0.02 | -0.05 | **better on both** |
| 1 source | +1.2 ± 1.0 | 0.024 | 0.98 ± 0.02 | 0.96 | 1.06 ± 0.04 | +0.10 | **better on both** |
| 2 sources | +2.3 ± 1.5 | 0.017 | 0.91 ± 0.03 | 0.89 | 1.23 ± 0.07 | -0.05 | **better on both** |
| 5 sources | +3.6 ± 1.1 | 0.000 | 0.94 ± 0.02 | 0.91 | 1.13 ± 0.04 | -0.22 | **better on both** |
| 10 sources | +9.8 ± 1.0 | 0.000 | 1.12 ± 0.02 | 1.00 | 0.86 ± 0.02 | +0.76 | higher PDR, more energy |
| 1 m/s | +2.2 ± 0.9 | 0.002 | 0.99 ± 0.02 | 0.96 | 1.13 ± 0.03 | -0.17 | **higher PDR, less energy per delivered packet** |
| 5 m/s | +3.9 ± 1.4 | 0.001 | 0.91 ± 0.03 | 0.88 | 1.15 ± 0.06 | -0.21 | **better on both** |

### LAQR + 2 retries + progress memory vs QLFR-97-SR (1 retry)

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | +2.9 ± 0.8 | 0.000 | 0.88 ± 0.02 | 0.85 | 1.21 ± 0.03 | -0.27 | **better on both** |
| Density 100–500, simultaneous | +3.7 ± 0.6 | 0.000 | 0.90 ± 0.01 | 0.87 | 1.15 ± 0.02 | -0.08 | **better on both** |
| 1 source | +1.2 ± 2.6 | 0.329 | 0.76 ± 0.03 | 0.75 | 1.46 ± 0.11 | +0.24 | same PDR, less energy |
| 2 sources | +1.9 ± 1.0 | 0.004 | 0.76 ± 0.03 | 0.74 | 1.53 ± 0.09 | +0.02 | **better on both** |
| 5 sources | +3.1 ± 1.0 | 0.000 | 0.88 ± 0.03 | 0.86 | 1.24 ± 0.07 | -0.34 | **better on both** |
| 10 sources | +9.3 ± 1.3 | 0.000 | 1.12 ± 0.02 | 1.00 | 0.87 ± 0.04 | +0.88 | higher PDR, more energy |
| 1 m/s | +3.1 ± 0.9 | 0.000 | 0.97 ± 0.05 | 0.94 | 1.17 ± 0.10 | -0.22 | **higher PDR, less energy per delivered packet** |
| 5 m/s | +4.0 ± 1.4 | 0.000 | 0.85 ± 0.02 | 0.81 | 1.28 ± 0.05 | -0.29 | **better on both** |

### LAQR + 2 retries + progress memory vs LAQR-ST (gating + 3 retries)

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | +0.3 ± 0.5 | 0.631 | 1.18 ± 0.02 | 1.17 | 0.97 ± 0.03 | -0.00 | no significant difference |
| Density 100–500, simultaneous | -0.2 ± 0.9 | 1.000 | 1.12 ± 0.02 | 1.12 | 1.01 ± 0.03 | -0.16 | no significant difference |
| 1 source | +3.2 ± 3.2 | 0.232 | 1.05 ± 0.02 | 1.01 | 0.95 ± 0.04 | -0.04 | higher PDR, more energy (not significant after Holm) |
| 2 sources | +2.4 ± 1.6 | 0.054 | 1.14 ± 0.04 | 1.11 | 0.91 ± 0.04 | -0.14 | higher PDR, more energy (not significant after Holm) |
| 5 sources | +0.8 ± 0.8 | 0.232 | 1.21 ± 0.03 | 1.20 | 0.92 ± 0.04 | +0.08 | higher PDR, more energy (not significant after Holm) |
| 10 sources | -0.1 ± 1.5 | 1.000 | 1.01 ± 0.02 | 1.01 | 1.09 ± 0.05 | -1.00 | no significant difference |
| 1 m/s | +0.5 ± 0.4 | 0.232 | 1.32 ± 0.04 | 1.31 | 0.89 ± 0.04 | +0.26 | higher PDR, more energy (not significant after Holm) |
| 5 m/s | +1.9 ± 1.8 | 0.232 | 1.19 ± 0.03 | 1.17 | 0.90 ± 0.03 | -0.18 | higher PDR, more energy (not significant after Holm) |

