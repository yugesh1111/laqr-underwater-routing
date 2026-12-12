# Second simulator (uwsim2, tag `eval`) against ns-3, held-out seeds 0-9

300 nodes, 3 m/s, 50 rounds. Each comparison: one Holm family over its 6 cases. ΔPDR in points (mean ± 95% half-width); bold: Holm-adjusted p < 0.05. Energy: ratio of sensor energy.

Runs in this file: 240.

| Comparison | uwsim2 higher / lower (Holm) | uwsim2 ΔPDR range | uwsim2 energy | ns-3 higher / lower (Holm) | ns-3 ΔPDR range | ns-3 energy |
|---|---|---|---|---|---|---|
| LAQR-E+N vs QLFR | 6 / 0 of 6 | +5.0 to +23.9 | 0.62–1.04 | 6 / 0 of 6 | +6.3 to +27.4 | 0.65–1.07 |
| LAQR-E+N vs QLFR+R | 6 / 0 of 6 | +4.4 to +8.3 | 0.56–0.74 | 6 / 0 of 6 | +3.7 to +9.8 | 0.59–0.73 |
| LAQR-E+N vs LAQR-E | 4 / 1 of 6 | -1.5 to +6.3 | 0.71–0.82 | 4 / 0 of 6 | -0.3 to +7.6 | 0.72–0.83 |
| LAQR-E vs QLFR | 6 / 0 of 6 | +4.6 to +17.5 | 0.82–1.30 | 6 / 0 of 6 | +6.6 to +19.7 | 0.82–1.28 |
| LAQR-E vs QLFR+R | 4 / 0 of 6 | -0.7 to +6.1 | 0.74–1.03 | 4 / 0 of 6 | +0.0 to +6.1 | 0.75–1.01 |

## LAQR-E+N vs QLFR

| Case | uwsim2 ΔPDR | uwsim2 energy | ns-3 ΔPDR | ns-3 energy |
|---|---|---|---|---|
| 2 sources, K = 9 | **+5.0 ± 2.0** | 0.62 | **+6.3 ± 1.6** | 0.65 |
| 5 sources, K = 9 | **+9.9 ± 1.9** | 0.73 | **+11.7 ± 1.5** | 0.73 |
| 10 sources, K = 9 | **+22.4 ± 2.5** | 0.99 | **+25.1 ± 1.5** | 0.99 |
| 2 sources, no fading | **+6.1 ± 1.7** | 0.67 | **+7.4 ± 1.2** | 0.66 |
| 5 sources, no fading | **+11.3 ± 1.1** | 0.73 | **+13.5 ± 1.7** | 0.75 |
| 10 sources, no fading | **+23.9 ± 1.8** | 1.04 | **+27.4 ± 1.7** | 1.07 |

## LAQR-E+N vs QLFR+R

| Case | uwsim2 ΔPDR | uwsim2 energy | ns-3 ΔPDR | ns-3 energy |
|---|---|---|---|---|
| 2 sources, K = 9 | **+5.0 ± 1.4** | 0.56 | **+5.8 ± 1.4** | 0.59 |
| 5 sources, K = 9 | **+5.3 ± 0.9** | 0.62 | **+6.4 ± 1.1** | 0.63 |
| 10 sources, K = 9 | **+4.4 ± 2.1** | 0.65 | **+6.1 ± 1.1** | 0.66 |
| 2 sources, no fading | **+4.6 ± 2.1** | 0.68 | **+3.7 ± 2.0** | 0.70 |
| 5 sources, no fading | **+7.9 ± 0.7** | 0.74 | **+8.3 ± 0.7** | 0.73 |
| 10 sources, no fading | **+8.3 ± 2.0** | 0.71 | **+9.8 ± 1.2** | 0.73 |

## LAQR-E+N vs LAQR-E

