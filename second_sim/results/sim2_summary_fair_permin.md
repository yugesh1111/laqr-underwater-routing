# The fair comparison in the second simulator (ns-3's worst-SINR rule), held-out seeds 0-9

300 nodes, 3 m/s, 50 rounds, 2, 5 and 10 sources, K = 9 and no fading: 6 cases, 540 runs. ΔPDR in points, Holm over the 6 cases. Energy: ratio of sensor energy. ns-3: the same cases, where they were run.

| Comparison | Higher / lower (Holm) | ΔPDR range | Mean | Energy | ns-3 higher / lower (Holm) | ns-3 ΔPDR range | ns-3 mean |
|---|---|---|---|---|---|---|---|
| LAQR-E + notice vs QLFR-SR + notice, no cap | 0 / 6 | -3.9 to -1.6 | -2.5 | 0.84–1.00 | 0 / 6 | -3.5 to -1.5 | -2.3 |
| LAQR-E + notice vs QLFR-SR + notice | 4 / 1 | -1.8 to +7.5 | +3.5 | 0.97–1.14 | 4 / 1 | -2.1 to +8.2 | +4.1 |
| LAQR-E full vs QLFR + every add-on, no cap | 0 / 3 | -2.7 to -0.1 | -1.3 | 0.91–1.02 | 0 / 1 | -2.6 to -0.1 | -1.3 |
| LAQR-E full, longer lists vs QLFR + every add-on, no cap | 0 / 0 | -0.2 to +0.7 | +0.3 | 1.00–1.04 | – | – | – |
| LAQR-E full, longer lists vs LAQR-E full | 3 / 0 | +0.7 to +2.6 | +1.6 | 1.01–1.10 | – | – | – |
| LAQR-E full vs QLFR | 6 / 0 | +6.3 to +34.0 | +17.7 | 0.61–1.17 | 6 / 0 | +6.9 to +34.2 | +18.6 |
| QLFR + every add-on, no cap vs QLFR | 6 / 0 | +8.8 to +34.1 | +19.0 | 0.63–1.17 | 6 / 0 | +9.5 to +34.3 | +19.9 |
| QLFR-SR + notice vs QLFR + 1 retry | 2 / 1 | -3.5 to +10.2 | +2.2 | 0.58–0.79 | – | – | – |

## Mean delivery per case

| Case | QLFR | QLFR + 1 retry | LAQR-E | LAQR-E + notice | QLFR-SR + notice | QLFR-SR + notice, no cap | LAQR-E full | LAQR-E full, longer lists | QLFR + every add-on, no cap |
|---|---|---|---|---|---|---|---|---|---|
| 2 sources, K = 9 | 0.899 | 0.898 | 0.958 | 0.948 | 0.895 | 0.987 | 0.967 | 0.992 | 0.994 |
| 5 sources, K = 9 | 0.841 | 0.895 | 0.928 | 0.952 | 0.900 | 0.970 | 0.974 | 0.990 | 0.983 |
| 10 sources, K = 9 | 0.612 | 0.809 | 0.794 | 0.862 | 0.880 | 0.880 | 0.941 | 0.953 | 0.946 |
| 2 sources, no fading | 0.905 | 0.933 | 0.976 | 0.959 | 0.898 | 0.997 | 0.968 | 0.994 | 0.993 |
| 5 sources, no fading | 0.851 | 0.901 | 0.946 | 0.969 | 0.894 | 0.985 | 0.982 | 0.992 | 0.990 |
| 10 sources, no fading | 0.614 | 0.790 | 0.809 | 0.881 | 0.892 | 0.900 | 0.954 | 0.960 | 0.955 |

## LAQR-E + notice vs QLFR-SR + notice, no cap

| Case | ΔPDR | Holm p | Energy |
|---|---|---|---|
| 2 sources, K = 9 | **-3.9 ± 2.4** | 0.025 | 0.91 |
| 5 sources, K = 9 | **-1.8 ± 1.4** | 0.040 | 0.95 |
| 10 sources, K = 9 | **-1.8 ± 1.1** | 0.025 | 1.00 |
| 2 sources, no fading | **-3.8 ± 1.7** | 0.004 | 0.84 |
| 5 sources, no fading | **-1.6 ± 1.1** | 0.040 | 0.91 |
| 10 sources, no fading | **-1.8 ± 1.5** | 0.040 | 0.99 |

## LAQR-E + notice vs QLFR-SR + notice

