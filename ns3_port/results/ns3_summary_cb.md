# LAQR-CB: bias-corrected estimator (ns-3, ALOHA, evaluation seeds 0–9)

LAQR-CB divides the rank-attributed estimate by the measured overhearing rate (`--ackMode=4`). Settings were fixed on development seeds 101–103 before these runs: LAQR-CB uses ρ = 0.999, LAQR-CB-HR ρ = 0.9999. QLFR and LAQR-CA rows come from the earlier evaluations (same seeds, settings and topologies). Mean ± 95% CI over seeds; paired columns: ΔPDR | ΔDelay (s) | energy ratio | lifetime ratio | seeds.

## Density 100–500 nodes, spread-out traffic

| Protocol | PDR | Delay (s) | Lifetime (s) | Energy (J) | Tx/packet |
|---|---|---|---|---|---|
| QLFR | 0.800 ± 0.008 | 2.00 | 46,045 | 4,663 ± 39 | 37.5 |
| LAQR-CA | 0.793 ± 0.008 | 1.98 | 46,078 | 4,607 ± 34 | 36.4 |
| LAQR-CB (ρ = 0.999) | 0.766 ± 0.011 | 1.84 | 49,310 | 4,398 ± 41 | 32.4 |
| LAQR-CB-HR (ρ = 0.9999) | 0.776 ± 0.010 | 1.90 | 48,496 | 4,504 ± 50 | 34.1 |

| Paired comparison | ΔPDR | ΔDelay (s) | Energy ratio | Lifetime ratio | Seeds |
|---|---|---|---|---|---|
| LAQR-CB (ρ = 0.999) vs QLFR | -0.034 ± 0.012 | -0.15 | 0.94 ± 0.01 | 1.07 | 10 |
| LAQR-CB-HR (ρ = 0.9999) vs QLFR | -0.025 ± 0.009 | -0.10 | 0.96 ± 0.01 | 1.05 | 10 |
| LAQR-CB (ρ = 0.999) vs LAQR-CA | -0.027 ± 0.011 | -0.13 | 0.95 ± 0.00 | 1.07 | 10 |
| LAQR-CB-HR (ρ = 0.9999) vs LAQR-CA | -0.018 ± 0.007 | -0.08 | 0.97 ± 0.00 | 1.05 | 10 |

## Density 100–500 nodes, simultaneous traffic

| Protocol | PDR | Delay (s) | Lifetime (s) | Energy (J) | Tx/packet |
|---|---|---|---|---|---|
| QLFR | 0.703 ± 0.010 | 2.30 | 53,760 | 4,294 ± 42 | 33.2 |
| LAQR-CA | 0.703 ± 0.012 | 2.30 | 54,365 | 4,236 ± 35 | 32.1 |
| LAQR-CB (ρ = 0.999) | 0.662 ± 0.011 | 2.18 | 57,325 | 4,060 ± 36 | 28.9 |
| LAQR-CB-HR (ρ = 0.9999) | 0.682 ± 0.011 | 2.21 | 56,002 | 4,161 ± 37 | 30.5 |

| Paired comparison | ΔPDR | ΔDelay (s) | Energy ratio | Lifetime ratio | Seeds |
|---|---|---|---|---|---|
| LAQR-CB (ρ = 0.999) vs QLFR | -0.041 ± 0.011 | -0.12 | 0.95 ± 0.01 | 1.07 | 10 |
| LAQR-CB-HR (ρ = 0.9999) vs QLFR | -0.021 ± 0.009 | -0.09 | 0.97 ± 0.01 | 1.04 | 10 |
| LAQR-CB (ρ = 0.999) vs LAQR-CA | -0.041 ± 0.007 | -0.12 | 0.96 ± 0.01 | 1.05 | 10 |
| LAQR-CB-HR (ρ = 0.9999) vs LAQR-CA | -0.022 ± 0.007 | -0.08 | 0.98 ± 0.01 | 1.03 | 10 |

