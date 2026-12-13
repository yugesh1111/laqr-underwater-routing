# Learning curves and reaction to change

300 nodes, 5 sources, 3 m/s, ALOHA, Rician K = 9, 50 rounds of 20 s, seeds 0–19 (100 packets per round per point). Events at round 25: 10% of non-source sensors fail (kill10), or one surface sink fails (killsink).

## Cold start (no event)

Ahead from: first round from which the 5-round centred mean stays above both QLFR+R and QLFR-SR in every later round (0–49).

| Protocol | Settled delivery (rounds 15–24) | Round reaching 97% of it | Delivery, rounds 0–4 | Ahead from |
|---|---|---|---|---|
| QLFR | 0.874 | 8 | 0.678 | – |
| QLFR+R | 0.899 | 3 | 0.848 | – |
| QLFR-SR | 0.921 | 5 | 0.792 | – |
| QLAR | 0.564 | 0 | 0.374 | – |
| LAQR-E | 0.939 | 10 | 0.818 | 21 |
| LAQR-E + suppression | 0.959 | 15 | 0.822 | 14 |

## 10% of sensors fail at round 25

| Protocol | Before (20–24) | Dip (25–29) | Settled after (40–49) | Recovery round | Loss vs no event, rounds 25–49 (points) |
|---|---|---|---|---|---|
| QLFR | 0.878 | 0.814 | 0.827 | 25 | -1.4 ± 2.3 |
| QLFR+R | 0.890 | 0.870 | 0.889 | 25 | +0.3 ± 1.1 |
| QLFR-SR | 0.906 | 0.882 | 0.911 | 25 | +0.5 ± 1.0 |
| QLAR | 0.566 | 0.556 | 0.545 | 25 | -0.4 ± 3.1 |
| LAQR-E | 0.954 | 0.934 | 0.944 | 25 | -1.0 ± 1.0 |
| LAQR-E + suppression | 0.958 | 0.970 | 0.961 | 25 | +0.5 ± 1.0 |

## one sink fails at round 25

| Protocol | Before (20–24) | Dip (25–29) | Settled after (40–49) | Recovery round | Loss vs no event, rounds 25–49 (points) |
|---|---|---|---|---|---|
| QLFR | 0.878 | 0.830 | 0.830 | 25 | -1.6 ± 1.8 |
| QLFR+R | 0.890 | 0.870 | 0.903 | 25 | +0.5 ± 1.4 |
| QLFR-SR | 0.906 | 0.864 | 0.904 | 27 | +0.3 ± 1.0 |
| QLAR | 0.566 | 0.524 | 0.531 | 25 | -3.2 ± 4.2 |
| LAQR-E | 0.954 | 0.960 | 0.937 | 25 | -1.0 ± 1.3 |
| LAQR-E + suppression | 0.958 | 0.954 | 0.956 | 25 | -0.5 ± 1.3 |