| Case | ΔPDR | Holm p | Energy |
|---|---|---|---|
| 2 sources, K = 9 | **+5.3 ± 2.0** | 0.001 | 1.00 |
| 5 sources, K = 9 | **+5.1 ± 1.2** | 0.000 | 1.08 |
| 10 sources, K = 9 | **-1.8 ± 1.1** | 0.009 | 1.00 |
| 2 sources, no fading | **+6.1 ± 2.0** | 0.000 | 0.97 |
| 5 sources, no fading | **+7.5 ± 1.0** | 0.000 | 1.14 |
| 10 sources, no fading | -1.0 ± 1.6 | 0.183 | 1.04 |

## LAQR-E full vs QLFR + every add-on, no cap

| Case | ΔPDR | Holm p | Energy |
|---|---|---|---|
| 2 sources, K = 9 | **-2.7 ± 1.8** | 0.038 | 0.96 |
| 5 sources, K = 9 | **-0.9 ± 0.6** | 0.028 | 0.98 |
| 10 sources, K = 9 | -0.6 ± 1.2 | 0.603 | 1.02 |
| 2 sources, no fading | **-2.5 ± 1.7** | 0.038 | 0.91 |
| 5 sources, no fading | -0.8 ± 0.7 | 0.096 | 0.92 |
| 10 sources, no fading | -0.1 ± 0.7 | 0.719 | 1.00 |

## LAQR-E full, longer lists vs QLFR + every add-on, no cap

| Case | ΔPDR | Holm p | Energy |
|---|---|---|---|
| 2 sources, K = 9 | -0.2 ± 1.1 | 1.000 | 1.00 |
| 5 sources, K = 9 | +0.6 ± 0.6 | 0.176 | 1.01 |
| 10 sources, K = 9 | +0.7 ± 1.2 | 0.911 | 1.04 |
| 2 sources, no fading | +0.1 ± 0.7 | 1.000 | 1.00 |
| 5 sources, no fading | +0.1 ± 0.9 | 1.000 | 1.01 |
| 10 sources, no fading | +0.5 ± 0.8 | 0.911 | 1.01 |

## LAQR-E full, longer lists vs LAQR-E full

| Case | ΔPDR | Holm p | Energy |
|---|---|---|---|
| 2 sources, K = 9 | **+2.5 ± 1.6** | 0.027 | 1.04 |
| 5 sources, K = 9 | **+1.6 ± 0.7** | 0.006 | 1.04 |
| 10 sources, K = 9 | +1.3 ± 1.3 | 0.135 | 1.02 |
| 2 sources, no fading | **+2.6 ± 1.9** | 0.045 | 1.10 |
| 5 sources, no fading | +0.9 ± 0.9 | 0.135 | 1.09 |
| 10 sources, no fading | +0.7 ± 1.4 | 0.302 | 1.01 |

## LAQR-E full vs QLFR

| Case | ΔPDR | Holm p | Energy |
|---|---|---|---|
| 2 sources, K = 9 | **+6.8 ± 1.3** | 0.000 | 0.61 |
| 5 sources, K = 9 | **+13.3 ± 1.3** | 0.000 | 0.72 |
| 10 sources, K = 9 | **+32.8 ± 1.5** | 0.000 | 1.06 |
| 2 sources, no fading | **+6.3 ± 2.3** | 0.000 | 0.64 |
| 5 sources, no fading | **+13.1 ± 1.9** | 0.000 | 0.71 |
| 10 sources, no fading | **+34.0 ± 1.5** | 0.000 | 1.17 |

## QLFR + every add-on, no cap vs QLFR

| Case | ΔPDR | Holm p | Energy |
|---|---|---|---|
| 2 sources, K = 9 | **+9.5 ± 1.1** | 0.000 | 0.63 |
| 5 sources, K = 9 | **+14.2 ± 1.0** | 0.000 | 0.74 |
| 10 sources, K = 9 | **+33.4 ± 1.9** | 0.000 | 1.05 |
| 2 sources, no fading | **+8.8 ± 0.9** | 0.000 | 0.70 |
| 5 sources, no fading | **+13.9 ± 1.6** | 0.000 | 0.77 |
| 10 sources, no fading | **+34.1 ± 1.6** | 0.000 | 1.17 |

## QLFR-SR + notice vs QLFR + 1 retry

| Case | ΔPDR | Holm p | Energy |
|---|---|---|---|
| 2 sources, K = 9 | -0.3 ± 1.2 | 0.591 | 0.58 |
| 5 sources, K = 9 | +0.6 ± 1.0 | 0.514 | 0.60 |
| 10 sources, K = 9 | **+7.0 ± 2.7** | 0.001 | 0.67 |
| 2 sources, no fading | **-3.5 ± 1.9** | 0.011 | 0.79 |
| 5 sources, no fading | -0.6 ± 0.7 | 0.235 | 0.61 |
| 10 sources, no fading | **+10.2 ± 1.1** | 0.000 | 0.72 |

