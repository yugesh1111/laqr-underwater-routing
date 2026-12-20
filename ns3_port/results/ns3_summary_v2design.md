# Strict retry limit, LAQR-E v2 and v3, light traffic, short lists and single parts (20 Dec 2026)

Data (all written by batch.py, every run with --strictRetx=1 --sharedWorld=1):
  results/ns3_eval_strict.csv     16 cases, seeds 0-9: the existing versions and baselines
  results/ns3_eval_v2design.csv   16 cases, seeds 310-319 (never used before): v2, and LQ-T2OR + R at 1 and 2 sources
  results/ns3_eval_v3.csv         16 cases, seeds 320-329 (never used before): v3, and LQ-T2OR + R at 1 and 2 sources
  results/ns3_eval_shortlist.csv  lists of 2, 3, 4 and 6 candidates, seeds 320-329
  results/ns3_ablation_v3.csv     v3 without one part, 5 cases, seeds 320-329
  results/ns3_ablation_light.csv  v3 without one part at 1 and 2 sources, seeds 320-329
The light-traffic removals and "no age model" were added after the v3 results were known, with v3 already frozen: they explain
which part does what and were not used to choose anything.
Differences are paired by seed. A case counts as higher or lower only if its paired t-test survives Holm's correction over
the cases of that comparison. "Mean" is the average over cases for each seed, with a 95% t interval over the seeds.

Usage: python3 ns3_port/report_v2design.py [--partial]   -> results/ns3_summary_v2design.md

## 1. The main tests with the retry limit kept across rounds (seeds 0-9)

| Comparison | Cases | Delivery higher / lower (Holm) | Mean change in delivery (points) | Range over cases | Delay shorter / longer (Holm) | Mean change in delay (s) | Slowest 10% of packets (s) | Energy | Energy per delivered packet | First-node lifetime |
|---|---|---|---|---|---|---|---|---|---|---|
| LAQR-E full, longer lists vs QLFR (published) | 16 | **16 / 0** | +17.60 ± 0.66 | +5.4 to +35.6 | 3 / 12 | +0.29 ± 0.02 | +0.55 ± 0.06 | 0.61-1.14× (mean 0.77) | 0.55-0.72× | 0.87-1.65× |
| LAQR-E full, longer lists vs QLFR + 1 retry | 16 | **16 / 0** | +9.85 ± 0.30 | +5.2 to +17.8 | 11 / 4 | -0.32 ± 0.04 | -0.92 ± 0.10 | 0.58-0.77× (mean 0.66) | 0.52-0.71× | 1.31-1.84× |
| LAQR-E full, longer lists vs QLFR-SR | 16 | **16 / 0** | +9.90 ± 0.26 | +8.1 to +15.1 | 14 / 1 | -0.44 ± 0.02 | -1.02 ± 0.08 | 0.74-0.92× (mean 0.82) | 0.67-0.83× | 1.29-1.55× |
| LAQR-E full, longer lists vs QLFR + old add-ons, no cap | 16 | **1 / 0** | +0.32 ± 0.21 | -0.5 to +1.7 | 0 / 0 | +0.04 ± 0.02 | +0.07 ± 0.04 | 0.98-1.02× (mean 1.00) | 0.98-1.02× | 0.98-1.03× |
| LAQR-E full, longer lists vs LQ-T2OR + 1 retry | 16 | **12 / 0** | +10.62 ± 0.75 | -1.6 to +32.0 | 16 / 0 | -3.93 ± 0.11 | -7.38 ± 0.23 | 0.23-0.62× (mean 0.36) | 0.23-0.41× | 1.75-4.55× |
| LAQR-E full vs QLFR (published) | 16 | **15 / 0** | +15.60 ± 0.71 | +1.8 to +33.9 | 2 / 14 | +0.52 ± 0.04 | +1.16 ± 0.08 | 0.60-1.12× (mean 0.74) | 0.56-0.72× | 0.88-1.65× |
| LAQR-E full vs QLFR + 1 retry | 16 | **15 / 0** | +7.85 ± 0.31 | +1.6 to +16.9 | 9 / 5 | -0.09 ± 0.05 | -0.31 ± 0.12 | 0.57-0.76× (mean 0.63) | 0.52-0.68× | 1.32-1.90× |
| LAQR-E full vs QLFR-SR | 16 | **16 / 0** | +7.91 ± 0.46 | +5.0 to +14.1 | 11 / 3 | -0.21 ± 0.03 | -0.40 ± 0.07 | 0.72-0.87× (mean 0.79) | 0.67-0.77× | 1.30-1.64× |
| LAQR-E full vs QLFR + old add-ons, no cap | 16 | **0 / 5** | -1.68 ± 0.38 | -3.8 to -0.2 | 0 / 16 | +0.27 ± 0.02 | +0.69 ± 0.05 | 0.90-1.01× (mean 0.96) | 0.93-1.02× | 0.99-1.11× |
| LAQR-E full vs LQ-T2OR + 1 retry | 16 | **12 / 1** | +8.62 ± 0.88 | -4.4 to +31.1 | 15 / 1 | -3.70 ± 0.11 | -6.76 ± 0.24 | 0.22-0.61× (mean 0.34) | 0.23-0.41× | 1.76-4.87× |
| LAQR-E + notice vs QLFR (published) | 16 | **15 / 0** | +13.46 ± 0.58 | +2.2 to +27.9 | 2 / 13 | +0.42 ± 0.02 | +0.88 ± 0.06 | 0.60-1.06× (mean 0.76) | 0.58-0.73× | 0.90-1.62× |
| LAQR-E + notice vs QLFR + 1 retry | 16 | **15 / 0** | +5.72 ± 0.39 | +2.0 to +10.9 | 10 / 5 | -0.19 ± 0.05 | -0.59 ± 0.11 | 0.58-0.72× (mean 0.65) | 0.55-0.68× | 1.36-1.78× |
| LAQR-E + notice vs QLFR-SR | 16 | **16 / 0** | +5.77 ± 0.43 | +2.6 to +8.9 | 12 / 2 | -0.30 ± 0.01 | -0.69 ± 0.05 | 0.75-0.90× (mean 0.81) | 0.71-0.82× | 1.27-1.50× |
| LAQR-E + notice vs QLFR + old add-ons, no cap | 16 | **0 / 16** | -3.81 ± 0.39 | -8.3 to -0.6 | 0 / 14 | +0.17 ± 0.02 | +0.40 ± 0.05 | 0.92-1.02× (mean 0.98) | 0.94-1.07× | 0.95-1.08× |
| LAQR-E + notice vs LQ-T2OR + 1 retry | 16 | **12 / 3** | +6.48 ± 0.78 | -6.2 to +25.0 | 15 / 0 | -3.80 ± 0.10 | -7.05 ± 0.24 | 0.23-0.57× (mean 0.35) | 0.23-0.41× | 1.81-4.72× |

