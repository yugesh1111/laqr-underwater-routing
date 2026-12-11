# Delivery notices: held-out evaluation (seeds 0-9)

Configuration frozen on development seeds 101-103 before these runs: the receiving surface sink broadcasts a delivery notice at +12 dB, with notice censoring. Paired by seed within each scenario; ΔPDR in points with its 95% t interval (n - 1 degrees of freedom; 9 with all 10 seeds); **bold** = the interval excludes zero. Energy and lifetime are paired ratios with their 95% t interval, bold when it excludes 1 (sensor energy; first sensor death). Holm p: paired t-test on the per-seed ΔPDR, Holm-adjusted within each comparison over its 16 scenario-channel cases (8 scenarios × 2 channels).

## LAQR-E + notice vs LAQR-E, sea-measured fading (K = 9)

| Scenario | Seeds | PDR | ΔPDR (pts) | Holm p | Energy ratio | Lifetime ratio | Δdelay (s) |
|---|---|---|---|---|---|---|---|
| density, desync | 10 | 0.920 | **+2.2 ± 0.7** | 0.001 | **0.77 ± 0.01** | **1.42 ± 0.03** | -0.47 |
| density, sync | 10 | 0.898 | **+1.7 ± 1.0** | 0.029 | **0.80 ± 0.01** | **1.32 ± 0.03** | -0.25 |
| 1 sources | 10 | 0.954 | +0.2 ± 2.0 | 1.000 | **0.87 ± 0.02** | **1.21 ± 0.05** | +0.11 |
| 2 sources | 10 | 0.956 | -0.3 ± 1.7 | 1.000 | **0.79 ± 0.02** | **1.40 ± 0.07** | -0.08 |
| 5 sources | 10 | 0.954 | **+2.2 ± 1.2** | 0.022 | **0.74 ± 0.01** | **1.52 ± 0.04** | -0.53 |
| 10 sources | 10 | 0.865 | **+6.1 ± 1.1** | 0.000 | **0.83 ± 0.02** | **1.31 ± 0.04** | -0.68 |
| 1 m/s | 10 | 0.973 | **+1.9 ± 1.2** | 0.042 | **0.76 ± 0.01** | **1.50 ± 0.05** | -0.44 |
| 5 m/s | 10 | 0.922 | **+3.5 ± 2.1** | 0.031 | **0.76 ± 0.01** | **1.42 ± 0.05** | -0.49 |

Delivery higher in 6, lower in 0 (after Holm over the 16 cases: higher in 6, lower in 0); sensor energy lower in 8; lifetime longer in 8 of the scenarios shown.

## LAQR-E + memory + 2 retries + notice vs LAQR-E + memory + 2 retries, sea-measured fading (K = 9)

| Scenario | Seeds | PDR | ΔPDR (pts) | Holm p | Energy ratio | Lifetime ratio | Δdelay (s) |
|---|---|---|---|---|---|---|---|
| density, desync | 10 | 0.941 | -0.2 ± 0.7 | 1.000 | **0.79 ± 0.01** | **1.33 ± 0.03** | -0.29 |
| density, sync | 10 | 0.939 | +0.6 ± 0.8 | 1.000 | **0.82 ± 0.01** | **1.27 ± 0.03** | -0.25 |
| 1 sources | 10 | 0.956 | -0.6 ± 3.2 | 1.000 | **0.91 ± 0.02** | **1.10 ± 0.04** | +0.19 |
| 2 sources | 10 | 0.963 | -1.1 ± 1.6 | 1.000 | **0.84 ± 0.02** | **1.24 ± 0.07** | +0.19 |
| 5 sources | 10 | 0.972 | +0.1 ± 1.2 | 1.000 | **0.77 ± 0.01** | **1.39 ± 0.06** | -0.32 |
| 10 sources | 10 | 0.938 | **+3.5 ± 1.1** | 0.001 | **0.78 ± 0.02** | **1.42 ± 0.05** | -1.10 |
| 1 m/s | 10 | 0.986 | +0.2 ± 0.8 | 1.000 | **0.76 ± 0.02** | **1.37 ± 0.05** | -0.31 |
| 5 m/s | 10 | 0.955 | +0.3 ± 0.9 | 1.000 | **0.80 ± 0.01** | **1.35 ± 0.08** | -0.33 |

