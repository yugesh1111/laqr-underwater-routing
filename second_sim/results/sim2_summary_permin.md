# Second simulator (uwsim2, tag `permin`) against ns-3, held-out seeds 0-9

300 nodes, 3 m/s, 50 rounds. Each comparison: one Holm family over its 6 cases. ΔPDR in points (mean ± 95% half-width); bold: Holm-adjusted p < 0.05. Energy: ratio of sensor energy.

Runs in this file: 240.

| Comparison | uwsim2 higher / lower (Holm) | uwsim2 ΔPDR range | uwsim2 energy | ns-3 higher / lower (Holm) | ns-3 ΔPDR range | ns-3 energy |
|---|---|---|---|---|---|---|
| LAQR-E+N vs QLFR | 6 / 0 of 6 | +6.6 to +27.5 | 0.63–1.09 | 6 / 0 of 6 | +6.3 to +27.4 | 0.65–1.07 |
| LAQR-E+N vs QLFR+R | 6 / 0 of 6 | +4.7 to +9.1 | 0.59–0.76 | 6 / 0 of 6 | +3.7 to +9.8 | 0.59–0.73 |
| LAQR-E+N vs LAQR-E | 4 / 0 of 6 | -1.3 to +8.1 | 0.72–0.83 | 4 / 0 of 6 | -0.3 to +7.6 | 0.72–0.83 |
| LAQR-E vs QLFR | 6 / 0 of 6 | +6.4 to +19.4 | 0.82–1.32 | 6 / 0 of 6 | +6.6 to +19.7 | 0.82–1.28 |
| LAQR-E vs QLFR+R | 4 / 0 of 6 | -0.1 to +6.5 | 0.77–1.06 | 4 / 0 of 6 | +0.0 to +6.1 | 0.75–1.01 |

## LAQR-E+N vs QLFR

| Case | uwsim2 ΔPDR | uwsim2 energy | ns-3 ΔPDR | ns-3 energy |
|---|---|---|---|---|
| 2 sources, K = 9 | **+6.6 ± 1.3** | 0.64 | **+6.3 ± 1.6** | 0.65 |
| 5 sources, K = 9 | **+10.4 ± 1.6** | 0.74 | **+11.7 ± 1.5** | 0.73 |
| 10 sources, K = 9 | **+25.4 ± 2.6** | 1.01 | **+25.1 ± 1.5** | 0.99 |
| 2 sources, no fading | **+7.1 ± 2.1** | 0.63 | **+7.4 ± 1.2** | 0.66 |
| 5 sources, no fading | **+10.8 ± 1.3** | 0.76 | **+13.5 ± 1.7** | 0.75 |
| 10 sources, no fading | **+27.5 ± 1.4** | 1.09 | **+27.4 ± 1.7** | 1.07 |

## LAQR-E+N vs QLFR+R

| Case | uwsim2 ΔPDR | uwsim2 energy | ns-3 ΔPDR | ns-3 energy |
|---|---|---|---|---|
| 2 sources, K = 9 | **+6.0 ± 1.8** | 0.59 | **+5.8 ± 1.4** | 0.59 |
| 5 sources, K = 9 | **+4.7 ± 1.2** | 0.61 | **+6.4 ± 1.1** | 0.63 |
| 10 sources, K = 9 | **+6.1 ± 1.5** | 0.66 | **+6.1 ± 1.1** | 0.66 |
| 2 sources, no fading | **+5.2 ± 2.2** | 0.75 | **+3.7 ± 2.0** | 0.70 |
| 5 sources, no fading | **+7.1 ± 0.5** | 0.76 | **+8.3 ± 0.7** | 0.73 |
| 10 sources, no fading | **+9.1 ± 1.8** | 0.73 | **+9.8 ± 1.2** | 0.73 |

## LAQR-E+N vs LAQR-E