| Case | QLFR (published) | QLFR + 1 retry | QLFR-SR | QLFR + old add-ons, no cap | LQ-T2OR + 1 retry | LAQR-E + notice | LAQR-E full | LAQR-E full, longer lists |
|---|---|---|---|---|---|---|---|---|
| 1 source, K = 9 | 89.4%, 1.26 s | 89.0%, 1.37 s | 90.0%, 1.60 s | 98.2%, 1.57 s | 100.0%, 1.98 s | 93.8%, 2.01 s | 96.0%, 2.32 s | 98.4%, 1.62 s |
| 2 sources, K = 9 | 88.5%, 1.53 s | 89.4%, 1.72 s | 90.1%, 1.96 s | 99.0%, 1.77 s | 98.7%, 2.87 s | 94.5%, 2.09 s | 96.4%, 2.30 s | 99.2%, 1.85 s |
| 5 sources, K = 9 | 83.8%, 2.39 s | 89.6%, 2.95 s | 89.4%, 3.00 s | 98.6%, 2.51 s | 89.4%, 6.64 s | 95.4%, 2.72 s | 97.3%, 2.77 s | 99.3%, 2.49 s |
| 100-500 nodes, spread, K = 9 | 77.4%, 2.29 s | 86.6%, 2.99 s | 88.0%, 3.08 s | 96.2%, 2.62 s | 87.6%, 6.60 s | 92.2%, 2.79 s | 94.5%, 2.89 s | 96.4%, 2.66 s |
| 10 sources, K = 9 | 60.6%, 2.96 s | 80.6%, 4.99 s | 81.2%, 4.68 s | 94.6%, 3.95 s | 70.6%, 10.12 s | 86.3%, 3.91 s | 93.8%, 4.21 s | 96.3%, 4.00 s |
| 1 m/s, K = 9 | 84.0%, 2.27 s | 89.6%, 2.82 s | 89.6%, 2.56 s | 99.0%, 2.10 s | 88.6%, 6.38 s | 97.0%, 2.28 s | 98.1%, 2.37 s | 99.2%, 2.13 s |
| 5 m/s, K = 9 | 83.7%, 2.34 s | 90.2%, 2.91 s | 89.6%, 3.44 s | 97.0%, 2.78 s | 89.4%, 6.74 s | 92.3%, 3.03 s | 94.6%, 3.15 s | 97.8%, 2.88 s |
| 100-500 nodes, simultaneous, K = 9 | 69.2%, 2.54 s | 85.3%, 3.37 s | 87.2%, 3.37 s | 95.7%, 3.05 s | 87.5%, 6.78 s | 89.8%, 3.15 s | 93.5%, 3.36 s | 95.9%, 3.09 s |
| 1 source, no fading | 93.6%, 0.71 s | 93.8%, 0.74 s | 89.6%, 1.00 s | 99.2%, 0.99 s | 99.8%, 2.27 s | 95.8%, 1.23 s | 95.4%, 1.25 s | 99.0%, 1.05 s |
| 2 sources, no fading | 90.0%, 0.92 s | 93.8%, 0.93 s | 90.3%, 1.34 s | 99.9%, 1.17 s | 97.1%, 3.34 s | 97.5%, 1.29 s | 97.2%, 1.31 s | 99.4%, 1.15 s |
| 5 sources, no fading | 84.8%, 2.08 s | 89.7%, 2.31 s | 89.0%, 2.51 s | 99.4%, 1.87 s | 86.0%, 7.13 s | 97.5%, 2.01 s | 98.1%, 2.00 s | 99.6%, 1.87 s |
| 100-500 nodes, spread, no fading | 80.4%, 2.00 s | 88.2%, 2.42 s | 87.7%, 2.65 s | 96.4%, 2.03 s | 84.0%, 7.14 s | 94.0%, 2.13 s | 95.0%, 2.14 s | 96.7%, 2.04 s |
| 10 sources, no fading | 61.5%, 2.75 s | 78.5%, 4.88 s | 81.3%, 4.84 s | 96.1%, 3.78 s | 64.4%, 10.43 s | 89.4%, 3.80 s | 95.4%, 3.94 s | 96.4%, 3.84 s |
| 1 m/s, no fading | 85.0%, 1.92 s | 89.8%, 2.07 s | 90.1%, 1.83 s | 99.6%, 1.36 s | 85.6%, 6.79 s | 99.0%, 1.48 s | 99.4%, 1.42 s | 99.9%, 1.39 s |
| 5 m/s, no fading | 85.0%, 2.08 s | 90.2%, 2.42 s | 89.8%, 2.95 s | 98.3%, 2.16 s | 85.7%, 7.33 s | 95.7%, 2.38 s | 96.4%, 2.35 s | 99.0%, 2.20 s |
| 100-500 nodes, simultaneous, no fading | 69.7%, 2.30 s | 86.2%, 3.21 s | 86.7%, 3.16 s | 95.5%, 2.69 s | 83.7%, 7.32 s | 91.8%, 2.82 s | 94.8%, 2.85 s | 95.7%, 2.72 s |

## 2. LAQR-E v2 on unused seeds (310-319)

| Comparison | Cases | Delivery higher / lower (Holm) | Mean change in delivery (points) | Range over cases | Delay shorter / longer (Holm) | Mean change in delay (s) | Slowest 10% of packets (s) | Energy | Energy per delivered packet | First-node lifetime |
|---|---|---|---|---|---|---|---|---|---|---|
| LAQR-E v2 vs LAQR-E full, longer lists | 16 | **5 / 0** | +0.64 ± 0.31 | -2.6 to +3.0 | 10 / 1 | -0.14 ± 0.03 | -0.21 ± 0.07 | 0.92-1.06× (mean 0.98) | 0.92-1.06× | 0.98-1.11× |
| LAQR-E v2 vs QLFR (published) | 16 | **16 / 0** | +18.52 ± 0.53 | +3.8 to +37.5 | 3 / 9 | +0.20 ± 0.06 | +0.48 ± 0.13 | 0.64-1.08× (mean 0.76) | 0.58-0.68× | 0.97-1.57× |
| LAQR-E v2 vs QLFR + the same add-ons | 16 | **1 / 0** | -0.23 ± 0.33 | -2.4 to +1.0 | 6 / 1 | -0.09 ± 0.02 | -0.03 ± 0.07 | 0.91-1.11× (mean 0.99) | 0.93-1.11× | 0.92-1.11× |
| QLFR + the same add-ons vs QLFR (published) | 16 | **16 / 0** | +18.76 ± 0.64 | +6.2 to +36.6 | 3 / 12 | +0.28 ± 0.04 | +0.51 ± 0.07 | 0.66-1.06× (mean 0.77) | 0.59-0.72× | 0.98-1.54× |
| LAQR-E full, longer lists vs QLFR (published) | 16 | **16 / 0** | +17.88 ± 0.65 | +6.4 to +34.4 | 2 / 12 | +0.34 ± 0.04 | +0.69 ± 0.08 | 0.63-1.15× (mean 0.78) | 0.57-0.74× | 0.88-1.57× |

### LAQR-E v2 vs LAQR-E full, longer lists

