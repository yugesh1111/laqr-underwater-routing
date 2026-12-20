# The fair comparison under harder conditions (held-out seeds 0-9)

**QLFR + every add-on, no cap:** QLFR with 2 retries, retry suppression, progress memory, delivery notices and sparse beacons, and no 0.90 delivery cap. Bold: Holm-adjusted p < 0.05.

| Condition | Comparison | Higher / lower (Holm) | ΔPDR range (pts) | Mean ΔPDR (pts) | Energy ratio | Mean delay difference (s) |
|---|---|---|---|---|---|---|
| Carrier sensing (UanMacCw), 16 cases | LAQR-E full vs QLFR + every add-on, no cap | **0 / 5** | -4.4 to -0.0 | -1.4 | 0.90–1.00 | +0.24 |
| Carrier sensing (UanMacCw), 16 cases | LAQR-E full, longer lists vs QLFR + every add-on, no cap | **0 / 0** | -0.6 to +1.3 | +0.4 | 0.98–1.02 | +0.05 |
| Carrier sensing (UanMacCw), 16 cases | LAQR-E full, longer lists vs LAQR-E full | **10 / 0** | +0.5 to +4.6 | +1.9 | 1.02–1.09 | -0.19 |
| Larger networks, fewer or more sinks, 8 cases | LAQR-E full vs QLFR + every add-on, no cap | **0 / 1** | -2.7 to +0.0 | -1.1 | 0.92–1.00 | +0.20 |
| Larger networks, fewer or more sinks, 8 cases | LAQR-E full, longer lists vs QLFR + every add-on, no cap | **1 / 0** | +0.1 to +1.6 | +0.7 | 0.99–1.02 | +0.05 |
| Larger networks, fewer or more sinks, 8 cases | LAQR-E full, longer lists vs LAQR-E full | **3 / 0** | +0.2 to +3.8 | +1.8 | 1.02–1.09 | -0.15 |
| Channels recorded at sea, 21 cases | LAQR-E full vs QLFR + every add-on, no cap | **0 / 3** | -3.2 to +0.0 | -1.4 | 0.91–1.01 | +0.25 |
| Channels recorded at sea, 21 cases | LAQR-E full, longer lists vs QLFR + every add-on, no cap | **0 / 0** | -0.3 to +1.6 | +0.4 | 0.97–1.03 | +0.04 |
| Channels recorded at sea, 21 cases | LAQR-E full, longer lists vs LAQR-E full | **12 / 0** | +0.8 to +3.1 | +1.8 | 1.01–1.09 | -0.21 |

## Carrier sensing (UanMacCw), 16 cases: LAQR-E full vs QLFR + every add-on, no cap

| Case | Delivery | ΔPDR (pts) | Holm p | Energy ratio |
|---|---|---|---|---|
| density, desync, K = 9 | 0.944 vs 0.957 | **-1.3 ± 0.8** | 0.045 | **0.97 ± 0.01** |
| density, sync, K = 9 | 0.940 vs 0.949 | -0.9 ± 0.6 | 0.087 | **0.98 ± 0.01** |
| 1 sources, K = 9 | 0.952 vs 0.992 | **-4.0 ± 1.9** | 0.015 | **0.97 ± 0.01** |
| 2 sources, K = 9 | 0.958 vs 0.990 | **-3.2 ± 1.1** | 0.002 | **0.97 ± 0.02** |
| 5 sources, K = 9 | 0.974 vs 0.984 | -1.1 ± 0.9 | 0.194 | **0.98 ± 0.01** |
| 10 sources, K = 9 | 0.946 vs 0.947 | -0.0 ± 0.9 | 0.924 | 0.99 ± 0.01 |
| 1 m/s, K = 9 | 0.988 vs 0.992 | -0.3 ± 0.9 | 0.915 | **0.97 ± 0.01** |
| 5 m/s, K = 9 | 0.953 vs 0.968 | -1.5 ± 1.6 | 0.335 | **0.97 ± 0.02** |
| density, desync, no fading | 0.953 vs 0.964 | **-1.2 ± 0.4** | 0.003 | **0.93 ± 0.01** |
| density, sync, no fading | 0.947 vs 0.955 | **-0.8 ± 0.4** | 0.035 | **0.96 ± 0.01** |
| 1 sources, no fading | 0.948 vs 0.992 | -4.4 ± 3.7 | 0.194 | **0.94 ± 0.01** |
| 2 sources, no fading | 0.977 vs 0.992 | -1.5 ± 1.1 | 0.119 | **0.90 ± 0.02** |
| 5 sources, no fading | 0.984 vs 0.995 | -1.1 ± 0.8 | 0.131 | **0.93 ± 0.01** |
| 10 sources, no fading | 0.954 vs 0.960 | -0.6 ± 0.9 | 0.705 | 1.00 ± 0.02 |
| 1 m/s, no fading | 0.994 vs 0.997 | -0.3 ± 0.5 | 0.771 | **0.92 ± 0.02** |
| 5 m/s, no fading | 0.973 vs 0.983 | -1.0 ± 1.1 | 0.335 | **0.95 ± 0.02** |

