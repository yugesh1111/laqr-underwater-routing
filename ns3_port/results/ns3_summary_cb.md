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
| LAQR-CB (ρ = 0.999) | 0.619 ± 0.013 | 2.01 | 62,920 | 2,794 ± 326 | 24.3 |
| LAQR-CB-HR (ρ = 0.9999) | 0.636 ± 0.014 | 2.03 | 62,004 | 2,761 ± 336 | 25.0 |

| Paired comparison | ΔPDR | ΔDelay (s) | Energy ratio | Lifetime ratio | Seeds |
|---|---|---|---|---|---|
| LAQR-CB (ρ = 0.999) vs QLFR | -0.040 ± 0.013 | -0.11 | 0.94 ± 0.01 | 1.07 | 10 |
| LAQR-CB-HR (ρ = 0.9999) vs QLFR | -0.020 ± 0.013 | -0.07 | 0.96 ± 0.01 | 1.04 | 10 |
| LAQR-CB (ρ = 0.999) vs LAQR-CA | -0.041 ± 0.010 | -0.13 | 0.95 ± 0.01 | 1.06 | 10 |
| LAQR-CB-HR (ρ = 0.9999) vs LAQR-CA | -0.021 ± 0.011 | -0.09 | 0.97 ± 0.01 | 1.03 | 10 |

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
| sync | 400 | 287,546 | 0.358 | 0.181 (-0.177) | 0.372 (+0.014) |