Delivery higher in 1, lower in 0 (after Holm over the 16 cases: higher in 1, lower in 0); sensor energy lower in 8; lifetime longer in 8 of the scenarios shown.

## LAQR-E + memory + 2 retries + notice vs LAQR-E, sea-measured fading (K = 9)

| Scenario | Seeds | PDR | ΔPDR (pts) | Holm p | Energy ratio | Lifetime ratio | Δdelay (s) |
|---|---|---|---|---|---|---|---|
| density, desync | 10 | 0.941 | **+4.3 ± 0.6** | 0.000 | **0.75 ± 0.01** | **1.46 ± 0.03** | -0.30 |
| density, sync | 10 | 0.939 | **+5.7 ± 0.7** | 0.000 | **0.78 ± 0.01** | **1.37 ± 0.04** | -0.08 |
| 1 sources | 10 | 0.956 | +0.4 ± 3.0 | 1.000 | **0.86 ± 0.02** | **1.24 ± 0.04** | +0.32 |
| 2 sources | 10 | 0.963 | +0.4 ± 2.1 | 1.000 | **0.76 ± 0.01** | **1.48 ± 0.08** | +0.22 |
| 5 sources | 10 | 0.972 | **+3.9 ± 1.3** | 0.001 | **0.72 ± 0.01** | **1.62 ± 0.06** | -0.39 |
| 10 sources | 10 | 0.938 | **+13.4 ± 0.9** | 0.000 | **0.88 ± 0.03** | **1.27 ± 0.06** | -0.41 |
| 1 m/s | 10 | 0.986 | **+3.2 ± 1.3** | 0.002 | **0.74 ± 0.01** | **1.58 ± 0.06** | -0.33 |
| 5 m/s | 10 | 0.955 | **+6.8 ± 1.6** | 0.000 | **0.75 ± 0.01** | **1.48 ± 0.06** | -0.24 |

Delivery higher in 6, lower in 0 (after Holm over the 16 cases: higher in 6, lower in 0); sensor energy lower in 8; lifetime longer in 8 of the scenarios shown.

## LAQR-E + notice vs QLFR (base paper), sea-measured fading (K = 9)

| Scenario | Seeds | PDR | ΔPDR (pts) | Holm p | Energy ratio | Lifetime ratio | Δdelay (s) |
|---|---|---|---|---|---|---|---|
| density, desync | 10 | 0.920 | **+14.7 ± 0.6** | 0.000 | **0.76 ± 0.01** | **1.20 ± 0.04** | +0.48 |
| density, sync | 10 | 0.898 | **+20.2 ± 1.6** | 0.000 | **0.81 ± 0.01** | 1.04 ± 0.04 | +0.68 |
| 1 sources | 10 | 0.954 | **+5.6 ± 2.2** | 0.001 | **0.61 ± 0.01** | **1.55 ± 0.08** | +0.76 |
| 2 sources | 10 | 0.956 | **+6.3 ± 1.6** | 0.000 | **0.65 ± 0.02** | **1.52 ± 0.11** | +0.55 |
| 5 sources | 10 | 0.954 | **+11.7 ± 1.5** | 0.000 | **0.73 ± 0.02** | **1.39 ± 0.08** | +0.26 |
| 10 sources | 10 | 0.865 | **+25.1 ± 1.5** | 0.000 | 0.99 ± 0.02 | 0.97 ± 0.05 | +1.00 |
| 1 m/s | 10 | 0.973 | **+12.4 ± 1.0** | 0.000 | **0.72 ± 0.01** | **1.38 ± 0.08** | -0.08 |
| 5 m/s | 10 | 0.922 | **+8.3 ± 2.5** | 0.000 | **0.73 ± 0.02** | **1.41 ± 0.09** | +0.60 |