## Carrier sensing (UanMacCw), 16 cases: LAQR-E full, longer lists vs QLFR + every add-on, no cap

| Case | Delivery | ΔPDR (pts) | Holm p | Energy ratio |
|---|---|---|---|---|
| density, desync, K = 9 | 0.960 vs 0.957 | +0.3 ± 0.7 | 1.000 | 1.00 ± 0.01 |
| density, sync, K = 9 | 0.957 vs 0.949 | +0.8 ± 0.5 | 0.143 | 1.01 ± 0.01 |
| 1 sources, K = 9 | 0.986 vs 0.992 | -0.6 ± 1.4 | 1.000 | **0.99 ± 0.01** |
| 2 sources, K = 9 | 0.991 vs 0.990 | +0.1 ± 0.7 | 1.000 | 0.99 ± 0.02 |
| 5 sources, K = 9 | 0.990 vs 0.984 | +0.6 ± 0.8 | 1.000 | 1.02 ± 0.02 |
| 10 sources, K = 9 | 0.954 vs 0.947 | +0.7 ± 1.1 | 1.000 | **1.02 ± 0.02** |
| 1 m/s, K = 9 | 0.998 vs 0.992 | +0.6 ± 0.6 | 0.802 | 1.00 ± 0.01 |
| 5 m/s, K = 9 | 0.982 vs 0.968 | +1.3 ± 1.1 | 0.400 | 1.00 ± 0.02 |
| density, desync, no fading | 0.966 vs 0.964 | +0.2 ± 0.5 | 1.000 | 1.00 ± 0.01 |
| density, sync, no fading | 0.959 vs 0.955 | +0.4 ± 0.4 | 0.750 | 1.00 ± 0.01 |
| 1 sources, no fading | 0.994 vs 0.992 | +0.2 ± 0.8 | 1.000 | 0.99 ± 0.02 |
| 2 sources, no fading | 0.997 vs 0.992 | +0.5 ± 0.6 | 1.000 | **0.98 ± 0.01** |
| 5 sources, no fading | 0.997 vs 0.995 | +0.2 ± 0.4 | 1.000 | 1.00 ± 0.02 |
| 10 sources, no fading | 0.968 vs 0.960 | +0.7 ± 1.1 | 1.000 | **1.02 ± 0.01** |
| 1 m/s, no fading | 0.999 vs 0.997 | +0.2 ± 0.4 | 1.000 | 1.00 ± 0.02 |
| 5 m/s, no fading | 0.990 vs 0.983 | +0.7 ± 0.8 | 1.000 | 1.00 ± 0.01 |

## Carrier sensing (UanMacCw), 16 cases: LAQR-E full, longer lists vs LAQR-E full

