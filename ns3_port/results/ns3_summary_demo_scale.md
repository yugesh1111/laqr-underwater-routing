# Network size: 100 to 500 nodes, seeds 0-9

10 sources, 5 buoys, 500 m cube, K = 9 fading, 3 m/s, ALOHA, 50 rounds of 20 s; 250 runs. On one seed every variant has the same start, drift and packets (`--sharedWorld=1`).

## Means

| Nodes | QLFR | LAQR-E + notice | LAQR-E full | LAQR-E full, longer lists | QLFR + every add-on, no cap |
|---|---|---|---|---|---|
| 100 | 34.7%, 1.95 s, 6.0 J | 66.1%, 3.93 s, 4.3 J | 76.5%, 4.57 s, 4.4 J | 77.8%, 4.50 s, 4.3 J | 77.6%, 4.51 s, 4.3 J |
| 200 | 56.7%, 2.72 s, 10.6 J | 85.1%, 4.04 s, 7.7 J | 92.8%, 4.43 s, 7.6 J | 94.3%, 4.26 s, 7.6 J | 93.4%, 4.19 s, 7.5 J |
| 300 | 60.6%, 2.96 s, 16.5 J | 86.9%, 3.93 s, 11.2 J | 93.9%, 4.22 s, 11.1 J | 95.7%, 4.09 s, 11.1 J | 94.5%, 4.00 s, 11.1 J |
| 400 | 64.0%, 3.19 s, 22.4 J | 86.3%, 3.93 s, 15.7 J | 94.8%, 4.22 s, 14.9 J | 96.3%, 4.00 s, 15.0 J | 95.1%, 3.96 s, 15.0 J |
| 500 | 62.9%, 3.33 s, 29.7 J | 85.6%, 4.08 s, 20.7 J | 94.3%, 4.39 s, 19.8 J | 95.4%, 4.21 s, 19.9 J | 95.2%, 4.11 s, 19.5 J |

Each cell: packets delivered, mean delay, sensor energy per delivered packet.

## Comparisons (Holm over the 5 sizes; energy columns: ratio of the means)

### LAQR-E full vs QLFR: 5 higher, 0 lower of 5; higher in 50 of 50 paired runs, equal in 0

| Nodes | ΔPDR, points | Holm p | Energy | Energy per delivered packet | Delay difference |
|---|---|---|---|---|---|
| 100 | **+41.8 ± 1.3** | 3.97e-13 | 1.62× | 0.74× | +2.61 s |
| 200 | **+36.0 ± 0.8** | 1.95e-14 | 1.18× | 0.72× | +1.70 s |
| 300 | **+33.3 ± 1.5** | 5.87e-12 | 1.04× | 0.67× | +1.26 s |
| 400 | **+30.8 ± 1.8** | 5.41e-11 | 0.99× | 0.67× | +1.03 s |
| 500 | **+31.4 ± 2.4** | 2.82e-10 | 1.00× | 0.67× | +1.06 s |

### LAQR-E full vs LAQR-E + notice: 5 higher, 0 lower of 5; higher in 50 of 50 paired runs, equal in 0

| Nodes | ΔPDR, points | Holm p | Energy | Energy per delivered packet | Delay difference |
|---|---|---|---|---|---|
| 100 | **+10.3 ± 1.3** | 7.08e-08 | 1.18× | 1.02× | +0.63 s |
| 200 | **+7.7 ± 0.5** | 5.89e-10 | 1.09× | 1.00× | +0.39 s |
| 300 | **+7.0 ± 1.0** | 1.29e-07 | 1.07× | 0.99× | +0.30 s |
| 400 | **+8.5 ± 0.8** | 9.84e-09 | 1.05× | 0.95× | +0.29 s |
| 500 | **+8.7 ± 1.2** | 1.29e-07 | 1.05× | 0.96× | +0.31 s |

### LAQR-E full, longer lists vs QLFR: 5 higher, 0 lower of 5; higher in 50 of 50 paired runs, equal in 0

