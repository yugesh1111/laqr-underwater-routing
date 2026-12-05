# 2026 baselines (LQ-T2OR, LQARP): held-out evaluation

Gating = audibility-gated forwarding with retry release (`--gate=3 --gateRelease=1`), with retry suppression (`--retxSuppress=1`). Progress memory (`--progressMemory=1`): a candidate ignores a copy of a packet it has already heard from a node shallower than the copy's sender. QLFR-97 = QLFR with delivery target 0.97 and sparse beacons. Designs frozen on development seeds 101–103 (`ns3_gate_dev.csv`, `ns3_st_dev*.csv`, `ns3_pm_dev.csv`).
Absolute table: PDR / network energy (J). Ratios are ours / baseline. Mean ± 95% CI over 10 seeds.

## Measured fading (Rician K = 9), seeds 0–9

### All scenarios pooled

| Protocol | PDR | Energy (J) | J / delivered packet | First-node lifetime (s) | Forwarders / packet | Delay (s) |
|---|---|---|---|---|---|---|
| LAQR-E (1 retry) | 0.899 | 4174 | 20.57 | 47078 | – | 3.23 |
| LAQR-ST (gating + 3 retries) | 0.941 | 3866 | 18.09 | 49708 | 20.6 | 4.35 |
| LAQR + 2 retries + progress memory | 0.945 | 4029 | 18.72 | 51834 | 23.4 | 3.33 |
| LAQR + 3 retries + progress memory | 0.963 | 4846 | 21.77 | 42178 | 28.0 | 3.78 |
| QLFR as published | 0.768 | 4227 | 24.65 | 52679 | – | 2.31 |
| QLFR-SR (1 retry) | 0.877 | 4144 | 21.07 | 46505 | – | 3.09 |
| LQ-T2OR (2026) | 0.713 | 5362 | 34.90 | 38779 | 54.2 | 3.15 |
| LQ-T2OR + 1 retry | 0.883 | 9355 | 51.57 | 19980 | 105.5 | 6.80 |
| LQARP (2026) | 0.154 | 2601 | 114.56 | 91437 | 4.3 | 0.79 |
| LQARP + 1 retry | 0.402 | 3056 | 35.45 | 72434 | 6.8 | 2.18 |
| QLAR (2025) | 0.472 | 4376 | 42.72 | 44693 | – | 4.75 |

### Per scenario

| Scenario | LAQR-E (1 retry) | LAQR-ST (gating + 3 retries) | LAQR + 2 retries + progress memory | LAQR + 3 retries + progress memory | QLFR as published | QLFR-SR (1 retry) | LQ-T2OR (2026) | LQ-T2OR + 1 retry | LQARP (2026) | LQARP + 1 retry | QLAR (2025) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | 0.898 / 4420 | 0.942 / 4027 | 0.944 / 4185 | 0.964 / 5084 | 0.773 / 4489 | 0.881 / 4351 | 0.706 / 5693 | 0.877 / 9344 | 0.174 / 2721 | 0.411 / 3166 | 0.439 / 4348 |
| Density 100–500, simultaneous | 0.882 / 4298 | 0.936 / 3957 | 0.933 / 4133 | 0.956 / 4941 | 0.697 / 4227 | 0.869 / 4331 | 0.648 / 5099 | 0.877 / 9321 | 0.048 / 2473 | 0.308 / 3021 | 0.433 / 4452 |
| 1 source | 0.952 / 1890 | 0.942 / 1686 | 0.962 / 1783 | 0.970 / 1869 | 0.898 / 2671 | 0.896 / 1968 | 1.000 / 4046 | 0.996 / 7134 | 0.388 / 2372 | 0.648 / 2454 | 0.608 / 2849 |
| 2 sources | 0.959 / 2576 | 0.962 / 2165 | 0.974 / 2343 | 0.983 / 2535 | 0.893 / 3141 | 0.893 / 2501 | 0.951 / 4761 | 0.991 / 8857 | 0.269 / 2449 | 0.598 / 2646 | 0.593 / 3250 |
| 5 sources | 0.933 / 4378 | 0.963 / 3886 | 0.971 / 4054 | 0.986 / 4991 | 0.837 / 4435 | 0.900 / 4300 | 0.721 / 5625 | 0.882 / 10000 | 0.199 / 2659 | 0.462 / 3109 | 0.501 / 4489 |
| 10 sources | 0.804 / 6009 | 0.898 / 6655 | 0.903 / 6715 | 0.916 / 8267 | 0.614 / 5049 | 0.806 / 6108 | 0.499 / 6101 | 0.696 / 10313 | 0.106 / 2866 | 0.260 / 3589 | 0.332 / 5989 |
| 1 m/s | 0.954 / 4057 | 0.982 / 3636 | 0.984 / 3954 | 0.993 / 4842 | 0.848 / 4277 | 0.898 / 3575 | 0.740 / 5646 | 0.897 / 9910 | 0.194 / 2629 | 0.430 / 3043 | 0.759 / 5215 |
| 5 m/s | 0.887 / 4285 | 0.924 / 3903 | 0.952 / 4020 | 0.966 / 4909 | 0.839 / 4486 | 0.894 / 4449 | 0.734 / 5664 | 0.891 / 10137 | 0.197 / 2670 | 0.441 / 3116 | 0.395 / 4215 |