| Case | Delivery | ΔPDR (pts) | Holm p | Energy ratio |
|---|---|---|---|---|
| density, desync, K = 9 | 0.960 vs 0.944 | **+1.6 ± 0.5** | 0.001 | **1.03 ± 0.01** |
| density, sync, K = 9 | 0.957 vs 0.940 | **+1.7 ± 0.2** | 0.000 | **1.03 ± 0.01** |
| 1 sources, K = 9 | 0.986 vs 0.952 | **+3.4 ± 2.1** | 0.040 | **1.02 ± 0.00** |
| 2 sources, K = 9 | 0.991 vs 0.958 | **+3.3 ± 1.3** | 0.004 | **1.03 ± 0.01** |
| 5 sources, K = 9 | 0.990 vs 0.974 | **+1.6 ± 0.8** | 0.016 | **1.03 ± 0.02** |
| 10 sources, K = 9 | 0.954 vs 0.946 | +0.7 ± 0.7 | 0.087 | **1.03 ± 0.02** |
| 1 m/s, K = 9 | 0.998 vs 0.988 | +0.9 ± 0.6 | 0.055 | **1.04 ± 0.02** |
| 5 m/s, K = 9 | 0.982 vs 0.953 | +2.8 ± 1.9 | 0.055 | **1.03 ± 0.01** |
| density, desync, no fading | 0.966 vs 0.953 | **+1.3 ± 0.5** | 0.003 | **1.07 ± 0.01** |
| density, sync, no fading | 0.959 vs 0.947 | **+1.2 ± 0.5** | 0.003 | **1.05 ± 0.01** |
| 1 sources, no fading | 0.994 vs 0.948 | +4.6 ± 3.9 | 0.075 | **1.05 ± 0.01** |
| 2 sources, no fading | 0.997 vs 0.977 | **+2.0 ± 0.9** | 0.007 | **1.09 ± 0.02** |
| 5 sources, no fading | 0.997 vs 0.984 | **+1.3 ± 0.7** | 0.020 | **1.08 ± 0.02** |
| 10 sources, no fading | 0.968 vs 0.954 | +1.3 ± 1.3 | 0.087 | **1.03 ± 0.01** |
| 1 m/s, no fading | 0.999 vs 0.994 | +0.5 ± 0.4 | 0.072 | **1.09 ± 0.02** |
| 5 m/s, no fading | 0.990 vs 0.973 | **+1.7 ± 1.0** | 0.022 | **1.06 ± 0.02** |

## Larger networks, fewer or more sinks, 8 cases: LAQR-E full vs QLFR + every add-on, no cap

| Case | Delivery | ΔPDR (pts) | Holm p | Energy ratio |
|---|---|---|---|---|
| 1,000 nodes, 750 m, 11 sinks, K = 9 | 0.974 vs 0.976 | -0.2 ± 1.4 | 1.000 | **0.95 ± 0.02** |
| 300 nodes, 1 sink, K = 9 | 0.826 vs 0.847 | -2.2 ± 2.2 | 0.153 | 1.00 ± 0.02 |
| 300 nodes, 3 sinks, K = 9 | 0.960 vs 0.968 | -0.8 ± 0.7 | 0.100 | 0.99 ± 0.02 |
| 300 nodes, 10 sinks, K = 9 | 0.981 vs 0.991 | -1.0 ± 0.8 | 0.100 | **0.98 ± 0.01** |
| 1,000 nodes, 750 m, 11 sinks, no fading | 0.980 vs 0.980 | +0.0 ± 0.6 | 1.000 | **0.92 ± 0.02** |
| 300 nodes, 1 sink, no fading | 0.850 vs 0.876 | -2.7 ± 2.1 | 0.100 | **0.95 ± 0.02** |
| 300 nodes, 3 sinks, no fading | 0.969 vs 0.979 | -1.0 ± 0.8 | 0.086 | **0.95 ± 0.02** |
| 300 nodes, 10 sinks, no fading | 0.989 vs 0.997 | **-0.8 ± 0.5** | 0.030 | **0.92 ± 0.02** |

## Larger networks, fewer or more sinks, 8 cases: LAQR-E full, longer lists vs QLFR + every add-on, no cap

| Case | Delivery | ΔPDR (pts) | Holm p | Energy ratio |
|---|---|---|---|---|
| 1,000 nodes, 750 m, 11 sinks, K = 9 | 0.982 vs 0.976 | +0.6 ± 1.2 | 1.000 | 0.99 ± 0.02 |
| 300 nodes, 1 sink, K = 9 | 0.864 vs 0.847 | +1.6 ± 1.6 | 0.306 | **1.02 ± 0.01** |
| 300 nodes, 3 sinks, K = 9 | 0.982 vs 0.968 | **+1.4 ± 0.8** | 0.031 | 1.01 ± 0.02 |
| 300 nodes, 10 sinks, K = 9 | 0.997 vs 0.991 | +0.6 ± 0.5 | 0.239 | **1.01 ± 0.01** |
| 1,000 nodes, 750 m, 11 sinks, no fading | 0.982 vs 0.980 | +0.2 ± 0.6 | 1.000 | 1.00 ± 0.02 |
| 300 nodes, 1 sink, no fading | 0.883 vs 0.876 | +0.7 ± 2.1 | 1.000 | 1.00 ± 0.02 |
| 300 nodes, 3 sinks, no fading | 0.983 vs 0.979 | +0.4 ± 0.6 | 0.839 | 1.01 ± 0.02 |
| 300 nodes, 10 sinks, no fading | 0.998 vs 0.997 | +0.1 ± 0.3 | 1.000 | 1.01 ± 0.01 |

