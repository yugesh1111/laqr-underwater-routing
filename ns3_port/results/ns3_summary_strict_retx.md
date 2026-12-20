# Retry limit kept at round ends, against reset (ns-3, demo setting, 10 paired seeds)

Delivery in percent; differences are kept − reset, mean ± 95% CI. Bold: the interval excludes 0.

| Version | nodes | reset | kept | difference (points) | sensor energy (kept ÷ reset) | delay difference (s) | seeds |
|---|---|---|---|---|---|---|---|
| LAQR-E + notice (1 retry) | 100 | 66.1 | 65.9 | -0.26 ± 1.80 | 0.994 | -0.05 | 10 |
| LAQR-E + notice (1 retry) | 200 | 85.1 | 85.7 | +0.60 ± 1.36 | 1.001 | +0.07 | 10 |
| LAQR-E + notice (1 retry) | 300 | 86.9 | 86.3 | -0.64 ± 0.66 | 0.994 | -0.02 | 10 |
| LAQR-E + notice (1 retry) | 400 | 86.3 | 86.5 | +0.18 ± 0.94 | 0.992 | -0.06 | 10 |
| LAQR-E + notice (1 retry) | 500 | 85.6 | 84.9 | -0.66 ± 1.05 | 0.983 | -0.07 | 10 |
| LAQR-E + notice (1 retry) | all | | | -0.16 (mean) | | | 50 |
| LAQR-E full (2 retries) | 100 | 76.5 | 76.0 | -0.42 ± 1.77 | 0.980 | +0.02 | 10 |
| LAQR-E full (2 retries) | 200 | 92.8 | 92.3 | -0.48 ± 1.30 | 0.969 | -0.10 | 10 |
| LAQR-E full (2 retries) | 300 | 93.9 | 93.8 | -0.16 ± 1.31 | 0.977 | -0.01 | 10 |
| LAQR-E full (2 retries) | 400 | 94.8 | 94.5 | -0.28 ± 0.99 | 0.980 | -0.07 | 10 |
| LAQR-E full (2 retries) | 500 | 94.3 | 94.0 | -0.24 ± 0.88 | 0.968 | -0.08 | 10 |
| LAQR-E full (2 retries) | all | | | -0.32 (mean) | | | 50 |
| LAQR-E full, longer lists | 100 | 77.8 | 77.6 | -0.12 ± 1.79 | 0.990 | +0.03 | 10 |
| LAQR-E full, longer lists | 200 | 94.3 | 93.3 | **-1.02 ± 0.94** | 0.959 | -0.10 | 10 |
| LAQR-E full, longer lists | 300 | 95.7 | 96.3 | **+0.58 ± 0.33** | 0.968 | -0.08 | 10 |
| LAQR-E full, longer lists | 400 | 96.3 | 95.9 | -0.38 ± 0.75 | 0.976 | -0.05 | 10 |
| LAQR-E full, longer lists | 500 | 95.4 | 96.3 | **+0.96 ± 0.48** | 0.976 | -0.07 | 10 |
| LAQR-E full, longer lists | all | | | +0.00 (mean) | | | 50 |
| QLFR + every add-on, no cap | 100 | 77.6 | 77.8 | +0.16 ± 1.11 | 0.983 | -0.06 | 10 |
| QLFR + every add-on, no cap | 200 | 93.4 | 92.6 | -0.78 ± 0.99 | 0.970 | -0.00 | 10 |
| QLFR + every add-on, no cap | 300 | 94.5 | 94.6 | +0.08 ± 0.97 | 0.969 | -0.04 | 10 |
| QLFR + every add-on, no cap | 400 | 95.1 | 94.6 | -0.52 ± 0.87 | 0.969 | -0.08 | 10 |
| QLFR + every add-on, no cap | 500 | 95.2 | 94.6 | -0.56 ± 0.75 | 0.981 | -0.06 | 10 |
| QLFR + every add-on, no cap | all | | | -0.32 (mean) | | | 50 |

## LAQR-E full against QLFR with the count kept

Published QLFR has no retries, so its runs do not change.

| nodes | QLFR | full, kept | difference (points) | full better in |
|---|---|---|---|---|
| 100 | 34.7 | 76.0 | +41.4 ± 2.2 | 10 of 10 |
| 200 | 56.7 | 92.3 | +35.6 ± 1.3 | 10 of 10 |
| 300 | 60.6 | 93.8 | +33.2 ± 1.7 | 10 of 10 |
| 400 | 64.0 | 94.5 | +30.6 ± 1.3 | 10 of 10 |
| 500 | 62.9 | 94.0 | +31.1 ± 1.7 | 10 of 10 |