## Estimator accuracy against ns-3 ground truth (LAQR-CB runs, ρ = 0.999 and 0.9999 pooled)

Reception probability of the candidates on the recorded samples: ground truth, the raw rank-attributed estimate (as in LAQR-CA) and the bias-corrected estimate (LAQR-CB); bias in brackets.

| Traffic | Nodes | Samples | True | Raw (bias) | Corrected (bias) |
|---|---|---|---|---|---|
| desync | 100 | 129,581 | 0.561 | 0.339 (-0.222) | 0.657 (+0.095) |
| desync | 200 | 364,439 | 0.436 | 0.244 (-0.193) | 0.499 (+0.063) |
| desync | 300 | 542,033 | 0.395 | 0.215 (-0.180) | 0.442 (+0.047) |
| desync | 400 | 636,665 | 0.384 | 0.208 (-0.176) | 0.424 (+0.040) |
| desync | 500 | 694,519 | 0.385 | 0.212 (-0.173) | 0.430 (+0.045) |
| sync | 100 | 117,702 | 0.495 | 0.271 (-0.224) | 0.546 (+0.051) |
| sync | 200 | 351,489 | 0.398 | 0.204 (-0.195) | 0.425 (+0.027) |
| sync | 300 | 528,141 | 0.365 | 0.183 (-0.182) | 0.382 (+0.017) |
| sync | 400 | 630,650 | 0.359 | 0.182 (-0.177) | 0.375 (+0.016) |
| sync | 500 | 691,608 | 0.357 | 0.185 (-0.172) | 0.377 (+0.020) |

## Offered load (300 nodes, spread-out traffic)

### 1 source(s)

| Protocol | PDR | Delay (s) | Lifetime (s) | Energy (J) | Tx/packet |
|---|---|---|---|---|---|
| QLFR | 0.952 ± 0.029 | 0.74 | 94,051 | 2,314 ± 154 | 16.2 |
| LAQR v1 | 0.922 ± 0.080 | 0.72 | 96,145 | 2,262 ± 31 | 12.5 |
| LAQR-CA | 0.980 ± 0.036 | 0.79 | 73,148 | 2,715 ± 60 | 41.9 |
| LAQR-CB (ρ = 0.999) | 0.974 ± 0.038 | 0.79 | 80,839 | 2,543 ± 51 | 30.4 |
| LAQR-CB-HR (ρ = 0.9999) | 0.984 ± 0.027 | 0.79 | 73,586 | 2,708 ± 62 | 41.4 |

| Paired comparison | ΔPDR | ΔDelay (s) | Energy ratio | Lifetime ratio | Seeds |
|---|---|---|---|---|---|
| LAQR-CB (ρ = 0.999) vs QLFR | +0.022 ± 0.033 | +0.05 | 1.11 ± 0.07 | 0.87 | 10 |
| LAQR-CB-HR (ρ = 0.9999) vs QLFR | +0.032 ± 0.029 | +0.05 | 1.18 ± 0.07 | 0.79 | 10 |
| LAQR-CB (ρ = 0.999) vs LAQR-CA | -0.006 ± 0.014 | -0.01 | 0.94 ± 0.01 | 1.11 | 10 |

### 2 source(s)

| Protocol | PDR | Delay (s) | Lifetime (s) | Energy (J) | Tx/packet |
|---|---|---|---|---|---|
| QLFR | 0.894 ± 0.007 | 0.95 | 71,747 | 2,864 ± 196 | 27.9 |
| LAQR v1 | 0.835 ± 0.039 | 0.76 | 89,336 | 2,417 ± 22 | 11.3 |
| LAQR-CA | 0.964 ± 0.016 | 1.16 | 54,949 | 3,451 ± 56 | 49.2 |
| LAQR-CB (ρ = 0.999) | 0.952 ± 0.023 | 1.08 | 60,384 | 3,210 ± 91 | 39.9 |
| LAQR-CB-HR (ρ = 0.9999) | 0.963 ± 0.014 | 1.16 | 55,061 | 3,411 ± 67 | 47.5 |