### Frontier

| Scenario | QLFR points covered by the LAQR frontier | LAQR points covered by the QLFR frontier | Largest LAQR margin at equal energy (points) |
|---|---|---|---|
| Density 100–500, spread-out | 2 of 2 comparable | 0 of 4 comparable | +17.0 |
| Density 100–500, simultaneous | 2 of 2 comparable | 0 of 4 comparable | +23.9 |
| 1 source | 0 of 0 comparable | 0 of 0 comparable | +nan |
| 2 sources | 2 of 2 comparable | 0 of 2 comparable | +71.0 |
| 5 sources | 2 of 2 comparable | 0 of 4 comparable | +13.4 |
| 10 sources | 2 of 2 comparable | 0 of 4 comparable | +31.9 |
| 1 m/s | 1 of 1 comparable | 0 of 4 comparable | +13.6 |
| 5 m/s | 2 of 2 comparable | 0 of 4 comparable | +11.3 |

### LAQR + 2 retries + progress memory vs LQ-T2OR + 1 retry

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | +6.7 ± 0.8 | 0.000 | 0.45 ± 0.00 | 0.41 | 2.33 ± 0.07 | -3.81 | **better on both** |
| Density 100–500, simultaneous | +5.6 ± 0.9 | 0.000 | 0.44 ± 0.00 | 0.41 | 2.38 ± 0.05 | -3.73 | **better on both** |
| 1 source | -3.4 ± 1.9 | 0.006 | 0.25 ± 0.01 | 0.26 | 4.07 ± 0.16 | +0.15 | **worse** (lower PDR) |
| 2 sources | -1.7 ± 1.6 | 0.042 | 0.26 ± 0.01 | 0.27 | 3.90 ± 0.26 | -0.80 | **worse** (lower PDR) |
| 5 sources | +8.9 ± 1.7 | 0.000 | 0.41 ± 0.01 | 0.37 | 2.57 ± 0.23 | -3.77 | **better on both** |
| 10 sources | +20.7 ± 1.7 | 0.000 | 0.65 ± 0.01 | 0.50 | 1.42 ± 0.12 | -5.60 | **better on both** |
| 1 m/s | +8.7 ± 1.6 | 0.000 | 0.40 ± 0.01 | 0.36 | 2.65 ± 0.20 | -4.04 | **better on both** |
| 5 m/s | +6.1 ± 1.9 | 0.000 | 0.40 ± 0.01 | 0.37 | 2.62 ± 0.16 | -3.87 | **better on both** |

### LAQR + 2 retries + progress memory vs LQ-T2OR (2026)

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | +23.8 ± 1.1 | 0.000 | 0.74 ± 0.01 | 0.55 | 1.23 ± 0.02 | +0.06 | **better on both** |
| Density 100–500, simultaneous | +28.4 ± 1.7 | 0.000 | 0.81 ± 0.01 | 0.57 | 1.10 ± 0.03 | +0.17 | **better on both** |
| 1 source | -3.8 ± 1.8 | 0.002 | 0.44 ± 0.01 | 0.46 | 2.29 ± 0.12 | +0.17 | **worse** (lower PDR) |
| 2 sources | +2.3 ± 1.8 | 0.017 | 0.49 ± 0.02 | 0.48 | 2.14 ± 0.15 | -0.21 | **better on both** |
| 5 sources | +25.0 ± 2.9 | 0.000 | 0.72 ± 0.03 | 0.53 | 1.36 ± 0.10 | -0.06 | **better on both** |
| 10 sources | +40.4 ± 1.2 | 0.000 | 1.10 ± 0.03 | 0.61 | 0.86 ± 0.08 | +1.80 | **higher PDR, less energy per delivered packet** |
| 1 m/s | +24.4 ± 1.2 | 0.000 | 0.70 ± 0.02 | 0.53 | 1.43 ± 0.11 | -0.51 | **better on both** |
| 5 m/s | +21.8 ± 2.0 | 0.000 | 0.71 ± 0.02 | 0.55 | 1.44 ± 0.08 | +0.45 | **better on both** |

