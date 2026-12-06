# Delivery notices vs QLFR's best fixed list length at equal energy (development seeds 101-103)

Baseline: per seed, the upper concave hull of QLFR with L = 1, 2, 3, 4, 6, 8, without and with one retry, with beacons every round (achievable by alternating two list lengths). Per run, on the same seed: ΔPDR at equal energy is the delivery difference to the hull at the energy the run used (only runs inside the hull's energy range; points, mean ± 95% t interval, number of runs); energy ratio at equal delivery is the run's energy over the energy the hull needs for the same delivery (only runs inside its delivery range); runs beyond QLFR deliver more than the hull reaches at any energy, or more than QLFR's cheapest point with less energy than it. Energy is sensor energy.

## no fading, 2 sources

| Protocol | PDR | Energy (J) | ΔPDR at equal energy (pts) | Energy ratio at equal delivery | Runs beyond QLFR |
|---|---|---|---|---|---|
| QLFR best single list length (qlfr_r_L4) | 1.000 | 3478 | | | |
| LAQR-E | 0.973 | 2398 | +8.0 ± 7.4 (2) | 0.80 (2) | 0 of 2 |
| LAQR-E + notice (receiving sink, +12 dB) | 0.977 | 1880 | – | 0.62 (2) | 2 of 2 |
| LAQR-E + notice (every sink, +12 dB) | 0.970 | 2225 | – | 0.75 (2) | 2 of 2 |
| LAQR-E + memory + 2 retries | 0.987 | 2196 | +14.1 ± nan (1) | 0.65 (2) | 1 of 2 |
| LAQR-E + memory + 2 retries + notice (receiving sink) | 0.973 | 1875 | – | 0.60 (2) | 2 of 2 |
| LAQR-E + memory + 2 retries + notice (every sink) | 0.973 | 2208 | – | 0.75 (2) | 2 of 2 |
| LAQR-E + notice (receiving sink) + notice censoring | 0.980 | 1948 | – | 0.63 (1) | 1 of 1 |
| LAQR-E + memory + 2 retries + notice + notice censoring | 0.970 | 1952 | – | 0.66 (1) | 1 of 1 |
| QLFR L = 2 + notice | 0.840 | 2475 | -5.2 ± nan (1) | 1.08 (1) | 0 of 1 |
| QLFR L = 4 + notice | 0.970 | 2675 | +3.0 ± nan (1) | 0.91 (1) | 0 of 1 |
| QLFR L = 8 + notice | 1.000 | 3080 | +2.2 ± nan (1) | 0.89 (1) | 0 of 1 |

## no fading, 5 sources

| Protocol | PDR | Energy (J) | ΔPDR at equal energy (pts) | Energy ratio at equal delivery | Runs beyond QLFR |
|---|---|---|---|---|---|
| QLFR best single list length (qlfr_r_L8) | 0.976 | 6548 | | | |
| LAQR-E | 0.952 | 4602 | +7.2 ± nan (1) | 0.70 (1) | 0 of 1 |
| LAQR-E + notice (receiving sink, +12 dB) | 0.980 | 3576 | +13.2 ± nan (1) | – | 1 of 1 |
| LAQR-E + notice (every sink, +12 dB) | 0.983 | 3878 | +10.6 ± nan (1) | – | 1 of 1 |
| LAQR-E + memory + 2 retries | 0.977 | 4358 | +9.7 ± nan (1) | – | 1 of 1 |
| LAQR-E + memory + 2 retries + notice (receiving sink) | 0.988 | 3279 | +15.3 ± nan (1) | – | 1 of 1 |
| LAQR-E + memory + 2 retries + notice (every sink) | 0.979 | 3813 | +10.8 ± nan (1) | – | 1 of 1 |
| LAQR-E + notice (receiving sink) + notice censoring | 0.980 | 3402 | +11.9 ± nan (1) | – | 1 of 1 |
| LAQR-E + memory + 2 retries + notice + notice censoring | 0.996 | 3221 | +16.1 ± nan (1) | – | 1 of 1 |
| QLFR L = 2 + notice | 0.628 | 2786 | -13.7 ± nan (1) | 1.10 (1) | 0 of 1 |
| QLFR L = 4 + notice | 0.812 | 3263 | -3.0 ± nan (1) | 1.06 (1) | 0 of 1 |
| QLFR L = 8 + notice | 0.908 | 4109 | +2.1 ± nan (1) | 0.88 (1) | 0 of 1 |

## no fading, 10 sources

| Protocol | PDR | Energy (J) | ΔPDR at equal energy (pts) | Energy ratio at equal delivery | Runs beyond QLFR |
|---|---|---|---|---|---|
| QLFR best single list length (qlfr_r_L6) | 0.812 | 7108 | | | |
| LAQR-E | 0.827 | 6546 | +4.1 ± nan (1) | – | 1 of 1 |
| LAQR-E + notice (receiving sink, +12 dB) | 0.917 | 5478 | +18.5 ± nan (1) | – | 1 of 1 |
| LAQR-E + notice (every sink, +12 dB) | 0.903 | 5965 | +14.3 ± nan (1) | – | 1 of 1 |
| LAQR-E + memory + 2 retries | 0.917 | 7543 | – | – | 1 of 1 |
| LAQR-E + memory + 2 retries + notice (receiving sink) | 0.967 | 6040 | +19.5 ± nan (1) | – | 1 of 1 |
| LAQR-E + memory + 2 retries + notice (every sink) | 0.967 | 6369 | +19.1 ± nan (1) | – | 1 of 1 |
| LAQR-E + notice (receiving sink) + notice censoring | 0.896 | 5714 | +15.0 ± nan (1) | – | 1 of 1 |
| LAQR-E + memory + 2 retries + notice + notice censoring | 0.960 | 6154 | +19.3 ± nan (1) | – | 1 of 1 |
| QLFR L = 2 + notice | 0.396 | 3116 | -8.5 ± nan (1) | 1.08 (1) | 0 of 1 |
| QLFR L = 4 + notice | 0.592 | 3758 | +2.7 ± nan (1) | 0.94 (1) | 0 of 1 |
| QLFR L = 8 + notice | 0.738 | 5009 | +4.7 ± nan (1) | 0.89 (1) | 0 of 1 |

## measured fading, K = 9, 2 sources

| Protocol | PDR | Energy (J) | ΔPDR at equal energy (pts) | Energy ratio at equal delivery | Runs beyond QLFR |
|---|---|---|---|---|---|
| QLFR best single list length (qlfr_r_L6) | 1.000 | 3876 | | | |
| LAQR-E | 0.957 | 2499 | +16.5 ± nan (1) | 0.83 (1) | 0 of 1 |
| LAQR-E + notice (receiving sink, +12 dB) | 0.963 | 2006 | – | 0.69 (1) | 1 of 1 |
| LAQR-E + notice (every sink, +12 dB) | 0.967 | 2288 | +45.9 ± nan (1) | 0.72 (1) | 0 of 1 |
| LAQR-E + memory + 2 retries | 0.967 | 2329 | +33.3 ± nan (1) | 0.68 (1) | 0 of 1 |
| LAQR-E + memory + 2 retries + notice (receiving sink) | 0.963 | 1972 | – | 0.56 (1) | 1 of 1 |
| LAQR-E + memory + 2 retries + notice (every sink) | 0.973 | 2272 | +42.4 ± nan (1) | 0.66 (1) | 0 of 1 |
| LAQR-E + notice (receiving sink) + notice censoring | 0.960 | 2056 | – | 0.65 (1) | 1 of 1 |
| LAQR-E + memory + 2 retries + notice + notice censoring | 0.950 | 2015 | – | 0.65 (1) | 1 of 1 |
| QLFR L = 2 + notice | 0.430 | 2292 | -7.5 ± nan (1) | 1.02 (1) | 0 of 1 |
| QLFR L = 4 + notice | 0.870 | 2577 | +8.3 ± nan (1) | 0.92 (1) | 0 of 1 |
| QLFR L = 8 + notice | 0.980 | 2923 | +7.8 ± nan (1) | 0.83 (1) | 0 of 1 |

## measured fading, K = 9, 5 sources

| Protocol | PDR | Energy (J) | ΔPDR at equal energy (pts) | Energy ratio at equal delivery | Runs beyond QLFR |
|---|---|---|---|---|---|
| QLFR best single list length (qlfr_r_L8) | 0.956 | 6202 | | | |
| LAQR-E | 0.945 | 4313 | +11.4 ± nan (1) | – | 1 of 1 |
| LAQR-E + notice (receiving sink, +12 dB) | 0.945 | 3328 | +25.8 ± nan (1) | 0.62 (1) | 0 of 1 |
| LAQR-E + notice (every sink, +12 dB) | 0.956 | 3747 | +20.0 ± nan (1) | – | 1 of 1 |
| LAQR-E + memory + 2 retries | 0.973 | 4111 | +18.6 ± nan (1) | – | 1 of 1 |
| LAQR-E + memory + 2 retries + notice (receiving sink) | 0.975 | 3174 | +34.0 ± nan (1) | – | 1 of 1 |
| LAQR-E + memory + 2 retries + notice (every sink) | 0.961 | 3775 | +18.9 ± nan (1) | – | 1 of 1 |
| LAQR-E + notice (receiving sink) + notice censoring | 0.972 | 3308 | +28.4 ± nan (1) | – | 1 of 1 |
| LAQR-E + memory + 2 retries + notice + notice censoring | 0.984 | 3091 | +35.0 ± nan (1) | – | 1 of 1 |
| QLFR L = 2 + notice | 0.268 | 2481 | -5.1 ± nan (1) | 1.03 (1) | 0 of 1 |
| QLFR L = 4 + notice | 0.668 | 3023 | +5.5 ± nan (1) | 0.94 (1) | 0 of 1 |
| QLFR L = 8 + notice | 0.888 | 3857 | +9.1 ± nan (1) | 0.81 (1) | 0 of 1 |

## measured fading, K = 9, 10 sources

| Protocol | PDR | Energy (J) | ΔPDR at equal energy (pts) | Energy ratio at equal delivery | Runs beyond QLFR |
|---|---|---|---|---|---|
| QLFR best single list length (qlfr_r_L8) | 0.822 | 7752 | | | |
| LAQR-E | 0.810 | 6057 | +5.3 ± nan (1) | 0.86 (1) | 0 of 1 |
| LAQR-E + notice (receiving sink, +12 dB) | 0.894 | 4977 | +23.0 ± nan (1) | – | 1 of 1 |
| LAQR-E + notice (every sink, +12 dB) | 0.881 | 5584 | +17.3 ± nan (1) | – | 1 of 1 |
| LAQR-E + memory + 2 retries | 0.923 | 6758 | +10.5 ± nan (1) | – | 1 of 1 |
| LAQR-E + memory + 2 retries + notice (receiving sink) | 0.949 | 5246 | +25.5 ± nan (1) | – | 1 of 1 |
| LAQR-E + memory + 2 retries + notice (every sink) | 0.951 | 6002 | +20.2 ± nan (1) | – | 1 of 1 |
| LAQR-E + notice (receiving sink) + notice censoring | 0.890 | 5106 | +21.8 ± nan (1) | – | 1 of 1 |
| LAQR-E + memory + 2 retries + notice + notice censoring | 0.976 | 5447 | +27.3 ± nan (1) | – | 1 of 1 |
| QLFR L = 2 + notice | 0.178 | 2745 | -1.8 ± nan (1) | 1.02 (1) | 0 of 1 |
| QLFR L = 4 + notice | 0.482 | 3543 | +4.6 ± nan (1) | 0.94 (1) | 0 of 1 |
| QLFR L = 8 + notice | 0.700 | 4751 | +6.5 ± nan (1) | 0.88 (1) | 0 of 1 |

