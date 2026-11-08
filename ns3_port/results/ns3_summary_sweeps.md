# ns-3 sweeps: DBR baseline, mobility, offered load, estimator ground truth

Evaluation seeds 0–9, ALOHA MAC, 50 rounds of 20 s. Mean ± 95% CI over seeds; paired comparisons use the same seed and topology.

## Classic baseline DBR, spread-out traffic (averaged over 100–500 nodes)

| Traffic | Protocol | PDR | Delay (s) | Lifetime (s) | Energy (J) | Tx/packet | seeds |
|---|---|---|---|---|---|---|---|
| desync | QLFR | 0.800 ± 0.008 | 2.00 | 46,045 | 4,663 | 37.5 | 10 |
| desync | LAQR v1 | 0.572 ± 0.015 | 0.82 | 83,316 | 2,808 | 8.3 | 10 |
| desync | LAQR-CA | 0.793 ± 0.008 | 1.98 | 46,078 | 4,607 | 36.4 | 10 |
| desync | DBR | 0.365 ± 0.010 | 1.52 | 121,390 | 1,323 | 40.6 | 10 |

**LAQR-CA vs DBR (paired)**

| Scenario | ΔPDR | Energy ratio | Lifetime ratio | Tx ratio | seeds |
|---|---|---|---|---|---|
| desync | +0.428 ± 0.009 | 3.16 | 0.39 | 0.90 | 10 |

## Classic baseline DBR, simultaneous traffic (averaged over 100–500 nodes)

| Traffic | Protocol | PDR | Delay (s) | Lifetime (s) | Energy (J) | Tx/packet | seeds |
|---|---|---|---|---|---|---|---|
| sync | QLFR | 0.703 ± 0.010 | 2.30 | 53,760 | 4,294 | 33.2 | 10 |
| sync | LAQR v1 | 0.250 ± 0.008 | 0.94 | 101,465 | 2,452 | 4.9 | 10 |
| sync | LAQR-CA | 0.703 ± 0.012 | 2.30 | 54,365 | 4,236 | 32.1 | 10 |
| sync | DBR | 0.158 ± 0.007 | 1.60 | 215,554 | 628 | 21.1 | 10 |

**LAQR-CA vs DBR (paired)**

| Scenario | ΔPDR | Energy ratio | Lifetime ratio | Tx ratio | seeds |
|---|---|---|---|---|---|
| sync | +0.546 ± 0.018 | 6.09 | 0.26 | 1.48 | 10 |

## Mobility (300 nodes, spread-out traffic)

| Speed (m/s) | Protocol | PDR | Delay (s) | Lifetime (s) | Energy (J) | Tx/packet | seeds |
|---|---|---|---|---|---|---|---|
| 1.0 | QLFR | 0.860 ± 0.016 | 2.00 | 35,595 | 4,519 | 39.2 | 10 |
| 1.0 | QLFR + R | 0.895 ± 0.004 | 2.32 | 32,540 | 5,049 | 51.1 | 10 |
| 1.0 | LAQR-CA | 0.858 ± 0.013 | 1.95 | 36,179 | 4,475 | 38.4 | 10 |
| 1.0 | LAQR-CA+R | 0.935 ± 0.010 | 2.66 | 28,694 | 5,643 | 61.3 | 10 |
| 1.0 | DBR | 0.402 ± 0.030 | 1.55 | 101,307 | 1,504 | 45.1 | 10 |
| 3.0 | QLFR | 0.844 ± 0.015 | 2.07 | 39,930 | 4,617 | 41.1 | 10 |
| 3.0 | QLFR + R | 0.892 ± 0.008 | 2.59 | 34,276 | 5,391 | 57.6 | 10 |
| 3.0 | LAQR-CA | 0.836 ± 0.016 | 2.06 | 40,505 | 4,581 | 40.2 | 10 |
| 3.0 | LAQR-CA+R | 0.926 ± 0.011 | 2.76 | 31,469 | 5,816 | 64.3 | 10 |
| 3.0 | DBR | 0.402 ± 0.014 | 1.52 | 123,851 | 1,464 | 44.1 | 10 |
| 5.0 | QLFR | 0.853 ± 0.018 | 2.11 | 44,785 | 4,655 | 42.0 | 10 |
| 5.0 | QLFR + R | 0.897 ± 0.005 | 2.64 | 37,736 | 5,422 | 58.9 | 10 |
| 5.0 | LAQR-CA | 0.837 ± 0.021 | 2.09 | 45,070 | 4,621 | 41.1 | 10 |
| 5.0 | LAQR-CA+R | 0.928 ± 0.022 | 2.86 | 35,065 | 5,890 | 66.5 | 10 |
| 5.0 | DBR | 0.390 ± 0.013 | 1.55 | 135,328 | 1,470 | 44.6 | 10 |

**LAQR-CA vs QLFR (paired)**

| Speed (m/s) | ΔPDR | Energy ratio | Lifetime ratio | Tx ratio | seeds |
|---|---|---|---|---|---|
| 1.0 | -0.002 ± 0.014 | 0.99 | 1.02 | 0.98 | 10 |
| 3.0 | -0.008 ± 0.019 | 0.99 | 1.01 | 0.98 | 10 |
| 5.0 | -0.016 ± 0.019 | 0.99 | 1.01 | 0.98 | 10 |

**LAQR-CA+R vs QLFR + R (paired)**