### LAQR + 2 retries + progress memory vs LQARP + 1 retry

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | +53.3 ± 1.5 | 0.000 | 1.32 ± 0.02 | 0.60 | 0.64 ± 0.01 | +1.19 | **higher PDR, less energy per delivered packet** |
| Density 100–500, simultaneous | +62.4 ± 1.3 | 0.000 | 1.37 ± 0.02 | 0.47 | 0.65 ± 0.02 | +1.03 | **higher PDR, less energy per delivered packet** |
| 1 source | +31.4 ± 10.0 | 0.000 | 0.73 ± 0.02 | 0.49 | 1.24 ± 0.06 | +0.67 | **better on both** |
| 2 sources | +37.6 ± 4.0 | 0.000 | 0.89 ± 0.02 | 0.54 | 1.00 ± 0.05 | +0.47 | **better on both** |
| 5 sources | +50.9 ± 2.5 | 0.000 | 1.30 ± 0.04 | 0.62 | 0.66 ± 0.04 | +1.05 | **higher PDR, less energy per delivered packet** |
| 10 sources | +64.3 ± 1.8 | 0.000 | 1.87 ± 0.04 | 0.54 | 0.48 ± 0.04 | +2.94 | **higher PDR, less energy per delivered packet** |
| 1 m/s | +55.4 ± 3.6 | 0.000 | 1.30 ± 0.04 | 0.57 | 0.66 ± 0.06 | +0.67 | **higher PDR, less energy per delivered packet** |
| 5 m/s | +51.1 ± 2.5 | 0.000 | 1.29 ± 0.03 | 0.60 | 0.71 ± 0.03 | +1.51 | **higher PDR, less energy per delivered packet** |

### LAQR + 2 retries + progress memory vs LQARP (2026)

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | +76.9 ± 1.0 | 0.000 | 1.54 ± 0.02 | 0.30 | 0.52 ± 0.01 | +2.43 | **higher PDR, less energy per delivered packet** |
| Density 100–500, simultaneous | +88.5 ± 0.9 | 0.000 | 1.67 ± 0.02 | 0.09 | 0.47 ± 0.01 | +2.84 | **higher PDR, less energy per delivered packet** |
| 1 source | +57.4 ± 9.0 | 0.000 | 0.75 ± 0.02 | 0.30 | 1.19 ± 0.07 | +1.28 | **better on both** |
| 2 sources | +70.5 ± 3.2 | 0.000 | 0.96 ± 0.03 | 0.26 | 0.90 ± 0.04 | +1.38 | **better on both** |
| 5 sources | +77.2 ± 1.9 | 0.000 | 1.52 ± 0.04 | 0.31 | 0.55 ± 0.03 | +2.29 | **higher PDR, less energy per delivered packet** |
| 10 sources | +79.7 ± 1.5 | 0.000 | 2.34 ± 0.04 | 0.27 | 0.37 ± 0.03 | +4.59 | **higher PDR, less energy per delivered packet** |
| 1 m/s | +79.0 ± 2.7 | 0.000 | 1.51 ± 0.05 | 0.30 | 0.54 ± 0.05 | +1.89 | **higher PDR, less energy per delivered packet** |
| 5 m/s | +75.5 ± 1.0 | 0.000 | 1.51 ± 0.03 | 0.31 | 0.58 ± 0.03 | +2.76 | **higher PDR, less energy per delivered packet** |

### LAQR-E (1 retry) vs LQ-T2OR + 1 retry

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | +2.1 ± 1.0 | 0.007 | 0.47 ± 0.00 | 0.45 | 2.12 ± 0.06 | -3.80 | **better on both** |
| Density 100–500, simultaneous | +0.5 ± 0.7 | 0.320 | 0.46 ± 0.00 | 0.45 | 2.22 ± 0.04 | -3.89 | same PDR, less energy |
| 1 source | -4.4 ± 2.7 | 0.019 | 0.27 ± 0.01 | 0.28 | 3.62 ± 0.16 | +0.02 | **worse** (lower PDR) |
| 2 sources | -3.2 ± 2.0 | 0.019 | 0.29 ± 0.01 | 0.30 | 3.27 ± 0.25 | -0.83 | **worse** (lower PDR) |
| 5 sources | +5.1 ± 1.7 | 0.000 | 0.44 ± 0.01 | 0.41 | 2.20 ± 0.17 | -3.70 | **better on both** |
| 10 sources | +10.8 ± 1.7 | 0.000 | 0.58 ± 0.01 | 0.50 | 1.60 ± 0.13 | -6.29 | **better on both** |
| 1 m/s | +5.7 ± 2.4 | 0.003 | 0.41 ± 0.01 | 0.39 | 2.30 ± 0.14 | -4.02 | **better on both** |
| 5 m/s | -0.4 ± 1.9 | 0.686 | 0.42 ± 0.01 | 0.42 | 2.40 ± 0.15 | -3.95 | same PDR, less energy |