## Larger networks, fewer or more sinks, 8 cases: LAQR-E full, longer lists vs LAQR-E full

| Case | Delivery | ΔPDR (pts) | Holm p | Energy ratio |
|---|---|---|---|---|
| 1,000 nodes, 750 m, 11 sinks, K = 9 | 0.982 vs 0.974 | +0.8 ± 0.7 | 0.082 | **1.04 ± 0.01** |
| 300 nodes, 1 sink, K = 9 | 0.864 vs 0.826 | **+3.8 ± 1.9** | 0.007 | **1.02 ± 0.02** |
| 300 nodes, 3 sinks, K = 9 | 0.982 vs 0.960 | **+2.3 ± 0.9** | 0.002 | 1.02 ± 0.02 |
| 300 nodes, 10 sinks, K = 9 | 0.997 vs 0.981 | **+1.6 ± 0.5** | 0.001 | **1.03 ± 0.01** |
| 1,000 nodes, 750 m, 11 sinks, no fading | 0.982 vs 0.980 | +0.2 ± 0.6 | 0.440 | **1.09 ± 0.03** |
| 300 nodes, 1 sink, no fading | 0.883 vs 0.850 | +3.4 ± 2.9 | 0.082 | **1.06 ± 0.02** |
| 300 nodes, 3 sinks, no fading | 0.983 vs 0.969 | +1.4 ± 1.1 | 0.056 | **1.07 ± 0.02** |
| 300 nodes, 10 sinks, no fading | 0.998 vs 0.989 | +0.9 ± 0.6 | 0.051 | **1.09 ± 0.02** |

## Channels recorded at sea, 21 cases: LAQR-E full vs QLFR + every add-on, no cap

| Case | Delivery | ΔPDR (pts) | Holm p | Energy ratio |
|---|---|---|---|---|
| Singapore, 0.1–0.4 km, 2 sources | 0.963 vs 0.995 | **-3.2 ± 1.4** | 0.011 | **0.94 ± 0.01** |
| Norway, 0.27 km, 2 sources | 0.971 vs 0.992 | -2.1 ± 1.6 | 0.168 | **0.91 ± 0.01** |
| N. Atlantic, 1 km, 2 sources | 0.967 vs 0.991 | -2.4 ± 1.4 | 0.079 | **0.93 ± 0.02** |
| N. Atlantic, 3–7 km, 2 sources | 0.964 vs 0.991 | -2.7 ± 1.8 | 0.135 | **0.93 ± 0.02** |
| Hawaii, 7 km, 2 sources | 0.968 vs 0.990 | -2.2 ± 2.2 | 0.316 | **0.92 ± 0.01** |
| Mariana Trench, 8.7 km, 2 sources | 0.966 vs 0.994 | -2.8 ± 1.8 | 0.108 | **0.91 ± 0.01** |
| Japan, 14 km, 2 sources | 0.972 vs 0.994 | -2.2 ± 2.0 | 0.286 | **0.91 ± 0.02** |
| Singapore, 0.1–0.4 km, 5 sources | 0.969 vs 0.988 | **-2.0 ± 0.7** | 0.003 | **0.97 ± 0.01** |
| Norway, 0.27 km, 5 sources | 0.986 vs 0.995 | -0.8 ± 0.6 | 0.161 | **0.94 ± 0.02** |
| N. Atlantic, 1 km, 5 sources | 0.980 vs 0.992 | -1.2 ± 0.7 | 0.079 | **0.97 ± 0.01** |
| N. Atlantic, 3–7 km, 5 sources | 0.975 vs 0.991 | **-1.6 ± 0.9** | 0.041 | **0.95 ± 0.01** |
| Hawaii, 7 km, 5 sources | 0.975 vs 0.989 | -1.4 ± 1.1 | 0.178 | **0.95 ± 0.01** |
| Mariana Trench, 8.7 km, 5 sources | 0.986 vs 0.994 | -0.8 ± 0.7 | 0.268 | **0.93 ± 0.02** |
| Japan, 14 km, 5 sources | 0.984 vs 0.992 | -0.9 ± 0.6 | 0.135 | **0.94 ± 0.02** |
| Singapore, 0.1–0.4 km, 10 sources | 0.941 vs 0.953 | -1.2 ± 1.2 | 0.316 | 1.01 ± 0.02 |
| Norway, 0.27 km, 10 sources | 0.958 vs 0.958 | -0.0 ± 0.9 | 1.000 | 1.01 ± 0.01 |
| N. Atlantic, 1 km, 10 sources | 0.945 vs 0.953 | -0.8 ± 1.3 | 0.902 | 1.00 ± 0.01 |
| N. Atlantic, 3–7 km, 10 sources | 0.950 vs 0.953 | -0.3 ± 0.8 | 1.000 | **1.01 ± 0.01** |
| Hawaii, 7 km, 10 sources | 0.949 vs 0.948 | +0.0 ± 0.7 | 1.000 | 1.00 ± 0.02 |
| Mariana Trench, 8.7 km, 10 sources | 0.953 vs 0.958 | -0.4 ± 0.6 | 0.686 | 1.00 ± 0.01 |
| Japan, 14 km, 10 sources | 0.949 vs 0.959 | -1.0 ± 0.8 | 0.192 | 0.99 ± 0.02 |

