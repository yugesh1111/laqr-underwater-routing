# The fair comparison in the second simulator (bit errors per interference segment), held-out seeds 0-9

300 nodes, 3 m/s, 50 rounds, 2, 5 and 10 sources, K = 9 and no fading: 6 cases, 540 runs. ΔPDR in points, Holm over the 6 cases. Energy: ratio of sensor energy. ns-3: the same cases, where they were run.

| Comparison | Higher / lower (Holm) | ΔPDR range | Mean | Energy | ns-3 higher / lower (Holm) | ns-3 ΔPDR range | ns-3 mean |
|---|---|---|---|---|---|---|---|
| LAQR-E + notice vs QLFR-SR + notice, no cap | 0 / 4 | -3.8 to -1.1 | -2.2 | 0.82–0.98 | 0 / 6 | -3.5 to -1.5 | -2.3 |
| LAQR-E + notice vs QLFR-SR + notice | 4 / 0 | -1.0 to +8.0 | +4.4 | 0.95–1.16 | 4 / 1 | -2.1 to +8.2 | +4.1 |
| LAQR-E full vs QLFR + every add-on, no cap | 0 / 1 | -3.3 to +0.0 | -1.3 | 0.90–1.02 | 0 / 1 | -2.6 to -0.1 | -1.3 |
| LAQR-E full, longer lists vs QLFR + every add-on, no cap | 1 / 0 | -0.2 to +1.5 | +0.4 | 0.97–1.02 | – | – | – |
| LAQR-E full, longer lists vs LAQR-E full | 2 / 0 | +0.7 to +3.1 | +1.7 | 1.01–1.10 | – | – | – |
| LAQR-E full vs QLFR | 6 / 0 | +6.1 to +30.0 | +16.2 | 0.63–1.13 | 6 / 0 | +6.9 to +34.2 | +18.6 |
| QLFR + every add-on, no cap vs QLFR | 6 / 0 | +9.4 to +30.4 | +17.6 | 0.66–1.14 | 6 / 0 | +9.5 to +34.3 | +19.9 |
| QLFR-SR + notice vs QLFR + 1 retry | 2 / 0 | -2.5 to +6.9 | +1.8 | 0.54–0.75 | – | – | – |

## Mean delivery per case

| Case | QLFR | QLFR + 1 retry | LAQR-E | LAQR-E + notice | QLFR-SR + notice | QLFR-SR + notice, no cap | LAQR-E full | LAQR-E full, longer lists | QLFR + every add-on, no cap |
|---|---|---|---|---|---|---|---|---|---|
| 2 sources, K = 9 | 0.891 | 0.896 | 0.971 | 0.954 | 0.895 | 0.992 | 0.965 | 0.992 | 0.991 |
| 5 sources, K = 9 | 0.855 | 0.896 | 0.936 | 0.952 | 0.898 | 0.976 | 0.978 | 0.988 | 0.989 |
| 10 sources, K = 9 | 0.651 | 0.831 | 0.828 | 0.887 | 0.897 | 0.903 | 0.947 | 0.962 | 0.947 |
| 2 sources, no fading | 0.901 | 0.923 | 0.975 | 0.968 | 0.898 | 0.997 | 0.962 | 0.993 | 0.995 |
| 5 sources, no fading | 0.867 | 0.900 | 0.956 | 0.976 | 0.896 | 0.989 | 0.987 | 0.994 | 0.992 |
| 10 sources, no fading | 0.659 | 0.828 | 0.840 | 0.907 | 0.897 | 0.918 | 0.959 | 0.970 | 0.963 |

## LAQR-E + notice vs QLFR-SR + notice, no cap

| Case | ΔPDR | Holm p | Energy |
|---|---|---|---|
| 2 sources, K = 9 | **-3.8 ± 1.2** | 0.000 | 0.92 |
| 5 sources, K = 9 | **-2.4 ± 1.1** | 0.005 | 0.95 |
| 10 sources, K = 9 | -1.6 ± 1.8 | 0.121 | 0.98 |
| 2 sources, no fading | **-2.9 ± 1.7** | 0.014 | 0.82 |
| 5 sources, no fading | **-1.3 ± 1.0** | 0.044 | 0.91 |
| 10 sources, no fading | -1.1 ± 1.2 | 0.121 | 0.97 |

## LAQR-E + notice vs QLFR-SR + notice