### LAQR-E (1 retry) vs LQ-T2OR (2026)

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | +19.3 ± 0.9 | 0.000 | 0.78 ± 0.01 | 0.61 | 1.12 ± 0.02 | +0.07 | **better on both** |
| Density 100–500, simultaneous | +23.4 ± 1.1 | 0.000 | 0.84 ± 0.01 | 0.63 | 1.03 ± 0.03 | +0.01 | **better on both** |
| 1 source | -4.8 ± 2.8 | 0.007 | 0.47 ± 0.01 | 0.49 | 2.04 ± 0.09 | +0.04 | **worse** (lower PDR) |
| 2 sources | +0.8 ± 1.8 | 0.343 | 0.54 ± 0.02 | 0.54 | 1.79 ± 0.16 | -0.24 | same PDR, less energy |
| 5 sources | +21.2 ± 2.8 | 0.000 | 0.78 ± 0.02 | 0.60 | 1.16 ± 0.07 | +0.01 | **better on both** |
| 10 sources | +30.5 ± 1.4 | 0.000 | 0.99 ± 0.03 | 0.61 | 0.96 ± 0.08 | +1.11 | **higher PDR, less energy per delivered packet** |
| 1 m/s | +21.4 ± 1.3 | 0.000 | 0.72 ± 0.02 | 0.56 | 1.24 ± 0.09 | -0.48 | **better on both** |
| 5 m/s | +15.3 ± 1.7 | 0.000 | 0.76 ± 0.02 | 0.63 | 1.32 ± 0.07 | +0.36 | **better on both** |

### LAQR-E (1 retry) vs LQARP + 1 retry

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | +48.8 ± 1.7 | 0.000 | 1.40 ± 0.02 | 0.67 | 0.58 ± 0.01 | +1.20 | **higher PDR, less energy per delivered packet** |
| Density 100–500, simultaneous | +57.3 ± 0.9 | 0.000 | 1.42 ± 0.01 | 0.52 | 0.61 ± 0.02 | +0.87 | **higher PDR, less energy per delivered packet** |
| 1 source | +30.4 ± 10.4 | 0.000 | 0.77 ± 0.03 | 0.52 | 1.10 ± 0.06 | +0.54 | **better on both** |
| 2 sources | +36.1 ± 4.4 | 0.000 | 0.97 ± 0.03 | 0.61 | 0.84 ± 0.04 | +0.44 | **higher PDR, less energy per delivered packet** |
| 5 sources | +47.1 ± 2.7 | 0.000 | 1.41 ± 0.03 | 0.70 | 0.57 ± 0.03 | +1.12 | **higher PDR, less energy per delivered packet** |
| 10 sources | +54.4 ± 1.8 | 0.000 | 1.68 ± 0.04 | 0.54 | 0.54 ± 0.04 | +2.25 | **higher PDR, less energy per delivered packet** |
| 1 m/s | +52.4 ± 3.6 | 0.000 | 1.33 ± 0.04 | 0.60 | 0.57 ± 0.04 | +0.69 | **higher PDR, less energy per delivered packet** |
| 5 m/s | +44.6 ± 3.5 | 0.000 | 1.38 ± 0.02 | 0.68 | 0.65 ± 0.03 | +1.42 | **higher PDR, less energy per delivered packet** |

### LAQR-E (1 retry) vs LQARP (2026)

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | +72.4 ± 1.2 | 0.000 | 1.62 ± 0.02 | 0.33 | 0.47 ± 0.01 | +2.44 | **higher PDR, less energy per delivered packet** |
| Density 100–500, simultaneous | +83.4 ± 0.6 | 0.000 | 1.74 ± 0.01 | 0.10 | 0.44 ± 0.01 | +2.67 | **higher PDR, less energy per delivered packet** |
| 1 source | +56.4 ± 9.2 | 0.000 | 0.80 ± 0.03 | 0.32 | 1.06 ± 0.06 | +1.15 | **better on both** |
| 2 sources | +69.0 ± 2.8 | 0.000 | 1.05 ± 0.03 | 0.29 | 0.75 ± 0.05 | +1.36 | **higher PDR, less energy per delivered packet** |
| 5 sources | +73.4 ± 2.4 | 0.000 | 1.65 ± 0.03 | 0.35 | 0.47 ± 0.02 | +2.36 | **higher PDR, less energy per delivered packet** |
| 10 sources | +69.8 ± 1.3 | 0.000 | 2.10 ± 0.05 | 0.28 | 0.41 ± 0.03 | +3.89 | **higher PDR, less energy per delivered packet** |
| 1 m/s | +76.0 ± 2.5 | 0.000 | 1.54 ± 0.05 | 0.31 | 0.47 ± 0.04 | +1.91 | **higher PDR, less energy per delivered packet** |
| 5 m/s | +69.0 ± 2.6 | 0.000 | 1.60 ± 0.03 | 0.36 | 0.53 ± 0.02 | +2.67 | **higher PDR, less energy per delivered packet** |