## Channels recorded at sea, 21 cases: LAQR-E full, longer lists vs QLFR + every add-on, no cap

| Case | Delivery | ΔPDR (pts) | Holm p | Energy ratio |
|---|---|---|---|---|
| Singapore, 0.1–0.4 km, 2 sources | 0.992 vs 0.995 | -0.3 ± 0.7 | 1.000 | **0.98 ± 0.01** |
| Norway, 0.27 km, 2 sources | 0.995 vs 0.992 | +0.3 ± 0.5 | 1.000 | **0.97 ± 0.01** |
| N. Atlantic, 1 km, 2 sources | 0.990 vs 0.991 | -0.1 ± 0.7 | 1.000 | **0.98 ± 0.01** |
| N. Atlantic, 3–7 km, 2 sources | 0.994 vs 0.991 | +0.3 ± 0.8 | 1.000 | **0.97 ± 0.01** |
| Hawaii, 7 km, 2 sources | 0.993 vs 0.990 | +0.3 ± 0.8 | 1.000 | **0.98 ± 0.02** |
| Mariana Trench, 8.7 km, 2 sources | 0.997 vs 0.994 | +0.3 ± 0.6 | 1.000 | 0.99 ± 0.01 |
| Japan, 14 km, 2 sources | 0.996 vs 0.994 | +0.2 ± 0.5 | 1.000 | 0.99 ± 0.01 |
| Singapore, 0.1–0.4 km, 5 sources | 0.988 vs 0.988 | -0.0 ± 0.6 | 1.000 | 1.01 ± 0.02 |
| Norway, 0.27 km, 5 sources | 0.995 vs 0.995 | +0.0 ± 0.3 | 1.000 | 1.01 ± 0.02 |
| N. Atlantic, 1 km, 5 sources | 0.994 vs 0.992 | +0.2 ± 0.5 | 1.000 | 1.00 ± 0.02 |
| N. Atlantic, 3–7 km, 5 sources | 0.994 vs 0.991 | +0.3 ± 0.4 | 1.000 | 1.00 ± 0.01 |
| Hawaii, 7 km, 5 sources | 0.995 vs 0.989 | +0.6 ± 0.4 | 0.173 | 1.00 ± 0.01 |
| Mariana Trench, 8.7 km, 5 sources | 0.996 vs 0.994 | +0.2 ± 0.5 | 1.000 | **0.98 ± 0.02** |
| Japan, 14 km, 5 sources | 0.996 vs 0.992 | +0.3 ± 0.5 | 1.000 | 1.00 ± 0.02 |
| Singapore, 0.1–0.4 km, 10 sources | 0.952 vs 0.953 | -0.1 ± 1.4 | 1.000 | **1.02 ± 0.02** |
| Norway, 0.27 km, 10 sources | 0.970 vs 0.958 | +1.2 ± 0.7 | 0.112 | **1.03 ± 0.01** |
| N. Atlantic, 1 km, 10 sources | 0.963 vs 0.953 | +1.0 ± 1.1 | 1.000 | **1.02 ± 0.01** |
| N. Atlantic, 3–7 km, 10 sources | 0.958 vs 0.953 | +0.5 ± 0.8 | 1.000 | **1.03 ± 0.01** |
| Hawaii, 7 km, 10 sources | 0.964 vs 0.948 | +1.6 ± 0.9 | 0.079 | **1.03 ± 0.01** |
| Mariana Trench, 8.7 km, 10 sources | 0.962 vs 0.958 | +0.5 ± 0.7 | 1.000 | **1.03 ± 0.02** |
| Japan, 14 km, 10 sources | 0.962 vs 0.959 | +0.3 ± 0.8 | 1.000 | 1.01 ± 0.02 |