| Case | Delivery | Change (points) | Holm p | Delay (s) | Change (s) | Holm p | Energy |
|---|---|---|---|---|---|---|---|
| 1 m/s, K = 9 | 99.1% vs 98.8% | +0.3 ± 0.5 | 1.000 | 2.28 vs 2.28 | -0.00 ± 0.11 | 1.000 | 1.05× |
| 1 m/s, no fading | 99.5% vs 99.4% | +0.1 ± 0.5 | 1.000 | 1.69 vs 1.51 | **+0.18 ± 0.08** | 0.011 | 1.06× |
| 1 source, K = 9 | 98.8% vs 99.0% | -0.2 ± 1.3 | 1.000 | 1.69 vs 1.72 | -0.03 ± 0.15 | 1.000 | 1.01× |
| 1 source, no fading | 97.0% vs 99.6% | -2.6 ± 3.2 | 0.924 | 0.92 vs 1.01 | **-0.08 ± 0.04** | 0.016 | 0.98× |
| 10 sources, K = 9 | 98.9% vs 95.8% | **+3.0 ± 0.9** | 0.000 | 3.86 vs 4.11 | **-0.26 ± 0.13** | 0.015 | 0.98× |
| 10 sources, no fading | 99.0% vs 96.5% | **+2.5 ± 0.7** | 0.000 | 3.66 vs 4.02 | **-0.36 ± 0.14** | 0.003 | 0.94× |
| 100-500 nodes, simultaneous, K = 9 | 97.1% vs 95.4% | **+1.7 ± 0.4** | 0.000 | 3.07 vs 3.13 | -0.06 ± 0.04 | 0.055 | 0.96× |
| 100-500 nodes, simultaneous, no fading | 96.7% vs 95.4% | **+1.3 ± 0.7** | 0.028 | 2.66 vs 2.78 | **-0.13 ± 0.07** | 0.020 | 0.92× |
| 100-500 nodes, spread, K = 9 | 97.4% vs 96.2% | **+1.2 ± 0.4** | 0.001 | 2.59 vs 2.71 | **-0.12 ± 0.04** | 0.003 | 0.97× |
| 100-500 nodes, spread, no fading | 96.9% vs 96.4% | +0.6 ± 0.5 | 0.487 | 1.88 vs 2.10 | **-0.22 ± 0.05** | 0.000 | 0.93× |
| 2 sources, K = 9 | 97.7% vs 96.9% | +0.8 ± 1.7 | 1.000 | 2.00 vs 2.00 | +0.01 ± 0.17 | 1.000 | 1.02× |
| 2 sources, no fading | 97.8% vs 97.9% | -0.1 ± 1.4 | 1.000 | 1.23 vs 1.31 | -0.08 ± 0.11 | 0.537 | 0.98× |
| 5 m/s, K = 9 | 97.9% vs 97.0% | +0.9 ± 1.0 | 0.777 | 2.77 vs 3.09 | **-0.32 ± 0.11** | 0.001 | 0.96× |
| 5 m/s, no fading | 98.5% vs 98.2% | +0.3 ± 0.9 | 1.000 | 2.01 vs 2.42 | **-0.41 ± 0.11** | 0.000 | 0.92× |
| 5 sources, K = 9 | 98.8% vs 98.6% | +0.2 ± 0.6 | 1.000 | 2.52 vs 2.69 | **-0.17 ± 0.11** | 0.035 | 0.98× |
| 5 sources, no fading | 99.4% vs 99.1% | +0.2 ± 0.6 | 1.000 | 1.81 vs 2.07 | **-0.26 ± 0.11** | 0.005 | 0.95× |

Higher in 98 of 160 paired values.

### LAQR-E v2 vs QLFR (published)

| Case | Delivery | Change (points) | Holm p | Delay (s) | Change (s) | Holm p | Energy |
|---|---|---|---|---|---|---|---|
| 1 m/s, K = 9 | 99.1% vs 82.6% | **+16.5 ± 1.9** | 0.000 | 2.28 vs 2.37 | -0.09 ± 0.17 | 0.512 | 0.77× |
| 1 m/s, no fading | 99.5% vs 83.1% | **+16.4 ± 3.3** | 0.000 | 1.69 vs 1.99 | **-0.30 ± 0.16** | 0.011 | 0.78× |
| 1 source, K = 9 | 98.8% vs 89.6% | **+9.2 ± 1.0** | 0.000 | 1.69 vs 1.25 | **+0.44 ± 0.10** | 0.000 | 0.64× |
| 1 source, no fading | 97.0% vs 93.2% | **+3.8 ± 3.5** | 0.035 | 0.92 vs 0.72 | **+0.20 ± 0.05** | 0.000 | 0.69× |
| 10 sources, K = 9 | 98.9% vs 61.4% | **+37.5 ± 1.2** | 0.000 | 3.86 vs 3.01 | **+0.85 ± 0.25** | 0.000 | 1.03× |
| 10 sources, no fading | 99.0% vs 62.1% | **+36.9 ± 1.3** | 0.000 | 3.66 vs 2.78 | **+0.88 ± 0.37** | 0.003 | 1.08× |
| 100-500 nodes, simultaneous, K = 9 | 97.1% vs 69.6% | **+27.5 ± 1.1** | 0.000 | 3.07 vs 2.58 | **+0.49 ± 0.05** | 0.000 | 0.78× |
| 100-500 nodes, simultaneous, no fading | 96.7% vs 69.0% | **+27.7 ± 1.2** | 0.000 | 2.66 vs 2.34 | **+0.32 ± 0.09** | 0.000 | 0.80× |
| 100-500 nodes, spread, K = 9 | 97.4% vs 76.5% | **+20.9 ± 0.9** | 0.000 | 2.59 vs 2.32 | **+0.27 ± 0.06** | 0.000 | 0.73× |
| 100-500 nodes, spread, no fading | 96.9% vs 79.5% | **+17.4 ± 1.0** | 0.000 | 1.88 vs 2.07 | **-0.18 ± 0.05** | 0.000 | 0.70× |
| 2 sources, K = 9 | 97.7% vs 87.9% | **+9.8 ± 1.2** | 0.000 | 2.00 vs 1.65 | **+0.35 ± 0.16** | 0.005 | 0.65× |
| 2 sources, no fading | 97.8% vs 89.6% | **+8.2 ± 1.2** | 0.000 | 1.23 vs 1.08 | +0.15 ± 0.14 | 0.129 | 0.69× |
| 5 m/s, K = 9 | 97.9% vs 82.4% | **+15.4 ± 2.1** | 0.000 | 2.77 vs 2.47 | **+0.31 ± 0.13** | 0.003 | 0.72× |
| 5 m/s, no fading | 98.5% vs 82.9% | **+15.6 ± 2.4** | 0.000 | 2.01 vs 2.17 | -0.16 ± 0.15 | 0.129 | 0.71× |
| 5 sources, K = 9 | 98.8% vs 81.2% | **+17.6 ± 1.8** | 0.000 | 2.52 vs 2.46 | +0.06 ± 0.17 | 0.512 | 0.73× |
| 5 sources, no fading | 99.4% vs 83.4% | **+16.0 ± 1.1** | 0.000 | 1.81 vs 2.24 | **-0.42 ± 0.13** | 0.000 | 0.71× |

Higher in 159 of 160 paired values.

### LAQR-E v2 vs QLFR + the same add-ons