## No fading, seeds 0–9

### All scenarios pooled

| Protocol | PDR | Energy (J) | J / delivered packet | First-node lifetime (s) | Forwarders / packet | Delay (s) |
|---|---|---|---|---|---|---|
| LAQR-E (1 retry) | 0.912 | 4540 | 21.34 | 45318 | – | 2.88 |
| LAQR-ST (gating + 3 retries) | 0.946 | 3802 | 17.30 | 51772 | 23.3 | 2.94 |
| LAQR + 2 retries + progress memory | 0.952 | 4354 | 19.52 | 49657 | 29.1 | 2.83 |
| LAQR + 3 retries + progress memory | 0.957 | 5237 | 23.04 | 41131 | 34.8 | 3.36 |
| QLFR as published | 0.783 | 4309 | 24.24 | 51370 | – | 2.01 |
| QLFR-SR (1 retry) | 0.876 | 4212 | 21.17 | 45977 | – | 2.72 |
| LQ-T2OR (2026) | 0.661 | 5005 | 35.01 | 40887 | 48.2 | 3.43 |
| LQ-T2OR + 1 retry | 0.849 | 8694 | 49.51 | 20973 | 93.8 | 7.36 |
| LQARP (2026) | 0.312 | 2630 | 60.78 | 89962 | 5.5 | 0.83 |
| LQARP + 1 retry | 0.545 | 3045 | 26.80 | 72466 | 8.0 | 1.82 |
| QLAR (2025) | 0.507 | 3974 | 36.92 | 48979 | – | 3.99 |

### Per scenario

| Scenario | LAQR-E (1 retry) | LAQR-ST (gating + 3 retries) | LAQR + 2 retries + progress memory | LAQR + 3 retries + progress memory | QLFR as published | QLFR-SR (1 retry) | LQ-T2OR (2026) | LQ-T2OR + 1 retry | LQARP (2026) | LQARP + 1 retry | QLAR (2025) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | 0.915 / 4819 | 0.944 / 3831 | 0.947 / 4519 | 0.954 / 5505 | 0.800 / 4663 | 0.880 / 4387 | 0.653 / 5287 | 0.843 / 8681 | 0.364 / 2791 | 0.580 / 3166 | 0.472 / 3874 |
| Density 100–500, simultaneous | 0.888 / 4780 | 0.940 / 4025 | 0.938 / 4522 | 0.950 / 5449 | 0.703 / 4294 | 0.864 / 4462 | 0.574 / 4756 | 0.837 / 8648 | 0.081 / 2420 | 0.414 / 2994 | 0.478 / 4073 |
| 1 source | 0.954 / 1651 | 0.934 / 1541 | 0.966 / 1612 | 0.964 / 1646 | 0.952 / 2314 | 0.896 / 1893 | 1.000 / 3782 | 0.998 / 6683 | 0.794 / 2381 | 0.796 / 2386 | 0.608 / 2613 |
| 2 sources | 0.961 / 2367 | 0.960 / 1895 | 0.984 / 2151 | 0.983 / 2306 | 0.894 / 2864 | 0.892 / 2386 | 0.916 / 4480 | 0.975 / 8142 | 0.618 / 2483 | 0.756 / 2574 | 0.590 / 2901 |
| 5 sources | 0.950 / 4753 | 0.977 / 3698 | 0.986 / 4481 | 0.988 / 5588 | 0.844 / 4617 | 0.902 / 4139 | 0.696 / 5344 | 0.866 / 9357 | 0.384 / 2743 | 0.635 / 3127 | 0.538 / 4043 |
| 10 sources | 0.812 / 6652 | 0.911 / 7431 | 0.910 / 7467 | 0.882 / 8562 | 0.615 / 5186 | 0.816 / 6687 | 0.449 / 5751 | 0.637 / 9653 | 0.203 / 2957 | 0.351 / 3654 | 0.361 / 5659 |
| 1 m/s | 0.972 / 4502 | 0.989 / 3364 | 0.994 / 4436 | 0.994 / 5727 | 0.860 / 4519 | 0.898 / 3480 | 0.681 / 5258 | 0.855 / 9184 | 0.364 / 2702 | 0.584 / 3058 | 0.823 / 4797 |
| 5 m/s | 0.930 / 4722 | 0.950 / 3616 | 0.969 / 4315 | 0.973 / 5200 | 0.853 / 4655 | 0.894 / 4566 | 0.688 / 5253 | 0.853 / 9436 | 0.407 / 2756 | 0.636 / 3118 | 0.444 / 3829 |

