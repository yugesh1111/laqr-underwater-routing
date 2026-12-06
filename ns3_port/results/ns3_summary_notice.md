# Delivery notices: held-out evaluation (seeds 0-9)

Configuration frozen on development seeds 101-103 before these runs: the receiving surface sink broadcasts a delivery notice at +12 dB, with notice censoring. Paired by seed within each scenario; ΔPDR in points with its 95% t interval (n - 1 degrees of freedom; 9 with all 10 seeds); **bold** = the interval excludes zero. Energy and lifetime are paired ratios with their 95% t interval, bold when it excludes 1 (sensor energy; first sensor death).

## LAQR-E + notice vs LAQR-E, sea-measured fading (K = 9)

| Scenario | Seeds | PDR | ΔPDR (pts) | Energy ratio | Lifetime ratio | Δdelay (s) |
|---|---|---|---|---|---|---|
| density, desync | 3 | 0.912 | **+1.7 ± 1.4** | **0.77 ± 0.02** | **1.44 ± 0.08** | -0.40 |
| density, sync | 3 | 0.894 | +1.5 ± 3.5 | **0.79 ± 0.03** | **1.34 ± 0.01** | -0.26 |
| 1 sources | 3 | 0.960 | -2.7 ± 2.9 | **0.87 ± 0.04** | **1.24 ± 0.10** | +0.14 |
| 2 sources | 3 | 0.947 | -1.0 ± 2.5 | **0.79 ± 0.04** | **1.32 ± 0.17** | -0.10 |
| 5 sources | 3 | 0.953 | +1.6 ± 5.2 | **0.75 ± 0.05** | **1.50 ± 0.23** | -0.40 |
| 10 sources | 3 | 0.859 | **+5.3 ± 2.3** | **0.84 ± 0.08** | **1.29 ± 0.22** | -0.64 |
| 1 m/s | 3 | 0.977 | +2.5 ± 3.2 | **0.76 ± 0.08** | **1.53 ± 0.25** | -0.42 |
| 5 m/s | 3 | 0.907 | +0.3 ± 6.4 | **0.76 ± 0.03** | **1.38 ± 0.08** | -0.46 |

Delivery higher in 2, lower in 0; sensor energy lower in 8; lifetime longer in 8 of the scenarios shown.

## LAQR-E + memory + 2 retries + notice vs LAQR-E + memory + 2 retries, sea-measured fading (K = 9)

| Scenario | Seeds | PDR | ΔPDR (pts) | Energy ratio | Lifetime ratio | Δdelay (s) |
|---|---|---|---|---|---|---|
| density, desync | 2 | 0.939 | -0.6 ± 11.2 | **0.79 ± 0.11** | 1.34 ± 0.70 | -0.27 |
| density, sync | 2 | 0.937 | -0.3 ± 11.2 | **0.83 ± 0.01** | **1.29 ± 0.02** | -0.27 |
| 1 sources | 2 | 0.960 | +1.0 ± 12.7 | **0.91 ± 0.02** | 1.10 ± 0.53 | +0.37 |
| 2 sources | 2 | 0.990 | **+2.0 ± 0.0** | 0.84 ± 0.16 | 1.23 ± 0.76 | +0.12 |
| 5 sources | 2 | 0.962 | -0.2 ± 12.7 | **0.79 ± 0.05** | 1.34 ± 0.93 | -0.26 |
| 10 sources | 2 | 0.936 | +3.8 ± 20.3 | 0.79 ± 0.31 | 1.46 ± 0.57 | -1.09 |
| 1 m/s | 2 | 0.984 | +0.0 ± 5.1 | **0.80 ± 0.17** | 1.35 ± 0.48 | -0.43 |
| 5 m/s | 2 | 0.954 | +1.4 ± 17.8 | **0.81 ± 0.10** | 1.26 ± 1.75 | -0.35 |

Delivery higher in 1, lower in 0; sensor energy lower in 6; lifetime longer in 1 of the scenarios shown.

## LAQR-E + memory + 2 retries + notice vs LAQR-E, sea-measured fading (K = 9)