| Nodes | ΔPDR, points | Holm p | Energy | Energy per delivered packet | Delay difference |
|---|---|---|---|---|---|
| 100 | **+43.1 ± 1.9** | 6.33e-12 | 1.62× | 0.72× | +2.55 s |
| 200 | **+37.6 ± 0.9** | 5.08e-14 | 1.20× | 0.72× | +1.54 s |
| 300 | **+35.1 ± 1.2** | 8.81e-13 | 1.06× | 0.67× | +1.13 s |
| 400 | **+32.3 ± 1.4** | 6.33e-12 | 1.01× | 0.67× | +0.80 s |
| 500 | **+32.5 ± 1.9** | 2.1e-11 | 1.02× | 0.67× | +0.88 s |

### LAQR-E full vs QLFR + every add-on, no cap: 0 higher, 0 lower of 5; higher in 14 of 50 paired runs, equal in 2

| Nodes | ΔPDR, points | Holm p | Energy | Energy per delivered packet | Delay difference |
|---|---|---|---|---|---|
| 100 | -1.2 ± 1.2 | 0.294 | 1.00× | 1.02× | +0.06 s |
| 200 | -0.6 ± 0.8 | 0.352 | 1.01× | 1.01× | +0.24 s |
| 300 | -0.6 ± 1.0 | 0.416 | 0.99× | 1.00× | +0.23 s |
| 400 | -0.3 ± 1.0 | 0.46 | 0.99× | 1.00× | +0.26 s |
| 500 | -0.9 ± 1.1 | 0.352 | 1.00× | 1.01× | +0.28 s |

### LAQR-E full, longer lists vs QLFR + every add-on, no cap: 2 higher, 0 lower of 5; higher in 35 of 50 paired runs, equal in 2

| Nodes | ΔPDR, points | Holm p | Energy | Energy per delivered packet | Delay difference |
|---|---|---|---|---|---|
| 100 | +0.1 ± 1.7 | 0.907 | 1.00× | 1.00× | -0.01 s |
| 200 | +0.9 ± 0.9 | 0.124 | 1.02× | 1.01× | +0.08 s |
| 300 | **+1.2 ± 0.6** | 0.00918 | 1.02× | 1.00× | +0.09 s |
| 400 | **+1.1 ± 0.7** | 0.0171 | 1.01× | 1.00× | +0.04 s |
| 500 | +0.2 ± 0.5 | 0.907 | 1.02× | 1.02× | +0.11 s |

### LAQR-E full, longer lists vs LAQR-E full: 3 higher, 0 lower of 5; higher in 40 of 50 paired runs, equal in 3

| Nodes | ΔPDR, points | Holm p | Energy | Energy per delivered packet | Delay difference |
|---|---|---|---|---|---|
| 100 | +1.3 ± 1.7 | 0.11 | 1.00× | 0.98× | -0.07 s |
| 200 | **+1.5 ± 1.0** | 0.0237 | 1.01× | 1.00× | -0.16 s |
| 300 | **+1.7 ± 0.9** | 0.0113 | 1.02× | 1.00× | -0.14 s |
| 400 | **+1.5 ± 1.0** | 0.0237 | 1.02× | 1.01× | -0.22 s |
| 500 | +1.1 ± 1.0 | 0.0771 | 1.02× | 1.01× | -0.18 s |

### QLFR + every add-on, no cap vs QLFR: 5 higher, 0 lower of 5; higher in 50 of 50 paired runs, equal in 0

| Nodes | ΔPDR, points | Holm p | Energy | Energy per delivered packet | Delay difference |
|---|---|---|---|---|---|
| 100 | **+43.0 ± 1.4** | 5.23e-13 | 1.61× | 0.72× | +2.56 s |
| 200 | **+36.7 ± 1.1** | 3.5e-13 | 1.18× | 0.71× | +1.46 s |
| 300 | **+33.9 ± 1.6** | 1.24e-11 | 1.05× | 0.67× | +1.04 s |
| 400 | **+31.2 ± 1.7** | 2.6e-11 | 1.00× | 0.67× | +0.77 s |
| 500 | **+32.3 ± 1.7** | 2.6e-11 | 0.99× | 0.66× | +0.77 s |

