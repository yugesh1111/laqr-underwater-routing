# Learning curves and reaction to change

300 nodes, 5 sources, 3 m/s, ALOHA, Rician K = 9, 50 rounds of 20 s, seeds 0–19 (100 packets per round per point). Events at round 25: 10% of non-source sensors fail (kill10), or one surface sink fails (killsink).

## Cold start (no event)

Ahead from: first round from which the 5-round centred mean stays above both QLFR+R and QLFR-SR in every later round (0–49).

| Protocol | Settled delivery (rounds 15–24) | Round reaching 97% of it | Delivery, rounds 0–4 | Ahead from |
|---|---|---|---|---|
| QLFR | 0.852 | 4 | 0.678 | – |
| QLFR+R | 0.893 | 3 | 0.854 | – |
| QLFR-SR | 0.895 | 3 | 0.814 | – |
| QLAR | 0.533 | 0 | 0.366 | – |
| LAQR-E | 0.952 | 11 | 0.776 | 14 |
| LAQR-E + suppression | 0.936 | 10 | 0.826 | 12 |

## 10% of sensors fail at round 25

| Protocol | Before (20–24) | Dip (25–29) | Settled after (40–49) | Recovery round | Loss vs no event, rounds 25–49 (points) |
|---|---|---|---|---|---|
| QLFR | 0.848 | 0.842 | 0.831 | 25 | -0.0 ± 2.0 |
| QLFR+R | 0.916 | 0.888 | 0.908 | 25 | +0.5 ± 1.2 |
| QLFR-SR | 0.918 | 0.888 | 0.904 | 25 | -0.8 ± 1.0 |
| QLAR | 0.530 | 0.522 | 0.533 | 25 | +0.6 ± 2.6 |
| LAQR-E | 0.948 | 0.968 | 0.946 | 25 | +0.0 ± 1.0 |
| LAQR-E + suppression | 0.930 | 0.960 | 0.955 | 25 | +0.0 ± 1.1 |

## one sink fails at round 25

| Protocol | Before (20–24) | Dip (25–29) | Settled after (40–49) | Recovery round | Loss vs no event, rounds 25–49 (points) |
|---|---|---|---|---|---|
| QLFR | 0.848 | 0.842 | 0.845 | 25 | +0.4 ± 2.2 |
| QLFR+R | 0.916 | 0.894 | 0.914 | 27 | +0.4 ± 1.1 |
| QLFR-SR | 0.918 | 0.884 | 0.900 | 25 | -0.2 ± 1.0 |
| QLAR | 0.530 | 0.522 | 0.525 | 25 | -1.8 ± 3.8 |
| LAQR-E | 0.948 | 0.930 | 0.952 | 25 | -1.5 ± 1.3 |
| LAQR-E + suppression | 0.930 | 0.942 | 0.965 | 25 | -0.6 ± 1.5 |