| Case | Delivery | Change (points) | Holm p | Delay (s) | Change (s) | Holm p | Energy |
|---|---|---|---|---|---|---|---|
| 1 m/s, K = 9 | 99.1% vs 99.3% | -0.2 ± 0.5 | 1.000 | 2.28 vs 2.23 | +0.05 ± 0.14 | 1.000 | 1.08× |
| 1 m/s, no fading | 99.5% vs 99.6% | -0.0 ± 0.4 | 1.000 | 1.69 vs 1.49 | **+0.20 ± 0.08** | 0.004 | 1.11× |
| 1 source, K = 9 | 98.8% vs 99.0% | -0.2 ± 1.4 | 1.000 | 1.69 vs 1.65 | +0.04 ± 0.09 | 1.000 | 0.96× |
| 1 source, no fading | 97.0% vs 99.4% | -2.4 ± 2.8 | 1.000 | 0.92 vs 0.98 | -0.06 ± 0.06 | 0.385 | 0.91× |
| 10 sources, K = 9 | 98.9% vs 97.9% | **+1.0 ± 0.5** | 0.043 | 3.86 vs 4.01 | **-0.16 ± 0.09** | 0.045 | 1.04× |
| 10 sources, no fading | 99.0% vs 98.7% | +0.3 ± 0.7 | 1.000 | 3.66 vs 3.79 | -0.13 ± 0.17 | 0.619 | 1.02× |
| 100-500 nodes, simultaneous, K = 9 | 97.1% vs 97.0% | +0.1 ± 0.4 | 1.000 | 3.07 vs 3.12 | -0.05 ± 0.04 | 0.224 | 0.99× |
| 100-500 nodes, simultaneous, no fading | 96.7% vs 96.9% | -0.2 ± 0.3 | 1.000 | 2.66 vs 2.73 | -0.08 ± 0.07 | 0.224 | 0.98× |
| 100-500 nodes, spread, K = 9 | 97.4% vs 97.5% | -0.1 ± 0.4 | 1.000 | 2.59 vs 2.68 | **-0.09 ± 0.05** | 0.045 | 0.98× |
| 100-500 nodes, spread, no fading | 96.9% vs 97.1% | -0.2 ± 0.6 | 1.000 | 1.88 vs 2.07 | **-0.19 ± 0.04** | 0.000 | 0.95× |
| 2 sources, K = 9 | 97.7% vs 98.2% | -0.5 ± 1.0 | 1.000 | 2.00 vs 1.94 | +0.07 ± 0.14 | 1.000 | 0.97× |
| 2 sources, no fading | 97.8% vs 98.7% | -0.9 ± 1.2 | 1.000 | 1.23 vs 1.28 | -0.05 ± 0.16 | 1.000 | 0.92× |
| 5 m/s, K = 9 | 97.9% vs 98.2% | -0.3 ± 0.9 | 1.000 | 2.77 vs 3.03 | **-0.25 ± 0.10** | 0.004 | 0.97× |
| 5 m/s, no fading | 98.5% vs 98.6% | -0.1 ± 0.6 | 1.000 | 2.01 vs 2.36 | **-0.36 ± 0.09** | 0.000 | 0.95× |
| 5 sources, K = 9 | 98.8% vs 99.3% | -0.4 ± 0.3 | 0.173 | 2.52 vs 2.61 | -0.08 ± 0.09 | 0.463 | 0.99× |
| 5 sources, no fading | 99.4% vs 99.0% | +0.4 ± 0.5 | 1.000 | 1.81 vs 2.05 | **-0.24 ± 0.09** | 0.002 | 0.98× |

Higher in 54 of 160 paired values.

### Light traffic, 1 and 2 sources: where v2 falls short

| Comparison | Cases | Delivery higher / lower (Holm) | Mean change in delivery (points) | Range over cases | Delay shorter / longer (Holm) | Mean change in delay (s) | Slowest 10% of packets (s) | Energy | Energy per delivered packet | First-node lifetime |
|---|---|---|---|---|---|---|---|---|---|---|
| LAQR-E v2 vs LQ-T2OR + 1 retry | 4 | **0 / 0** | -1.23 ± 1.83 | -2.8 to -0.2 | 4 / 0 | -1.25 ± 0.14 | -1.57 ± 0.31 | 0.24-0.25× (mean 0.24) | 0.24-0.25× | 4.17-4.57× |
| LAQR-E full, longer lists vs LQ-T2OR + 1 retry | 4 | **0 / 0** | -0.70 ± 2.17 | -1.5 to -0.1 | 4 / 0 | -1.21 ± 0.09 | -1.62 ± 0.26 | 0.24-0.25× (mean 0.24) | 0.24-0.25× | 4.26-4.44× |
| QLFR + the same add-ons vs LQ-T2OR + 1 retry | 4 | **0 / 0** | -0.22 ± 1.23 | -1.0 to +0.7 | 4 / 0 | -1.25 ± 0.09 | -1.75 ± 0.24 | 0.25-0.27× (mean 0.26) | 0.25-0.27× | 4.00-4.35× |

### LAQR-E v2 vs LQ-T2OR + 1 retry

| Case | Delivery | Change (points) | Holm p | Delay (s) | Change (s) | Holm p | Energy |
|---|---|---|---|---|---|---|---|
| 1 source, K = 9 | 98.8% vs 100.0% | -1.2 ± 1.0 | 0.095 | 1.69 vs 1.97 | **-0.28 ± 0.08** | 0.000 | 0.24× |
| 1 source, no fading | 97.0% vs 99.8% | -2.8 ± 3.7 | 0.365 | 0.92 vs 2.34 | **-1.41 ± 0.09** | 0.000 | 0.24× |
| 2 sources, K = 9 | 97.7% vs 98.4% | -0.7 ± 3.2 | 1.000 | 2.00 vs 3.07 | **-1.06 ± 0.29** | 0.000 | 0.24× |
| 2 sources, no fading | 97.8% vs 98.0% | -0.2 ± 2.7 | 1.000 | 1.23 vs 3.49 | **-2.26 ± 0.18** | 0.000 | 0.25× |

Higher in 13 of 40 paired values.

## 3. LAQR-E v3 on unused seeds (320-329)

| Comparison | Cases | Delivery higher / lower (Holm) | Mean change in delivery (points) | Range over cases | Delay shorter / longer (Holm) | Mean change in delay (s) | Slowest 10% of packets (s) | Energy | Energy per delivered packet | First-node lifetime |
|---|---|---|---|---|---|---|---|---|---|---|
| LAQR-E v3 vs LAQR-E full, longer lists | 16 | **7 / 0** | +1.06 ± 0.20 | -0.2 to +3.4 | 14 / 1 | -0.21 ± 0.02 | -0.37 ± 0.04 | 0.94-1.10× (mean 1.00) | 0.94-1.11× | 0.93-1.07× |
| LAQR-E v3 vs QLFR (published) | 16 | **16 / 0** | +18.76 ± 0.82 | +6.4 to +37.5 | 4 / 8 | +0.11 ± 0.06 | +0.26 ± 0.15 | 0.64-1.10× (mean 0.78) | 0.57-0.68× | 0.93-1.57× |
| LAQR-E v3 vs QLFR + the same add-ons | 16 | **0 / 0** | +0.27 ± 0.10 | -0.3 to +0.8 | 12 / 1 | -0.15 ± 0.02 | -0.20 ± 0.04 | 0.95-1.15× (mean 1.01) | 0.95-1.15× | 0.87-1.05× |
| QLFR + the same add-ons vs QLFR (published) | 16 | **16 / 0** | +18.49 ± 0.77 | +6.2 to +37.7 | 2 / 12 | +0.26 ± 0.06 | +0.45 ± 0.16 | 0.66-1.04× (mean 0.77) | 0.59-0.72× | 1.00-1.56× |

### LAQR-E v3 vs LAQR-E full, longer lists