Delivery higher in 8, lower in 0 (after Holm over the 16 cases: higher in 8, lower in 0); sensor energy lower in 7; lifetime longer in 6 of the scenarios shown.

## LAQR-E + memory + 2 retries + notice vs LQ-T2OR (2026) + 1 retry, sea-measured fading (K = 9)

| Scenario | Seeds | PDR | ΔPDR (pts) | Holm p | Energy ratio | Lifetime ratio | Δdelay (s) |
|---|---|---|---|---|---|---|---|
| density, desync | 10 | 0.941 | **+6.4 ± 1.0** | 0.000 | **0.35 ± 0.00** | **3.10 ± 0.07** | -4.10 |
| density, sync | 10 | 0.939 | **+6.2 ± 0.8** | 0.000 | **0.36 ± 0.00** | **3.03 ± 0.09** | -3.97 |
| 1 sources | 10 | 0.956 | **-4.0 ± 3.1** | 0.050 | **0.23 ± 0.01** | **4.48 ± 0.13** | +0.34 |
| 2 sources | 10 | 0.963 | **-2.8 ± 1.8** | 0.027 | **0.22 ± 0.01** | **4.82 ± 0.40** | -0.61 |
| 5 sources | 10 | 0.972 | **+9.0 ± 1.8** | 0.000 | **0.31 ± 0.01** | **3.56 ± 0.27** | -4.09 |
| 10 sources | 10 | 0.938 | **+24.2 ± 1.8** | 0.000 | **0.51 ± 0.02** | **2.02 ± 0.16** | -6.71 |
| 1 m/s | 10 | 0.986 | **+8.9 ± 1.4** | 0.000 | **0.30 ± 0.01** | **3.63 ± 0.22** | -4.35 |
| 5 m/s | 10 | 0.955 | **+6.4 ± 1.5** | 0.000 | **0.32 ± 0.01** | **3.55 ± 0.28** | -4.19 |

Delivery higher in 6, lower in 2 (after Holm over the 16 cases: higher in 6, lower in 1); sensor energy lower in 8; lifetime longer in 8 of the scenarios shown.

## LAQR-E + notice vs LAQR-E, no fading

| Scenario | Seeds | PDR | ΔPDR (pts) | Holm p | Energy ratio | Lifetime ratio | Δdelay (s) |
|---|---|---|---|---|---|---|---|
| density, desync | 10 | 0.941 | **+2.6 ± 0.5** | 0.000 | **0.74 ± 0.01** | **1.46 ± 0.03** | -0.67 |
| density, sync | 10 | 0.923 | **+3.5 ± 0.8** | 0.000 | **0.79 ± 0.01** | **1.30 ± 0.03** | -0.42 |
| 1 sources | 10 | 0.956 | +0.2 ± 2.5 | 1.000 | **0.93 ± 0.02** | **1.14 ± 0.04** | +0.03 |
| 2 sources | 10 | 0.968 | +0.7 ± 1.3 | 0.967 | **0.80 ± 0.02** | **1.41 ± 0.07** | -0.15 |
| 5 sources | 10 | 0.978 | **+2.9 ± 1.2** | 0.005 | **0.72 ± 0.01** | **1.57 ± 0.09** | -0.68 |
| 10 sources | 10 | 0.889 | **+7.6 ± 1.3** | 0.000 | **0.83 ± 0.01** | **1.34 ± 0.05** | -1.08 |
| 1 m/s | 10 | 0.988 | **+1.6 ± 1.1** | 0.052 | **0.70 ± 0.02** | **1.66 ± 0.06** | -0.68 |
| 5 m/s | 10 | 0.954 | **+2.4 ± 1.1** | 0.011 | **0.73 ± 0.01** | **1.52 ± 0.06** | -0.77 |