## Channels recorded at sea, 21 cases: LAQR-E full, longer lists vs LAQR-E full

| Case | Delivery | ΔPDR (pts) | Holm p | Energy ratio |
|---|---|---|---|---|
| Singapore, 0.1–0.4 km, 2 sources | 0.992 vs 0.963 | **+2.9 ± 1.6** | 0.040 | **1.05 ± 0.01** |
| Norway, 0.27 km, 2 sources | 0.995 vs 0.971 | **+2.4 ± 1.4** | 0.048 | **1.07 ± 0.02** |
| N. Atlantic, 1 km, 2 sources | 0.990 vs 0.967 | **+2.3 ± 1.3** | 0.040 | **1.05 ± 0.02** |
| N. Atlantic, 3–7 km, 2 sources | 0.994 vs 0.964 | **+3.0 ± 1.7** | 0.040 | **1.05 ± 0.01** |
| Hawaii, 7 km, 2 sources | 0.993 vs 0.968 | +2.5 ± 1.9 | 0.097 | **1.06 ± 0.02** |
| Mariana Trench, 8.7 km, 2 sources | 0.997 vs 0.966 | +3.1 ± 2.0 | 0.061 | **1.09 ± 0.02** |
| Japan, 14 km, 2 sources | 0.996 vs 0.972 | +2.4 ± 1.7 | 0.086 | **1.09 ± 0.02** |
| Singapore, 0.1–0.4 km, 5 sources | 0.988 vs 0.969 | **+1.9 ± 0.8** | 0.007 | **1.04 ± 0.02** |
| Norway, 0.27 km, 5 sources | 0.995 vs 0.986 | +0.9 ± 0.7 | 0.097 | **1.07 ± 0.02** |
| N. Atlantic, 1 km, 5 sources | 0.994 vs 0.980 | **+1.5 ± 0.7** | 0.019 | **1.04 ± 0.02** |
| N. Atlantic, 3–7 km, 5 sources | 0.994 vs 0.975 | **+1.9 ± 0.9** | 0.013 | **1.06 ± 0.02** |
| Hawaii, 7 km, 5 sources | 0.995 vs 0.975 | **+2.0 ± 1.0** | 0.020 | **1.06 ± 0.02** |
| Mariana Trench, 8.7 km, 5 sources | 0.996 vs 0.986 | +1.0 ± 0.8 | 0.102 | **1.05 ± 0.02** |
| Japan, 14 km, 5 sources | 0.996 vs 0.984 | **+1.2 ± 0.5** | 0.008 | **1.07 ± 0.02** |
| Singapore, 0.1–0.4 km, 10 sources | 0.952 vs 0.941 | +1.1 ± 0.9 | 0.102 | 1.01 ± 0.02 |
| Norway, 0.27 km, 10 sources | 0.970 vs 0.958 | +1.2 ± 1.0 | 0.102 | **1.03 ± 0.02** |
| N. Atlantic, 1 km, 10 sources | 0.963 vs 0.945 | **+1.8 ± 1.1** | 0.050 | **1.02 ± 0.01** |
| N. Atlantic, 3–7 km, 10 sources | 0.958 vs 0.950 | +0.8 ± 0.9 | 0.157 | 1.01 ± 0.01 |
| Hawaii, 7 km, 10 sources | 0.964 vs 0.949 | **+1.5 ± 0.5** | 0.002 | **1.03 ± 0.01** |
| Mariana Trench, 8.7 km, 10 sources | 0.962 vs 0.953 | +0.9 ± 1.2 | 0.157 | **1.03 ± 0.01** |
| Japan, 14 km, 10 sources | 0.962 vs 0.949 | **+1.3 ± 0.7** | 0.040 | **1.03 ± 0.01** |