### Frontier

| Scenario | QLFR points covered by the LAQR frontier | LAQR points covered by the QLFR frontier | Largest LAQR margin at equal energy (points) |
|---|---|---|---|
| Density 100–500, spread-out | 3 of 3 comparable | 0 of 4 comparable | +29.4 |
| Density 100–500, simultaneous | 3 of 3 comparable | 0 of 4 comparable | +36.5 |
| 1 source | 0 of 0 comparable | 0 of 0 comparable | +nan |
| 2 sources | 0 of 0 comparable | 0 of 0 comparable | +nan |
| 5 sources | 3 of 3 comparable | 0 of 4 comparable | +29.0 |
| 10 sources | 1 of 1 comparable | 0 of 4 comparable | +0.0 |
| 1 m/s | 3 of 3 comparable | 0 of 4 comparable | +31.3 |
| 5 m/s | 2 of 2 comparable | 0 of 4 comparable | +11.6 |

### LAQR + 2 retries + progress memory vs LQ-T2OR + 1 retry

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | +10.5 ± 1.4 | 0.000 | 0.52 ± 0.01 | 0.45 | 2.05 ± 0.06 | -4.89 | **better on both** |
| Density 100–500, simultaneous | +10.1 ± 1.2 | 0.000 | 0.52 ± 0.01 | 0.45 | 2.07 ± 0.06 | -4.71 | **better on both** |
| 1 source | -3.2 ± 3.2 | 0.106 | 0.24 ± 0.01 | 0.25 | 4.37 ± 0.20 | -1.11 | same PDR, less energy |
| 2 sources | +0.9 ± 1.4 | 0.171 | 0.26 ± 0.01 | 0.26 | 4.08 ± 0.24 | -2.13 | same PDR, less energy |
| 5 sources | +12.0 ± 1.1 | 0.000 | 0.48 ± 0.01 | 0.42 | 2.15 ± 0.13 | -5.05 | **better on both** |
| 10 sources | +27.3 ± 1.0 | 0.000 | 0.77 ± 0.01 | 0.54 | 1.17 ± 0.09 | -5.71 | **better on both** |
| 1 m/s | +13.9 ± 2.1 | 0.000 | 0.48 ± 0.02 | 0.42 | 2.15 ± 0.19 | -5.33 | **better on both** |
| 5 m/s | +11.6 ± 1.8 | 0.000 | 0.46 ± 0.01 | 0.40 | 2.31 ± 0.11 | -5.15 | **better on both** |

### LAQR + 2 retries + progress memory vs LQ-T2OR (2026)

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | +29.4 ± 1.2 | 0.000 | 0.85 ± 0.02 | 0.59 | 1.10 ± 0.04 | -0.77 | **better on both** |
| Density 100–500, simultaneous | +36.4 ± 1.2 | 0.000 | 0.95 ± 0.02 | 0.59 | 0.97 ± 0.03 | -0.48 | **better on both** |
| 1 source | -3.4 ± 3.2 | 0.038 | 0.43 ± 0.02 | 0.44 | 2.40 ± 0.15 | -0.99 | **worse** (lower PDR) |
| 2 sources | +6.8 ± 1.5 | 0.000 | 0.48 ± 0.02 | 0.45 | 2.15 ± 0.14 | -1.38 | **better on both** |
| 5 sources | +29.0 ± 2.3 | 0.000 | 0.84 ± 0.02 | 0.59 | 1.16 ± 0.08 | -0.88 | **better on both** |
| 10 sources | +46.1 ± 1.3 | 0.000 | 1.30 ± 0.02 | 0.64 | 0.67 ± 0.04 | +1.81 | **higher PDR, less energy per delivered packet** |
| 1 m/s | +31.3 ± 1.3 | 0.000 | 0.84 ± 0.05 | 0.58 | 1.18 ± 0.11 | -1.42 | **better on both** |
| 5 m/s | +28.1 ± 1.6 | 0.000 | 0.82 ± 0.03 | 0.58 | 1.18 ± 0.06 | -0.52 | **better on both** |