Delivery higher in 6, lower in 0 (after Holm over the 16 cases: higher in 5, lower in 0); sensor energy lower in 8; lifetime longer in 8 of the scenarios shown.

## LAQR-E + memory + 2 retries + notice vs LAQR-E + memory + 2 retries, no fading

| Scenario | Seeds | PDR | ΔPDR (pts) | Holm p | Energy ratio | Lifetime ratio | Δdelay (s) |
|---|---|---|---|---|---|---|---|
| density, desync | 10 | 0.954 | +0.6 ± 0.6 | 0.605 | **0.75 ± 0.01** | **1.41 ± 0.04** | -0.51 |
| density, sync | 10 | 0.946 | **+0.8 ± 0.8** | 0.531 | **0.79 ± 0.01** | **1.31 ± 0.02** | -0.37 |
| 1 sources | 10 | 0.958 | -0.8 ± 1.4 | 1.000 | **0.96 ± 0.02** | **1.08 ± 0.04** | +0.04 |
| 2 sources | 10 | 0.967 | **-1.7 ± 0.9** | 0.028 | **0.87 ± 0.02** | **1.20 ± 0.06** | -0.02 |
| 5 sources | 10 | 0.985 | -0.1 ± 0.9 | 1.000 | **0.73 ± 0.02** | **1.53 ± 0.06** | -0.50 |
| 10 sources | 10 | 0.957 | **+4.7 ± 1.1** | 0.000 | **0.79 ± 0.03** | **1.46 ± 0.06** | -1.63 |
| 1 m/s | 10 | 0.997 | +0.3 ± 0.5 | 1.000 | **0.67 ± 0.02** | **1.60 ± 0.05** | -0.61 |
| 5 m/s | 10 | 0.975 | +0.6 ± 1.0 | 1.000 | **0.76 ± 0.02** | **1.41 ± 0.05** | -0.56 |

Delivery higher in 2, lower in 1 (after Holm over the 16 cases: higher in 1, lower in 1); sensor energy lower in 8; lifetime longer in 8 of the scenarios shown.

## LAQR-E + memory + 2 retries + notice vs LAQR-E, no fading

| Scenario | Seeds | PDR | ΔPDR (pts) | Holm p | Energy ratio | Lifetime ratio | Δdelay (s) |
|---|---|---|---|---|---|---|---|
| density, desync | 10 | 0.954 | **+3.9 ± 0.7** | 0.000 | **0.70 ± 0.01** | **1.57 ± 0.05** | -0.67 |
| density, sync | 10 | 0.946 | **+5.8 ± 0.7** | 0.000 | **0.75 ± 0.01** | **1.40 ± 0.04** | -0.42 |
| 1 sources | 10 | 0.958 | +0.4 ± 0.9 | 1.000 | **0.93 ± 0.02** | **1.14 ± 0.04** | +0.13 |
| 2 sources | 10 | 0.967 | +0.6 ± 1.8 | 1.000 | **0.79 ± 0.02** | **1.46 ± 0.08** | -0.08 |
| 5 sources | 10 | 0.985 | **+3.5 ± 1.0** | 0.000 | **0.69 ± 0.01** | **1.73 ± 0.07** | -0.72 |
| 10 sources | 10 | 0.957 | **+14.5 ± 0.7** | 0.000 | **0.89 ± 0.03** | **1.26 ± 0.06** | -0.87 |
| 1 m/s | 10 | 0.997 | **+2.5 ± 1.0** | 0.002 | **0.66 ± 0.01** | **1.81 ± 0.07** | -0.78 |
| 5 m/s | 10 | 0.975 | **+4.5 ± 1.2** | 0.000 | **0.69 ± 0.02** | **1.62 ± 0.08** | -0.77 |