| Case | Delivery | Change (points) | Holm p | Delay (s) | Change (s) | Holm p | Energy |
|---|---|---|---|---|---|---|---|
| 1 m/s, K = 9 | 98.7% vs 98.7% | +0.0 ± 0.3 | 0.798 | 2.31 vs 2.28 | +0.03 ± 0.13 | 0.626 | 1.10× |
| 1 m/s, no fading | 99.4% vs 99.7% | -0.2 ± 0.5 | 0.652 | 1.76 vs 1.53 | **+0.23 ± 0.06** | 0.000 | 1.10× |
| 1 source, K = 9 | 99.8% vs 98.8% | +1.0 ± 0.8 | 0.135 | 1.45 vs 1.65 | **-0.20 ± 0.12** | 0.014 | 1.04× |
| 1 source, no fading | 99.8% vs 99.2% | +0.6 ± 0.7 | 0.487 | 0.85 vs 0.99 | **-0.14 ± 0.05** | 0.001 | 1.02× |
| 10 sources, K = 9 | 99.2% vs 95.8% | **+3.4 ± 0.6** | 0.000 | 3.71 vs 3.96 | **-0.25 ± 0.10** | 0.001 | 0.99× |
| 10 sources, no fading | 99.1% vs 97.1% | **+2.0 ± 0.5** | 0.000 | 3.54 vs 3.84 | **-0.30 ± 0.12** | 0.001 | 0.96× |
| 100-500 nodes, simultaneous, K = 9 | 97.1% vs 95.1% | **+2.0 ± 0.2** | 0.000 | 2.92 vs 3.08 | **-0.16 ± 0.03** | 0.000 | 0.97× |
| 100-500 nodes, simultaneous, no fading | 96.6% vs 95.5% | **+1.1 ± 0.4** | 0.005 | 2.54 vs 2.73 | **-0.19 ± 0.03** | 0.000 | 0.94× |
| 100-500 nodes, spread, K = 9 | 97.4% vs 95.9% | **+1.5 ± 0.4** | 0.000 | 2.43 vs 2.65 | **-0.22 ± 0.04** | 0.000 | 0.98× |
| 100-500 nodes, spread, no fading | 96.8% vs 96.1% | **+0.7 ± 0.4** | 0.039 | 1.78 vs 2.03 | **-0.25 ± 0.04** | 0.000 | 0.95× |
| 2 sources, K = 9 | 99.9% vs 99.5% | +0.4 ± 0.4 | 0.258 | 1.70 vs 1.87 | **-0.17 ± 0.10** | 0.014 | 1.05× |
| 2 sources, no fading | 99.8% vs 99.5% | +0.3 ± 0.3 | 0.487 | 1.02 vs 1.22 | **-0.20 ± 0.05** | 0.000 | 1.01× |
| 5 m/s, K = 9 | 98.5% vs 97.1% | +1.4 ± 1.1 | 0.135 | 2.63 vs 3.10 | **-0.47 ± 0.09** | 0.000 | 0.97× |
| 5 m/s, no fading | 98.7% vs 98.2% | +0.5 ± 0.8 | 0.652 | 1.96 vs 2.40 | **-0.44 ± 0.08** | 0.000 | 0.95× |
| 5 sources, K = 9 | 99.0% vs 97.6% | **+1.4 ± 0.8** | 0.039 | 2.47 vs 2.70 | **-0.23 ± 0.06** | 0.000 | 1.00× |
| 5 sources, no fading | 99.4% vs 98.5% | +0.9 ± 1.3 | 0.584 | 1.82 vs 2.13 | **-0.32 ± 0.08** | 0.000 | 0.97× |

Higher in 106 of 160 paired values.

### LAQR-E v3 vs QLFR (published)

| Case | Delivery | Change (points) | Holm p | Delay (s) | Change (s) | Holm p | Energy |
|---|---|---|---|---|---|---|---|
| 1 m/s, K = 9 | 98.7% vs 84.2% | **+14.5 ± 1.7** | 0.000 | 2.31 vs 2.43 | -0.12 ± 0.18 | 0.483 | 0.80× |
| 1 m/s, no fading | 99.4% vs 84.7% | **+14.7 ± 2.5** | 0.000 | 1.76 vs 2.02 | **-0.26 ± 0.13** | 0.014 | 0.80× |
| 1 source, K = 9 | 99.8% vs 88.8% | **+11.0 ± 1.0** | 0.000 | 1.45 vs 1.23 | **+0.22 ± 0.14** | 0.037 | 0.64× |
| 1 source, no fading | 99.8% vs 93.4% | **+6.4 ± 3.0** | 0.001 | 0.85 vs 0.70 | **+0.14 ± 0.04** | 0.000 | 0.73× |
| 10 sources, K = 9 | 99.2% vs 61.7% | **+37.5 ± 1.8** | 0.000 | 3.71 vs 2.98 | **+0.72 ± 0.15** | 0.000 | 1.02× |
| 10 sources, no fading | 99.1% vs 61.7% | **+37.4 ± 1.7** | 0.000 | 3.54 vs 2.75 | **+0.79 ± 0.28** | 0.001 | 1.10× |
| 100-500 nodes, simultaneous, K = 9 | 97.1% vs 69.5% | **+27.6 ± 1.1** | 0.000 | 2.92 vs 2.51 | **+0.41 ± 0.04** | 0.000 | 0.79× |
| 100-500 nodes, simultaneous, no fading | 96.6% vs 70.5% | **+26.1 ± 1.0** | 0.000 | 2.54 vs 2.31 | **+0.22 ± 0.04** | 0.000 | 0.81× |
| 100-500 nodes, spread, K = 9 | 97.4% vs 76.6% | **+20.8 ± 0.6** | 0.000 | 2.43 vs 2.28 | **+0.15 ± 0.06** | 0.002 | 0.73× |
| 100-500 nodes, spread, no fading | 96.8% vs 79.9% | **+16.9 ± 0.9** | 0.000 | 1.78 vs 1.99 | **-0.21 ± 0.05** | 0.000 | 0.72× |
| 2 sources, K = 9 | 99.9% vs 89.2% | **+10.7 ± 0.8** | 0.000 | 1.70 vs 1.57 | +0.12 ± 0.10 | 0.068 | 0.67× |
| 2 sources, no fading | 99.8% vs 89.3% | **+10.5 ± 0.8** | 0.000 | 1.02 vs 0.97 | +0.05 ± 0.08 | 0.483 | 0.71× |
| 5 m/s, K = 9 | 98.5% vs 81.8% | **+16.7 ± 2.2** | 0.000 | 2.63 vs 2.46 | **+0.17 ± 0.08** | 0.006 | 0.73× |
| 5 m/s, no fading | 98.7% vs 83.0% | **+15.6 ± 1.7** | 0.000 | 1.96 vs 2.20 | **-0.24 ± 0.15** | 0.037 | 0.72× |
| 5 sources, K = 9 | 99.0% vs 81.6% | **+17.5 ± 2.4** | 0.000 | 2.47 vs 2.48 | -0.01 ± 0.19 | 0.916 | 0.75× |
| 5 sources, no fading | 99.4% vs 83.3% | **+16.2 ± 2.4** | 0.000 | 1.82 vs 2.18 | **-0.37 ± 0.21** | 0.020 | 0.74× |

Higher in 158 of 160 paired values.

### LAQR-E v3 vs QLFR + the same add-ons