| Speed (m/s) | ΔPDR | Energy ratio | Lifetime ratio | Tx ratio | seeds |
|---|---|---|---|---|---|
| 1.0 | +0.040 ± 0.010 | 1.12 | 0.89 | 1.22 | 10 |
| 3.0 | +0.034 ± 0.015 | 1.08 | 0.92 | 1.13 | 10 |
| 5.0 | +0.031 ± 0.024 | 1.09 | 0.93 | 1.13 | 10 |

## Offered load (300 nodes, spread-out traffic): number of sea-floor sources

| Sources | Protocol | PDR | Delay (s) | Lifetime (s) | Energy (J) | Tx/packet | seeds |
|---|---|---|---|---|---|---|---|
| 1 | QLFR | 0.952 ± 0.029 | 0.74 | 94,051 | 2,314 | 16.2 | 10 |
| 1 | LAQR v1 | 0.922 ± 0.080 | 0.72 | 96,145 | 2,262 | 12.5 | 10 |
| 1 | LAQR-CA | 0.980 ± 0.036 | 0.79 | 73,148 | 2,715 | 41.9 | 10 |
| 2 | QLFR | 0.894 ± 0.007 | 0.95 | 71,747 | 2,864 | 27.9 | 10 |
| 2 | LAQR v1 | 0.835 ± 0.039 | 0.76 | 89,336 | 2,417 | 11.3 | 10 |
| 2 | LAQR-CA | 0.964 ± 0.016 | 1.16 | 54,949 | 3,451 | 49.2 | 10 |
| 5 | QLFR | 0.844 ± 0.015 | 2.07 | 39,930 | 4,617 | 41.1 | 10 |
| 5 | LAQR v1 | 0.596 ± 0.024 | 0.81 | 77,071 | 2,737 | 8.4 | 10 |
| 5 | LAQR-CA | 0.836 ± 0.016 | 2.06 | 40,505 | 4,581 | 40.2 | 10 |
| 10 | QLFR | 0.615 ± 0.011 | 2.80 | 36,782 | 5,186 | 27.6 | 10 |
| 10 | LAQR v1 | 0.377 ± 0.023 | 0.89 | 71,197 | 3,001 | 6.2 | 10 |
| 10 | LAQR-CA | 0.620 ± 0.018 | 2.82 | 36,704 | 5,252 | 28.1 | 10 |

**LAQR-CA vs QLFR (paired)**

| Sources | ΔPDR | Energy ratio | Lifetime ratio | Tx ratio | seeds |
|---|---|---|---|---|---|
| 1.0 | +0.028 ± 0.034 | 1.18 | 0.79 | 4.41 | 10 |
| 2.0 | +0.070 ± 0.011 | 1.21 | 0.78 | 1.99 | 10 |
| 5.0 | -0.008 ± 0.019 | 0.99 | 1.01 | 0.98 | 10 |
| 10.0 | +0.005 ± 0.014 | 1.01 | 1.00 | 1.02 | 10 |

**LAQR v1 vs QLFR (paired)**

| Sources | ΔPDR | Energy ratio | Lifetime ratio | Tx ratio | seeds |
|---|---|---|---|---|---|
| 1.0 | -0.030 ± 0.071 | 0.98 | 1.04 | 1.32 | 10 |
| 2.0 | -0.059 ± 0.041 | 0.85 | 1.27 | 0.46 | 10 |
| 5.0 | -0.247 ± 0.026 | 0.59 | 1.93 | 0.20 | 10 |
| 10.0 | -0.238 ± 0.019 | 0.58 | 1.94 | 0.23 | 10 |

## Estimator ground truth (LAQR-CA, no retransmission)

For every sample the estimator records (failure or success for one candidate), ns-3 also logs whether that candidate really decoded the packet. `estimated` is the mean recorded success, `true` the mean real reception on the same samples. Missed forwards = received and forwarded, but the sender did not hear the forward; not forwarded = received but never forwarded; false success = forwarded a copy received from another sender.

| Traffic | Nodes | Samples | Estimated | True | Bias | Missed forwards | Not forwarded | False success |
|---|---|---|---|---|---|---|---|---|
| desync | 100 | 78,979 | 0.322 | 0.538 | -0.216 | 0.232 | 0.049 | 0.065 |
| desync | 200 | 219,983 | 0.231 | 0.414 | -0.184 | 0.192 | 0.057 | 0.066 |
| desync | 300 | 308,798 | 0.211 | 0.382 | -0.172 | 0.175 | 0.061 | 0.065 |
| desync | 400 | 358,158 | 0.204 | 0.373 | -0.169 | 0.167 | 0.063 | 0.062 |
| desync | 500 | 381,463 | 0.209 | 0.378 | -0.169 | 0.165 | 0.067 | 0.063 |
| sync | 100 | 67,839 | 0.265 | 0.485 | -0.220 | 0.227 | 0.048 | 0.055 |
| sync | 200 | 202,017 | 0.199 | 0.389 | -0.189 | 0.191 | 0.054 | 0.055 |
| sync | 300 | 294,099 | 0.179 | 0.359 | -0.180 | 0.174 | 0.058 | 0.053 |
| sync | 400 | 348,128 | 0.180 | 0.351 | -0.171 | 0.164 | 0.059 | 0.052 |
| sync | 500 | 377,902 | 0.183 | 0.351 | -0.169 | 0.161 | 0.060 | 0.052 |