| Scenario | Seeds | PDR | ΔPDR (pts) | Energy ratio | Lifetime ratio | Δdelay (s) |
|---|---|---|---|---|---|---|
| density, desync | 2 | 0.939 | **+3.7 ± 2.5** | **0.75 ± 0.08** | **1.49 ± 0.28** | -0.28 |
| density, sync | 2 | 0.937 | **+5.2 ± 0.5** | **0.79 ± 0.03** | **1.40 ± 0.02** | -0.06 |
| 1 sources | 2 | 0.960 | **-2.0 ± 0.0** | 0.85 ± 0.33 | 1.29 ± 1.08 | +0.51 |
| 2 sources | 2 | 0.990 | +3.0 ± 12.7 | **0.78 ± 0.06** | 1.39 ± 0.88 | +0.07 |
| 5 sources | 2 | 0.962 | +2.0 ± 15.2 | **0.72 ± 0.20** | 1.58 ± 1.03 | -0.32 |
| 10 sources | 2 | 0.936 | **+13.4 ± 7.6** | **0.90 ± 0.10** | 1.29 ± 1.55 | -0.38 |
| 1 m/s | 2 | 0.984 | +2.8 ± 15.2 | **0.75 ± 0.09** | **1.64 ± 0.33** | -0.41 |
| 5 m/s | 2 | 0.954 | +4.4 ± 5.1 | **0.74 ± 0.02** | 1.46 ± 1.31 | -0.24 |

Delivery higher in 3, lower in 1; sensor energy lower in 7; lifetime longer in 3 of the scenarios shown.

## LAQR-E + notice vs QLFR (base paper), sea-measured fading (K = 9)

| Scenario | Seeds | PDR | ΔPDR (pts) | Energy ratio | Lifetime ratio | Δdelay (s) |
|---|---|---|---|---|---|---|
| density, desync | 3 | 0.912 | **+15.7 ± 5.6** | **0.77 ± 0.02** | **1.18 ± 0.07** | +0.58 |
| density, sync | 3 | 0.894 | **+22.6 ± 10.0** | **0.82 ± 0.07** | 1.01 ± 0.06 | +0.73 |
| 1 sources | 3 | 0.960 | +6.7 ± 10.3 | **0.61 ± 0.07** | **1.54 ± 0.27** | +0.79 |
| 2 sources | 3 | 0.947 | +4.7 ± 5.2 | **0.64 ± 0.08** | **1.53 ± 0.42** | +0.55 |
| 5 sources | 3 | 0.953 | **+12.7 ± 6.0** | **0.72 ± 0.08** | **1.41 ± 0.18** | +0.27 |
| 10 sources | 3 | 0.859 | **+24.9 ± 4.5** | 0.97 ± 0.05 | 0.94 ± 0.13 | +0.98 |
| 1 m/s | 3 | 0.977 | **+12.7 ± 5.5** | **0.71 ± 0.05** | **1.42 ± 0.23** | -0.08 |
| 5 m/s | 3 | 0.907 | +8.1 ± 12.9 | **0.71 ± 0.02** | **1.44 ± 0.35** | +0.57 |

Delivery higher in 5, lower in 0; sensor energy lower in 7; lifetime longer in 6 of the scenarios shown.

## LAQR-E + memory + 2 retries + notice vs LQ-T2OR (2026) + 1 retry, sea-measured fading (K = 9)

| Scenario | Seeds | PDR | ΔPDR (pts) | Energy ratio | Lifetime ratio | Δdelay (s) |
|---|---|---|---|---|---|---|
| density, desync | 2 | 0.939 | **+6.9 ± 1.5** | **0.35 ± 0.00** | **3.05 ± 0.67** | -4.24 |
| density, sync | 2 | 0.937 | +5.2 ± 8.6 | **0.36 ± 0.02** | **3.04 ± 0.81** | -4.11 |
| 1 sources | 2 | 0.960 | -4.0 ± 25.4 | **0.22 ± 0.08** | **4.62 ± 0.70** | +0.32 |
| 2 sources | 2 | 0.990 | -0.5 ± 6.4 | **0.22 ± 0.10** | 4.85 ± 6.06 | -0.82 |
| 5 sources | 2 | 0.962 | +8.2 ± 12.7 | **0.31 ± 0.02** | **3.58 ± 1.66** | -4.27 |
| 10 sources | 2 | 0.936 | **+22.6 ± 12.7** | **0.51 ± 0.11** | 2.03 ± 1.83 | -7.00 |
| 1 m/s | 2 | 0.984 | +9.6 ± 40.7 | **0.30 ± 0.10** | **3.76 ± 2.66** | -4.68 |
| 5 m/s | 2 | 0.954 | **+6.0 ± 0.0** | **0.31 ± 0.01** | 3.52 ± 3.86 | -4.37 |

Delivery higher in 3, lower in 0; sensor energy lower in 8; lifetime longer in 5 of the scenarios shown.