| Case | Delivery | Change (points) | Holm p | Delay (s) | Change (s) | Holm p | Energy |
|---|---|---|---|---|---|---|---|
| 1 m/s, K = 9 | 98.7% vs 99.0% | -0.3 ± 0.9 | 1.000 | 2.31 vs 2.23 | +0.09 ± 0.08 | 0.143 | 1.12× |
| 1 m/s, no fading | 99.4% vs 99.3% | +0.2 ± 0.3 | 1.000 | 1.76 vs 1.50 | **+0.26 ± 0.03** | 0.000 | 1.15× |
| 1 source, K = 9 | 99.8% vs 99.6% | +0.2 ± 0.8 | 1.000 | 1.45 vs 1.54 | -0.09 ± 0.12 | 0.218 | 0.98× |
| 1 source, no fading | 99.8% vs 99.6% | +0.2 ± 1.1 | 1.000 | 0.85 vs 0.98 | **-0.13 ± 0.05** | 0.002 | 0.95× |
| 10 sources, K = 9 | 99.2% vs 98.5% | +0.7 ± 0.6 | 0.228 | 3.71 vs 3.88 | **-0.18 ± 0.08** | 0.003 | 1.05× |
| 10 sources, no fading | 99.1% vs 99.3% | -0.2 ± 0.4 | 1.000 | 3.54 vs 3.55 | -0.01 ± 0.13 | 0.843 | 1.06× |
| 100-500 nodes, simultaneous, K = 9 | 97.1% vs 96.8% | +0.3 ± 0.4 | 1.000 | 2.92 vs 3.06 | **-0.14 ± 0.04** | 0.000 | 1.01× |
| 100-500 nodes, simultaneous, no fading | 96.6% vs 96.6% | -0.0 ± 0.2 | 1.000 | 2.54 vs 2.68 | **-0.14 ± 0.04** | 0.000 | 1.00× |
| 100-500 nodes, spread, K = 9 | 97.4% vs 97.0% | +0.4 ± 0.5 | 1.000 | 2.43 vs 2.64 | **-0.20 ± 0.03** | 0.000 | 1.00× |
| 100-500 nodes, spread, no fading | 96.8% vs 96.7% | +0.1 ± 0.4 | 1.000 | 1.78 vs 2.00 | **-0.23 ± 0.03** | 0.000 | 0.98× |
| 2 sources, K = 9 | 99.9% vs 99.1% | +0.8 ± 0.8 | 0.793 | 1.70 vs 1.81 | **-0.12 ± 0.06** | 0.011 | 1.00× |
| 2 sources, no fading | 99.8% vs 99.6% | +0.2 ± 0.3 | 1.000 | 1.02 vs 1.19 | **-0.17 ± 0.07** | 0.003 | 0.95× |
| 5 m/s, K = 9 | 98.5% vs 98.2% | +0.3 ± 0.9 | 1.000 | 2.63 vs 3.07 | **-0.44 ± 0.14** | 0.000 | 0.98× |
| 5 m/s, no fading | 98.7% vs 98.5% | +0.2 ± 0.7 | 1.000 | 1.96 vs 2.36 | **-0.40 ± 0.12** | 0.000 | 0.97× |
| 5 sources, K = 9 | 99.0% vs 98.6% | +0.4 ± 0.5 | 0.925 | 2.47 vs 2.69 | **-0.22 ± 0.07** | 0.000 | 1.03× |
| 5 sources, no fading | 99.4% vs 98.6% | +0.8 ± 1.1 | 1.000 | 1.82 vs 2.06 | **-0.24 ± 0.05** | 0.000 | 1.00× |

Higher in 69 of 160 paired values.

### Light traffic: 1 and 2 sources against LQ-T2OR + 1 retry (seeds 320-329)

| Comparison | Cases | Delivery higher / lower (Holm) | Mean change in delivery (points) | Range over cases | Delay shorter / longer (Holm) | Mean change in delay (s) | Slowest 10% of packets (s) | Energy | Energy per delivered packet | First-node lifetime |
|---|---|---|---|---|---|---|---|---|---|---|
| LAQR-E v3 vs LQ-T2OR + 1 retry | 4 | **2 / 0** | +0.95 ± 0.54 | -0.2 to +2.4 | 4 / 0 | -1.42 ± 0.06 | -2.02 ± 0.25 | 0.24-0.26× (mean 0.25) | 0.24-0.25× | 4.31-4.52× |
| LAQR-E full, longer lists vs LQ-T2OR + 1 retry | 4 | **2 / 1** | +0.38 ± 0.42 | -1.2 to +2.1 | 4 / 0 | -1.24 ± 0.07 | -1.77 ± 0.27 | 0.23-0.25× (mean 0.24) | 0.23-0.25× | 4.39-4.59× |
| QLFR + the same add-ons vs LQ-T2OR + 1 retry | 4 | **1 / 0** | +0.60 ± 0.39 | -0.4 to +2.2 | 4 / 0 | -1.29 ± 0.08 | -1.87 ± 0.27 | 0.25-0.27× (mean 0.26) | 0.24-0.27× | 4.10-4.46× |

### LAQR-E v3 vs LQ-T2OR + 1 retry

| Case | Delivery | Change (points) | Holm p | Delay (s) | Change (s) | Holm p | Energy |
|---|---|---|---|---|---|---|---|
| 1 source, K = 9 | 99.8% vs 100.0% | -0.2 ± 0.5 | 0.687 | 1.45 vs 1.97 | **-0.52 ± 0.09** | 0.000 | 0.24× |
| 1 source, no fading | 99.8% vs 99.8% | +0.0 ± 0.7 | 1.000 | 0.85 vs 2.31 | **-1.47 ± 0.06** | 0.000 | 0.25× |
| 2 sources, K = 9 | 99.9% vs 98.3% | **+1.6 ± 1.0** | 0.015 | 1.70 vs 2.97 | **-1.27 ± 0.11** | 0.000 | 0.25× |
| 2 sources, no fading | 99.8% vs 97.4% | **+2.4 ± 1.4** | 0.015 | 1.02 vs 3.42 | **-2.40 ± 0.11** | 0.000 | 0.26× |

Higher in 18 of 40 paired values.

## 4. Short candidate lists: where the learned links pay (10 sources, K = 9, seeds 320-329)

| Comparison | Cases | Delivery higher / lower (Holm) | Mean change in delivery (points) | Range over cases | Delay shorter / longer (Holm) | Mean change in delay (s) | Slowest 10% of packets (s) | Energy | Energy per delivered packet | First-node lifetime |
|---|---|---|---|---|---|---|---|---|---|---|
| LAQR-E v3 vs QLFR + the same add-ons | 8 | **8 / 0** | +9.95 ± 0.77 | +1.4 to +22.1 | 5 / 2 | -0.03 ± 0.04 | -0.03 ± 0.09 | 1.02-1.20× (mean 1.08) | 0.76-1.04× | 0.90-1.02× |
| LAQR-E v3 vs links estimated from beacons only | 8 | **7 / 0** | +10.61 ± 0.57 | +1.0 to +22.5 | 0 / 6 | +0.28 ± 0.04 | +0.46 ± 0.06 | 1.12-1.26× (mean 1.16) | 0.80-1.11× | 0.85-0.99× |
| LAQR-E v3 vs candidates ordered by Q only | 8 | **7 / 0** | +9.05 ± 0.69 | +0.4 to +20.0 | 4 / 2 | -0.02 ± 0.06 | -0.01 ± 0.08 | 1.01-1.20× (mean 1.07) | 0.79-1.03× | 0.89-1.02× |
| candidates ordered by Q only vs QLFR + the same add-ons | 8 | **1 / 0** | +0.91 ± 0.65 | -0.0 to +2.2 | 0 / 0 | -0.01 ± 0.06 | -0.03 ± 0.11 | 1.00-1.02× (mean 1.01) | 0.97-1.00× | 0.98-1.02× |
| links estimated from beacons only vs QLFR + the same add-ons | 8 | **0 / 1** | -0.66 ± 0.97 | -3.8 to +0.9 | 7 / 0 | -0.32 ± 0.06 | -0.50 ± 0.11 | 0.91-0.96× (mean 0.94) | 0.91-0.97× | 1.02-1.14× |
| LAQR-E v3 vs links learned, age of entries ignored | 8 | **5 / 0** | +2.73 ± 0.52 | +0.4 to +6.5 | 1 / 0 | -0.12 ± 0.05 | -0.19 ± 0.11 | 1.01-1.06× (mean 1.04) | 0.96-1.06× | 0.95-1.03× |
| links learned, age of entries ignored vs links estimated from beacons only | 8 | **7 / 0** | +7.88 ± 0.68 | +0.4 to +16.0 | 0 / 8 | +0.40 ± 0.05 | +0.66 ± 0.11 | 1.06-1.20× (mean 1.12) | 0.84-1.07× | 0.85-1.00× |

