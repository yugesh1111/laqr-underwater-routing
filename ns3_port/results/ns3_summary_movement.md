# Do the nodes move? (ns-3)

## Measured movement, 50 rounds of 20 s, 3 m/s

| nodes | sinks (fixed) | nodes that moved | relay: mean step per round (m) | source: mean step per round (m) | source: depth change (m) | start to end, mean (m) |
|---|---|---|---|---|---|---|
| 100 | 5 | 100 of 100 | 57.7 | 47.0 | 0.0 | 250 |
| 200 | 5 | 200 of 200 | 57.7 | 45.5 | 0.0 | 259 |
| 300 | 5 | 300 of 300 | 57.8 | 46.8 | 0.0 | 275 |
| 400 | 5 | 400 of 400 | 57.7 | 44.9 | 0.0 | 274 |
| 500 | 5 | 500 of 500 | 57.8 | 45.7 | 0.0 | 270 |

The movement is the same for both protocols in every file. Positions change once per round, at its start.

## Delivery by speed, 10 paired seeds (0-9)

| nodes | speed (m/s) | QLFR (%) | LAQR-E full (%) | difference (points, 95% CI) | full better in | QLFR delay (s) | full delay (s) |
|---|---|---|---|---|---|---|---|
| 100 | 0 | 32.2 | 78.9 | +46.7 ± 4.1 | 10 of 10 | 1.82 | 4.34 |
| 100 | 1 | 35.5 | 79.5 | +44.0 ± 2.4 | 10 of 10 | 1.92 | 4.24 |
| 100 | 3 | 34.7 | 76.5 | +41.8 ± 1.3 | 10 of 10 | 1.95 | 4.57 |
| 100 | 5 | 35.0 | 69.4 | +34.3 ± 2.1 | 10 of 10 | 1.91 | 5.07 |
| 300 | 0 | 63.4 | 96.8 | +33.4 ± 3.1 | 10 of 10 | 2.94 | 3.56 |
| 300 | 1 | 62.1 | 96.7 | +34.6 ± 3.2 | 10 of 10 | 2.98 | 3.66 |
| 300 | 3 | 60.6 | 93.9 | +33.3 ± 1.5 | 10 of 10 | 2.96 | 4.22 |
| 300 | 5 | 59.8 | 90.0 | +30.1 ± 1.3 | 10 of 10 | 2.97 | 4.84 |