| Case | uwsim2 ΔPDR | uwsim2 energy | ns-3 ΔPDR | ns-3 energy |
|---|---|---|---|---|
| 2 sources, K = 9 | +0.2 ± 1.3 | 0.77 | -0.3 ± 1.7 | 0.79 |
| 5 sources, K = 9 | **+2.6 ± 2.0** | 0.74 | **+2.2 ± 1.2** | 0.74 |
| 10 sources, K = 9 | **+6.3 ± 2.1** | 0.82 | **+6.1 ± 1.1** | 0.83 |
| 2 sources, no fading | -1.3 ± 1.9 | 0.75 | +0.7 ± 1.3 | 0.80 |
| 5 sources, no fading | **+1.8 ± 0.9** | 0.72 | **+2.9 ± 1.2** | 0.72 |
| 10 sources, no fading | **+8.1 ± 1.5** | 0.83 | **+7.6 ± 1.3** | 0.83 |

## LAQR-E vs QLFR

| Case | uwsim2 ΔPDR | uwsim2 energy | ns-3 ΔPDR | ns-3 energy |
|---|---|---|---|---|
| 2 sources, K = 9 | **+6.4 ± 1.2** | 0.82 | **+6.6 ± 1.1** | 0.82 |
| 5 sources, K = 9 | **+7.7 ± 2.3** | 1.00 | **+9.6 ± 1.3** | 0.99 |
| 10 sources, K = 9 | **+19.1 ± 2.7** | 1.23 | **+19.0 ± 1.4** | 1.19 |
| 2 sources, no fading | **+8.4 ± 1.2** | 0.84 | **+6.7 ± 1.4** | 0.83 |
| 5 sources, no fading | **+8.9 ± 1.9** | 1.07 | **+10.6 ± 2.0** | 1.03 |
| 10 sources, no fading | **+19.4 ± 1.8** | 1.32 | **+19.7 ± 1.6** | 1.28 |

## LAQR-E vs QLFR+R

| Case | uwsim2 ΔPDR | uwsim2 energy | ns-3 ΔPDR | ns-3 energy |
|---|---|---|---|---|
| 2 sources, K = 9 | **+5.8 ± 1.4** | 0.77 | **+6.1 ± 1.8** | 0.75 |
| 5 sources, K = 9 | **+2.1 ± 1.5** | 0.82 | **+4.2 ± 1.1** | 0.84 |
| 10 sources, K = 9 | -0.1 ± 2.1 | 0.81 | +0.0 ± 1.6 | 0.79 |
| 2 sources, no fading | **+6.5 ± 1.5** | 1.00 | +3.0 ± 2.6 | 0.88 |
| 5 sources, no fading | **+5.2 ± 1.0** | 1.06 | **+5.4 ± 1.2** | 1.01 |
| 10 sources, no fading | +1.1 ± 2.0 | 0.89 | **+2.1 ± 1.2** | 0.87 |

## Mean delivery and sensor energy per case (uwsim2)

| Case | QLFR | QLFR+R | LAQR-E | LAQR-E+N |
|---|---|---|---|---|
| 2 sources, K = 9 | 0.894 / 2877 J | 0.900 / 3084 J | 0.958 / 2366 J | 0.960 / 1828 J |
| 5 sources, K = 9 | 0.843 / 4107 J | 0.899 / 4994 J | 0.920 / 4105 J | 0.946 / 3020 J |
| 10 sources, K = 9 | 0.611 / 4615 J | 0.803 / 7040 J | 0.802 / 5682 J | 0.864 / 4670 J |
| 2 sources, no fading | 0.900 / 2743 J | 0.919 / 2319 J | 0.984 / 2306 J | 0.971 / 1723 J |
| 5 sources, no fading | 0.862 / 4295 J | 0.899 / 4362 J | 0.951 / 4583 J | 0.970 / 3278 J |
| 10 sources, no fading | 0.614 / 4800 J | 0.798 / 7133 J | 0.808 / 6323 J | 0.889 / 5225 J |