### LAQR + 2 retries + progress memory vs LQARP + 1 retry

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | +36.8 ± 2.5 | 0.000 | 1.43 ± 0.03 | 0.87 | 0.61 ± 0.01 | +1.01 | **higher PDR, less energy per delivered packet** |
| Density 100–500, simultaneous | +52.4 ± 1.5 | 0.000 | 1.51 ± 0.03 | 0.67 | 0.59 ± 0.01 | +0.84 | **higher PDR, less energy per delivered packet** |
| 1 source | +17.0 ± 10.8 | 0.006 | 0.68 ± 0.02 | 0.56 | 1.35 ± 0.09 | +0.39 | **better on both** |
| 2 sources | +22.8 ± 6.0 | 0.000 | 0.84 ± 0.02 | 0.64 | 1.06 ± 0.05 | +0.30 | **better on both** |
| 5 sources | +35.0 ± 5.9 | 0.000 | 1.43 ± 0.04 | 0.92 | 0.60 ± 0.03 | +0.89 | higher PDR, more energy |
| 10 sources | +55.9 ± 2.2 | 0.000 | 2.04 ± 0.04 | 0.79 | 0.42 ± 0.03 | +3.54 | **higher PDR, less energy per delivered packet** |
| 1 m/s | +41.0 ± 6.2 | 0.000 | 1.45 ± 0.07 | 0.86 | 0.57 ± 0.06 | +0.43 | **higher PDR, less energy per delivered packet** |
| 5 m/s | +33.3 ± 4.3 | 0.000 | 1.38 ± 0.04 | 0.91 | 0.63 ± 0.03 | +1.25 | **higher PDR, less energy per delivered packet** |

### LAQR + 2 retries + progress memory vs LQARP (2026)

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | +58.3 ± 1.5 | 0.000 | 1.62 ± 0.04 | 0.62 | 0.50 ± 0.01 | +1.82 | **higher PDR, less energy per delivered packet** |
| Density 100–500, simultaneous | +85.7 ± 1.0 | 0.000 | 1.87 ± 0.03 | 0.16 | 0.43 ± 0.01 | +2.40 | **higher PDR, less energy per delivered packet** |
| 1 source | +17.2 ± 9.6 | 0.003 | 0.68 ± 0.02 | 0.55 | 1.34 ± 0.09 | +0.40 | **better on both** |
| 2 sources | +36.6 ± 6.7 | 0.000 | 0.87 ± 0.02 | 0.54 | 1.01 ± 0.04 | +0.54 | **better on both** |
| 5 sources | +60.2 ± 2.5 | 0.000 | 1.63 ± 0.05 | 0.64 | 0.49 ± 0.02 | +1.71 | **higher PDR, less energy per delivered packet** |
| 10 sources | +70.7 ± 1.6 | 0.000 | 2.53 ± 0.05 | 0.56 | 0.31 ± 0.02 | +4.88 | **higher PDR, less energy per delivered packet** |
| 1 m/s | +63.0 ± 3.0 | 0.000 | 1.64 ± 0.09 | 0.60 | 0.48 ± 0.05 | +1.17 | **higher PDR, less energy per delivered packet** |
| 5 m/s | +56.2 ± 2.8 | 0.000 | 1.57 ± 0.04 | 0.66 | 0.54 ± 0.02 | +2.07 | **higher PDR, less energy per delivered packet** |

### LAQR-E (1 retry) vs LQ-T2OR + 1 retry

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | +7.2 ± 1.1 | 0.000 | 0.56 ± 0.01 | 0.50 | 1.85 ± 0.05 | -4.73 | **better on both** |
| Density 100–500, simultaneous | +5.2 ± 1.4 | 0.000 | 0.55 ± 0.01 | 0.50 | 1.94 ± 0.05 | -4.66 | **better on both** |
| 1 source | -4.4 ± 3.4 | 0.035 | 0.25 ± 0.01 | 0.26 | 4.14 ± 0.20 | -1.21 | **worse** (lower PDR) |
| 2 sources | -1.4 ± 1.7 | 0.100 | 0.29 ± 0.01 | 0.30 | 3.35 ± 0.29 | -2.08 | same PDR, less energy |
| 5 sources | +8.4 ± 1.1 | 0.000 | 0.51 ± 0.01 | 0.46 | 1.91 ± 0.13 | -4.83 | **better on both** |
| 10 sources | +17.5 ± 1.4 | 0.000 | 0.69 ± 0.01 | 0.54 | 1.36 ± 0.09 | -6.47 | **better on both** |
| 1 m/s | +11.7 ± 2.1 | 0.000 | 0.49 ± 0.02 | 0.43 | 1.90 ± 0.15 | -5.16 | **better on both** |
| 5 m/s | +7.7 ± 1.8 | 0.000 | 0.50 ± 0.01 | 0.46 | 2.02 ± 0.09 | -4.94 | **better on both** |

