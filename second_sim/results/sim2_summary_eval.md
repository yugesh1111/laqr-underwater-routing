# Second simulator (uwsim2, tag `eval`) against ns-3, held-out seeds 0-9

300 nodes, 3 m/s, 50 rounds. Each comparison: one Holm family over its 6 cases. ΔPDR in points (mean ± 95% half-width); bold: Holm-adjusted p < 0.05. Energy: ratio of sensor energy.

Runs in this file: 65.

| Comparison | uwsim2 higher / lower (Holm) | uwsim2 ΔPDR range | uwsim2 energy | ns-3 higher / lower (Holm) | ns-3 ΔPDR range | ns-3 energy |
|---|---|---|---|---|---|---|
| LAQR-E+N vs QLFR | 3 / 0 of 6 | +6.0 to +24.6 | 0.62–1.02 | 6 / 0 of 6 | +6.3 to +27.4 | 0.65–1.07 |
| LAQR-E+N vs QLFR+R | 1 / 0 of 6 | +4.3 to +8.0 | 0.57–0.75 | 6 / 0 of 6 | +3.7 to +9.8 | 0.59–0.73 |
| LAQR-E+N vs LAQR-E | 0 / 0 of 6 | -0.3 to +6.2 | 0.66–0.80 | 4 / 0 of 6 | -0.3 to +7.6 | 0.72–0.83 |
| LAQR-E vs QLFR | 4 / 0 of 6 | +5.7 to +18.7 | 0.79–1.28 | 6 / 0 of 6 | +6.6 to +19.7 | 0.82–1.28 |
| LAQR-E vs QLFR+R | 1 / 0 of 6 | -1.3 to +6.7 | 0.73–1.12 | 4 / 0 of 6 | +0.0 to +6.1 | 0.75–1.01 |

## LAQR-E+N vs QLFR

| Case | uwsim2 ΔPDR | uwsim2 energy | ns-3 ΔPDR | ns-3 energy |
|---|---|---|---|---|
| 2 sources, K = 9 | +6.0 ± 4.3 | 0.62 | **+6.3 ± 1.6** | 0.65 |
| 5 sources, K = 9 | **+8.8 ± 3.0** | 0.73 | **+11.7 ± 1.5** | 0.73 |
| 10 sources, K = 9 | +21.4 ± 45.7 | 0.98 | **+25.1 ± 1.5** | 0.99 |
| 2 sources, no fading | **+7.7 ± 1.4** | 0.69 | **+7.4 ± 1.2** | 0.66 |
| 5 sources, no fading | **+11.1 ± 1.5** | 0.68 | **+13.5 ± 1.7** | 0.75 |
| 10 sources, no fading | +24.6 ± 35.6 | 1.02 | **+27.4 ± 1.7** | 1.07 |

## LAQR-E+N vs QLFR+R

| Case | uwsim2 ΔPDR | uwsim2 energy | ns-3 ΔPDR | ns-3 energy |
|---|---|---|---|---|
| 2 sources, K = 9 | +5.7 ± 5.7 | 0.57 | **+5.8 ± 1.4** | 0.59 |
| 5 sources, K = 9 | +4.9 ± 4.5 | 0.63 | **+6.4 ± 1.1** | 0.63 |
| 10 sources, K = 9 | +4.9 ± 36.8 | 0.63 | **+6.1 ± 1.1** | 0.66 |
| 2 sources, no fading | +4.3 ± 8.0 | 0.75 | **+3.7 ± 2.0** | 0.70 |
| 5 sources, no fading | **+8.0 ± 3.0** | 0.74 | **+8.3 ± 0.7** | 0.73 |
| 10 sources, no fading | +6.4 ± 15.2 | 0.70 | **+9.8 ± 1.2** | 0.73 |

## LAQR-E+N vs LAQR-E