| Case | QLFR + the same add-ons | links estimated from beacons only | candidates ordered by Q only | links learned, age of entries ignored | LAQR-E v3 |
|---|---|---|---|---|---|
| 100 nodes, list of 2 | 39.2%, 4.56 s | 40.1%, 4.23 s | 39.2%, 4.55 s | 49.6%, 4.88 s | 53.6%, 4.91 s |
| 100 nodes, list of 3 | 61.2%, 4.52 s | 60.9%, 4.38 s | 61.6%, 4.50 s | 67.1%, 4.71 s | 68.4%, 4.61 s |
| 100 nodes, list of 4 | 72.7%, 4.56 s | 72.6%, 4.30 s | 74.1%, 4.62 s | 75.7%, 4.59 s | 76.1%, 4.46 s |
| 300 nodes, list of 2 | 44.4%, 4.25 s | 44.1%, 3.85 s | 46.6%, 4.15 s | 60.1%, 4.64 s | 66.6%, 4.54 s |
| 300 nodes, list of 3 | 71.5%, 4.15 s | 70.5%, 3.81 s | 72.6%, 4.15 s | 81.0%, 4.20 s | 85.0%, 3.97 s |
| 300 nodes, list of 4 | 86.5%, 4.02 s | 85.5%, 3.71 s | 87.3%, 4.01 s | 90.7%, 3.85 s | 92.5%, 3.75 s |
| 300 nodes, list of 6 | 96.3%, 3.90 s | 96.8%, 3.50 s | 97.3%, 3.90 s | 97.2%, 3.63 s | 97.7%, 3.61 s |
| 500 nodes, list of 3 | 71.8%, 4.12 s | 68.0%, 3.76 s | 72.3%, 4.11 s | 80.1%, 4.24 s | 83.4%, 3.97 s |

### LAQR-E v3 vs QLFR + the same add-ons

| Case | Delivery | Change (points) | Holm p | Delay (s) | Change (s) | Holm p | Energy |
|---|---|---|---|---|---|---|---|
| 100 nodes, list of 2 | 53.6% vs 39.2% | **+14.5 ± 2.7** | 0.000 | 4.91 vs 4.56 | **+0.35 ± 0.25** | 0.045 | 1.20× |
| 100 nodes, list of 3 | 68.4% vs 61.2% | **+7.2 ± 2.2** | 0.000 | 4.61 vs 4.52 | +0.09 ± 0.15 | 0.196 | 1.11× |
| 100 nodes, list of 4 | 76.1% vs 72.7% | **+3.4 ± 2.7** | 0.019 | 4.46 vs 4.56 | **-0.11 ± 0.08** | 0.045 | 1.08× |
| 300 nodes, list of 2 | 66.6% vs 44.4% | **+22.1 ± 2.8** | 0.000 | 4.54 vs 4.25 | **+0.29 ± 0.18** | 0.029 | 1.14× |
| 300 nodes, list of 3 | 85.0% vs 71.5% | **+13.5 ± 1.4** | 0.000 | 3.97 vs 4.15 | **-0.18 ± 0.13** | 0.045 | 1.06× |
| 300 nodes, list of 4 | 92.5% vs 86.5% | **+5.9 ± 1.2** | 0.000 | 3.75 vs 4.02 | **-0.27 ± 0.09** | 0.001 | 1.04× |
| 300 nodes, list of 6 | 97.7% vs 96.3% | **+1.4 ± 0.5** | 0.000 | 3.61 vs 3.90 | **-0.29 ± 0.10** | 0.001 | 1.02× |
| 500 nodes, list of 3 | 83.4% vs 71.8% | **+11.7 ± 1.2** | 0.000 | 3.97 vs 4.12 | **-0.16 ± 0.10** | 0.039 | 1.03× |

Higher in 78 of 80 paired values.

## 5. v3 without one part (seeds 320-329)

Each row is the version without the part, compared with the complete v3.

| Comparison | Cases | Delivery higher / lower (Holm) | Mean change in delivery (points) | Range over cases | Delay shorter / longer (Holm) | Mean change in delay (s) | Slowest 10% of packets (s) | Energy | Energy per delivered packet | First-node lifetime |
|---|---|---|---|---|---|---|---|---|---|---|
| no delivery notices vs LAQR-E v3 | 5 | **0 / 2** | -2.35 ± 0.35 | -5.3 to -0.3 | 0 / 4 | +0.98 ± 0.06 | +2.05 ± 0.13 | 1.27-1.66× (mean 1.46) | 1.27-1.67× | 0.50-0.75× |
| notices do not repeat earlier deliveries vs LAQR-E v3 | 5 | **0 / 1** | -0.20 ± 0.49 | -0.9 to +0.5 | 0 / 3 | +0.20 ± 0.05 | +0.46 ± 0.10 | 1.02-1.26× (mean 1.15) | 1.02-1.27× | 0.79-0.97× |
| no retry on the last hop vs LAQR-E v3 | 5 | **0 / 1** | -0.64 ± 0.37 | -2.2 to +0.0 | 0 / 0 | +0.01 ± 0.06 | +0.05 ± 0.14 | 0.99-1.01× (mean 1.00) | 0.99-1.03× | 0.98-1.00× |
| candidates ordered by Q only vs LAQR-E v3 | 5 | **1 / 0** | +0.40 ± 0.27 | -0.4 to +2.3 | 0 / 3 | +0.17 ± 0.05 | +0.22 ± 0.09 | 0.98-1.05× (mean 1.02) | 0.97-1.05× | 0.92-1.04× |
| no dead-end flag in beacons vs LAQR-E v3 | 5 | **0 / 0** | +0.16 ± 0.20 | -0.2 to +1.4 | 0 / 0 | +0.02 ± 0.04 | +0.04 ± 0.11 | 1.00-1.01× (mean 1.00) | 0.99-1.01× | 0.99-1.02× |
| links estimated from beacons only vs LAQR-E v3 | 5 | **0 / 0** | -0.10 ± 0.67 | -1.4 to +1.3 | 1 / 1 | -0.01 ± 0.06 | -0.05 ± 0.11 | 0.87-0.96× (mean 0.92) | 0.87-0.96× | 1.03-1.18× |
| no progress memory vs LAQR-E v3 | 5 | **0 / 0** | +0.24 ± 0.34 | -0.2 to +1.5 | 0 / 2 | +0.11 ± 0.06 | +0.23 ± 0.16 | 1.07-1.18× (mean 1.11) | 1.06-1.18× | 0.79-0.94× |
| no retry suppression vs LAQR-E v3 | 5 | **0 / 1** | -0.10 ± 0.33 | -0.6 to +0.3 | 0 / 1 | +0.08 ± 0.06 | +0.11 ± 0.12 | 1.03-1.09× (mean 1.05) | 1.03-1.09× | 0.91-1.00× |
| beacons every round vs LAQR-E v3 | 5 | **0 / 1** | -1.25 ± 0.39 | -5.5 to +0.0 | 3 / 1 | -0.08 ± 0.06 | -0.05 ± 0.12 | 1.06-1.44× (mean 1.31) | 1.14-1.44× | 0.72-0.98× |
| no retries vs LAQR-E v3 | 5 | **0 / 5** | -17.75 ± 0.81 | -44.9 to -3.0 | 5 / 0 | -0.91 ± 0.07 | -1.84 ± 0.14 | 0.48-0.90× (mean 0.75) | 0.88-1.06× | 1.11-2.17× |
| 2 retries instead of 3 vs LAQR-E v3 | 5 | **0 / 3** | -1.62 ± 0.30 | -5.6 to -0.1 | 1 / 0 | -0.13 ± 0.06 | -0.28 ± 0.11 | 0.90-0.98× (mean 0.95) | 0.96-0.98× | 1.02-1.16× |
| lists stop at 95% reliability vs LAQR-E v3 | 5 | **0 / 1** | -0.72 ± 0.53 | -1.9 to +0.2 | 0 / 4 | +0.32 ± 0.06 | +0.75 ± 0.10 | 0.90-1.00× (mean 0.96) | 0.92-0.99× | 1.02-1.11× |
| no random retry delay vs LAQR-E v3 | 5 | **0 / 2** | -1.72 ± 0.51 | -4.7 to -0.1 | 1 / 0 | -0.04 ± 0.07 | -0.13 ± 0.10 | 1.01-1.04× (mean 1.03) | 1.02-1.09× | 0.96-0.98× |