### LAQR-E (1 retry) vs LQ-T2OR (2026)

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | +26.1 ± 0.9 | 0.000 | 0.91 ± 0.01 | 0.65 | 0.99 ± 0.03 | -0.61 | **better on both** |
| Density 100–500, simultaneous | +31.4 ± 1.3 | 0.000 | 1.01 ± 0.02 | 0.65 | 0.91 ± 0.03 | -0.44 | **higher PDR, less energy per delivered packet** |
| 1 source | -4.6 ± 3.4 | 0.014 | 0.44 ± 0.02 | 0.46 | 2.27 ± 0.13 | -1.09 | **worse** (lower PDR) |
| 2 sources | +4.5 ± 2.7 | 0.008 | 0.53 ± 0.02 | 0.50 | 1.77 ± 0.17 | -1.32 | **better on both** |
| 5 sources | +25.4 ± 1.8 | 0.000 | 0.89 ± 0.01 | 0.65 | 1.03 ± 0.06 | -0.66 | **better on both** |
| 10 sources | +36.3 ± 1.7 | 0.000 | 1.16 ± 0.02 | 0.64 | 0.78 ± 0.05 | +1.06 | **higher PDR, less energy per delivered packet** |
| 1 m/s | +29.1 ± 1.5 | 0.000 | 0.86 ± 0.04 | 0.60 | 1.04 ± 0.09 | -1.26 | **better on both** |
| 5 m/s | +24.2 ± 1.5 | 0.000 | 0.90 ± 0.02 | 0.66 | 1.04 ± 0.07 | -0.30 | **better on both** |

### LAQR-E (1 retry) vs LQARP + 1 retry

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | +33.5 ± 2.5 | 0.000 | 1.52 ± 0.03 | 0.96 | 0.55 ± 0.01 | +1.17 | higher PDR, more energy |
| Density 100–500, simultaneous | +47.4 ± 1.6 | 0.000 | 1.60 ± 0.03 | 0.74 | 0.56 ± 0.02 | +0.89 | **higher PDR, less energy per delivered packet** |
| 1 source | +15.8 ± 10.7 | 0.009 | 0.69 ± 0.02 | 0.58 | 1.28 ± 0.06 | +0.30 | **better on both** |
| 2 sources | +20.5 ± 6.1 | 0.000 | 0.92 ± 0.04 | 0.72 | 0.87 ± 0.07 | +0.35 | **better on both** |
| 5 sources | +31.4 ± 6.2 | 0.000 | 1.52 ± 0.02 | 1.02 | 0.53 ± 0.03 | +1.11 | higher PDR, more energy |
| 10 sources | +46.2 ± 2.1 | 0.000 | 1.82 ± 0.04 | 0.78 | 0.48 ± 0.03 | +2.78 | **higher PDR, less energy per delivered packet** |
| 1 m/s | +38.8 ± 6.5 | 0.000 | 1.47 ± 0.06 | 0.89 | 0.50 ± 0.05 | +0.60 | higher PDR, more energy |
| 5 m/s | +29.4 ± 4.0 | 0.000 | 1.51 ± 0.04 | 1.04 | 0.56 ± 0.03 | +1.46 | higher PDR, more energy |

### LAQR-E (1 retry) vs LQARP (2026)

| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |
|---|---|---|---|---|---|---|---|
| Density 100–500, spread-out | +55.0 ± 1.4 | 0.000 | 1.73 ± 0.03 | 0.68 | 0.45 ± 0.01 | +1.98 | **higher PDR, less energy per delivered packet** |
| Density 100–500, simultaneous | +80.7 ± 0.8 | 0.000 | 1.98 ± 0.04 | 0.18 | 0.40 ± 0.01 | +2.44 | **higher PDR, less energy per delivered packet** |
| 1 source | +16.0 ± 9.4 | 0.004 | 0.69 ± 0.02 | 0.58 | 1.26 ± 0.06 | +0.30 | **better on both** |
| 2 sources | +34.3 ± 7.1 | 0.000 | 0.95 ± 0.04 | 0.61 | 0.83 ± 0.07 | +0.60 | **better on both** |
| 5 sources | +56.6 ± 2.7 | 0.000 | 1.73 ± 0.03 | 0.70 | 0.44 ± 0.02 | +1.92 | **higher PDR, less energy per delivered packet** |
| 10 sources | +60.9 ± 1.4 | 0.000 | 2.25 ± 0.04 | 0.56 | 0.36 ± 0.03 | +4.12 | **higher PDR, less energy per delivered packet** |
| 1 m/s | +60.8 ± 3.3 | 0.000 | 1.67 ± 0.07 | 0.63 | 0.42 ± 0.04 | +1.34 | **higher PDR, less energy per delivered packet** |
| 5 m/s | +52.3 ± 2.6 | 0.000 | 1.71 ± 0.04 | 0.75 | 0.47 ± 0.02 | +2.28 | **higher PDR, less energy per delivered packet** |

