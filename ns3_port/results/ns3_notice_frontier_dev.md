# Delivery notices vs QLFR's best fixed list length at equal energy (development seeds 101-103)

Baseline: per seed, the upper concave hull of QLFR with L = 1, 2, 3, 4, 6, 8, without and with one retry, with beacons every round (achievable by alternating two list lengths). ΔPDR is the paired delivery difference to that hull at the energy the run used (points, mean ± 95% t interval over 3 seeds). Energy is sensor energy.

## no fading, 2 sources

| Protocol | PDR | Energy (J) | ΔPDR vs QLFR hull (pts) | Seeds below / above hull range |
|---|---|---|---|---|
| QLFR best single list length (qlfr_r_L4) | 1.000 | 3468 | 0 by definition | |
| LAQR-E | 0.973 | 2398 | +8.6 ± nan | 0 / 0 of 1 |
| LAQR-E + notice (receiving sink, +12 dB) | 0.977 | 1880 | +21.0 ± nan | 1 / 0 of 1 |
| LAQR-E + notice (every sink, +12 dB) | 0.970 | 2225 | +19.0 ± nan | 1 / 0 of 1 |
| LAQR-E + memory + 2 retries | 0.987 | 2196 | +14.1 ± nan | 0 / 0 of 1 |
| LAQR-E + memory + 2 retries + notice (receiving sink) | 0.973 | 1875 | +20.0 ± nan | 1 / 0 of 1 |
| LAQR-E + memory + 2 retries + notice (every sink) | 0.973 | 2208 | +22.0 ± nan | 1 / 0 of 1 |
| LAQR-E + notice (receiving sink) + notice censoring | 0.980 | 1948 | +20.0 ± nan | 1 / 0 of 1 |
| LAQR-E + memory + 2 retries + notice + notice censoring | 0.970 | 1952 | +19.0 ± nan | 1 / 0 of 1 |
| QLFR L = 2 + notice | 0.840 | 2475 | -5.2 ± nan | 0 / 0 of 1 |
| QLFR L = 4 + notice | 0.970 | 2675 | +3.0 ± nan | 0 / 0 of 1 |
| QLFR L = 8 + notice | 1.000 | 3080 | +2.2 ± nan | 0 / 0 of 1 |

## no fading, 5 sources

| Protocol | PDR | Energy (J) | ΔPDR vs QLFR hull (pts) | Seeds below / above hull range |
|---|---|---|---|---|
| QLFR best single list length (qlfr_r_L8) | 0.976 | 6548 | 0 by definition | |
| LAQR-E | 0.952 | 4602 | +7.2 ± nan | 0 / 0 of 1 |
| LAQR-E + notice (receiving sink, +12 dB) | 0.980 | 3576 | +13.2 ± nan | 0 / 0 of 1 |
| LAQR-E + notice (every sink, +12 dB) | 0.983 | 3878 | +10.6 ± nan | 0 / 0 of 1 |
| LAQR-E + memory + 2 retries | 0.977 | 4358 | +9.7 ± nan | 0 / 0 of 1 |
| LAQR-E + memory + 2 retries + notice (receiving sink) | 0.988 | 3279 | +15.3 ± nan | 0 / 0 of 1 |
| LAQR-E + memory + 2 retries + notice (every sink) | 0.979 | 3813 | +10.8 ± nan | 0 / 0 of 1 |
| LAQR-E + notice (receiving sink) + notice censoring | 0.980 | 3402 | +11.9 ± nan | 0 / 0 of 1 |
| LAQR-E + memory + 2 retries + notice + notice censoring | 0.996 | 3221 | +16.1 ± nan | 0 / 0 of 1 |
| QLFR L = 2 + notice | 0.628 | 2786 | -13.7 ± nan | 0 / 0 of 1 |
| QLFR L = 4 + notice | 0.812 | 3263 | -3.0 ± nan | 0 / 0 of 1 |
| QLFR L = 8 + notice | 0.908 | 4109 | +2.1 ± nan | 0 / 0 of 1 |

## no fading, 10 sources

| Protocol | PDR | Energy (J) | ΔPDR vs QLFR hull (pts) | Seeds below / above hull range |
|---|---|---|---|---|
| QLFR best single list length (qlfr_r_L6) | 0.812 | 7108 | 0 by definition | |
| LAQR-E | 0.827 | 6546 | +4.1 ± nan | 0 / 0 of 1 |
| LAQR-E + notice (receiving sink, +12 dB) | 0.917 | 5478 | +18.5 ± nan | 0 / 0 of 1 |
| LAQR-E + notice (every sink, +12 dB) | 0.903 | 5965 | +14.3 ± nan | 0 / 0 of 1 |
| LAQR-E + memory + 2 retries | 0.917 | 7543 | +11.6 ± nan | 0 / 1 of 1 |
| LAQR-E + memory + 2 retries + notice (receiving sink) | 0.967 | 6040 | +19.5 ± nan | 0 / 0 of 1 |
| LAQR-E + memory + 2 retries + notice (every sink) | 0.967 | 6369 | +19.1 ± nan | 0 / 0 of 1 |
| LAQR-E + notice (receiving sink) + notice censoring | 0.896 | 5714 | +15.0 ± nan | 0 / 0 of 1 |
| LAQR-E + memory + 2 retries + notice + notice censoring | 0.960 | 6154 | +19.3 ± nan | 0 / 0 of 1 |
| QLFR L = 2 + notice | 0.396 | 3116 | -8.5 ± nan | 0 / 0 of 1 |
| QLFR L = 4 + notice | 0.592 | 3758 | +2.7 ± nan | 0 / 0 of 1 |
| QLFR L = 8 + notice | 0.738 | 5009 | +4.7 ± nan | 0 / 0 of 1 |

## measured fading, K = 9, 2 sources

| Protocol | PDR | Energy (J) | ΔPDR vs QLFR hull (pts) | Seeds below / above hull range |
|---|---|---|---|---|
| QLFR best single list length (qlfr_r_L6) | 1.000 | 3876 | 0 by definition | |
| LAQR-E | 0.957 | 2499 | +16.5 ± nan | 0 / 0 of 1 |
| LAQR-E + notice (receiving sink, +12 dB) | 0.963 | 2006 | +88.0 ± nan | 1 / 0 of 1 |
| LAQR-E + notice (every sink, +12 dB) | 0.967 | 2288 | +45.9 ± nan | 0 / 0 of 1 |
| LAQR-E + memory + 2 retries | 0.967 | 2329 | +33.3 ± nan | 0 / 0 of 1 |
| LAQR-E + memory + 2 retries + notice (receiving sink) | 0.963 | 1972 | +94.0 ± nan | 1 / 0 of 1 |
| LAQR-E + memory + 2 retries + notice (every sink) | 0.973 | 2272 | +42.4 ± nan | 0 / 0 of 1 |
| QLFR L = 2 + notice | 0.430 | 2292 | -7.5 ± nan | 0 / 0 of 1 |
| QLFR L = 4 + notice | 0.870 | 2577 | +8.3 ± nan | 0 / 0 of 1 |

## measured fading, K = 9, 5 sources

| Protocol | PDR | Energy (J) | ΔPDR vs QLFR hull (pts) | Seeds below / above hull range |
|---|---|---|---|---|
(no QLFR runs yet)

## measured fading, K = 9, 10 sources

| Protocol | PDR | Energy (J) | ΔPDR vs QLFR hull (pts) | Seeds below / above hull range |
|---|---|---|---|---|
(no QLFR runs yet)