| Case | LAQR-E v3 | no delivery notices | notices do not repeat earlier deliveries | no retry on the last hop | candidates ordered by Q only | no dead-end flag in beacons | links estimated from beacons only | links learned, age of entries ignored | no progress memory | no retry suppression | beacons every round | no retries | 2 retries instead of 3 | lists stop at 95% reliability | no random retry delay |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 100 nodes, 10 sources, K = 9 | 82.2%, 4.64 s | 77.1%, 5.41 s | 82.6%, 4.79 s | 79.9%, 4.63 s | 84.4%, 4.72 s | 83.5%, 4.64 s | 83.5%, 4.53 s |  | 83.7%, 4.68 s | 82.5%, 4.76 s | 76.7%, 4.25 s | 37.3%, 2.00 s | 76.5%, 4.15 s | 82.4%, 4.74 s | 77.4%, 4.33 s |
| 300 nodes, 2 sources, K = 9 | 99.9%, 1.70 s | 99.6%, 1.81 s | 99.9%, 1.66 s | 99.9%, 1.67 s | 99.5%, 1.76 s | 99.8%, 1.65 s | 99.8%, 1.80 s |  | 99.8%, 1.61 s | 99.9%, 1.65 s | 99.9%, 1.40 s | 96.9%, 1.57 s | 99.4%, 1.67 s | 98.5%, 2.27 s | 99.3%, 1.62 s |
| 300 nodes, 10 sources, K = 9 | 99.2%, 3.71 s | 93.9%, 5.87 s | 98.3%, 4.33 s | 98.5%, 3.75 s | 99.3%, 3.91 s | 99.1%, 3.76 s | 99.0%, 3.49 s |  | 99.0%, 4.02 s | 98.6%, 3.92 s | 98.6%, 4.14 s | 73.0%, 2.45 s | 97.8%, 3.59 s | 98.9%, 3.94 s | 96.9%, 3.82 s |
| 500 nodes, 5 sources, K = 9 | 99.8%, 2.15 s | 99.5%, 2.88 s | 99.8%, 2.25 s | 99.7%, 2.15 s | 99.8%, 2.36 s | 99.7%, 2.19 s | 99.6%, 2.22 s |  | 99.9%, 2.20 s | 99.8%, 2.20 s | 99.8%, 2.09 s | 92.4%, 1.88 s | 99.7%, 2.14 s | 99.5%, 2.68 s | 99.7%, 2.19 s |
| 300 nodes, 5 sources, no fading | 99.4%, 1.82 s | 98.6%, 2.94 s | 98.9%, 1.99 s | 99.3%, 1.86 s | 99.5%, 2.12 s | 99.2%, 1.89 s | 98.1%, 1.89 s |  | 99.3%, 2.04 s | 99.2%, 1.87 s | 99.2%, 1.75 s | 92.2%, 1.55 s | 98.9%, 1.82 s | 97.6%, 1.95 s | 98.5%, 1.85 s |

### The same at 1 and 2 sources (300 nodes)

| Comparison | Cases | Delivery higher / lower (Holm) | Mean change in delivery (points) | Range over cases | Delay shorter / longer (Holm) | Mean change in delay (s) | Slowest 10% of packets (s) | Energy | Energy per delivered packet | First-node lifetime |
|---|---|---|---|---|---|---|---|---|---|---|
| no dead-end flag in beacons vs LAQR-E v3 | 4 | **0 / 0** | -0.20 ± 0.30 | -0.5 to +0.0 | 0 / 1 | +0.02 ± 0.04 | +0.04 ± 0.10 | 1.00-1.00× (mean 1.00) | 1.00-1.01× | 0.98-1.02× |
| lists stop at 95% reliability vs LAQR-E v3 | 4 | **0 / 3** | -2.08 ± 0.92 | -4.1 to -0.2 | 0 / 4 | +0.49 ± 0.05 | +1.38 ± 0.18 | 0.89-0.96× (mean 0.93) | 0.93-0.96× | 1.03-1.16× |
| candidates ordered by Q only vs LAQR-E v3 | 4 | **0 / 0** | +0.05 ± 0.16 | -0.4 to +0.2 | 0 / 2 | +0.13 ± 0.04 | +0.16 ± 0.10 | 1.02-1.07× (mean 1.05) | 1.02-1.07× | 0.93-0.96× |
| links estimated from beacons only vs LAQR-E v3 | 4 | **0 / 0** | -0.23 ± 0.20 | -0.4 to +0.0 | 0 / 2 | +0.10 ± 0.04 | +0.14 ± 0.05 | 0.96-0.98× (mean 0.97) | 0.96-0.98× | 1.02-1.07× |

| Case | LAQR-E v3 | no dead-end flag in beacons | lists stop at 95% reliability | candidates ordered by Q only | links estimated from beacons only |
|---|---|---|---|---|---|
| 1 source, K = 9 | 99.8%, 1.45 s | 99.8%, 1.49 s | 99.6%, 2.17 s | 100.0%, 1.57 s | 99.8%, 1.55 s |
| 2 sources, K = 9 | 99.9%, 1.70 s | 99.8%, 1.65 s | 98.5%, 2.27 s | 99.5%, 1.76 s | 99.8%, 1.80 s |
| 1 source, no fading | 99.8%, 0.85 s | 99.6%, 0.88 s | 97.2%, 1.18 s | 100.0%, 0.99 s | 99.4%, 0.95 s |
| 2 sources, no fading | 99.8%, 1.02 s | 99.3%, 1.08 s | 95.7%, 1.36 s | 100.0%, 1.20 s | 99.4%, 1.13 s |