| Paired comparison | ΔPDR | ΔDelay (s) | Energy ratio | Lifetime ratio | Seeds |
|---|---|---|---|---|---|
| LAQR-CB (ρ = 0.999) vs QLFR | +0.058 ± 0.020 | +0.13 | 1.13 ± 0.08 | 0.86 | 10 |
| LAQR-CB-HR (ρ = 0.9999) vs QLFR | +0.069 ± 0.010 | +0.21 | 1.20 ± 0.09 | 0.78 | 10 |
| LAQR-CB (ρ = 0.999) vs LAQR-CA | -0.012 ± 0.017 | -0.08 | 0.93 ± 0.02 | 1.10 | 10 |

### 5 source(s)

| Protocol | PDR | Delay (s) | Lifetime (s) | Energy (J) | Tx/packet |
|---|---|---|---|---|---|
| QLFR | 0.844 ± 0.015 | 2.07 | 39,930 | 4,617 ± 85 | 41.1 |
| LAQR v1 | 0.596 ± 0.024 | 0.81 | 77,071 | 2,737 ± 43 | 8.4 |
| LAQR-CA | 0.836 ± 0.016 | 2.06 | 40,505 | 4,581 ± 88 | 40.2 |
| LAQR-CB (ρ = 0.999) | 0.807 ± 0.019 | 1.91 | 42,513 | 4,381 ± 116 | 35.8 |
| LAQR-CB-HR (ρ = 0.9999) | 0.816 ± 0.019 | 1.97 | 41,370 | 4,485 ± 104 | 37.9 |

| Paired comparison | ΔPDR | ΔDelay (s) | Energy ratio | Lifetime ratio | Seeds |
|---|---|---|---|---|---|
| LAQR-CB (ρ = 0.999) vs QLFR | -0.037 ± 0.026 | -0.16 | 0.95 ± 0.01 | 1.06 | 10 |
| LAQR-CB-HR (ρ = 0.9999) vs QLFR | -0.028 ± 0.021 | -0.11 | 0.97 ± 0.01 | 1.04 | 10 |
| LAQR-CB (ρ = 0.999) vs LAQR-CA | -0.029 ± 0.025 | -0.15 | 0.96 ± 0.01 | 1.05 | 10 |

### 10 source(s)

| Protocol | PDR | Delay (s) | Lifetime (s) | Energy (J) | Tx/packet |
|---|---|---|---|---|---|
| QLFR | 0.615 ± 0.011 | 2.80 | 36,782 | 5,186 ± 41 | 27.6 |
| LAQR v1 | 0.377 ± 0.023 | 0.89 | 71,197 | 3,001 ± 20 | 6.2 |
| LAQR-CA | 0.620 ± 0.018 | 2.82 | 36,704 | 5,252 ± 77 | 28.1 |
| LAQR-CB (ρ = 0.999) | 0.586 ± 0.015 | 2.63 | 39,343 | 4,973 ± 57 | 25.0 |
| LAQR-CB-HR (ρ = 0.9999) | 0.589 ± 0.021 | 2.63 | 38,963 | 5,023 ± 58 | 25.5 |

| Paired comparison | ΔPDR | ΔDelay (s) | Energy ratio | Lifetime ratio | Seeds |
|---|---|---|---|---|---|
| LAQR-CB (ρ = 0.999) vs QLFR | -0.029 ± 0.014 | -0.17 | 0.96 ± 0.01 | 1.07 | 10 |
| LAQR-CB-HR (ρ = 0.9999) vs QLFR | -0.026 ± 0.018 | -0.17 | 0.97 ± 0.01 | 1.06 | 10 |
| LAQR-CB (ρ = 0.999) vs LAQR-CA | -0.034 ± 0.013 | -0.19 | 0.95 ± 0.01 | 1.07 | 10 |