| Case | uwsim2 ΔPDR | uwsim2 energy | ns-3 ΔPDR | ns-3 energy |
|---|---|---|---|---|
| 2 sources, K = 9 | +0.4 ± 1.6 | 0.76 | -0.3 ± 1.7 | 0.79 |
| 5 sources, K = 9 | **+1.7 ± 0.8** | 0.74 | **+2.2 ± 1.2** | 0.74 |
| 10 sources, K = 9 | **+5.1 ± 2.3** | 0.82 | **+6.1 ± 1.1** | 0.83 |
| 2 sources, no fading | **-1.5 ± 1.2** | 0.76 | +0.7 ± 1.3 | 0.80 |
| 5 sources, no fading | **+1.9 ± 1.1** | 0.71 | **+2.9 ± 1.2** | 0.72 |
| 10 sources, no fading | **+6.3 ± 1.1** | 0.80 | **+7.6 ± 1.3** | 0.83 |

## LAQR-E vs QLFR

| Case | uwsim2 ΔPDR | uwsim2 energy | ns-3 ΔPDR | ns-3 energy |
|---|---|---|---|---|
| 2 sources, K = 9 | **+4.6 ± 2.2** | 0.82 | **+6.6 ± 1.1** | 0.82 |
| 5 sources, K = 9 | **+8.2 ± 2.2** | 0.99 | **+9.6 ± 1.3** | 0.99 |
| 10 sources, K = 9 | **+17.3 ± 1.4** | 1.21 | **+19.0 ± 1.4** | 1.19 |
| 2 sources, no fading | **+7.6 ± 1.4** | 0.88 | **+6.7 ± 1.4** | 0.83 |
| 5 sources, no fading | **+9.4 ± 1.3** | 1.02 | **+10.6 ± 2.0** | 1.03 |
| 10 sources, no fading | **+17.5 ± 1.6** | 1.30 | **+19.7 ± 1.6** | 1.28 |

## LAQR-E vs QLFR+R

| Case | uwsim2 ΔPDR | uwsim2 energy | ns-3 ΔPDR | ns-3 energy |
|---|---|---|---|---|
| 2 sources, K = 9 | **+4.6 ± 1.7** | 0.74 | **+6.1 ± 1.8** | 0.75 |
| 5 sources, K = 9 | **+3.6 ± 1.2** | 0.84 | **+4.2 ± 1.1** | 0.84 |
| 10 sources, K = 9 | -0.7 ± 1.9 | 0.79 | +0.0 ± 1.6 | 0.79 |
| 2 sources, no fading | **+6.1 ± 1.5** | 0.89 | +3.0 ± 2.6 | 0.88 |
| 5 sources, no fading | **+6.0 ± 1.5** | 1.03 | **+5.4 ± 1.2** | 1.01 |
| 10 sources, no fading | +2.0 ± 1.8 | 0.88 | **+2.1 ± 1.2** | 0.87 |

## Mean delivery and sensor energy per case (uwsim2)

| Case | QLFR | QLFR+R | LAQR-E | LAQR-E+N |
|---|---|---|---|---|
| 2 sources, K = 9 | 0.899 / 2884 J | 0.899 / 3192 J | 0.945 / 2366 J | 0.949 / 1795 J |
| 5 sources, K = 9 | 0.855 / 4096 J | 0.900 / 4838 J | 0.937 / 4069 J | 0.954 / 2997 J |
| 10 sources, K = 9 | 0.654 / 4690 J | 0.834 / 7122 J | 0.827 / 5659 J | 0.878 / 4630 J |
| 2 sources, no fading | 0.907 / 2532 J | 0.922 / 2503 J | 0.983 / 2203 J | 0.968 / 1674 J |
| 5 sources, no fading | 0.866 / 4352 J | 0.900 / 4302 J | 0.960 / 4420 J | 0.979 / 3154 J |
| 10 sources, no fading | 0.667 / 4954 J | 0.822 / 7261 J | 0.842 / 6422 J | 0.906 / 5132 J |