Delivery higher in 6, lower in 0 (after Holm over the 16 cases: higher in 6, lower in 0); sensor energy lower in 8; lifetime longer in 8 of the scenarios shown.

## LAQR-E + notice vs QLFR (base paper), no fading

| Scenario | Seeds | PDR | ΔPDR (pts) | Holm p | Energy ratio | Lifetime ratio | Δdelay (s) |
|---|---|---|---|---|---|---|---|
| density, desync | 10 | 0.941 | **+14.1 ± 0.9** | 0.000 | **0.76 ± 0.01** | **1.23 ± 0.03** | +0.15 |
| density, sync | 10 | 0.923 | **+22.0 ± 1.2** | 0.000 | **0.88 ± 0.01** | 0.99 ± 0.03 | +0.55 |
| 1 sources | 10 | 0.956 | +0.4 ± 2.8 | 0.751 | **0.67 ± 0.04** | **1.45 ± 0.12** | +0.46 |
| 2 sources | 10 | 0.968 | **+7.4 ± 1.2** | 0.000 | **0.66 ± 0.04** | **1.49 ± 0.18** | +0.34 |
| 5 sources | 10 | 0.978 | **+13.5 ± 1.7** | 0.000 | **0.75 ± 0.02** | **1.39 ± 0.08** | +0.00 |
| 10 sources | 10 | 0.889 | **+27.4 ± 1.7** | 0.000 | **1.07 ± 0.03** | **0.92 ± 0.05** | +1.08 |
| 1 m/s | 10 | 0.988 | **+12.8 ± 1.7** | 0.000 | **0.70 ± 0.03** | **1.47 ± 0.11** | -0.49 |
| 5 m/s | 10 | 0.954 | **+10.2 ± 2.3** | 0.000 | **0.74 ± 0.03** | **1.40 ± 0.11** | +0.24 |

Delivery higher in 7, lower in 0 (after Holm over the 16 cases: higher in 7, lower in 0); sensor energy lower in 7; lifetime longer in 6 of the scenarios shown.

## LAQR-E + memory + 2 retries + notice vs LQ-T2OR (2026) + 1 retry, no fading

| Scenario | Seeds | PDR | ΔPDR (pts) | Holm p | Energy ratio | Lifetime ratio | Δdelay (s) |
|---|---|---|---|---|---|---|---|
| density, desync | 10 | 0.954 | **+11.1 ± 1.1** | 0.000 | **0.39 ± 0.00** | **2.90 ± 0.11** | -5.40 |
| density, sync | 10 | 0.946 | **+11.0 ± 1.4** | 0.000 | **0.41 ± 0.00** | **2.71 ± 0.10** | -5.07 |
| 1 sources | 10 | 0.958 | **-4.0 ± 3.9** | 0.094 | **0.23 ± 0.01** | **4.70 ± 0.18** | -1.08 |
| 2 sources | 10 | 0.967 | -0.8 ± 1.2 | 0.168 | **0.23 ± 0.00** | **4.87 ± 0.28** | -2.15 |
| 5 sources | 10 | 0.985 | **+11.9 ± 1.2** | 0.000 | **0.35 ± 0.01** | **3.29 ± 0.20** | -5.55 |
| 10 sources | 10 | 0.957 | **+32.0 ± 1.3** | 0.000 | **0.61 ± 0.02** | **1.71 ± 0.16** | -7.34 |
| 1 m/s | 10 | 0.997 | **+14.2 ± 1.9** | 0.000 | **0.32 ± 0.01** | **3.43 ± 0.29** | -5.94 |
| 5 m/s | 10 | 0.975 | **+12.2 ± 2.0** | 0.000 | **0.35 ± 0.01** | **3.26 ± 0.14** | -5.72 |

Delivery higher in 6, lower in 1 (after Holm over the 16 cases: higher in 6, lower in 0); sensor energy lower in 8; lifetime longer in 8 of the scenarios shown.

