# Delivery notices vs QLFR's best fixed list length at equal energy (held-out seeds 0-9)

Baseline: per seed, the upper concave hull of QLFR with L = 1, 2, 3, 4, 6, 8, without and with one retry, with beacons every round and every second round (achievable by alternating two list lengths). Per run, on the same seed: ΔPDR at equal energy is the delivery difference to the hull at the energy the run used (only runs inside the hull's energy range; points, mean ± 95% t interval over 10 seeds, number of runs); energy ratio at equal delivery is the run's energy over the energy the hull needs for the same delivery (only runs inside its delivery range); runs beyond QLFR deliver more than the hull reaches at any energy, or more than QLFR's cheapest point with less energy than it. Energy is sensor energy.

## no fading, 2 sources

| Protocol | PDR | Energy (J) | ΔPDR at equal energy (pts) | Energy ratio at equal delivery | Runs beyond QLFR |
|---|---|---|---|---|---|
| QLFR best single list length (qlfr_h2r_L8) | 0.998 | 3215 | | | |
| LAQR-E | 0.961 | 2367 | -1.3 ± 1.5 (10) | 1.08 (10) | 0 of 10 |
| LAQR-E + memory + 2 retries | 0.984 | 2151 | +2.8 ± 1.3 (10) | 0.86 (10) | 0 of 10 |
| LAQR-E + notice (receiving sink) + notice censoring | 0.968 | 1889 | +6.2 ± 2.0 (10) | 0.83 (10) | 0 of 10 |
| LAQR-E + memory + 2 retries + notice + notice censoring | 0.967 | 1866 | +6.5 ± 2.2 (10) | 0.82 (10) | 0 of 10 |
| QLFR L = 2 + notice | 0.823 | 2461 | -15.6 ± 3.4 (10) | 1.44 (10) | 0 of 10 |
| QLFR L = 4 + notice | 0.967 | 2674 | -2.1 ± 1.4 (9) | 1.17 (10) | 0 of 10 |
| QLFR L = 8 + notice | 0.983 | 3011 | -1.8 ± 3.2 (2) | 1.23 (10) | 0 of 10 |

## no fading, 5 sources

| Protocol | PDR | Energy (J) | ΔPDR at equal energy (pts) | Energy ratio at equal delivery | Runs beyond QLFR |
|---|---|---|---|---|---|
| QLFR best single list length (qlfr_h2r_L8) | 0.966 | 5324 | | | |
| LAQR-E | 0.950 | 4753 | -0.2 ± 0.8 (10) | 1.02 (9) | 1 of 10 |
| LAQR-E + memory + 2 retries | 0.986 | 4481 | +4.1 ± 0.8 (10) | 0.85 (1) | 9 of 10 |
| LAQR-E + notice (receiving sink) + notice censoring | 0.978 | 3445 | +9.1 ± 1.5 (10) | 0.65 (4) | 6 of 10 |
| LAQR-E + memory + 2 retries + notice + notice censoring | 0.985 | 3286 | +11.0 ± 1.9 (10) | 0.62 (2) | 8 of 10 |
| QLFR L = 2 + notice | 0.614 | 2857 | -20.6 ± 2.1 (10) | 1.34 (10) | 0 of 10 |
| QLFR L = 4 + notice | 0.820 | 3318 | -5.8 ± 2.1 (10) | 1.16 (10) | 0 of 10 |
| QLFR L = 8 + notice | 0.926 | 4095 | -0.3 ± 1.1 (10) | 1.01 (10) | 0 of 10 |

## no fading, 10 sources

| Protocol | PDR | Energy (J) | ΔPDR at equal energy (pts) | Energy ratio at equal delivery | Runs beyond QLFR |
|---|---|---|---|---|---|
| QLFR best single list length (qlfr_h2r_L8) | 0.815 | 6899 | | | |
| LAQR-E | 0.812 | 6652 | +0.4 ± 1.1 (10) | 1.03 (6) | 4 of 10 |
| LAQR-E + memory + 2 retries | 0.910 | 7467 | +9.5 ± nan (1) | – | 10 of 10 |
| LAQR-E + notice (receiving sink) + notice censoring | 0.889 | 5546 | +11.4 ± 0.9 (10) | – | 10 of 10 |
| LAQR-E + memory + 2 retries + notice + notice censoring | 0.957 | 5919 | +16.9 ± 1.2 (10) | – | 10 of 10 |
| QLFR L = 2 + notice | 0.391 | 3171 | -15.2 ± 1.2 (10) | 1.36 (10) | 0 of 10 |
| QLFR L = 4 + notice | 0.558 | 3800 | -7.0 ± 1.3 (10) | 1.17 (10) | 0 of 10 |
| QLFR L = 8 + notice | 0.714 | 4991 | -1.9 ± 1.7 (10) | 1.05 (10) | 0 of 10 |

## measured fading, K = 9, 2 sources

| Protocol | PDR | Energy (J) | ΔPDR at equal energy (pts) | Energy ratio at equal delivery | Runs beyond QLFR |
|---|---|---|---|---|---|
| QLFR best single list length (qlfr_r_L8) | 0.996 | 4288 | | | |
| LAQR-E | 0.959 | 2576 | -2.2 ± 1.8 (9) | 1.06 (10) | 0 of 10 |
| LAQR-E + memory + 2 retries | 0.974 | 2343 | +2.4 ± 2.0 (10) | 0.89 (10) | 0 of 10 |
| LAQR-E + notice (receiving sink) + notice censoring | 0.956 | 2028 | +6.6 ± 2.1 (10) | 0.86 (10) | 0 of 10 |
| LAQR-E + memory + 2 retries + notice + notice censoring | 0.963 | 1962 | +10.3 ± 2.2 (10) | 0.81 (10) | 0 of 10 |
| QLFR L = 2 + notice | 0.340 | 2282 | -60.2 ± 3.5 (10) | 1.56 (10) | 0 of 10 |
| QLFR L = 4 + notice | 0.855 | 2596 | -12.3 ± 2.6 (9) | 1.32 (10) | 0 of 10 |
| QLFR L = 8 + notice | 0.987 | 2946 | -0.7 ± 1.8 (8) | 1.07 (10) | 0 of 10 |

## measured fading, K = 9, 5 sources

| Protocol | PDR | Energy (J) | ΔPDR at equal energy (pts) | Energy ratio at equal delivery | Runs beyond QLFR |
|---|---|---|---|---|---|
| QLFR best single list length (qlfr_h2r_L8) | 0.960 | 4786 | | | |
| LAQR-E | 0.933 | 4378 | -0.5 ± 1.5 (10) | 1.02 (10) | 0 of 10 |
| LAQR-E + memory + 2 retries | 0.971 | 4054 | +5.1 ± 1.1 (10) | 0.78 (5) | 5 of 10 |
| LAQR-E + notice (receiving sink) + notice censoring | 0.954 | 3256 | +10.9 ± 1.0 (10) | 0.67 (9) | 1 of 10 |
| LAQR-E + memory + 2 retries + notice + notice censoring | 0.972 | 3132 | +14.4 ± 0.9 (10) | 0.61 (5) | 5 of 10 |
| QLFR L = 2 + notice | 0.277 | 2528 | -42.8 ± 1.8 (10) | 1.51 (10) | 0 of 10 |
| QLFR L = 4 + notice | 0.665 | 3088 | -15.5 ± 2.2 (10) | 1.28 (10) | 0 of 10 |
| QLFR L = 8 + notice | 0.907 | 3901 | -0.4 ± 1.7 (10) | 1.01 (10) | 0 of 10 |

## measured fading, K = 9, 10 sources

| Protocol | PDR | Energy (J) | ΔPDR at equal energy (pts) | Energy ratio at equal delivery | Runs beyond QLFR |
|---|---|---|---|---|---|
| QLFR best single list length (qlfr_h2r_L8) | 0.826 | 6281 | | | |
| LAQR-E | 0.804 | 6009 | -0.2 ± 1.7 (10) | 0.99 (10) | 0 of 10 |
| LAQR-E + memory + 2 retries | 0.903 | 6715 | +8.3 ± 4.1 (4) | – | 10 of 10 |
| LAQR-E + notice (receiving sink) + notice censoring | 0.865 | 4984 | +13.3 ± 1.0 (10) | – | 10 of 10 |
| LAQR-E + memory + 2 retries + notice + notice censoring | 0.938 | 5261 | +18.6 ± 1.5 (10) | – | 10 of 10 |
| QLFR L = 2 + notice | 0.186 | 2762 | -27.3 ± 1.3 (10) | 1.49 (10) | 0 of 10 |
| QLFR L = 4 + notice | 0.455 | 3510 | -13.2 ± 0.9 (10) | 1.28 (10) | 0 of 10 |
| QLFR L = 8 + notice | 0.703 | 4792 | -1.4 ± 1.5 (10) | 1.03 (10) | 0 of 10 |

## Holm check

Each protocol is one family over the settings above; one-sample t-test of the per-seed ΔPDR at equal energy against zero (runs inside the hull's energy range only), Holm-adjusted, 0.05.

| Protocol | Settings | Above / below the hull (95% interval) | Above / below (after Holm) |
|---|---|---|---|
| LAQR-E | 6 | 0 / 1 | 0 / 0 |
| LAQR-E + memory + 2 retries | 5 | 5 / 0 | 5 / 0 |
| LAQR-E + notice (receiving sink) + notice censoring | 6 | 6 / 0 | 6 / 0 |
| LAQR-E + memory + 2 retries + notice + notice censoring | 6 | 6 / 0 | 6 / 0 |
| QLFR L = 2 + notice | 6 | 0 / 6 | 0 / 6 |
| QLFR L = 4 + notice | 6 | 0 / 6 | 0 / 6 |
| QLFR L = 8 + notice | 6 | 0 / 1 | 0 / 0 |

## QLFR with delivery notices against the same QLFR without

Same list length and beacons (every round, as published); paired by seed; ratios are means of per-seed ratios; ΔPDR in points, mean ± 95% t interval over 10 seeds; **bold** = the interval excludes zero. Last column: ΔPDR at equal energy against the hull of QLFR with the same beacons (L = 1-8, without and with one retry, beacons every round; number of runs inside its energy range).

| Channel | Sources | L | Data tx per packet | Energy | ΔPDR (pts) | vs same-beacon hull (pts) |
|---|---|---|---|---|---|---|
| no fading | 2 | 2 | 0.83× | 1.02× | -0.1 ± 2.0 | **-8.5 ± 1.6 (10)** |
| no fading | 2 | 4 | 0.61× | 0.95× | **+3.5 ± 1.6** | +1.0 ± 1.3 (10) |
| no fading | 2 | 8 | 0.44× | 0.80× | +0.2 ± 0.9 | -0.3 ± 1.0 (8) |
| no fading | 5 | 2 | 0.89× | 1.05× | +0.9 ± 1.9 | **-16.4 ± 2.2 (10)** |
| no fading | 5 | 4 | 0.71× | 0.98× | **+8.4 ± 1.6** | **-1.8 ± 1.4 (10)** |
| no fading | 5 | 8 | 0.58× | 0.86× | **+7.8 ± 1.1** | **+3.2 ± 1.8 (10)** |
| no fading | 10 | 2 | 0.90× | 1.06× | +0.7 ± 1.2 | **-7.8 ± 1.7 (10)** |
| no fading | 10 | 4 | 0.80× | 1.02× | **+6.6 ± 1.5** | -0.1 ± 1.3 (10) |
| no fading | 10 | 8 | 0.72× | 0.93× | **+9.5 ± 1.7** | **+4.6 ± 1.8 (10)** |
| K = 9 | 2 | 2 | 0.90× | 1.01× | -0.8 ± 5.5 | **-5.7 ± 2.9 (10)** |
| K = 9 | 2 | 4 | 0.67× | 0.98× | +2.6 ± 2.8 | **+6.1 ± 2.5 (10)** |
| K = 9 | 2 | 8 | 0.47× | 0.84× | **+1.7 ± 1.5** | **+5.4 ± 2.5 (10)** |
| K = 9 | 5 | 2 | 0.95× | 1.03× | +1.2 ± 2.5 | **-4.5 ± 1.4 (10)** |
| K = 9 | 5 | 4 | 0.75× | 1.00× | **+3.2 ± 1.2** | **+3.0 ± 1.2 (10)** |
| K = 9 | 5 | 8 | 0.57× | 0.87× | **+6.5 ± 1.5** | **+9.9 ± 1.1 (10)** |
| K = 9 | 10 | 2 | 0.95× | 1.04× | +0.1 ± 1.2 | **-3.7 ± 0.8 (10)** |
| K = 9 | 10 | 4 | 0.82× | 1.02× | **+3.5 ± 1.5** | **+2.1 ± 1.4 (10)** |
| K = 9 | 10 | 8 | 0.70× | 0.93× | **+7.4 ± 1.8** | **+8.9 ± 1.2 (10)** |