| Case | uwsim2 ΔPDR | uwsim2 energy | ns-3 ΔPDR | ns-3 energy |
|---|---|---|---|---|
| 2 sources, K = 9 | +0.3 ± 5.2 | 0.78 | -0.3 ± 1.7 | 0.79 |
| 5 sources, K = 9 | +1.2 ± 3.0 | 0.74 | **+2.2 ± 1.2** | 0.74 |
| 10 sources, K = 9 | +6.2 ± 22.9 | 0.80 | **+6.1 ± 1.1** | 0.83 |
| 2 sources, no fading | -0.3 ± 5.2 | 0.74 | +0.7 ± 1.3 | 0.80 |
| 5 sources, no fading | +1.3 ± 1.5 | 0.66 | **+2.9 ± 1.2** | 0.72 |
| 10 sources, no fading | +5.9 ± 1.3 | 0.79 | **+7.6 ± 1.3** | 0.83 |

## LAQR-E vs QLFR

| Case | uwsim2 ΔPDR | uwsim2 energy | ns-3 ΔPDR | ns-3 energy |
|---|---|---|---|---|
| 2 sources, K = 9 | **+5.7 ± 1.4** | 0.79 | **+6.6 ± 1.1** | 0.82 |
| 5 sources, K = 9 | **+7.6 ± 0.0** | 0.99 | **+9.6 ± 1.3** | 0.99 |
| 10 sources, K = 9 | +15.2 ± 22.9 | 1.22 | **+19.0 ± 1.4** | 1.19 |
| 2 sources, no fading | **+8.0 ± 4.3** | 0.94 | **+6.7 ± 1.4** | 0.83 |
| 5 sources, no fading | **+9.7 ± 1.5** | 1.03 | **+10.6 ± 2.0** | 1.03 |
| 10 sources, no fading | +18.7 ± 36.8 | 1.28 | **+19.7 ± 1.6** | 1.28 |

## LAQR-E vs QLFR+R

| Case | uwsim2 ΔPDR | uwsim2 energy | ns-3 ΔPDR | ns-3 energy |
|---|---|---|---|---|
| 2 sources, K = 9 | **+5.3 ± 1.4** | 0.73 | **+6.1 ± 1.8** | 0.75 |
| 5 sources, K = 9 | +3.7 ± 6.6 | 0.85 | **+4.2 ± 1.1** | 0.84 |
| 10 sources, K = 9 | -1.3 ± 14.0 | 0.79 | +0.0 ± 1.6 | 0.79 |
| 2 sources, no fading | +4.7 ± 3.8 | 1.02 | +3.0 ± 2.6 | 0.88 |
| 5 sources, no fading | +6.7 ± 4.1 | 1.12 | **+5.4 ± 1.2** | 1.01 |
| 10 sources, no fading | +0.5 ± 16.5 | 0.88 | **+2.1 ± 1.2** | 0.87 |

## Mean delivery and sensor energy per case (uwsim2)

| Case | QLFR | QLFR+R | LAQR-E | LAQR-E+N |
|---|---|---|---|---|
| 2 sources, K = 9 | 0.900 / 2869 J | 0.903 / 3130 J | 0.957 / 2274 J | 0.960 / 1774 J |
| 5 sources, K = 9 | 0.857 / 4104 J | 0.896 / 4799 J | 0.933 / 4059 J | 0.945 / 2989 J |
| 10 sources, K = 9 | 0.665 / 4689 J | 0.837 / 7270 J | 0.824 / 5749 J | 0.886 / 4602 J |
| 2 sources, no fading | 0.907 / 2403 J | 0.940 / 2195 J | 0.987 / 2247 J | 0.983 / 1648 J |
| 5 sources, no fading | 0.865 / 4395 J | 0.896 / 4092 J | 0.963 / 4549 J | 0.976 / 2995 J |
| 10 sources, no fading | 0.667 / 4942 J | 0.849 / 7197 J | 0.854 / 6336 J | 0.913 / 5025 J |