| Case | ΔPDR | Holm p | Energy |
|---|---|---|---|
| 2 sources, K = 9 | **+5.9 ± 1.3** | 0.000 | 1.04 |
| 5 sources, K = 9 | **+5.4 ± 1.2** | 0.000 | 1.10 |
| 10 sources, K = 9 | -1.0 ± 1.3 | 0.233 | 0.99 |
| 2 sources, no fading | **+7.0 ± 1.7** | 0.000 | 0.95 |
| 5 sources, no fading | **+8.0 ± 0.8** | 0.000 | 1.16 |
| 10 sources, no fading | +1.0 ± 1.6 | 0.233 | 1.06 |

## LAQR-E full vs QLFR + every add-on, no cap

| Case | ΔPDR | Holm p | Energy |
|---|---|---|---|
| 2 sources, K = 9 | -2.6 ± 2.2 | 0.111 | 0.96 |
| 5 sources, K = 9 | -1.2 ± 0.9 | 0.109 | 0.95 |
| 10 sources, K = 9 | +0.0 ± 1.3 | 1.000 | 1.02 |
| 2 sources, no fading | **-3.3 ± 1.2** | 0.001 | 0.90 |
| 5 sources, no fading | -0.5 ± 0.6 | 0.192 | 0.93 |
| 10 sources, no fading | -0.4 ± 0.8 | 0.610 | 1.00 |

## LAQR-E full, longer lists vs QLFR + every add-on, no cap

| Case | ΔPDR | Holm p | Energy |
|---|---|---|---|
| 2 sources, K = 9 | +0.1 ± 1.0 | 1.000 | 0.97 |
| 5 sources, K = 9 | -0.2 ± 0.7 | 1.000 | 1.00 |
| 10 sources, K = 9 | **+1.5 ± 0.6** | 0.001 | 1.02 |
| 2 sources, no fading | -0.2 ± 1.3 | 1.000 | 1.00 |
| 5 sources, no fading | +0.2 ± 0.5 | 1.000 | 0.98 |
| 10 sources, no fading | +0.6 ± 1.0 | 0.903 | 1.01 |

## LAQR-E full, longer lists vs LAQR-E full

| Case | ΔPDR | Holm p | Energy |
|---|---|---|---|
| 2 sources, K = 9 | +2.7 ± 2.0 | 0.051 | 1.02 |
| 5 sources, K = 9 | +1.0 ± 0.8 | 0.076 | 1.06 |
| 10 sources, K = 9 | **+1.5 ± 1.0** | 0.037 | 1.01 |
| 2 sources, no fading | **+3.1 ± 1.4** | 0.004 | 1.10 |
| 5 sources, no fading | +0.7 ± 0.9 | 0.088 | 1.06 |
| 10 sources, no fading | +1.0 ± 0.9 | 0.076 | 1.01 |

## LAQR-E full vs QLFR

| Case | ΔPDR | Holm p | Energy |
|---|---|---|---|
| 2 sources, K = 9 | **+7.4 ± 2.7** | 0.000 | 0.63 |
| 5 sources, K = 9 | **+12.2 ± 1.5** | 0.000 | 0.70 |
| 10 sources, K = 9 | **+29.6 ± 3.4** | 0.000 | 1.04 |
| 2 sources, no fading | **+6.1 ± 1.5** | 0.000 | 0.64 |
| 5 sources, no fading | **+12.0 ± 1.9** | 0.000 | 0.69 |
| 10 sources, no fading | **+30.0 ± 1.7** | 0.000 | 1.13 |

## QLFR + every add-on, no cap vs QLFR

| Case | ΔPDR | Holm p | Energy |
|---|---|---|---|
| 2 sources, K = 9 | **+10.0 ± 1.4** | 0.000 | 0.66 |
| 5 sources, K = 9 | **+13.4 ± 1.2** | 0.000 | 0.74 |
| 10 sources, K = 9 | **+29.6 ± 2.7** | 0.000 | 1.02 |
| 2 sources, no fading | **+9.4 ± 0.9** | 0.000 | 0.70 |
| 5 sources, no fading | **+12.6 ± 1.7** | 0.000 | 0.75 |
| 10 sources, no fading | **+30.4 ± 2.2** | 0.000 | 1.14 |

## QLFR-SR + notice vs QLFR + 1 retry

| Case | ΔPDR | Holm p | Energy |
|---|---|---|---|
| 2 sources, K = 9 | -0.1 ± 1.3 | 1.000 | 0.54 |
| 5 sources, K = 9 | +0.2 ± 0.8 | 1.000 | 0.55 |
| 10 sources, K = 9 | **+6.6 ± 1.4** | 0.000 | 0.65 |
| 2 sources, no fading | -2.5 ± 1.8 | 0.051 | 0.75 |
| 5 sources, no fading | -0.4 ± 0.8 | 0.858 | 0.65 |
| 10 sources, no fading | **+6.9 ± 2.5** | 0.001 | 0.67 |

