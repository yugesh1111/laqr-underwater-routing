# LAQR-E v4: final tests, realistic deployments, harder conditions, single parts (20 Dec 2026)

LAQR-E v4: final tests, realistic deployments, harder conditions and the removal of single parts (docs/36). v4 was chosen on
development seeds 101-110 and frozen on 20 Dec 2026 before any run on seeds 340-359; the comparisons below were fixed then too.

Data (all written by batch.py with --strictRetx=1 --sharedWorld=1):
  results/ns3_eval_v4.csv       the 16 main cases, seeds 350-359, and LQ-T2OR + 1 retry at 1 and 2 sources
  results/ns3_v4_real.csv       10 deployments x 300 and 100 nodes, 5 sources, seeds 340-349
  results/ns3_v4_shortlist.csv  lists of 2, 3, 4 and 6 candidates, seeds 350-359
  results/ns3_v4_payload.csv    32 bytes of sensor data in every packet, lists of 2, 3, 4 and 8, seeds 350-359
  results/ns3_v4_ablation.csv   v4 without one part, 5 general cases and 4 realistic deployments, seeds 350-359
  results/ns3_v3_cw.csv, ns3_v4_cw.csv        the main cases with carrier sensing (UanMacCw) instead of ALOHA, seeds 330-339
  results/ns3_v3_trace.csv, ns3_v4_trace.csv  fading replayed from recordings at 7 sea sites, seeds 330-339
  results/ns3_v3_scale.csv, ns3_v4_scale.csv  1,000 nodes in a 750 m cube with 11 buoys; 300 nodes with 1, 3, 10 buoys, seeds 330-339
  results/ns3_v4_buoys.csv      1 to 3 buoys, 7 cases, seeds 360-369. This test was added after v4 had stood out with 1 buoy on
                                seeds 330-339; its own seeds had never been used
The ns3_v3_* files hold the older versions and QLFR, the ns3_v4_* files v4 on the same seeds.
Differences are paired by seed. A case counts as higher or lower only if its paired t-test survives Holm's correction over the
cases of that comparison. "Mean" is the average over cases for each seed, with a 95% t interval over the seeds.

Usage: python3 ns3_port/report_v4.py [--partial]   -> results/ns3_summary_v4.md


## 1. Main cases on unused seeds (350-359)

| Comparison | Cases | Delivery higher / lower (Holm) | Mean change in delivery (points) | Range over cases | Delay shorter / longer (Holm) | Mean change in delay (s) | Slowest 10% of packets (s) | Energy | Energy per delivered packet | First-node lifetime |
|---|---|---|---|---|---|---|---|---|---|---|
| LAQR-E v4 vs QLFR (published) | 16 | **16 / 0** | +19.27 ± 0.54 | +7.4 to +38.6 | 4 / 11 | +0.17 ± 0.04 | +0.28 ± 0.08 | 0.65-1.14× (mean 0.79) | 0.58-0.69× | 0.88-1.51× |
| LAQR-E v4 vs QLFR + the same add-ons | 16 | **4 / 0** | +0.66 ± 0.26 | +0.0 to +1.4 | 7 / 0 | -0.12 ± 0.03 | -0.23 ± 0.06 | 0.97-1.08× (mean 1.02) | 0.97-1.07× | 0.92-1.04× |
| LAQR-E v4 vs LAQR-E v3 | 16 | **3 / 0** | +0.32 ± 0.11 | -0.2 to +0.7 | 2 / 4 | +0.01 ± 0.03 | -0.10 ± 0.07 | 0.93-1.06× (mean 1.01) | 0.92-1.06× | 0.93-1.07× |
| LAQR-E v3 vs QLFR + the same add-ons | 16 | **1 / 0** | +0.34 ± 0.20 | -0.1 to +1.0 | 11 / 1 | -0.12 ± 0.02 | -0.13 ± 0.04 | 0.96-1.15× (mean 1.02) | 0.96-1.14× | 0.87-1.08× |
| QLFR + the same add-ons vs QLFR (published) | 16 | **16 / 0** | +18.61 ± 0.52 | +7.4 to +38.3 | 1 / 11 | +0.29 ± 0.06 | +0.52 ± 0.11 | 0.66-1.06× (mean 0.77) | 0.59-0.68× | 0.95-1.52× |

| Case | LAQR-E v4 | LAQR-E v3 | QLFR + the same add-ons | QLFR (published) |
|---|---|---|---|---|
| 1 source, K = 9 | 99.8%, 1.49 s | 100.0%, 1.47 s | 99.4%, 1.58 s | 89.2%, 1.24 s |
| 2 sources, K = 9 | 99.9%, 1.73 s | 99.8%, 1.69 s | 99.3%, 1.78 s | 89.8%, 1.59 s |
| 5 sources, K = 9 | 99.6%, 2.42 s | 98.9%, 2.53 s | 98.8%, 2.71 s | 81.9%, 2.46 s |
| 100-500 nodes, spread, K = 9 | 97.9%, 2.53 s | 97.3%, 2.53 s | 97.2%, 2.73 s | 76.4%, 2.31 s |
| 10 sources, K = 9 | 99.2%, 3.88 s | 98.9%, 3.95 s | 98.1%, 4.00 s | 61.4%, 3.04 s |
| 1 m/s, K = 9 | 99.7%, 2.10 s | 99.6%, 2.44 s | 99.1%, 2.34 s | 82.9%, 2.48 s |
| 5 m/s, K = 9 | 98.9%, 2.97 s | 98.5%, 2.75 s | 97.6%, 3.09 s | 82.0%, 2.49 s |
| 100-500 nodes, simultaneous, K = 9 | 97.5%, 2.97 s | 97.1%, 2.99 s | 96.8%, 3.14 s | 69.3%, 2.54 s |
| 1 source, no fading | 99.8%, 0.98 s | 100.0%, 0.86 s | 99.8%, 0.96 s | 92.4%, 0.70 s |
| 2 sources, no fading | 99.9%, 1.18 s | 99.8%, 1.06 s | 99.8%, 1.23 s | 90.1%, 1.06 s |
| 5 sources, no fading | 99.7%, 1.86 s | 99.4%, 1.86 s | 98.8%, 2.08 s | 84.0%, 2.18 s |
| 100-500 nodes, spread, no fading | 97.4%, 1.93 s | 96.7%, 1.86 s | 96.6%, 2.07 s | 79.9%, 2.01 s |
| 10 sources, no fading | 99.3%, 3.71 s | 99.0%, 3.74 s | 99.0%, 3.71 s | 60.8%, 2.81 s |
| 1 m/s, no fading | 100.0%, 1.46 s | 99.6%, 1.87 s | 99.4%, 1.57 s | 83.9%, 2.09 s |
| 5 m/s, no fading | 99.5%, 2.47 s | 98.9%, 2.03 s | 98.1%, 2.40 s | 83.2%, 2.25 s |
| 100-500 nodes, simultaneous, no fading | 96.9%, 2.61 s | 96.4%, 2.58 s | 96.5%, 2.76 s | 69.6%, 2.33 s |

### LAQR-E v4 vs QLFR (published)

| Case | Delivery | Change (points) | Holm p | Delay (s) | Change (s) | Holm p | Energy |
|---|---|---|---|---|---|---|---|
| 1 m/s, K = 9 | 99.7% vs 82.9% | **+16.8 ± 1.8** | 0.000 | 2.10 vs 2.48 | **-0.38 ± 0.10** | 0.000 | 0.78× |
| 1 m/s, no fading | 100.0% vs 83.9% | **+16.0 ± 1.1** | 0.000 | 1.46 vs 2.09 | **-0.64 ± 0.09** | 0.000 | 0.76× |
| 1 source, K = 9 | 99.8% vs 89.2% | **+10.6 ± 0.7** | 0.000 | 1.49 vs 1.24 | **+0.25 ± 0.09** | 0.001 | 0.65× |
| 1 source, no fading | 99.8% vs 92.4% | **+7.4 ± 1.5** | 0.000 | 0.98 vs 0.70 | **+0.27 ± 0.03** | 0.000 | 0.71× |
| 10 sources, K = 9 | 99.2% vs 61.4% | **+37.8 ± 2.2** | 0.000 | 3.88 vs 3.04 | **+0.84 ± 0.13** | 0.000 | 1.05× |
| 10 sources, no fading | 99.3% vs 60.8% | **+38.6 ± 3.0** | 0.000 | 3.71 vs 2.81 | **+0.90 ± 0.22** | 0.000 | 1.14× |
| 100-500 nodes, simultaneous, K = 9 | 97.5% vs 69.3% | **+28.2 ± 1.5** | 0.000 | 2.97 vs 2.54 | **+0.43 ± 0.04** | 0.000 | 0.81× |
| 100-500 nodes, simultaneous, no fading | 96.9% vs 69.6% | **+27.3 ± 0.9** | 0.000 | 2.61 vs 2.33 | **+0.28 ± 0.06** | 0.000 | 0.84× |
| 100-500 nodes, spread, K = 9 | 97.9% vs 76.4% | **+21.5 ± 1.4** | 0.000 | 2.53 vs 2.31 | **+0.22 ± 0.05** | 0.000 | 0.75× |
| 100-500 nodes, spread, no fading | 97.4% vs 79.9% | **+17.5 ± 0.9** | 0.000 | 1.93 vs 2.01 | **-0.08 ± 0.06** | 0.029 | 0.74× |
| 2 sources, K = 9 | 99.9% vs 89.8% | **+10.1 ± 0.7** | 0.000 | 1.73 vs 1.59 | **+0.14 ± 0.09** | 0.018 | 0.68× |
| 2 sources, no fading | 99.9% vs 90.1% | **+9.8 ± 0.8** | 0.000 | 1.18 vs 1.06 | **+0.13 ± 0.07** | 0.018 | 0.69× |
| 5 m/s, K = 9 | 98.9% vs 82.0% | **+17.0 ± 0.9** | 0.000 | 2.97 vs 2.49 | **+0.48 ± 0.08** | 0.000 | 0.77× |
| 5 m/s, no fading | 99.5% vs 83.2% | **+16.3 ± 1.7** | 0.000 | 2.47 vs 2.25 | **+0.23 ± 0.13** | 0.018 | 0.78× |
| 5 sources, K = 9 | 99.6% vs 81.9% | **+17.7 ± 2.6** | 0.000 | 2.42 vs 2.46 | -0.04 ± 0.09 | 0.338 | 0.76× |
| 5 sources, no fading | 99.7% vs 84.0% | **+15.8 ± 1.3** | 0.000 | 1.86 vs 2.18 | **-0.32 ± 0.06** | 0.000 | 0.74× |

Higher in 160 of 160 paired values.

### LAQR-E v4 vs QLFR + the same add-ons

| Case | Delivery | Change (points) | Holm p | Delay (s) | Change (s) | Holm p | Energy |
|---|---|---|---|---|---|---|---|
| 1 m/s, K = 9 | 99.7% vs 99.1% | +0.6 ± 0.8 | 0.482 | 2.10 vs 2.34 | **-0.24 ± 0.06** | 0.000 | 1.07× |
| 1 m/s, no fading | 100.0% vs 99.4% | +0.6 ± 0.6 | 0.482 | 1.46 vs 1.57 | -0.11 ± 0.07 | 0.053 | 1.06× |
| 1 source, K = 9 | 99.8% vs 99.4% | +0.4 ± 0.9 | 1.000 | 1.49 vs 1.58 | -0.10 ± 0.08 | 0.154 | 1.00× |
| 1 source, no fading | 99.8% vs 99.8% | +0.0 ± 0.7 | 1.000 | 0.98 vs 0.96 | +0.02 ± 0.03 | 0.797 | 0.97× |
| 10 sources, K = 9 | 99.2% vs 98.1% | **+1.1 ± 0.6** | 0.026 | 3.88 vs 4.00 | -0.13 ± 0.13 | 0.338 | 1.06× |
| 10 sources, no fading | 99.3% vs 99.0% | +0.3 ± 0.3 | 0.482 | 3.71 vs 3.71 | -0.00 ± 0.13 | 0.969 | 1.08× |
| 100-500 nodes, simultaneous, K = 9 | 97.5% vs 96.8% | +0.6 ± 0.6 | 0.439 | 2.97 vs 3.14 | **-0.17 ± 0.05** | 0.000 | 1.02× |
| 100-500 nodes, simultaneous, no fading | 96.9% vs 96.5% | +0.4 ± 0.5 | 0.482 | 2.61 vs 2.76 | **-0.14 ± 0.04** | 0.000 | 1.02× |
| 100-500 nodes, spread, K = 9 | 97.9% vs 97.2% | **+0.6 ± 0.3** | 0.006 | 2.53 vs 2.73 | **-0.20 ± 0.07** | 0.001 | 1.01× |
| 100-500 nodes, spread, no fading | 97.4% vs 96.6% | **+0.7 ± 0.4** | 0.040 | 1.93 vs 2.07 | **-0.14 ± 0.03** | 0.000 | 0.99× |
| 2 sources, K = 9 | 99.9% vs 99.3% | +0.6 ± 0.5 | 0.239 | 1.73 vs 1.78 | -0.04 ± 0.09 | 0.797 | 1.01× |
| 2 sources, no fading | 99.9% vs 99.8% | +0.1 ± 0.4 | 1.000 | 1.18 vs 1.23 | -0.04 ± 0.06 | 0.605 | 0.97× |
| 5 m/s, K = 9 | 98.9% vs 97.6% | **+1.4 ± 0.7** | 0.026 | 2.97 vs 3.09 | -0.12 ± 0.09 | 0.094 | 1.03× |
| 5 m/s, no fading | 99.5% vs 98.1% | +1.4 ± 0.9 | 0.063 | 2.47 vs 2.40 | +0.07 ± 0.09 | 0.452 | 1.05× |
| 5 sources, K = 9 | 99.6% vs 98.8% | +0.8 ± 0.8 | 0.482 | 2.42 vs 2.71 | **-0.30 ± 0.09** | 0.000 | 1.02× |
| 5 sources, no fading | 99.7% vs 98.8% | +0.9 ± 0.7 | 0.228 | 1.86 vs 2.08 | **-0.22 ± 0.08** | 0.001 | 1.00× |

Higher in 100 of 160 paired values.

### LAQR-E v4 vs LAQR-E v3

| Case | Delivery | Change (points) | Holm p | Delay (s) | Change (s) | Holm p | Energy |
|---|---|---|---|---|---|---|---|
| 1 m/s, K = 9 | 99.7% vs 99.6% | +0.1 ± 0.3 | 1.000 | 2.10 vs 2.44 | **-0.33 ± 0.10** | 0.001 | 0.96× |
| 1 m/s, no fading | 100.0% vs 99.6% | +0.3 ± 0.5 | 1.000 | 1.46 vs 1.87 | **-0.41 ± 0.09** | 0.000 | 0.93× |
| 1 source, K = 9 | 99.8% vs 100.0% | -0.2 ± 0.5 | 1.000 | 1.49 vs 1.47 | +0.01 ± 0.07 | 1.000 | 1.02× |
| 1 source, no fading | 99.8% vs 100.0% | -0.2 ± 0.5 | 1.000 | 0.98 vs 0.86 | **+0.12 ± 0.05** | 0.005 | 1.00× |
| 10 sources, K = 9 | 99.2% vs 98.9% | +0.4 ± 0.6 | 1.000 | 3.88 vs 3.95 | -0.07 ± 0.16 | 1.000 | 1.00× |
| 10 sources, no fading | 99.3% vs 99.0% | +0.4 ± 0.3 | 0.183 | 3.71 vs 3.74 | -0.03 ± 0.17 | 1.000 | 1.01× |
| 100-500 nodes, simultaneous, K = 9 | 97.5% vs 97.1% | +0.3 ± 0.6 | 1.000 | 2.97 vs 2.99 | -0.02 ± 0.05 | 1.000 | 1.01× |
| 100-500 nodes, simultaneous, no fading | 96.9% vs 96.4% | **+0.5 ± 0.2** | 0.020 | 2.61 vs 2.58 | +0.03 ± 0.06 | 1.000 | 1.02× |
| 100-500 nodes, spread, K = 9 | 97.9% vs 97.3% | **+0.6 ± 0.3** | 0.020 | 2.53 vs 2.53 | +0.00 ± 0.06 | 1.000 | 1.01× |
| 100-500 nodes, spread, no fading | 97.4% vs 96.7% | **+0.7 ± 0.3** | 0.023 | 1.93 vs 1.86 | +0.07 ± 0.04 | 0.056 | 1.01× |
| 2 sources, K = 9 | 99.9% vs 99.8% | +0.1 ± 0.4 | 1.000 | 1.73 vs 1.69 | +0.04 ± 0.10 | 1.000 | 1.02× |
| 2 sources, no fading | 99.9% vs 99.8% | +0.1 ± 0.4 | 1.000 | 1.18 vs 1.06 | **+0.12 ± 0.04** | 0.001 | 1.01× |
| 5 m/s, K = 9 | 98.9% vs 98.5% | +0.4 ± 0.4 | 0.574 | 2.97 vs 2.75 | **+0.22 ± 0.11** | 0.013 | 1.04× |
| 5 m/s, no fading | 99.5% vs 98.9% | +0.6 ± 0.5 | 0.263 | 2.47 vs 2.03 | **+0.44 ± 0.07** | 0.000 | 1.06× |
| 5 sources, K = 9 | 99.6% vs 98.9% | +0.7 ± 0.8 | 0.900 | 2.42 vs 2.53 | -0.11 ± 0.09 | 0.173 | 1.00× |
| 5 sources, no fading | 99.7% vs 99.4% | +0.4 ± 0.5 | 1.000 | 1.86 vs 1.86 | -0.00 ± 0.08 | 1.000 | 1.00× |

Higher in 80 of 160 paired values.

### 1 and 2 sources against LQ-T2OR + 1 retry

| Comparison | Cases | Delivery higher / lower (Holm) | Mean change in delivery (points) | Range over cases | Delay shorter / longer (Holm) | Mean change in delay (s) | Slowest 10% of packets (s) | Energy | Energy per delivered packet | First-node lifetime |
|---|---|---|---|---|---|---|---|---|---|---|
| LAQR-E v4 vs LQ-T2OR + 1 retry | 4 | **2 / 0** | +0.95 ± 0.48 | -0.2 to +2.6 | 4 / 0 | -1.31 ± 0.05 | -1.92 ± 0.20 | 0.25-0.26× (mean 0.26) | 0.25-0.26× | 4.12-4.27× |

### LAQR-E v4 vs LQ-T2OR + 1 retry

| Case | Delivery | Change (points) | Holm p | Delay (s) | Change (s) | Holm p | Energy |
|---|---|---|---|---|---|---|---|
| 1 source, K = 9 | 99.8% vs 99.8% | +0.0 ± 0.7 | 1.000 | 1.49 vs 1.98 | **-0.50 ± 0.11** | 0.000 | 0.25× |
| 1 source, no fading | 99.8% vs 100.0% | -0.2 ± 0.5 | 0.687 | 0.98 vs 2.25 | **-1.27 ± 0.06** | 0.000 | 0.26× |
| 2 sources, K = 9 | 99.9% vs 98.5% | **+1.4 ± 1.1** | 0.049 | 1.73 vs 3.03 | **-1.30 ± 0.11** | 0.000 | 0.25× |
| 2 sources, no fading | 99.9% vs 97.3% | **+2.6 ± 1.0** | 0.001 | 1.18 vs 3.36 | **-2.18 ± 0.13** | 0.000 | 0.26× |

Higher in 18 of 40 paired values.

## 2. Node types as in real deployments (seeds 340-349)

| Comparison | Cases | Delivery higher / lower (Holm) | Mean change in delivery (points) | Range over cases | Delay shorter / longer (Holm) | Mean change in delay (s) | Slowest 10% of packets (s) | Energy | Energy per delivered packet | First-node lifetime |
|---|---|---|---|---|---|---|---|---|---|---|
| LAQR-E v4 vs QLFR (published) | 20 | **20 / 0** | +23.69 ± 2.27 | +11.2 to +41.0 | 9 / 10 | +0.20 ± 0.09 | +0.47 ± 0.17 | 0.71-1.19× (mean 0.91) | 0.63-0.70× | 0.79-1.56× |
| LAQR-E v4 vs QLFR + the same add-ons | 20 | **0 / 1** | +0.62 ± 0.33 | -1.0 to +2.1 | 8 / 0 | -0.12 ± 0.03 | -0.23 ± 0.06 | 1.01-1.11× (mean 1.04) | 0.99-1.10× | 0.89-1.02× |
| LAQR-E v4 vs LAQR-E v3 | 20 | **0 / 0** | +0.77 ± 0.33 | -0.1 to +2.4 | 2 / 0 | -0.12 ± 0.06 | -0.23 ± 0.12 | 0.94-1.03× (mean 0.97) | 0.93-1.03× | 0.94-1.13× |
| LAQR-E v3 vs QLFR + the same add-ons | 20 | **0 / 0** | -0.16 ± 0.30 | -1.1 to +0.8 | 1 / 0 | +0.00 ± 0.04 | +0.00 ± 0.10 | 1.00-1.16× (mean 1.08) | 1.01-1.16× | 0.86-1.03× |
| QLFR + the same add-ons vs QLFR (published) | 20 | **20 / 0** | +23.07 ± 2.14 | +10.9 to +40.8 | 5 / 10 | +0.32 ± 0.09 | +0.70 ± 0.18 | 0.69-1.15× (mean 0.88) | 0.59-0.71× | 0.79-1.61× |
| LAQR-E v4 vs LAQR-E full, longer lists | 20 | **5 / 0** | +2.55 ± 0.69 | +0.3 to +5.8 | 11 / 0 | -0.11 ± 0.03 | -0.23 ± 0.06 | 1.01-1.08× (mean 1.05) | 0.98-1.08× | 0.93-1.01× |
| LAQR-E v4 vs QLFR + 1 retry | 20 | **20 / 0** | +13.37 ± 1.61 | +9.6 to +20.2 | 12 / 1 | -0.36 ± 0.08 | -0.87 ± 0.16 | 0.61-0.80× (mean 0.70) | 0.54-0.64× | 1.22-1.81× |
| LAQR-E v4 vs LQ-T2OR + 1 retry | 20 | **19 / 0** | +7.65 ± 1.08 | +3.1 to +10.4 | 20 / 0 | -2.58 ± 0.14 | -5.47 ± 0.30 | 0.29-0.38× (mean 0.34) | 0.27-0.35× | 2.73-4.31× |

| Case | LAQR-E v4 | LAQR-E v3 | QLFR + the same add-ons | LAQR-E full, longer lists | QLFR (published) | QLFR + 1 retry | LQ-T2OR + 1 retry |
|---|---|---|---|---|---|---|---|
| 300 nodes: all nodes fixed | 100.0%, 1.98 s | 99.8%, 2.17 s | 99.6%, 2.09 s | 99.6%, 2.14 s | 85.0%, 2.33 s | 90.2%, 2.83 s | 89.9%, 6.49 s |
| 300 nodes: relays on cables, 0.3 m/s current | 100.0%, 1.97 s | 99.8%, 2.13 s | 99.7%, 2.08 s | 99.6%, 2.10 s | 85.2%, 2.32 s | 89.8%, 2.78 s | 90.4%, 6.56 s |
| 300 nodes: cables, 3 source vehicles at 1 m/s | 99.6%, 1.21 s | 99.2%, 1.32 s | 99.4%, 1.34 s | 98.4%, 1.37 s | 88.4%, 1.47 s | 89.8%, 1.68 s | 90.8%, 3.70 s |
| 300 nodes: cables, 3 source vehicles at 2 m/s | 99.6%, 1.22 s | 98.8%, 1.35 s | 99.1%, 1.37 s | 98.1%, 1.37 s | 87.2%, 1.44 s | 89.7%, 1.65 s | 90.8%, 3.64 s |
| 300 nodes: cables, 3 source vehicles at 3 m/s | 99.6%, 1.21 s | 98.7%, 1.37 s | 99.3%, 1.37 s | 98.4%, 1.37 s | 88.3%, 1.44 s | 89.8%, 1.66 s | 90.8%, 3.59 s |
| 300 nodes: cables tilt up to 30 degrees in a 1 m/s current, 3 source vehicles at 2 m/s | 99.1%, 1.24 s | 98.4%, 1.38 s | 98.8%, 1.37 s | 97.4%, 1.41 s | 86.7%, 1.41 s | 89.4%, 1.70 s | 90.7%, 3.64 s |
| 300 nodes: cables, 3 relay vehicles at 2 m/s | 100.0%, 1.96 s | 99.8%, 2.20 s | 99.6%, 2.13 s | 99.4%, 2.13 s | 85.3%, 2.32 s | 89.3%, 2.82 s | 89.5%, 6.58 s |
| 300 nodes: relays float in a 0.3 m/s current | 100.0%, 1.98 s | 99.6%, 2.18 s | 99.5%, 2.14 s | 99.4%, 2.23 s | 84.8%, 2.39 s | 89.6%, 2.95 s | 89.8%, 6.45 s |
| 300 nodes: floating relays, 3 source vehicles at 2 m/s | 99.6%, 1.24 s | 99.2%, 1.37 s | 99.0%, 1.39 s | 98.4%, 1.43 s | 87.0%, 1.47 s | 89.4%, 1.76 s | 90.4%, 3.66 s |
| 300 nodes: every sensor wanders at 3 m/s (the base paper's model) | 99.6%, 2.39 s | 99.7%, 2.27 s | 99.2%, 2.53 s | 98.9%, 2.66 s | 83.3%, 2.43 s | 89.2%, 3.05 s | 89.4%, 6.59 s |
| 100 nodes: all nodes fixed | 95.7%, 2.50 s | 94.6%, 2.64 s | 95.5%, 2.64 s | 92.3%, 2.55 s | 56.0%, 1.74 s | 75.5%, 2.63 s | 86.7%, 4.62 s |
| 100 nodes: relays on cables, 0.3 m/s current | 94.8%, 2.56 s | 94.7%, 2.61 s | 95.8%, 2.57 s | 91.7%, 2.54 s | 55.0%, 1.66 s | 75.2%, 2.63 s | 87.6%, 4.72 s |
| 100 nodes: cables, 3 source vehicles at 1 m/s | 95.0%, 1.49 s | 93.8%, 1.67 s | 93.0%, 1.61 s | 90.5%, 1.56 s | 67.3%, 1.06 s | 81.2%, 1.64 s | 91.4%, 2.87 s |
| 100 nodes: cables, 3 source vehicles at 2 m/s | 94.8%, 1.56 s | 94.1%, 1.68 s | 94.9%, 1.66 s | 91.2%, 1.64 s | 68.2%, 1.18 s | 81.9%, 1.72 s | 91.5%, 2.93 s |
| 100 nodes: cables, 3 source vehicles at 3 m/s | 95.3%, 1.58 s | 93.9%, 1.72 s | 94.0%, 1.69 s | 90.5%, 1.64 s | 66.8%, 1.13 s | 81.2%, 1.67 s | 91.9%, 2.95 s |
| 100 nodes: cables tilt up to 30 degrees in a 1 m/s current, 3 source vehicles at 2 m/s | 94.0%, 1.59 s | 92.6%, 1.74 s | 93.0%, 1.71 s | 89.4%, 1.66 s | 66.1%, 1.16 s | 78.4%, 1.71 s | 90.9%, 2.98 s |
| 100 nodes: cables, 3 relay vehicles at 2 m/s | 96.4%, 2.54 s | 95.3%, 2.55 s | 96.0%, 2.57 s | 91.4%, 2.52 s | 55.4%, 1.71 s | 76.6%, 2.62 s | 87.6%, 4.78 s |
| 100 nodes: relays float in a 0.3 m/s current | 95.6%, 2.52 s | 95.2%, 2.68 s | 94.8%, 2.64 s | 92.8%, 2.61 s | 56.6%, 1.76 s | 77.5%, 2.71 s | 87.5%, 4.63 s |
| 100 nodes: floating relays, 3 source vehicles at 2 m/s | 96.7%, 1.61 s | 95.2%, 1.74 s | 94.6%, 1.71 s | 92.8%, 1.64 s | 67.3%, 1.20 s | 82.2%, 1.71 s | 91.3%, 2.95 s |
| 100 nodes: every sensor wanders at 3 m/s (the base paper's model) | 92.6%, 2.99 s | 90.2%, 2.99 s | 90.8%, 3.10 s | 86.8%, 3.03 s | 54.4%, 1.74 s | 74.6%, 2.64 s | 86.0%, 4.65 s |

### LAQR-E v4 vs QLFR (published)

| Case | Delivery | Change (points) | Holm p | Delay (s) | Change (s) | Holm p | Energy |
|---|---|---|---|---|---|---|---|
| 100 nodes: all nodes fixed | 95.7% vs 56.0% | **+39.6 ± 6.1** | 0.000 | 2.50 vs 1.74 | **+0.76 ± 0.23** | 0.000 | 1.16× |
| 100 nodes: cables tilt up to 30 degrees in a 1 m/s current, 3 source vehicles at 2 m/s | 94.0% vs 66.1% | **+27.9 ± 3.7** | 0.000 | 1.59 vs 1.16 | **+0.44 ± 0.16** | 0.001 | 1.00× |
| 100 nodes: cables, 3 relay vehicles at 2 m/s | 96.4% vs 55.4% | **+41.0 ± 5.3** | 0.000 | 2.54 vs 1.71 | **+0.83 ± 0.24** | 0.000 | 1.18× |
| 100 nodes: cables, 3 source vehicles at 1 m/s | 95.0% vs 67.3% | **+27.8 ± 5.0** | 0.000 | 1.49 vs 1.06 | **+0.43 ± 0.18** | 0.002 | 1.00× |
| 100 nodes: cables, 3 source vehicles at 2 m/s | 94.8% vs 68.2% | **+26.6 ± 4.5** | 0.000 | 1.56 vs 1.18 | **+0.38 ± 0.17** | 0.002 | 0.98× |
| 100 nodes: cables, 3 source vehicles at 3 m/s | 95.3% vs 66.8% | **+28.5 ± 4.9** | 0.000 | 1.58 vs 1.13 | **+0.46 ± 0.17** | 0.001 | 0.99× |
| 100 nodes: every sensor wanders at 3 m/s (the base paper's model) | 92.6% vs 54.4% | **+38.2 ± 4.0** | 0.000 | 2.99 vs 1.74 | **+1.25 ± 0.12** | 0.000 | 1.16× |
| 100 nodes: floating relays, 3 source vehicles at 2 m/s | 96.7% vs 67.3% | **+29.4 ± 4.6** | 0.000 | 1.61 vs 1.20 | **+0.41 ± 0.15** | 0.001 | 0.99× |
| 100 nodes: relays float in a 0.3 m/s current | 95.6% vs 56.6% | **+39.0 ± 4.5** | 0.000 | 2.52 vs 1.76 | **+0.76 ± 0.24** | 0.000 | 1.15× |
| 100 nodes: relays on cables, 0.3 m/s current | 94.8% vs 55.0% | **+39.8 ± 5.1** | 0.000 | 2.56 vs 1.66 | **+0.90 ± 0.25** | 0.000 | 1.19× |
| 300 nodes: all nodes fixed | 100.0% vs 85.0% | **+15.0 ± 3.9** | 0.000 | 1.98 vs 2.33 | **-0.35 ± 0.10** | 0.000 | 0.76× |
| 300 nodes: cables tilt up to 30 degrees in a 1 m/s current, 3 source vehicles at 2 m/s | 99.1% vs 86.7% | **+12.4 ± 2.2** | 0.000 | 1.24 vs 1.41 | **-0.18 ± 0.05** | 0.000 | 0.73× |
| 300 nodes: cables, 3 relay vehicles at 2 m/s | 100.0% vs 85.3% | **+14.7 ± 2.6** | 0.000 | 1.96 vs 2.32 | **-0.36 ± 0.07** | 0.000 | 0.77× |
| 300 nodes: cables, 3 source vehicles at 1 m/s | 99.6% vs 88.4% | **+11.2 ± 1.0** | 0.000 | 1.21 vs 1.47 | **-0.27 ± 0.06** | 0.000 | 0.71× |
| 300 nodes: cables, 3 source vehicles at 2 m/s | 99.6% vs 87.2% | **+12.4 ± 1.7** | 0.000 | 1.22 vs 1.44 | **-0.22 ± 0.07** | 0.000 | 0.72× |
| 300 nodes: cables, 3 source vehicles at 3 m/s | 99.6% vs 88.3% | **+11.2 ± 1.1** | 0.000 | 1.21 vs 1.44 | **-0.23 ± 0.06** | 0.000 | 0.72× |
| 300 nodes: every sensor wanders at 3 m/s (the base paper's model) | 99.6% vs 83.3% | **+16.3 ± 2.5** | 0.000 | 2.39 vs 2.43 | -0.04 ± 0.11 | 0.388 | 0.75× |
| 300 nodes: floating relays, 3 source vehicles at 2 m/s | 99.6% vs 87.0% | **+12.6 ± 1.5** | 0.000 | 1.24 vs 1.47 | **-0.23 ± 0.06** | 0.000 | 0.72× |
| 300 nodes: relays float in a 0.3 m/s current | 100.0% vs 84.8% | **+15.2 ± 4.5** | 0.000 | 1.98 vs 2.39 | **-0.42 ± 0.06** | 0.000 | 0.76× |
| 300 nodes: relays on cables, 0.3 m/s current | 100.0% vs 85.2% | **+14.8 ± 1.9** | 0.000 | 1.97 vs 2.32 | **-0.35 ± 0.10** | 0.000 | 0.77× |

Higher in 200 of 200 paired values.

### LAQR-E v4 vs QLFR + the same add-ons

| Case | Delivery | Change (points) | Holm p | Delay (s) | Change (s) | Holm p | Energy |
|---|---|---|---|---|---|---|---|
| 100 nodes: all nodes fixed | 95.7% vs 95.5% | +0.2 ± 1.1 | 1.000 | 2.50 vs 2.64 | -0.14 ± 0.09 | 0.072 | 1.01× |
| 100 nodes: cables tilt up to 30 degrees in a 1 m/s current, 3 source vehicles at 2 m/s | 94.0% vs 93.0% | +0.9 ± 1.5 | 1.000 | 1.59 vs 1.71 | -0.12 ± 0.08 | 0.080 | 1.02× |
| 100 nodes: cables, 3 relay vehicles at 2 m/s | 96.4% vs 96.0% | +0.4 ± 1.0 | 1.000 | 2.54 vs 2.57 | -0.03 ± 0.13 | 1.000 | 1.04× |
| 100 nodes: cables, 3 source vehicles at 1 m/s | 95.0% vs 93.0% | +2.0 ± 2.4 | 0.974 | 1.49 vs 1.61 | -0.13 ± 0.08 | 0.054 | 1.02× |
| 100 nodes: cables, 3 source vehicles at 2 m/s | 94.8% vs 94.9% | -0.0 ± 0.9 | 1.000 | 1.56 vs 1.66 | -0.10 ± 0.07 | 0.089 | 1.01× |
| 100 nodes: cables, 3 source vehicles at 3 m/s | 95.3% vs 94.0% | +1.3 ± 1.1 | 0.441 | 1.58 vs 1.69 | -0.11 ± 0.08 | 0.091 | 1.02× |
| 100 nodes: every sensor wanders at 3 m/s (the base paper's model) | 92.6% vs 90.8% | +1.8 ± 1.7 | 0.680 | 2.99 vs 3.10 | -0.11 ± 0.12 | 0.214 | 1.01× |
| 100 nodes: floating relays, 3 source vehicles at 2 m/s | 96.7% vs 94.6% | +2.1 ± 1.9 | 0.650 | 1.61 vs 1.71 | -0.10 ± 0.07 | 0.091 | 1.01× |
| 100 nodes: relays float in a 0.3 m/s current | 95.6% vs 94.8% | +0.8 ± 1.2 | 1.000 | 2.52 vs 2.64 | -0.12 ± 0.09 | 0.091 | 1.03× |
| 100 nodes: relays on cables, 0.3 m/s current | 94.8% vs 95.8% | **-1.0 ± 0.5** | 0.011 | 2.56 vs 2.57 | -0.01 ± 0.11 | 1.000 | 1.04× |
| 300 nodes: all nodes fixed | 100.0% vs 99.6% | +0.4 ± 0.4 | 0.575 | 1.98 vs 2.09 | -0.10 ± 0.09 | 0.105 | 1.10× |
| 300 nodes: cables tilt up to 30 degrees in a 1 m/s current, 3 source vehicles at 2 m/s | 99.1% vs 98.8% | +0.2 ± 0.9 | 1.000 | 1.24 vs 1.37 | **-0.14 ± 0.08** | 0.040 | 1.04× |
| 300 nodes: cables, 3 relay vehicles at 2 m/s | 100.0% vs 99.6% | +0.4 ± 0.4 | 0.974 | 1.96 vs 2.13 | **-0.17 ± 0.07** | 0.006 | 1.11× |
| 300 nodes: cables, 3 source vehicles at 1 m/s | 99.6% vs 99.4% | +0.3 ± 0.4 | 1.000 | 1.21 vs 1.34 | **-0.13 ± 0.05** | 0.002 | 1.04× |
| 300 nodes: cables, 3 source vehicles at 2 m/s | 99.6% vs 99.1% | +0.5 ± 0.7 | 1.000 | 1.22 vs 1.37 | **-0.15 ± 0.03** | 0.000 | 1.05× |
| 300 nodes: cables, 3 source vehicles at 3 m/s | 99.6% vs 99.3% | +0.3 ± 0.6 | 1.000 | 1.21 vs 1.37 | **-0.16 ± 0.06** | 0.003 | 1.02× |
| 300 nodes: every sensor wanders at 3 m/s (the base paper's model) | 99.6% vs 99.2% | +0.5 ± 0.5 | 0.956 | 2.39 vs 2.53 | **-0.15 ± 0.08** | 0.039 | 1.04× |
| 300 nodes: floating relays, 3 source vehicles at 2 m/s | 99.6% vs 99.0% | +0.6 ± 0.6 | 0.783 | 1.24 vs 1.39 | **-0.14 ± 0.04** | 0.000 | 1.04× |
| 300 nodes: relays float in a 0.3 m/s current | 100.0% vs 99.5% | +0.5 ± 0.5 | 0.818 | 1.98 vs 2.14 | **-0.17 ± 0.08** | 0.021 | 1.09× |
| 300 nodes: relays on cables, 0.3 m/s current | 100.0% vs 99.7% | +0.3 ± 0.4 | 1.000 | 1.97 vs 2.08 | -0.11 ± 0.08 | 0.091 | 1.10× |

Higher in 100 of 200 paired values.

### Packets of the vehicles and of the fixed floor sensors

| Deployment | Protocol | Delivery, vehicles | Delivery, floor sensors | Delay, vehicles (s) | Delay, floor sensors (s) |
|---|---|---|---|---|---|
| 300 nodes: cables, 3 source vehicles at 1 m/s | LAQR-E v4 | 99.4% | 100.0% | 0.90 | 1.66 |
| 300 nodes: cables, 3 source vehicles at 1 m/s | QLFR + the same add-ons | 99.0% | 99.9% | 1.01 | 1.83 |
| 300 nodes: cables, 3 source vehicles at 1 m/s | QLFR (published) | 86.3% | 91.7% | 1.08 | 2.03 |
| 300 nodes: cables, 3 source vehicles at 2 m/s | LAQR-E v4 | 99.3% | 100.0% | 0.93 | 1.66 |
| 300 nodes: cables, 3 source vehicles at 2 m/s | QLFR + the same add-ons | 98.7% | 99.7% | 1.04 | 1.87 |
| 300 nodes: cables, 3 source vehicles at 2 m/s | QLFR (published) | 83.6% | 92.5% | 1.02 | 2.01 |
| 300 nodes: cables, 3 source vehicles at 3 m/s | LAQR-E v4 | 99.3% | 100.0% | 0.92 | 1.65 |
| 300 nodes: cables, 3 source vehicles at 3 m/s | QLFR + the same add-ons | 98.8% | 100.0% | 1.03 | 1.87 |
| 300 nodes: cables, 3 source vehicles at 3 m/s | QLFR (published) | 86.0% | 91.8% | 1.01 | 2.04 |
| 300 nodes: cables tilt up to 30 degrees in a 1 m/s current, 3 source vehicles at 2 m/s | LAQR-E v4 | 98.5% | 100.0% | 0.91 | 1.71 |
| 300 nodes: cables tilt up to 30 degrees in a 1 m/s current, 3 source vehicles at 2 m/s | QLFR + the same add-ons | 98.3% | 99.7% | 1.03 | 1.88 |
| 300 nodes: cables tilt up to 30 degrees in a 1 m/s current, 3 source vehicles at 2 m/s | QLFR (published) | 83.5% | 91.4% | 1.01 | 1.97 |
| 300 nodes: floating relays, 3 source vehicles at 2 m/s | LAQR-E v4 | 99.4% | 100.0% | 0.94 | 1.69 |
| 300 nodes: floating relays, 3 source vehicles at 2 m/s | QLFR + the same add-ons | 98.5% | 99.8% | 1.05 | 1.88 |
| 300 nodes: floating relays, 3 source vehicles at 2 m/s | QLFR (published) | 85.3% | 89.6% | 1.05 | 2.08 |
| 100 nodes: cables, 3 source vehicles at 1 m/s | LAQR-E v4 | 94.2% | 96.3% | 1.12 | 2.04 |
| 100 nodes: cables, 3 source vehicles at 1 m/s | QLFR + the same add-ons | 92.3% | 94.0% | 1.25 | 2.15 |
| 100 nodes: cables, 3 source vehicles at 1 m/s | QLFR (published) | 68.2% | 65.9% | 0.71 | 1.61 |
| 100 nodes: cables, 3 source vehicles at 2 m/s | LAQR-E v4 | 93.9% | 96.2% | 1.20 | 2.09 |
| 100 nodes: cables, 3 source vehicles at 2 m/s | QLFR + the same add-ons | 94.4% | 95.6% | 1.26 | 2.27 |
| 100 nodes: cables, 3 source vehicles at 2 m/s | QLFR (published) | 68.9% | 67.1% | 0.84 | 1.72 |
| 100 nodes: cables, 3 source vehicles at 3 m/s | LAQR-E v4 | 94.6% | 96.4% | 1.25 | 2.07 |
| 100 nodes: cables, 3 source vehicles at 3 m/s | QLFR + the same add-ons | 93.4% | 95.0% | 1.33 | 2.23 |
| 100 nodes: cables, 3 source vehicles at 3 m/s | QLFR (published) | 69.0% | 63.5% | 0.79 | 1.69 |
| 100 nodes: cables tilt up to 30 degrees in a 1 m/s current, 3 source vehicles at 2 m/s | LAQR-E v4 | 92.7% | 95.9% | 1.21 | 2.14 |
| 100 nodes: cables tilt up to 30 degrees in a 1 m/s current, 3 source vehicles at 2 m/s | QLFR + the same add-ons | 91.7% | 95.1% | 1.31 | 2.28 |
| 100 nodes: cables tilt up to 30 degrees in a 1 m/s current, 3 source vehicles at 2 m/s | QLFR (published) | 65.8% | 66.5% | 0.80 | 1.67 |
| 100 nodes: floating relays, 3 source vehicles at 2 m/s | LAQR-E v4 | 96.3% | 97.4% | 1.24 | 2.16 |
| 100 nodes: floating relays, 3 source vehicles at 2 m/s | QLFR + the same add-ons | 94.3% | 95.1% | 1.33 | 2.27 |
| 100 nodes: floating relays, 3 source vehicles at 2 m/s | QLFR (published) | 68.4% | 65.6% | 0.83 | 1.79 |

## 3. Short candidate lists (10 sources, K = 9, seeds 350-359)

| Comparison | Cases | Delivery higher / lower (Holm) | Mean change in delivery (points) | Range over cases | Delay shorter / longer (Holm) | Mean change in delay (s) | Slowest 10% of packets (s) | Energy | Energy per delivered packet | First-node lifetime |
|---|---|---|---|---|---|---|---|---|---|---|
| LAQR-E v4 vs QLFR + the same add-ons | 8 | **8 / 0** | +11.59 ± 1.23 | +2.3 to +22.1 | 1 / 1 | +0.04 ± 0.04 | +0.03 ± 0.06 | 1.04-1.22× (mean 1.11) | 0.77-1.05× | 0.85-0.98× |
| LAQR-E v4 vs LAQR-E v3 | 8 | **0 / 0** | +2.03 ± 1.48 | +0.9 to +3.4 | 0 / 1 | +0.06 ± 0.06 | +0.02 ± 0.08 | 1.02-1.03× (mean 1.02) | 0.98-1.01× | 0.93-1.00× |
| LAQR-E v4 vs links from beacons only | 8 | **6 / 0** | +10.73 ± 0.65 | +0.5 to +23.7 | 0 / 7 | +0.32 ± 0.05 | +0.47 ± 0.09 | 1.12-1.25× (mean 1.16) | 0.79-1.11× | 0.86-0.95× |
| LAQR-E v4 vs learned links, age of entries ignored | 8 | **4 / 0** | +2.74 ± 0.71 | +0.3 to +6.4 | 4 / 0 | -0.15 ± 0.05 | -0.21 ± 0.08 | 1.01-1.06× (mean 1.04) | 0.95-1.06× | 0.93-1.01× |
| LAQR-E v4 vs learned links also inside the Q-values | 8 | **1 / 1** | -0.50 ± 0.78 | -2.6 to +1.9 | 5 / 0 | -0.21 ± 0.05 | -0.29 ± 0.12 | 0.90-0.97× (mean 0.95) | 0.90-0.99× | 0.99-1.10× |

| Case | LAQR-E v4 | LAQR-E v3 | QLFR + the same add-ons | links from beacons only | learned links, age of entries ignored | learned links also inside the Q-values |
|---|---|---|---|---|---|---|
| 100 nodes, list of 2 | 55.0%, 5.10 s | 53.9%, 4.88 s | 39.6%, 4.62 s | 40.0%, 4.36 s | 51.5%, 5.25 s | 55.4%, 5.21 s |
| 100 nodes, list of 3 | 71.2%, 4.82 s | 69.0%, 4.76 s | 62.1%, 4.63 s | 64.7%, 4.51 s | 70.2%, 4.94 s | 69.3%, 4.94 s |
| 100 nodes, list of 4 | 79.6%, 4.85 s | 76.2%, 4.70 s | 74.6%, 4.71 s | 77.0%, 4.57 s | 79.2%, 4.83 s | 79.2%, 4.87 s |
| 300 nodes, list of 2 | 66.7%, 4.59 s | 64.5%, 4.56 s | 44.6%, 4.34 s | 43.0%, 3.99 s | 60.3%, 4.81 s | 69.3%, 4.88 s |
| 300 nodes, list of 3 | 85.1%, 4.15 s | 82.1%, 4.15 s | 69.5%, 4.20 s | 69.6%, 3.89 s | 81.2%, 4.42 s | 86.1%, 4.36 s |
| 300 nodes, list of 4 | 92.9%, 3.82 s | 91.8%, 3.87 s | 84.5%, 4.18 s | 86.0%, 3.85 s | 90.9%, 4.06 s | 92.8%, 4.15 s |
| 300 nodes, list of 6 | 97.8%, 3.82 s | 96.9%, 3.75 s | 95.5%, 4.07 s | 97.3%, 3.62 s | 97.5%, 3.72 s | 98.1%, 4.12 s |
| 500 nodes, list of 3 | 85.9%, 4.03 s | 83.6%, 3.99 s | 71.0%, 4.10 s | 70.7%, 3.78 s | 81.5%, 4.31 s | 88.0%, 4.28 s |

### LAQR-E v4 vs QLFR + the same add-ons

| Case | Delivery | Change (points) | Holm p | Delay (s) | Change (s) | Holm p | Energy |
|---|---|---|---|---|---|---|---|
| 100 nodes, list of 2 | 55.0% vs 39.6% | **+15.4 ± 2.0** | 0.000 | 5.10 vs 4.62 | **+0.48 ± 0.14** | 0.000 | 1.22× |
| 100 nodes, list of 3 | 71.2% vs 62.1% | **+9.1 ± 2.6** | 0.000 | 4.82 vs 4.63 | +0.19 ± 0.15 | 0.073 | 1.14× |
| 100 nodes, list of 4 | 79.6% vs 74.6% | **+5.0 ± 1.9** | 0.000 | 4.85 vs 4.71 | +0.14 ± 0.20 | 0.346 | 1.12× |
| 300 nodes, list of 2 | 66.7% vs 44.6% | **+22.1 ± 3.3** | 0.000 | 4.59 vs 4.34 | +0.25 ± 0.18 | 0.062 | 1.15× |
| 300 nodes, list of 3 | 85.1% vs 69.5% | **+15.5 ± 2.6** | 0.000 | 4.15 vs 4.20 | -0.05 ± 0.11 | 0.374 | 1.10× |
| 300 nodes, list of 4 | 92.9% vs 84.5% | **+8.4 ± 2.2** | 0.000 | 3.82 vs 4.18 | **-0.36 ± 0.13** | 0.001 | 1.06× |
| 300 nodes, list of 6 | 97.8% vs 95.5% | **+2.3 ± 0.8** | 0.000 | 3.82 vs 4.07 | -0.25 ± 0.17 | 0.053 | 1.04× |
| 500 nodes, list of 3 | 85.9% vs 71.0% | **+14.9 ± 1.8** | 0.000 | 4.03 vs 4.10 | -0.07 ± 0.09 | 0.346 | 1.06× |

Higher in 79 of 80 paired values.

### 32 bytes of sensor data in every packet: does a short list pay?

| Comparison | Cases | Delivery higher / lower (Holm) | Mean change in delivery (points) | Range over cases | Delay shorter / longer (Holm) | Mean change in delay (s) | Slowest 10% of packets (s) | Energy | Energy per delivered packet | First-node lifetime |
|---|---|---|---|---|---|---|---|---|---|---|
| LAQR-E v4 vs QLFR + the same add-ons | 8 | **7 / 0** | +9.00 ± 0.97 | -0.1 to +21.2 | 0 / 3 | +0.13 ± 0.06 | +0.19 ± 0.10 | 1.02-1.23× (mean 1.11) | 0.77-1.07× | 0.84-1.00× |
| LAQR-E v4 vs shallowest first, nothing learned | 8 | **6 / 0** | +9.29 ± 0.99 | -0.4 to +22.3 | 0 / 7 | +0.48 ± 0.09 | +0.74 ± 0.11 | 1.05-1.30× (mean 1.19) | 0.80-1.18× | 0.79-0.97× |

| Case | LAQR-E v4 | shallowest first, nothing learned | QLFR + the same add-ons |
|---|---|---|---|
| 100 nodes, list of 2 | 52.7%, 5.19 s | 36.8%, 4.40 s | 37.6%, 4.76 s |
| 100 nodes, list of 3 | 66.2%, 5.33 s | 58.5%, 4.78 s | 59.1%, 5.01 s |
| 100 nodes, list of 4 | 75.0%, 5.37 s | 69.7%, 5.01 s | 70.6%, 5.24 s |
| 100 nodes, list of 8 | 80.1%, 5.99 s | 80.5%, 5.94 s | 80.2%, 6.11 s |
| 300 nodes, list of 2 | 63.7%, 4.81 s | 41.3%, 4.01 s | 42.5%, 4.48 s |
| 300 nodes, list of 3 | 80.9%, 4.56 s | 64.7%, 4.18 s | 66.0%, 4.56 s |
| 300 nodes, list of 4 | 88.4%, 4.56 s | 81.1%, 4.34 s | 80.5%, 4.72 s |
| 300 nodes, list of 8 | 96.2%, 5.91 s | 96.2%, 5.23 s | 94.8%, 5.83 s |

| Case | Protocol | Energy (kJ) | Energy per delivered packet (J) |
|---|---|---|---|
| 100 nodes, list of 2 | shallowest first, nothing learned | 1.05 | 5.8 |
| 100 nodes, list of 2 | LAQR-E v4 | 1.37 | 5.2 |
| 100 nodes, list of 2 | QLFR + the same add-ons | 1.11 | 6.0 |
| 100 nodes, list of 3 | LAQR-E v4 | 1.63 | 4.9 |
| 100 nodes, list of 3 | shallowest first, nothing learned | 1.33 | 4.6 |
| 100 nodes, list of 3 | QLFR + the same add-ons | 1.41 | 4.8 |
| 100 nodes, list of 4 | LAQR-E v4 | 1.80 | 4.8 |
| 100 nodes, list of 4 | shallowest first, nothing learned | 1.56 | 4.5 |
| 100 nodes, list of 4 | QLFR + the same add-ons | 1.64 | 4.7 |
| 100 nodes, list of 8 | LAQR-E v4 | 2.27 | 5.7 |
| 100 nodes, list of 8 | shallowest first, nothing learned | 2.16 | 5.4 |
| 100 nodes, list of 8 | QLFR + the same add-ons | 2.23 | 5.6 |
| 300 nodes, list of 2 | shallowest first, nothing learned | 3.12 | 15.3 |
| 300 nodes, list of 2 | LAQR-E v4 | 3.86 | 12.1 |
| 300 nodes, list of 2 | QLFR + the same add-ons | 3.36 | 15.9 |
| 300 nodes, list of 3 | LAQR-E v4 | 4.44 | 11.0 |
| 300 nodes, list of 3 | shallowest first, nothing learned | 3.71 | 11.6 |
| 300 nodes, list of 3 | QLFR + the same add-ons | 4.04 | 12.3 |
| 300 nodes, list of 4 | LAQR-E v4 | 4.87 | 11.0 |
| 300 nodes, list of 4 | shallowest first, nothing learned | 4.22 | 10.5 |
| 300 nodes, list of 4 | QLFR + the same add-ons | 4.57 | 11.4 |
| 300 nodes, list of 8 | LAQR-E v4 | 7.10 | 14.8 |
| 300 nodes, list of 8 | shallowest first, nothing learned | 6.00 | 12.5 |
| 300 nodes, list of 8 | QLFR + the same add-ons | 6.56 | 13.9 |

## 4. v4 without one part (seeds 350-359)

Each row is the version without the part, compared with the complete v4.

### All 9 cases

| Comparison | Cases | Delivery higher / lower (Holm) | Mean change in delivery (points) | Range over cases | Delay shorter / longer (Holm) | Mean change in delay (s) | Slowest 10% of packets (s) | Energy | Energy per delivered packet | First-node lifetime |
|---|---|---|---|---|---|---|---|---|---|---|
| shallowest first, nothing learned vs LAQR-E v4 | 9 | **0 / 1** | -0.74 ± 0.41 | -1.6 to -0.1 | 1 / 2 | +0.05 ± 0.04 | +0.12 ± 0.11 | 0.86-0.96× (mean 0.93) | 0.87-0.98× | 1.01-1.21× |
| no delivery notices vs LAQR-E v4 | 9 | **0 / 7** | -2.18 ± 0.35 | -6.7 to +0.0 | 0 / 9 | +0.90 ± 0.04 | +1.85 ± 0.10 | 1.29-1.74× (mean 1.52) | 1.29-1.75× | 0.40-0.73× |
| notices do not repeat earlier deliveries vs LAQR-E v4 | 9 | **0 / 0** | -0.47 ± 0.29 | -1.8 to +0.2 | 0 / 5 | +0.16 ± 0.02 | +0.33 ± 0.06 | 1.01-1.29× (mean 1.16) | 1.00-1.30× | 0.75-0.99× |
| no retry on the last hop vs LAQR-E v4 | 9 | **0 / 2** | -0.89 ± 0.25 | -3.0 to +0.1 | 0 / 0 | +0.01 ± 0.03 | +0.05 ± 0.07 | 0.97-1.01× (mean 0.99) | 0.99-1.03× | 0.99-1.05× |
| no retries vs LAQR-E v4 | 9 | **0 / 9** | -15.84 ± 0.94 | -46.8 to -2.4 | 9 / 0 | -0.69 ± 0.06 | -1.44 ± 0.13 | 0.49-0.89× (mean 0.76) | 0.86-1.07× | 1.13-2.08× |
| 2 retries instead of 3 vs LAQR-E v4 | 9 | **0 / 2** | -1.48 ± 0.37 | -6.8 to +0.0 | 1 / 0 | -0.07 ± 0.03 | -0.18 ± 0.08 | 0.91-0.98× (mean 0.96) | 0.95-0.99× | 1.03-1.13× |
| no random retry delay vs LAQR-E v4 | 9 | **0 / 3** | -1.35 ± 0.28 | -6.2 to +0.1 | 1 / 2 | +0.00 ± 0.03 | -0.08 ± 0.06 | 1.00-1.06× (mean 1.03) | 1.00-1.13× | 0.93-1.00× |
| no retry suppression vs LAQR-E v4 | 9 | **0 / 0** | -0.15 ± 0.22 | -1.2 to +0.3 | 0 / 2 | +0.05 ± 0.02 | +0.11 ± 0.07 | 1.00-1.08× (mean 1.04) | 1.00-1.08× | 0.91-1.00× |
| no progress memory vs LAQR-E v4 | 9 | **0 / 0** | +0.13 ± 0.15 | -0.4 to +1.0 | 0 / 5 | +0.10 ± 0.03 | +0.20 ± 0.06 | 1.03-1.19× (mean 1.10) | 1.04-1.19× | 0.81-0.96× |
| beacons every round vs LAQR-E v4 | 9 | **0 / 4** | -2.11 ± 0.40 | -7.4 to +0.2 | 4 / 0 | -0.08 ± 0.02 | +0.00 ± 0.06 | 1.08-1.42× (mean 1.29) | 1.18-1.42× | 0.74-0.98× |
| lists stop at 95% reliability vs LAQR-E v4 | 9 | **0 / 1** | -0.66 ± 0.31 | -1.3 to -0.0 | 0 / 6 | +0.24 ± 0.04 | +0.56 ± 0.08 | 0.90-1.01× (mean 0.96) | 0.91-1.01× | 0.98-1.13× |
| ordered by QLFR's Q-value vs LAQR-E v4 | 9 | **0 / 0** | -0.47 ± 0.34 | -1.0 to +0.0 | 0 / 5 | +0.14 ± 0.03 | +0.25 ± 0.06 | 0.93-1.02× (mean 0.99) | 0.94-1.02× | 1.00-1.07× |
| no Q-learning: fixed depth rule vs LAQR-E v4 | 9 | **0 / 0** | -0.80 ± 0.34 | -1.8 to -0.1 | 0 / 2 | +0.13 ± 0.05 | +0.25 ± 0.10 | 0.96-1.00× (mean 0.98) | 0.96-1.02× | 0.99-1.08× |
| no discount vs LAQR-E v4 | 9 | **0 / 0** | +0.01 ± 0.32 | -0.5 to +0.3 | 0 / 1 | +0.04 ± 0.03 | +0.10 ± 0.07 | 1.00-1.06× (mean 1.03) | 1.01-1.06× | 0.92-1.00× |
| links from beacons only vs LAQR-E v4 | 9 | **0 / 0** | +0.02 ± 0.17 | -0.6 to +0.7 | 2 / 0 | -0.04 ± 0.02 | -0.06 ± 0.05 | 0.89-1.00× (mean 0.95) | 0.89-1.01× | 1.00-1.13× |
| learned links also inside the Q-values vs LAQR-E v4 | 9 | **0 / 0** | -0.34 ± 0.24 | -1.5 to +0.1 | 0 / 3 | +0.13 ± 0.03 | +0.21 ± 0.04 | 1.04-1.16× (mean 1.10) | 1.05-1.17× | 0.89-0.97× |
| learned links, age of entries ignored vs LAQR-E v4 | 9 | **0 / 0** | -0.07 ± 0.21 | -0.8 to +0.2 | 0 / 0 | +0.01 ± 0.03 | +0.02 ± 0.08 | 0.94-1.01× (mean 0.98) | 0.94-1.01× | 0.99-1.07× |

### The 5 general cases

| Comparison | Cases | Delivery higher / lower (Holm) | Mean change in delivery (points) | Range over cases | Delay shorter / longer (Holm) | Mean change in delay (s) | Slowest 10% of packets (s) | Energy | Energy per delivered packet | First-node lifetime |
|---|---|---|---|---|---|---|---|---|---|---|
| shallowest first, nothing learned vs LAQR-E v4 | 5 | **0 / 1** | -0.59 ± 0.38 | -0.8 to -0.1 | 1 / 0 | -0.03 ± 0.05 | +0.00 ± 0.14 | 0.86-0.95× (mean 0.91) | 0.87-0.96× | 1.06-1.21× |
| no delivery notices vs LAQR-E v4 | 5 | **0 / 3** | -2.63 ± 0.33 | -6.7 to +0.0 | 0 / 5 | +1.21 ± 0.06 | +2.39 ± 0.11 | 1.29-1.74× (mean 1.51) | 1.29-1.75× | 0.46-0.73× |
| notices do not repeat earlier deliveries vs LAQR-E v4 | 5 | **0 / 1** | -0.56 ± 0.35 | -1.8 to +0.1 | 0 / 4 | +0.23 ± 0.04 | +0.54 ± 0.08 | 1.01-1.29× (mean 1.17) | 1.00-1.30× | 0.75-0.99× |
| no retry on the last hop vs LAQR-E v4 | 5 | **0 / 1** | -0.51 ± 0.26 | -2.1 to +0.1 | 0 / 0 | +0.02 ± 0.03 | +0.14 ± 0.07 | 0.99-1.01× (mean 0.99) | 0.99-1.03× | 0.99-1.02× |
| no retries vs LAQR-E v4 | 5 | **0 / 5** | -17.25 ± 0.37 | -46.8 to -2.4 | 5 / 0 | -0.88 ± 0.06 | -1.75 ± 0.11 | 0.49-0.89× (mean 0.75) | 0.86-1.07× | 1.15-2.08× |
| 2 retries instead of 3 vs LAQR-E v4 | 5 | **0 / 2** | -1.58 ± 0.29 | -6.8 to -0.0 | 1 / 0 | -0.11 ± 0.03 | -0.22 ± 0.09 | 0.91-0.98× (mean 0.95) | 0.95-0.99× | 1.03-1.13× |
| no random retry delay vs LAQR-E v4 | 5 | **0 / 3** | -1.79 ± 0.26 | -6.2 to -0.2 | 0 / 2 | +0.02 ± 0.04 | +0.00 ± 0.08 | 1.00-1.04× (mean 1.03) | 1.00-1.13× | 0.94-1.00× |
| no retry suppression vs LAQR-E v4 | 5 | **0 / 0** | -0.05 ± 0.17 | -0.5 to +0.2 | 0 / 2 | +0.08 ± 0.04 | +0.19 ± 0.11 | 1.02-1.08× (mean 1.05) | 1.02-1.08× | 0.91-0.98× |
| no progress memory vs LAQR-E v4 | 5 | **0 / 0** | +0.18 ± 0.21 | -0.2 to +1.0 | 0 / 3 | +0.15 ± 0.04 | +0.33 ± 0.08 | 1.08-1.19× (mean 1.12) | 1.06-1.19× | 0.82-0.95× |
| beacons every round vs LAQR-E v4 | 5 | **0 / 2** | -1.65 ± 0.31 | -7.4 to +0.2 | 4 / 0 | -0.20 ± 0.03 | -0.16 ± 0.07 | 1.08-1.42× (mean 1.30) | 1.18-1.42× | 0.74-0.97× |
| lists stop at 95% reliability vs LAQR-E v4 | 5 | **0 / 1** | -0.64 ± 0.41 | -0.8 to -0.5 | 0 / 4 | +0.34 ± 0.07 | +0.79 ± 0.15 | 0.90-1.01× (mean 0.96) | 0.91-1.01× | 0.98-1.13× |
| ordered by QLFR's Q-value vs LAQR-E v4 | 5 | **0 / 0** | -0.45 ± 0.43 | -1.0 to +0.0 | 0 / 3 | +0.15 ± 0.04 | +0.30 ± 0.07 | 0.96-1.02× (mean 0.99) | 0.97-1.02× | 1.00-1.07× |
| no Q-learning: fixed depth rule vs LAQR-E v4 | 5 | **0 / 0** | -0.50 ± 0.29 | -1.2 to -0.1 | 0 / 0 | +0.07 ± 0.05 | +0.17 ± 0.14 | 0.96-0.98× (mean 0.97) | 0.96-1.00× | 1.04-1.08× |
| no discount vs LAQR-E v4 | 5 | **0 / 0** | +0.08 ± 0.30 | -0.1 to +0.2 | 0 / 3 | +0.08 ± 0.05 | +0.18 ± 0.11 | 1.02-1.06× (mean 1.05) | 1.02-1.06× | 0.92-0.98× |
| links from beacons only vs LAQR-E v4 | 5 | **0 / 0** | +0.14 ± 0.24 | -0.1 to +0.7 | 1 / 0 | -0.05 ± 0.03 | -0.03 ± 0.05 | 0.89-0.99× (mean 0.94) | 0.89-0.98× | 1.03-1.13× |
| learned links also inside the Q-values vs LAQR-E v4 | 5 | **0 / 0** | -0.20 ± 0.32 | -0.5 to +0.1 | 0 / 2 | +0.15 ± 0.04 | +0.29 ± 0.08 | 1.04-1.16× (mean 1.10) | 1.05-1.16× | 0.89-0.97× |
| learned links, age of entries ignored vs LAQR-E v4 | 5 | **0 / 0** | -0.04 ± 0.27 | -0.2 to +0.1 | 0 / 0 | -0.00 ± 0.04 | +0.03 ± 0.10 | 0.94-1.01× (mean 0.97) | 0.94-1.01× | 1.01-1.07× |

### The 4 realistic deployments

| Comparison | Cases | Delivery higher / lower (Holm) | Mean change in delivery (points) | Range over cases | Delay shorter / longer (Holm) | Mean change in delay (s) | Slowest 10% of packets (s) | Energy | Energy per delivered packet | First-node lifetime |
|---|---|---|---|---|---|---|---|---|---|---|
| shallowest first, nothing learned vs LAQR-E v4 | 4 | **0 / 2** | -0.94 ± 0.56 | -1.6 to -0.1 | 0 / 2 | +0.15 ± 0.05 | +0.26 ± 0.12 | 0.92-0.96× (mean 0.95) | 0.92-0.98× | 1.01-1.09× |
| no delivery notices vs LAQR-E v4 | 4 | **0 / 4** | -1.61 ± 0.49 | -2.6 to -0.4 | 0 / 4 | +0.51 ± 0.03 | +1.17 ± 0.12 | 1.44-1.67× (mean 1.55) | 1.47-1.67× | 0.40-0.59× |
| notices do not repeat earlier deliveries vs LAQR-E v4 | 4 | **0 / 0** | -0.35 ± 0.44 | -1.2 to +0.2 | 0 / 1 | +0.06 ± 0.02 | +0.08 ± 0.07 | 1.09-1.21× (mean 1.14) | 1.09-1.21× | 0.81-0.91× |
| no retry on the last hop vs LAQR-E v4 | 4 | **0 / 1** | -1.36 ± 0.45 | -3.0 to -0.1 | 0 / 0 | -0.00 ± 0.04 | -0.05 ± 0.11 | 0.97-0.99× (mean 0.98) | 0.99-1.01× | 0.99-1.05× |
| no retries vs LAQR-E v4 | 4 | **0 / 4** | -14.08 ± 2.01 | -28.0 to -4.4 | 4 / 0 | -0.46 ± 0.09 | -1.06 ± 0.23 | 0.66-0.89× (mean 0.78) | 0.86-0.94× | 1.13-1.69× |
| 2 retries instead of 3 vs LAQR-E v4 | 4 | **0 / 1** | -1.35 ± 0.69 | -3.2 to +0.0 | 0 / 0 | -0.03 ± 0.05 | -0.12 ± 0.15 | 0.94-0.98× (mean 0.96) | 0.96-0.99× | 1.03-1.10× |
| no random retry delay vs LAQR-E v4 | 4 | **0 / 0** | -0.80 ± 0.56 | -2.2 to +0.1 | 1 / 0 | -0.02 ± 0.05 | -0.18 ± 0.14 | 1.03-1.06× (mean 1.04) | 1.04-1.09× | 0.93-0.97× |
| no retry suppression vs LAQR-E v4 | 4 | **0 / 0** | -0.27 ± 0.43 | -1.2 to +0.3 | 0 / 0 | +0.01 ± 0.03 | +0.00 ± 0.10 | 1.00-1.06× (mean 1.03) | 1.00-1.06× | 0.91-1.00× |
| no progress memory vs LAQR-E v4 | 4 | **0 / 0** | +0.07 ± 0.24 | -0.4 to +0.4 | 0 / 2 | +0.04 ± 0.03 | +0.04 ± 0.06 | 1.03-1.15× (mean 1.09) | 1.04-1.15× | 0.81-0.96× |
| beacons every round vs LAQR-E v4 | 4 | **0 / 2** | -2.68 ± 1.00 | -6.4 to -0.2 | 0 / 1 | +0.07 ± 0.03 | +0.21 ± 0.10 | 1.15-1.37× (mean 1.27) | 1.23-1.38× | 0.76-0.98× |
| lists stop at 95% reliability vs LAQR-E v4 | 4 | **0 / 0** | -0.68 ± 0.42 | -1.3 to -0.0 | 0 / 2 | +0.12 ± 0.03 | +0.29 ± 0.08 | 0.95-0.97× (mean 0.97) | 0.96-0.98× | 1.00-1.05× |
| ordered by QLFR's Q-value vs LAQR-E v4 | 4 | **0 / 0** | -0.50 ± 0.39 | -0.9 to +0.0 | 0 / 3 | +0.13 ± 0.05 | +0.19 ± 0.08 | 0.93-1.00× (mean 0.98) | 0.94-1.00× | 1.00-1.07× |
| no Q-learning: fixed depth rule vs LAQR-E v4 | 4 | **0 / 1** | -1.19 ± 0.54 | -1.8 to -0.4 | 0 / 2 | +0.21 ± 0.07 | +0.35 ± 0.11 | 0.97-1.00× (mean 0.99) | 0.99-1.02× | 0.99-1.02× |
| no discount vs LAQR-E v4 | 4 | **0 / 0** | -0.08 ± 0.50 | -0.5 to +0.3 | 0 / 0 | -0.01 ± 0.04 | -0.01 ± 0.10 | 1.00-1.03× (mean 1.02) | 1.01-1.03× | 0.95-1.00× |
| links from beacons only vs LAQR-E v4 | 4 | **0 / 0** | -0.14 ± 0.39 | -0.6 to +0.2 | 1 / 0 | -0.03 ± 0.03 | -0.10 ± 0.07 | 0.90-1.00× (mean 0.96) | 0.90-1.01× | 1.00-1.11× |
| learned links also inside the Q-values vs LAQR-E v4 | 4 | **0 / 0** | -0.51 ± 0.48 | -1.5 to -0.0 | 0 / 2 | +0.10 ± 0.05 | +0.12 ± 0.14 | 1.07-1.16× (mean 1.11) | 1.08-1.17× | 0.89-0.97× |
| learned links, age of entries ignored vs LAQR-E v4 | 4 | **0 / 0** | -0.11 ± 0.41 | -0.8 to +0.2 | 0 / 0 | +0.02 ± 0.03 | +0.02 ± 0.08 | 1.00-1.00× (mean 1.00) | 0.99-1.01× | 0.99-1.02× |

| Case | LAQR-E v4 | shallowest first, nothing learned | no delivery notices | notices do not repeat earlier deliveries | no retry on the last hop | no retries | 2 retries instead of 3 | no random retry delay | no retry suppression | no progress memory | beacons every round | lists stop at 95% reliability | ordered by QLFR's Q-value | no Q-learning: fixed depth rule | no discount | links from beacons only | learned links also inside the Q-values | learned links, age of entries ignored |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 100 nodes, 10 sources, K = 9 | 86.7%, 4.80 s | 85.9%, 4.79 s | 80.0%, 5.73 s | 84.9%, 4.94 s | 84.6%, 4.84 s | 39.9%, 2.18 s | 79.9%, 4.39 s | 80.5%, 4.67 s | 86.2%, 4.88 s | 87.7%, 4.89 s | 79.3%, 4.44 s | 86.2%, 4.88 s | 85.7%, 4.87 s | 85.5%, 4.90 s | 86.9%, 4.83 s | 87.4%, 4.80 s | 86.2%, 4.85 s | 86.5%, 4.81 s |
| 300 nodes, 2 sources, K = 9 | 99.9%, 1.73 s | 99.8%, 1.75 s | 99.9%, 1.89 s | 100.0%, 1.69 s | 99.9%, 1.69 s | 97.5%, 1.64 s | 99.8%, 1.71 s | 99.7%, 1.71 s | 99.9%, 1.74 s | 99.9%, 1.75 s | 99.8%, 1.39 s | 99.1%, 2.29 s | 99.9%, 1.80 s | 99.5%, 1.77 s | 99.9%, 1.72 s | 99.8%, 1.72 s | 99.7%, 1.67 s | 99.9%, 1.72 s |
| 300 nodes, 10 sources, K = 9 | 99.2%, 3.88 s | 98.5%, 3.66 s | 93.6%, 6.77 s | 98.3%, 4.61 s | 98.8%, 3.91 s | 74.1%, 2.63 s | 98.4%, 3.77 s | 97.6%, 4.01 s | 99.2%, 4.08 s | 99.1%, 4.17 s | 98.4%, 3.98 s | 98.7%, 4.14 s | 98.4%, 4.04 s | 98.8%, 3.92 s | 99.4%, 4.03 s | 99.2%, 3.64 s | 98.8%, 4.23 s | 99.4%, 3.80 s |
| 500 nodes, 5 sources, K = 9 | 99.9%, 2.23 s | 99.4%, 2.31 s | 99.7%, 3.10 s | 99.8%, 2.38 s | 99.8%, 2.23 s | 93.4%, 2.00 s | 99.9%, 2.19 s | 99.6%, 2.25 s | 100.0%, 2.23 s | 100.0%, 2.33 s | 99.9%, 2.05 s | 99.4%, 2.85 s | 99.6%, 2.44 s | 99.6%, 2.29 s | 99.8%, 2.30 s | 100.0%, 2.22 s | 100.0%, 2.33 s | 99.9%, 2.27 s |
| 300 nodes, 5 sources, no fading | 99.7%, 1.86 s | 98.9%, 1.82 s | 99.2%, 3.08 s | 99.6%, 2.06 s | 99.8%, 1.92 s | 94.4%, 1.67 s | 99.7%, 1.91 s | 99.2%, 1.99 s | 100.0%, 1.95 s | 99.7%, 2.12 s | 99.9%, 1.65 s | 98.9%, 2.03 s | 99.7%, 2.10 s | 99.6%, 1.98 s | 99.9%, 2.01 s | 99.8%, 1.89 s | 99.8%, 2.17 s | 99.6%, 1.88 s |
| 300 nodes: all nodes fixed | 99.9%, 2.05 s | 99.2%, 2.25 s | 99.5%, 2.92 s | 99.9%, 2.13 s | 99.8%, 2.06 s | 94.5%, 1.81 s | 99.8%, 2.02 s | 99.8%, 2.09 s | 99.9%, 2.09 s | 99.9%, 2.16 s | 99.7%, 2.12 s | 99.5%, 2.18 s | 99.6%, 2.22 s | 99.5%, 2.34 s | 99.8%, 2.07 s | 99.9%, 1.93 s | 99.9%, 2.32 s | 99.9%, 2.10 s |
| 300 nodes: cables, 3 source vehicles at 2 m/s | 98.5%, 1.36 s | 97.0%, 1.57 s | 97.5%, 1.87 s | 98.7%, 1.45 s | 98.0%, 1.41 s | 94.1%, 1.23 s | 98.5%, 1.37 s | 98.6%, 1.40 s | 98.8%, 1.38 s | 98.9%, 1.44 s | 97.8%, 1.39 s | 98.4%, 1.57 s | 98.5%, 1.53 s | 97.1%, 1.68 s | 98.8%, 1.34 s | 98.7%, 1.34 s | 98.3%, 1.47 s | 98.7%, 1.38 s |
| 100 nodes: all nodes fixed | 96.4%, 2.62 s | 94.8%, 2.74 s | 93.7%, 3.09 s | 95.1%, 2.66 s | 94.4%, 2.60 s | 68.3%, 1.68 s | 93.2%, 2.52 s | 94.1%, 2.55 s | 95.1%, 2.62 s | 96.7%, 2.63 s | 90.0%, 2.74 s | 95.1%, 2.66 s | 95.4%, 2.72 s | 94.6%, 2.74 s | 95.8%, 2.58 s | 95.7%, 2.65 s | 94.9%, 2.61 s | 95.6%, 2.61 s |
| 100 nodes: cables, 3 source vehicles at 2 m/s | 96.6%, 1.61 s | 96.5%, 1.69 s | 94.2%, 1.81 s | 96.3%, 1.62 s | 93.6%, 1.57 s | 78.1%, 1.09 s | 94.4%, 1.59 s | 95.7%, 1.52 s | 96.5%, 1.61 s | 96.2%, 1.55 s | 93.1%, 1.68 s | 95.6%, 1.70 s | 95.8%, 1.70 s | 95.4%, 1.70 s | 96.6%, 1.63 s | 96.5%, 1.59 s | 96.3%, 1.62 s | 96.8%, 1.62 s |

## 5. Second MAC: carrier sensing (seeds 330-339)

| Comparison | Cases | Delivery higher / lower (Holm) | Mean change in delivery (points) | Range over cases | Delay shorter / longer (Holm) | Mean change in delay (s) | Slowest 10% of packets (s) | Energy | Energy per delivered packet | First-node lifetime |
|---|---|---|---|---|---|---|---|---|---|---|
| LAQR-E v4 vs QLFR (published) | 16 | **16 / 0** | +17.16 ± 0.55 | +7.4 to +36.1 | 6 / 6 | -0.04 ± 0.04 | -0.16 ± 0.06 | 0.64-1.09× (mean 0.75) | 0.57-0.69× | 0.95-1.62× |
| LAQR-E v4 vs QLFR + the same add-ons | 16 | **1 / 0** | +0.53 ± 0.25 | +0.0 to +1.3 | 7 / 0 | -0.07 ± 0.03 | -0.13 ± 0.07 | 0.98-1.09× (mean 1.03) | 0.98-1.07× | 0.90-1.03× |
| LAQR-E v4 vs LAQR-E v3 | 16 | **0 / 0** | +0.26 ± 0.14 | -0.2 to +0.7 | 2 / 3 | +0.04 ± 0.04 | -0.02 ± 0.11 | 0.90-1.06× (mean 1.00) | 0.90-1.07× | 0.92-1.11× |
| LAQR-E v3 vs QLFR + the same add-ons | 16 | **1 / 0** | +0.28 ± 0.20 | -0.4 to +1.0 | 10 / 1 | -0.11 ± 0.03 | -0.11 ± 0.06 | 0.97-1.18× (mean 1.03) | 0.97-1.18× | 0.84-1.03× |
| QLFR + the same add-ons vs QLFR (published) | 16 | **16 / 0** | +16.63 ± 0.43 | +6.8 to +35.4 | 6 / 10 | +0.03 ± 0.05 | -0.03 ± 0.10 | 0.64-1.01× (mean 0.72) | 0.57-0.68× | 1.05-1.68× |
| LAQR-E v4 vs LAQR-E full, longer lists | 16 | **8 / 0** | +1.25 ± 0.32 | -0.2 to +3.9 | 9 / 0 | -0.13 ± 0.03 | -0.30 ± 0.06 | 0.98-1.06× (mean 1.02) | 0.97-1.06× | 0.94-1.03× |

| Case | LAQR-E v4 | LAQR-E v3 | QLFR + the same add-ons | LAQR-E full, longer lists | QLFR (published) |
|---|---|---|---|---|---|
| 1 source, K = 9 | 99.8%, 1.51 s | 99.4%, 1.45 s | 99.8%, 1.59 s | 100.0%, 1.70 s | 88.8%, 1.29 s |
| 2 sources, K = 9 | 100.0%, 1.68 s | 100.0%, 1.74 s | 99.5%, 1.85 s | 98.8%, 1.94 s | 89.5%, 1.73 s |
| 5 sources, K = 9 | 99.7%, 2.51 s | 99.6%, 2.46 s | 99.1%, 2.62 s | 99.1%, 2.77 s | 86.6%, 2.84 s |
| 100-500 nodes, spread, K = 9 | 98.0%, 2.59 s | 97.6%, 2.58 s | 97.5%, 2.77 s | 96.6%, 2.78 s | 79.4%, 2.66 s |
| 10 sources, K = 9 | 99.0%, 4.47 s | 98.7%, 4.53 s | 97.7%, 4.47 s | 95.0%, 4.51 s | 63.6%, 3.77 s |
| 1 m/s, K = 9 | 99.9%, 2.14 s | 99.8%, 2.35 s | 99.4%, 2.26 s | 99.4%, 2.30 s | 85.1%, 2.68 s |
| 5 m/s, K = 9 | 99.6%, 2.97 s | 98.9%, 2.74 s | 98.4%, 3.04 s | 97.0%, 3.10 s | 84.4%, 2.82 s |
| 100-500 nodes, simultaneous, K = 9 | 98.0%, 3.11 s | 97.5%, 3.11 s | 97.4%, 3.24 s | 95.9%, 3.26 s | 73.2%, 2.93 s |
| 1 source, no fading | 99.8%, 0.99 s | 100.0%, 0.87 s | 99.2%, 0.99 s | 99.6%, 1.01 s | 92.4%, 0.70 s |
| 2 sources, no fading | 100.0%, 1.18 s | 99.5%, 1.07 s | 99.7%, 1.26 s | 99.7%, 1.25 s | 90.2%, 1.13 s |
| 5 sources, no fading | 99.9%, 2.00 s | 99.6%, 1.86 s | 99.6%, 2.12 s | 99.6%, 2.17 s | 85.9%, 2.63 s |
| 100-500 nodes, spread, no fading | 97.4%, 2.07 s | 97.2%, 1.94 s | 97.1%, 2.18 s | 96.3%, 2.21 s | 81.6%, 2.47 s |
| 10 sources, no fading | 99.2%, 4.58 s | 98.4%, 4.63 s | 98.5%, 4.45 s | 96.2%, 4.67 s | 63.1%, 3.71 s |
| 1 m/s, no fading | 99.9%, 1.46 s | 99.8%, 1.83 s | 99.9%, 1.53 s | 99.7%, 1.56 s | 87.1%, 2.35 s |
| 5 m/s, no fading | 99.5%, 2.59 s | 99.6%, 2.07 s | 98.7%, 2.48 s | 98.2%, 2.48 s | 86.2%, 2.68 s |
| 100-500 nodes, simultaneous, no fading | 97.2%, 2.84 s | 96.8%, 2.80 s | 96.6%, 2.91 s | 95.5%, 2.98 s | 75.0%, 2.84 s |

### LAQR-E v4 vs QLFR + the same add-ons

| Case | Delivery | Change (points) | Holm p | Delay (s) | Change (s) | Holm p | Energy |
|---|---|---|---|---|---|---|---|
| 1 m/s, K = 9 | 99.9% vs 99.4% | +0.5 ± 0.4 | 0.133 | 2.14 vs 2.26 | **-0.13 ± 0.05** | 0.006 | 1.07× |
| 1 m/s, no fading | 99.9% vs 99.9% | +0.0 ± 0.1 | 1.000 | 1.46 vs 1.53 | -0.07 ± 0.07 | 0.350 | 1.06× |
| 1 source, K = 9 | 99.8% vs 99.8% | +0.0 ± 0.7 | 1.000 | 1.51 vs 1.59 | -0.07 ± 0.07 | 0.350 | 1.00× |
| 1 source, no fading | 99.8% vs 99.2% | +0.6 ± 1.2 | 1.000 | 0.99 vs 0.99 | +0.00 ± 0.07 | 1.000 | 0.98× |
| 10 sources, K = 9 | 99.0% vs 97.7% | +1.3 ± 0.8 | 0.070 | 4.47 vs 4.47 | +0.00 ± 0.14 | 1.000 | 1.09× |
| 10 sources, no fading | 99.2% vs 98.5% | +0.7 ± 1.1 | 1.000 | 4.58 vs 4.45 | +0.13 ± 0.09 | 0.070 | 1.08× |
| 100-500 nodes, simultaneous, K = 9 | 98.0% vs 97.4% | +0.6 ± 0.4 | 0.074 | 3.11 vs 3.24 | **-0.14 ± 0.03** | 0.000 | 1.03× |
| 100-500 nodes, simultaneous, no fading | 97.2% vs 96.6% | +0.6 ± 0.4 | 0.133 | 2.84 vs 2.91 | -0.07 ± 0.06 | 0.132 | 1.03× |
| 100-500 nodes, spread, K = 9 | 98.0% vs 97.5% | +0.5 ± 0.3 | 0.061 | 2.59 vs 2.77 | **-0.18 ± 0.04** | 0.000 | 1.02× |
| 100-500 nodes, spread, no fading | 97.4% vs 97.1% | +0.2 ± 0.4 | 1.000 | 2.07 vs 2.18 | **-0.10 ± 0.02** | 0.000 | 1.00× |
| 2 sources, K = 9 | 100.0% vs 99.5% | +0.5 ± 0.6 | 0.709 | 1.68 vs 1.85 | **-0.17 ± 0.10** | 0.035 | 1.01× |
| 2 sources, no fading | 100.0% vs 99.7% | +0.3 ± 0.7 | 1.000 | 1.18 vs 1.26 | -0.08 ± 0.08 | 0.350 | 0.98× |
| 5 m/s, K = 9 | 99.6% vs 98.4% | **+1.2 ± 0.6** | 0.042 | 2.97 vs 3.04 | -0.07 ± 0.12 | 0.689 | 1.03× |
| 5 m/s, no fading | 99.5% vs 98.7% | +0.8 ± 0.5 | 0.062 | 2.59 vs 2.48 | +0.11 ± 0.11 | 0.350 | 1.05× |
| 5 sources, K = 9 | 99.7% vs 99.1% | +0.6 ± 0.5 | 0.309 | 2.51 vs 2.62 | **-0.11 ± 0.06** | 0.029 | 1.04× |
| 5 sources, no fading | 99.9% vs 99.6% | +0.3 ± 0.3 | 0.709 | 2.00 vs 2.12 | **-0.12 ± 0.05** | 0.008 | 1.02× |

Higher in 87 of 160 paired values.

## 6. Fading recorded at sea (seeds 330-339)

| Comparison | Cases | Delivery higher / lower (Holm) | Mean change in delivery (points) | Range over cases | Delay shorter / longer (Holm) | Mean change in delay (s) | Slowest 10% of packets (s) | Energy | Energy per delivered packet | First-node lifetime |
|---|---|---|---|---|---|---|---|---|---|---|
| LAQR-E v4 vs QLFR (published) | 21 | **21 / 0** | +21.10 ± 0.66 | +9.3 to +38.9 | 7 / 11 | +0.29 ± 0.09 | +0.49 ± 0.20 | 0.66-1.14× (mean 0.84) | 0.60-0.70× | 0.87-1.54× |
| LAQR-E v4 vs QLFR + the same add-ons | 21 | **0 / 0** | +0.57 ± 0.30 | +0.1 to +1.2 | 3 / 0 | -0.07 ± 0.03 | -0.13 ± 0.06 | 0.97-1.09× (mean 1.02) | 0.96-1.08× | 0.88-1.04× |
| LAQR-E v4 vs LAQR-E v3 | 21 | **0 / 0** | +0.34 ± 0.35 | -0.1 to +0.8 | 0 / 5 | +0.07 ± 0.07 | -0.00 ± 0.12 | 0.99-1.03× (mean 1.01) | 0.99-1.03× | 0.94-1.00× |
| LAQR-E v3 vs QLFR + the same add-ons | 21 | **0 / 0** | +0.23 ± 0.12 | -0.3 to +0.8 | 13 / 0 | -0.15 ± 0.06 | -0.12 ± 0.10 | 0.96-1.08× (mean 1.01) | 0.96-1.08× | 0.91-1.06× |
| QLFR + the same add-ons vs QLFR (published) | 21 | **21 / 0** | +20.53 ± 0.49 | +8.7 to +38.4 | 3 / 14 | +0.36 ± 0.11 | +0.61 ± 0.22 | 0.67-1.07× (mean 0.81) | 0.60-0.66× | 0.96-1.57× |
| LAQR-E v4 vs LAQR-E full, longer lists | 21 | **10 / 0** | +1.54 ± 0.53 | +0.2 to +3.7 | 16 / 0 | -0.17 ± 0.03 | -0.38 ± 0.09 | 0.97-1.05× (mean 1.01) | 0.95-1.04× | 0.94-1.05× |

| Case | LAQR-E v4 | LAQR-E v3 | QLFR + the same add-ons | LAQR-E full, longer lists | QLFR (published) |
|---|---|---|---|---|---|
| red_1, 2 sources | 99.7%, 1.45 s | 99.5%, 1.38 s | 99.3%, 1.57 s | 99.2%, 1.65 s | 89.9%, 1.31 s |
| green, 2 sources | 99.9%, 1.15 s | 99.7%, 1.06 s | 98.9%, 1.24 s | 99.3%, 1.25 s | 90.2%, 1.07 s |
| purple_5, 2 sources | 99.8%, 1.40 s | 99.6%, 1.34 s | 99.7%, 1.47 s | 98.9%, 1.51 s | 89.5%, 1.27 s |
| blue_1, 2 sources | 99.5%, 1.39 s | 99.4%, 1.31 s | 99.0%, 1.52 s | 99.1%, 1.52 s | 89.5%, 1.30 s |
| yellow_4, 2 sources | 100.0%, 1.32 s | 99.6%, 1.18 s | 98.9%, 1.44 s | 98.8%, 1.46 s | 89.8%, 1.21 s |
| black, 2 sources | 99.8%, 1.17 s | 99.5%, 1.07 s | 99.2%, 1.25 s | 98.9%, 1.25 s | 90.5%, 1.08 s |
| pink_3, 2 sources | 100.0%, 1.18 s | 99.5%, 1.12 s | 99.8%, 1.25 s | 99.4%, 1.24 s | 89.5%, 1.11 s |
| red_1, 5 sources | 99.7%, 2.11 s | 99.5%, 1.97 s | 99.1%, 2.30 s | 99.0%, 2.33 s | 84.8%, 2.27 s |
| green, 5 sources | 99.8%, 1.83 s | 99.5%, 1.67 s | 99.4%, 1.92 s | 99.1%, 2.01 s | 84.5%, 2.12 s |
| purple_5, 5 sources | 99.7%, 2.04 s | 99.6%, 1.94 s | 99.3%, 2.21 s | 99.2%, 2.24 s | 85.1%, 2.31 s |
| blue_1, 5 sources | 99.6%, 2.11 s | 99.4%, 1.94 s | 99.2%, 2.20 s | 99.0%, 2.31 s | 85.2%, 2.31 s |
| yellow_4, 5 sources | 99.5%, 1.99 s | 99.6%, 1.84 s | 99.3%, 2.12 s | 99.3%, 2.15 s | 84.1%, 2.24 s |
| black, 5 sources | 99.8%, 1.82 s | 99.7%, 1.69 s | 99.4%, 1.94 s | 99.3%, 2.01 s | 83.8%, 2.17 s |
| pink_3, 5 sources | 99.8%, 1.86 s | 99.5%, 1.66 s | 99.6%, 1.95 s | 99.4%, 2.03 s | 84.0%, 2.16 s |
| red_1, 10 sources | 98.9%, 3.89 s | 98.3%, 3.94 s | 97.7%, 3.98 s | 95.1%, 4.15 s | 61.5%, 2.94 s |
| green, 10 sources | 99.1%, 3.88 s | 98.6%, 3.92 s | 98.5%, 3.81 s | 96.2%, 4.08 s | 61.1%, 2.83 s |
| purple_5, 10 sources | 98.9%, 3.97 s | 98.4%, 3.99 s | 98.4%, 3.99 s | 95.8%, 4.23 s | 60.0%, 2.93 s |
| blue_1, 10 sources | 99.0%, 3.96 s | 98.5%, 3.94 s | 98.1%, 3.94 s | 95.5%, 4.10 s | 61.4%, 2.94 s |
| yellow_4, 10 sources | 99.2%, 3.88 s | 98.4%, 3.89 s | 98.4%, 3.86 s | 95.9%, 4.15 s | 60.9%, 2.89 s |
| black, 10 sources | 99.3%, 3.89 s | 98.5%, 3.92 s | 98.3%, 3.89 s | 95.8%, 4.09 s | 61.0%, 2.87 s |
| pink_3, 10 sources | 99.2%, 3.85 s | 98.5%, 3.87 s | 98.6%, 3.86 s | 95.7%, 4.05 s | 60.6%, 2.83 s |

### LAQR-E v4 vs QLFR + the same add-ons

| Case | Delivery | Change (points) | Holm p | Delay (s) | Change (s) | Holm p | Energy |
|---|---|---|---|---|---|---|---|
| black, 10 sources | 99.3% vs 98.3% | +1.0 ± 0.7 | 0.227 | 3.89 vs 3.89 | +0.01 ± 0.12 | 1.000 | 1.07× |
| black, 2 sources | 99.8% vs 99.2% | +0.6 ± 0.8 | 1.000 | 1.17 vs 1.25 | -0.08 ± 0.06 | 0.196 | 0.97× |
| black, 5 sources | 99.8% vs 99.4% | +0.4 ± 0.3 | 0.279 | 1.82 vs 1.94 | **-0.12 ± 0.06** | 0.047 | 1.01× |
| blue_1, 10 sources | 99.0% vs 98.1% | +0.9 ± 0.7 | 0.365 | 3.96 vs 3.94 | +0.02 ± 0.14 | 1.000 | 1.08× |
| blue_1, 2 sources | 99.5% vs 99.0% | +0.5 ± 0.8 | 1.000 | 1.39 vs 1.52 | -0.13 ± 0.10 | 0.196 | 0.98× |
| blue_1, 5 sources | 99.6% vs 99.2% | +0.4 ± 0.6 | 1.000 | 2.11 vs 2.20 | -0.09 ± 0.11 | 0.814 | 1.03× |
| green, 10 sources | 99.1% vs 98.5% | +0.5 ± 0.7 | 1.000 | 3.88 vs 3.81 | +0.07 ± 0.15 | 1.000 | 1.08× |
| green, 2 sources | 99.9% vs 98.9% | +1.0 ± 0.7 | 0.161 | 1.15 vs 1.24 | -0.08 ± 0.06 | 0.196 | 0.97× |
| green, 5 sources | 99.8% vs 99.4% | +0.4 ± 0.4 | 0.445 | 1.83 vs 1.92 | -0.09 ± 0.08 | 0.273 | 1.02× |
| pink_3, 10 sources | 99.2% vs 98.6% | +0.6 ± 0.8 | 1.000 | 3.85 vs 3.86 | -0.01 ± 0.12 | 1.000 | 1.06× |
| pink_3, 2 sources | 100.0% vs 99.8% | +0.2 ± 0.3 | 1.000 | 1.18 vs 1.25 | -0.07 ± 0.04 | 0.108 | 0.97× |
| pink_3, 5 sources | 99.8% vs 99.6% | +0.2 ± 0.3 | 1.000 | 1.86 vs 1.95 | -0.09 ± 0.07 | 0.203 | 1.02× |
| purple_5, 10 sources | 98.9% vs 98.4% | +0.5 ± 0.3 | 0.156 | 3.97 vs 3.99 | -0.02 ± 0.07 | 1.000 | 1.07× |
| purple_5, 2 sources | 99.8% vs 99.7% | +0.1 ± 0.4 | 1.000 | 1.40 vs 1.47 | -0.07 ± 0.05 | 0.196 | 0.97× |
| purple_5, 5 sources | 99.7% vs 99.3% | +0.4 ± 0.5 | 1.000 | 2.04 vs 2.21 | -0.16 ± 0.11 | 0.135 | 1.00× |
| red_1, 10 sources | 98.9% vs 97.7% | +1.2 ± 0.9 | 0.245 | 3.89 vs 3.98 | -0.09 ± 0.10 | 0.479 | 1.08× |
| red_1, 2 sources | 99.7% vs 99.3% | +0.4 ± 0.7 | 1.000 | 1.45 vs 1.57 | **-0.13 ± 0.06** | 0.033 | 0.99× |
| red_1, 5 sources | 99.7% vs 99.1% | +0.6 ± 0.4 | 0.098 | 2.11 vs 2.30 | -0.19 ± 0.11 | 0.086 | 1.02× |
| yellow_4, 10 sources | 99.2% vs 98.4% | +0.7 ± 1.2 | 1.000 | 3.88 vs 3.86 | +0.02 ± 0.13 | 1.000 | 1.09× |
| yellow_4, 2 sources | 100.0% vs 98.9% | +1.1 ± 1.0 | 0.518 | 1.32 vs 1.44 | -0.12 ± 0.08 | 0.159 | 0.97× |
| yellow_4, 5 sources | 99.5% vs 99.3% | +0.2 ± 0.5 | 1.000 | 1.99 vs 2.12 | **-0.13 ± 0.06** | 0.026 | 1.02× |

Higher in 123 of 210 paired values.

## 7. 1,000 nodes, and 1 to 10 buoys (seeds 330-339)

| Comparison | Cases | Delivery higher / lower (Holm) | Mean change in delivery (points) | Range over cases | Delay shorter / longer (Holm) | Mean change in delay (s) | Slowest 10% of packets (s) | Energy | Energy per delivered packet | First-node lifetime |
|---|---|---|---|---|---|---|---|---|---|---|
| LAQR-E v4 vs QLFR (published) | 8 | **8 / 0** | +21.76 ± 2.18 | +13.6 to +33.8 | 3 / 2 | +0.28 ± 0.12 | +0.54 ± 0.25 | 0.70-1.30× (mean 0.90) | 0.56-1.02× | 0.65-1.53× |
| LAQR-E v4 vs QLFR + the same add-ons | 8 | **2 / 0** | +1.97 ± 0.70 | +0.1 to +7.4 | 6 / 0 | -0.28 ± 0.06 | -0.53 ± 0.09 | 1.00-1.03× (mean 1.01) | 0.92-1.02× | 0.95-1.04× |
| LAQR-E v4 vs LAQR-E v3 | 8 | **1 / 0** | +1.49 ± 0.69 | -0.1 to +6.9 | 2 / 4 | -0.02 ± 0.05 | -0.14 ± 0.07 | 0.96-1.02× (mean 1.01) | 0.89-1.02× | 0.94-1.10× |
| LAQR-E v3 vs QLFR + the same add-ons | 8 | **0 / 0** | +0.48 ± 0.35 | -0.0 to +1.7 | 6 / 0 | -0.27 ± 0.04 | -0.39 ± 0.09 | 0.99-1.04× (mean 1.01) | 0.99-1.04× | 0.95-1.03× |
| QLFR + the same add-ons vs QLFR (published) | 8 | **8 / 0** | +19.80 ± 1.71 | +13.4 to +26.4 | 1 / 5 | +0.56 ± 0.15 | +1.07 ± 0.28 | 0.70-1.28× (mean 0.89) | 0.60-1.01× | 0.68-1.55× |
| LAQR-E v4 vs LAQR-E full, longer lists | 8 | **5 / 0** | +3.18 ± 1.02 | +0.3 to +11.7 | 6 / 1 | -0.26 ± 0.06 | -0.54 ± 0.09 | 0.96-1.05× (mean 1.01) | 0.89-1.05× | 0.89-1.07× |

| Case | LAQR-E v4 | LAQR-E v3 | QLFR + the same add-ons | LAQR-E full, longer lists | QLFR (published) |
|---|---|---|---|---|---|
| 1000 nodes, 11 buoys, K = 9 | 99.5%, 4.18 s | 99.2%, 3.85 s | 98.5%, 4.38 s | 98.9%, 4.25 s | 75.4%, 3.12 s |
| 1000 nodes, 11 buoys, no fading | 99.0%, 3.98 s | 98.9%, 3.61 s | 98.8%, 4.06 s | 98.6%, 3.86 s | 77.6%, 2.61 s |
| 300 nodes, 1 buoy, K = 9 | 95.7%, 3.50 s | 88.8%, 4.30 s | 88.3%, 4.27 s | 84.0%, 4.24 s | 62.0%, 3.25 s |
| 300 nodes, 1 buoy, no fading | 96.2%, 3.09 s | 92.7%, 3.58 s | 91.0%, 3.65 s | 88.2%, 3.61 s | 66.0%, 2.92 s |
| 300 nodes, 3 buoys, K = 9 | 99.7%, 2.57 s | 99.1%, 2.57 s | 98.6%, 2.83 s | 97.4%, 2.87 s | 80.4%, 2.56 s |
| 300 nodes, 3 buoys, no fading | 99.6%, 2.07 s | 98.9%, 1.97 s | 99.0%, 2.25 s | 98.4%, 2.32 s | 82.3%, 2.35 s |
| 300 nodes, 10 buoys, K = 9 | 99.8%, 2.11 s | 99.9%, 1.98 s | 99.7%, 2.25 s | 99.1%, 2.30 s | 85.4%, 2.22 s |
| 300 nodes, 10 buoys, no fading | 99.9%, 1.64 s | 99.9%, 1.41 s | 99.8%, 1.69 s | 99.6%, 1.76 s | 86.3%, 1.88 s |

### LAQR-E v4 vs QLFR + the same add-ons

| Case | Delivery | Change (points) | Holm p | Delay (s) | Change (s) | Holm p | Energy |
|---|---|---|---|---|---|---|---|
| 1000 nodes, 11 buoys, K = 9 | 99.5% vs 98.5% | +1.0 ± 0.8 | 0.096 | 4.18 vs 4.38 | **-0.21 ± 0.14** | 0.031 | 1.02× |
| 1000 nodes, 11 buoys, no fading | 99.0% vs 98.8% | +0.2 ± 0.5 | 0.687 | 3.98 vs 4.06 | -0.08 ± 0.12 | 0.147 | 1.01× |
| 300 nodes, 1 buoy, K = 9 | 95.7% vs 88.3% | **+7.4 ± 2.8** | 0.002 | 3.50 vs 4.27 | **-0.77 ± 0.23** | 0.000 | 1.00× |
| 300 nodes, 1 buoy, no fading | 96.2% vs 91.0% | **+5.2 ± 2.7** | 0.014 | 3.09 vs 3.65 | **-0.56 ± 0.21** | 0.001 | 1.01× |
| 300 nodes, 10 buoys, K = 9 | 99.8% vs 99.7% | +0.1 ± 0.4 | 0.687 | 2.11 vs 2.25 | **-0.14 ± 0.03** | 0.000 | 1.01× |
| 300 nodes, 10 buoys, no fading | 99.9% vs 99.8% | +0.1 ± 0.1 | 0.243 | 1.64 vs 1.69 | -0.06 ± 0.05 | 0.065 | 1.01× |
| 300 nodes, 3 buoys, K = 9 | 99.7% vs 98.6% | +1.0 ± 0.8 | 0.094 | 2.57 vs 2.83 | **-0.26 ± 0.10** | 0.001 | 1.03× |
| 300 nodes, 3 buoys, no fading | 99.6% vs 99.0% | +0.7 ± 0.5 | 0.057 | 2.07 vs 2.25 | **-0.18 ± 0.09** | 0.006 | 1.02× |

Higher in 58 of 80 paired values.

## 8. Few buoys: where the Q-learning pays (seeds 360-369)

| Comparison | Cases | Delivery higher / lower (Holm) | Mean change in delivery (points) | Range over cases | Delay shorter / longer (Holm) | Mean change in delay (s) | Slowest 10% of packets (s) | Energy | Energy per delivered packet | First-node lifetime |
|---|---|---|---|---|---|---|---|---|---|---|
| LAQR-E v4 vs QLFR (published) | 7 | **7 / 0** | +29.33 ± 2.22 | +19.0 to +39.0 | 0 / 1 | +0.31 ± 0.18 | +0.80 ± 0.35 | 0.76-1.05× (mean 0.89) | 0.56-0.67× | 0.91-1.38× |
| LAQR-E v4 vs QLFR + the same add-ons | 7 | **7 / 0** | +4.95 ± 1.38 | +1.1 to +8.2 | 7 / 0 | -0.62 ± 0.12 | -1.16 ± 0.19 | 1.00-1.07× (mean 1.03) | 0.92-1.01× | 0.94-1.03× |
| LAQR-E v4 vs LAQR-E v3 | 7 | **6 / 0** | +5.44 ± 1.89 | +0.6 to +14.0 | 7 / 0 | -0.51 ± 0.11 | -1.03 ± 0.16 | 0.96-1.01× (mean 0.99) | 0.81-1.00× | 0.96-1.27× |
| LAQR-E v4 vs shallowest first, nothing learned | 7 | **6 / 0** | +7.97 ± 2.46 | +1.2 to +16.2 | 6 / 0 | -0.43 ± 0.11 | -0.94 ± 0.23 | 1.06-1.14× (mean 1.11) | 0.87-1.08× | 0.85-1.21× |
| LAQR-E v4 vs ordered by QLFR's Q-value | 7 | **4 / 0** | +3.58 ± 1.16 | +0.3 to +6.8 | 7 / 0 | -0.60 ± 0.12 | -1.06 ± 0.20 | 0.98-1.04× (mean 1.01) | 0.92-1.00× | 0.96-1.05× |
| LAQR-E v4 vs no Q-learning: fixed depth rule | 7 | **7 / 0** | +6.31 ± 1.75 | +0.9 to +14.1 | 7 / 0 | -0.69 ± 0.09 | -1.31 ± 0.21 | 0.99-1.04× (mean 1.02) | 0.84-1.02× | 0.93-1.22× |
| LAQR-E v4 vs no discount | 7 | **0 / 2** | -1.15 ± 0.52 | -2.7 to +0.0 | 0 / 0 | +0.03 ± 0.07 | +0.12 ± 0.11 | 0.95-0.98× (mean 0.96) | 0.96-1.00× | 1.02-1.08× |
| LAQR-E v4 vs links from beacons only | 7 | **0 / 0** | -0.29 ± 0.42 | -0.8 to +0.3 | 0 / 2 | +0.20 ± 0.08 | +0.39 ± 0.15 | 1.06-1.14× (mean 1.11) | 1.06-1.14× | 0.88-0.93× |

| Case | LAQR-E v4 | shallowest first, nothing learned | ordered by QLFR's Q-value | no Q-learning: fixed depth rule | no discount | links from beacons only | LAQR-E v3 | QLFR + the same add-ons | QLFR (published) |
|---|---|---|---|---|---|---|---|---|---|
| 300 nodes, 1 buoy | 93.6%, 3.74 s | 82.2%, 4.35 s | 86.8%, 4.56 s | 85.6%, 4.58 s | 95.3%, 3.72 s | 94.0%, 3.46 s | 85.6%, 4.43 s | 86.9%, 4.44 s | 61.0%, 3.37 s |
| 300 nodes, 2 buoys | 98.6%, 2.87 s | 96.0%, 3.14 s | 97.4%, 3.29 s | 96.4%, 3.32 s | 99.0%, 2.82 s | 98.9%, 2.82 s | 97.8%, 3.21 s | 96.4%, 3.27 s | 74.6%, 2.88 s |
| 300 nodes, 3 buoys | 99.8%, 2.50 s | 98.6%, 2.63 s | 99.5%, 2.81 s | 98.8%, 2.71 s | 99.7%, 2.54 s | 99.5%, 2.54 s | 99.1%, 2.59 s | 98.7%, 2.83 s | 80.8%, 2.62 s |
| 300 nodes, 1 buoy, no fading | 94.2%, 3.30 s | 82.6%, 3.53 s | 89.3%, 4.05 s | 86.7%, 4.17 s | 95.8%, 3.32 s | 94.3%, 3.03 s | 87.5%, 3.93 s | 87.2%, 4.11 s | 63.4%, 2.94 s |
| 500 nodes, 1 buoy | 91.9%, 5.09 s | 83.5%, 5.58 s | 88.4%, 5.85 s | 83.6%, 5.97 s | 94.6%, 4.86 s | 92.6%, 4.63 s | 86.3%, 5.73 s | 85.0%, 6.02 s | 52.8%, 3.83 s |
| 500 nodes, 2 buoys | 96.5%, 4.11 s | 92.2%, 4.38 s | 94.7%, 4.70 s | 93.3%, 4.61 s | 97.4%, 4.07 s | 97.2%, 3.81 s | 94.2%, 4.40 s | 93.9%, 4.74 s | 67.4%, 3.56 s |
| 300 nodes, 1 buoy, cables, 3 source vehicles | 93.1%, 2.05 s | 76.9%, 3.04 s | 86.5%, 2.59 s | 79.0%, 3.16 s | 93.9%, 2.11 s | 93.2%, 1.95 s | 79.1%, 2.96 s | 84.9%, 2.60 s | 62.2%, 2.27 s |

### LAQR-E v4 vs no Q-learning: fixed depth rule

| Case | Delivery | Change (points) | Holm p | Delay (s) | Change (s) | Holm p | Energy |
|---|---|---|---|---|---|---|---|
| 300 nodes, 1 buoy | 93.6% vs 85.6% | **+8.1 ± 2.9** | 0.001 | 3.74 vs 4.58 | **-0.84 ± 0.31** | 0.000 | 1.01× |
| 300 nodes, 1 buoy, cables, 3 source vehicles | 93.1% vs 79.0% | **+14.1 ± 4.8** | 0.001 | 2.05 vs 3.16 | **-1.11 ± 0.27** | 0.000 | 0.99× |
| 300 nodes, 1 buoy, no fading | 94.2% vs 86.7% | **+7.4 ± 4.3** | 0.011 | 3.30 vs 4.17 | **-0.87 ± 0.27** | 0.000 | 1.01× |
| 300 nodes, 2 buoys | 98.6% vs 96.4% | **+2.2 ± 1.0** | 0.005 | 2.87 vs 3.32 | **-0.44 ± 0.14** | 0.000 | 1.02× |
| 300 nodes, 3 buoys | 99.8% vs 98.8% | **+0.9 ± 0.7** | 0.026 | 2.50 vs 2.71 | **-0.20 ± 0.10** | 0.001 | 1.03× |
| 500 nodes, 1 buoy | 91.9% vs 83.6% | **+8.2 ± 4.4** | 0.009 | 5.09 vs 5.97 | **-0.89 ± 0.28** | 0.000 | 1.03× |
| 500 nodes, 2 buoys | 96.5% vs 93.3% | **+3.2 ± 2.4** | 0.026 | 4.11 vs 4.61 | **-0.50 ± 0.19** | 0.000 | 1.04× |

Higher in 65 of 70 paired values.

### LAQR-E v4 vs QLFR + the same add-ons

| Case | Delivery | Change (points) | Holm p | Delay (s) | Change (s) | Holm p | Energy |
|---|---|---|---|---|---|---|---|
| 300 nodes, 1 buoy | 93.6% vs 86.9% | **+6.7 ± 3.0** | 0.005 | 3.74 vs 4.44 | **-0.70 ± 0.28** | 0.001 | 1.03× |
| 300 nodes, 1 buoy, cables, 3 source vehicles | 93.1% vs 84.9% | **+8.2 ± 3.9** | 0.005 | 2.05 vs 2.60 | **-0.55 ± 0.17** | 0.000 | 1.07× |
| 300 nodes, 1 buoy, no fading | 94.2% vs 87.2% | **+6.9 ± 3.7** | 0.009 | 3.30 vs 4.11 | **-0.81 ± 0.29** | 0.000 | 1.00× |
| 300 nodes, 2 buoys | 98.6% vs 96.4% | **+2.2 ± 0.8** | 0.001 | 2.87 vs 3.27 | **-0.40 ± 0.13** | 0.000 | 1.02× |
| 300 nodes, 3 buoys | 99.8% vs 98.7% | **+1.1 ± 0.7** | 0.012 | 2.50 vs 2.83 | **-0.33 ± 0.13** | 0.001 | 1.01× |
| 500 nodes, 1 buoy | 91.9% vs 85.0% | **+6.9 ± 4.4** | 0.012 | 5.09 vs 6.02 | **-0.93 ± 0.29** | 0.000 | 1.03× |
| 500 nodes, 2 buoys | 96.5% vs 93.9% | **+2.6 ± 1.6** | 0.012 | 4.11 vs 4.74 | **-0.62 ± 0.15** | 0.000 | 1.04× |

Higher in 67 of 70 paired values.

## 9. QLFR with the paper's own P_th = 0.95

QLFR shortens its candidate list when the delivery ratio is above a threshold P_th and lengthens it below. The paper sets P_th = 0.95 (Sec. IV-D); every QLFR run in sections 1-8 used 0.90, taken by mistake from our earlier reproduction. QLFR was rerun with 0.95 on the same seeds and cases (files ns3_qlfr95_*.csv, variant qlfr95). Nothing else changed.

### Main cases (seeds 350-359)

| Comparison | Cases | Delivery higher / lower (Holm) | Mean change in delivery (points) | Range over cases | Delay shorter / longer (Holm) | Mean change in delay (s) | Slowest 10% of packets (s) | Energy | Energy per delivered packet | First-node lifetime |
|---|---|---|---|---|---|---|---|---|---|---|
| LAQR-E v4 vs QLFR (published, P_th 0.95) | 16 | **16 / 0** | +18.27 ± 0.62 | +3.6 to +38.6 | 4 / 9 | +0.16 ± 0.04 | +0.25 ± 0.08 | 0.62-1.14× (mean 0.78) | 0.58-0.69× | 0.88-1.73× |
| QLFR + the same add-ons vs QLFR (published, P_th 0.95) | 16 | **16 / 0** | +17.61 ± 0.59 | +3.6 to +38.3 | 1 / 9 | +0.27 ± 0.06 | +0.48 ± 0.12 | 0.63-1.06× (mean 0.76) | 0.59-0.66× | 0.95-1.67× |
| QLFR (published, P_th 0.95) vs QLFR (published) | 16 | **4 / 0** | +1.00 ± 0.18 | +0.0 to +3.8 | 0 / 1 | +0.01 ± 0.01 | +0.03 ± 0.01 | 1.00-1.12× (mean 1.02) | 1.00-1.08× | 0.87-1.00× |
| LAQR-E v4 vs QLFR (published) | 16 | **16 / 0** | +19.27 ± 0.54 | +7.4 to +38.6 | 4 / 11 | +0.17 ± 0.04 | +0.28 ± 0.08 | 0.65-1.14× (mean 0.79) | 0.58-0.69× | 0.88-1.51× |

| Case | LAQR-E v4 | QLFR + the same add-ons | QLFR (published, P_th 0.95) | QLFR (published) |
|---|---|---|---|---|
| 1 source, K = 9 | 99.8%, 1.49 s | 99.4%, 1.58 s | 93.0%, 1.27 s | 89.2%, 1.24 s |
| 2 sources, K = 9 | 99.9%, 1.73 s | 99.3%, 1.78 s | 93.5%, 1.63 s | 89.8%, 1.59 s |
| 5 sources, K = 9 | 99.6%, 2.42 s | 98.8%, 2.71 s | 82.2%, 2.46 s | 81.9%, 2.46 s |
| 100-500 nodes, spread, K = 9 | 97.9%, 2.53 s | 97.2%, 2.73 s | 76.6%, 2.32 s | 76.4%, 2.31 s |
| 10 sources, K = 9 | 99.2%, 3.88 s | 98.1%, 4.00 s | 61.4%, 3.04 s | 61.4%, 3.04 s |
| 1 m/s, K = 9 | 99.7%, 2.10 s | 99.1%, 2.34 s | 82.9%, 2.48 s | 82.9%, 2.48 s |
| 5 m/s, K = 9 | 98.9%, 2.97 s | 97.6%, 3.09 s | 82.0%, 2.49 s | 82.0%, 2.49 s |
| 100-500 nodes, simultaneous, K = 9 | 97.5%, 2.97 s | 96.8%, 3.14 s | 69.3%, 2.54 s | 69.3%, 2.54 s |
| 1 source, no fading | 99.8%, 0.98 s | 99.8%, 0.96 s | 96.2%, 0.73 s | 92.4%, 0.70 s |
| 2 sources, no fading | 99.9%, 1.18 s | 99.8%, 1.23 s | 93.9%, 1.15 s | 90.1%, 1.06 s |
| 5 sources, no fading | 99.7%, 1.86 s | 98.8%, 2.08 s | 84.0%, 2.18 s | 84.0%, 2.18 s |
| 100-500 nodes, spread, no fading | 97.4%, 1.93 s | 96.6%, 2.07 s | 80.0%, 2.02 s | 79.9%, 2.01 s |
| 10 sources, no fading | 99.3%, 3.71 s | 99.0%, 3.71 s | 60.8%, 2.81 s | 60.8%, 2.81 s |
| 1 m/s, no fading | 100.0%, 1.46 s | 99.4%, 1.57 s | 84.3%, 2.10 s | 83.9%, 2.09 s |
| 5 m/s, no fading | 99.5%, 2.47 s | 98.1%, 2.40 s | 83.2%, 2.25 s | 83.2%, 2.25 s |
| 100-500 nodes, simultaneous, no fading | 96.9%, 2.61 s | 96.5%, 2.76 s | 69.6%, 2.33 s | 69.6%, 2.33 s |

### Carrier sensing (seeds 330-339)

| Comparison | Cases | Delivery higher / lower (Holm) | Mean change in delivery (points) | Range over cases | Delay shorter / longer (Holm) | Mean change in delay (s) | Slowest 10% of packets (s) | Energy | Energy per delivered packet | First-node lifetime |
|---|---|---|---|---|---|---|---|---|---|---|
| LAQR-E v4 vs QLFR (published, P_th 0.95) | 16 | **16 / 0** | +16.07 ± 0.62 | +4.0 to +36.1 | 7 / 6 | -0.06 ± 0.04 | -0.20 ± 0.06 | 0.60-1.09× (mean 0.73) | 0.56-0.69× | 0.95-1.80× |
| QLFR + the same add-ons vs QLFR (published, P_th 0.95) | 16 | **16 / 0** | +15.53 ± 0.48 | +3.4 to +35.4 | 6 / 8 | +0.01 ± 0.05 | -0.08 ± 0.09 | 0.61-1.01× (mean 0.71) | 0.56-0.65× | 1.05-1.78× |
| QLFR (published, P_th 0.95) vs QLFR (published) | 16 | **3 / 0** | +1.10 ± 0.20 | -0.1 to +4.5 | 0 / 1 | +0.03 ± 0.01 | +0.05 ± 0.02 | 1.00-1.13× (mean 1.02) | 0.99-1.08× | 0.85-1.01× |
| LAQR-E v4 vs QLFR (published) | 16 | **16 / 0** | +17.16 ± 0.55 | +7.4 to +36.1 | 6 / 6 | -0.04 ± 0.04 | -0.16 ± 0.06 | 0.64-1.09× (mean 0.75) | 0.57-0.69× | 0.95-1.62× |

| Case | LAQR-E v4 | QLFR + the same add-ons | QLFR (published, P_th 0.95) | QLFR (published) |
|---|---|---|---|---|
| 1 source, K = 9 | 99.8%, 1.51 s | 99.8%, 1.59 s | 92.6%, 1.33 s | 88.8%, 1.29 s |
| 2 sources, K = 9 | 100.0%, 1.68 s | 99.5%, 1.85 s | 94.0%, 1.80 s | 89.5%, 1.73 s |
| 5 sources, K = 9 | 99.7%, 2.51 s | 99.1%, 2.62 s | 86.6%, 2.84 s | 86.6%, 2.84 s |
| 100-500 nodes, spread, K = 9 | 98.0%, 2.59 s | 97.5%, 2.77 s | 79.4%, 2.66 s | 79.4%, 2.66 s |
| 10 sources, K = 9 | 99.0%, 4.47 s | 97.7%, 4.47 s | 63.6%, 3.77 s | 63.6%, 3.77 s |
| 1 m/s, K = 9 | 99.9%, 2.14 s | 99.4%, 2.26 s | 85.2%, 2.68 s | 85.1%, 2.68 s |
| 5 m/s, K = 9 | 99.6%, 2.97 s | 98.4%, 3.04 s | 84.2%, 2.82 s | 84.4%, 2.82 s |
| 100-500 nodes, simultaneous, K = 9 | 98.0%, 3.11 s | 97.4%, 3.24 s | 73.2%, 2.93 s | 73.2%, 2.93 s |
| 1 source, no fading | 99.8%, 0.99 s | 99.2%, 0.99 s | 95.8%, 0.75 s | 92.4%, 0.70 s |
| 2 sources, no fading | 100.0%, 1.18 s | 99.7%, 1.26 s | 94.5%, 1.30 s | 90.2%, 1.13 s |
| 5 sources, no fading | 99.9%, 2.00 s | 99.6%, 2.12 s | 86.2%, 2.65 s | 85.9%, 2.63 s |
| 100-500 nodes, spread, no fading | 97.4%, 2.07 s | 97.1%, 2.18 s | 81.7%, 2.48 s | 81.6%, 2.47 s |
| 10 sources, no fading | 99.2%, 4.58 s | 98.5%, 4.45 s | 63.1%, 3.71 s | 63.1%, 3.71 s |
| 1 m/s, no fading | 99.9%, 1.46 s | 99.9%, 1.53 s | 87.6%, 2.40 s | 87.1%, 2.35 s |
| 5 m/s, no fading | 99.5%, 2.59 s | 98.7%, 2.48 s | 86.8%, 2.71 s | 86.2%, 2.68 s |
| 100-500 nodes, simultaneous, no fading | 97.2%, 2.84 s | 96.6%, 2.91 s | 75.0%, 2.84 s | 75.0%, 2.84 s |

### Fading recorded at sea (seeds 330-339)

| Comparison | Cases | Delivery higher / lower (Holm) | Mean change in delivery (points) | Range over cases | Delay shorter / longer (Holm) | Mean change in delay (s) | Slowest 10% of packets (s) | Energy | Energy per delivered packet | First-node lifetime |
|---|---|---|---|---|---|---|---|---|---|---|
| LAQR-E v4 vs QLFR (published, P_th 0.95) | 21 | **21 / 0** | +19.68 ± 0.68 | +5.2 to +38.9 | 7 / 7 | +0.26 ± 0.09 | +0.41 ± 0.20 | 0.61-1.14× (mean 0.82) | 0.57-0.70× | 0.87-1.70× |
| QLFR + the same add-ons vs QLFR (published, P_th 0.95) | 21 | **21 / 0** | +19.11 ± 0.52 | +4.3 to +38.4 | 3 / 9 | +0.33 ± 0.11 | +0.54 ± 0.22 | 0.61-1.07× (mean 0.79) | 0.58-0.65× | 0.96-1.70× |
| QLFR (published, P_th 0.95) vs QLFR (published) | 21 | **7 / 0** | +1.42 ± 0.09 | -0.3 to +4.7 | 0 / 2 | +0.03 ± 0.01 | +0.07 ± 0.02 | 1.00-1.12× (mean 1.03) | 1.00-1.06× | 0.87-1.00× |
| LAQR-E v4 vs QLFR (published) | 21 | **21 / 0** | +21.10 ± 0.66 | +9.3 to +38.9 | 7 / 11 | +0.29 ± 0.09 | +0.49 ± 0.20 | 0.66-1.14× (mean 0.84) | 0.60-0.70× | 0.87-1.54× |

| Case | LAQR-E v4 | QLFR + the same add-ons | QLFR (published, P_th 0.95) | QLFR (published) |
|---|---|---|---|---|
| red_1, 2 sources | 99.7%, 1.45 s | 99.3%, 1.57 s | 94.5%, 1.44 s | 89.9%, 1.31 s |
| green, 2 sources | 99.9%, 1.15 s | 98.9%, 1.24 s | 94.6%, 1.18 s | 90.2%, 1.07 s |
| purple_5, 2 sources | 99.8%, 1.40 s | 99.7%, 1.47 s | 93.7%, 1.34 s | 89.5%, 1.27 s |
| blue_1, 2 sources | 99.5%, 1.39 s | 99.0%, 1.52 s | 94.2%, 1.38 s | 89.5%, 1.30 s |
| yellow_4, 2 sources | 100.0%, 1.32 s | 98.9%, 1.44 s | 93.6%, 1.27 s | 89.8%, 1.21 s |
| black, 2 sources | 99.8%, 1.17 s | 99.2%, 1.25 s | 94.1%, 1.15 s | 90.5%, 1.08 s |
| pink_3, 2 sources | 100.0%, 1.18 s | 99.8%, 1.25 s | 94.1%, 1.21 s | 89.5%, 1.11 s |
| red_1, 5 sources | 99.7%, 2.11 s | 99.1%, 2.30 s | 84.5%, 2.27 s | 84.8%, 2.27 s |
| green, 5 sources | 99.8%, 1.83 s | 99.4%, 1.92 s | 84.6%, 2.13 s | 84.5%, 2.12 s |
| purple_5, 5 sources | 99.7%, 2.04 s | 99.3%, 2.21 s | 85.2%, 2.29 s | 85.1%, 2.31 s |
| blue_1, 5 sources | 99.6%, 2.11 s | 99.2%, 2.20 s | 85.3%, 2.31 s | 85.2%, 2.31 s |
| yellow_4, 5 sources | 99.5%, 1.99 s | 99.3%, 2.12 s | 84.1%, 2.24 s | 84.1%, 2.24 s |
| black, 5 sources | 99.8%, 1.82 s | 99.4%, 1.94 s | 83.8%, 2.17 s | 83.8%, 2.17 s |
| pink_3, 5 sources | 99.8%, 1.86 s | 99.6%, 1.95 s | 84.0%, 2.16 s | 84.0%, 2.16 s |
| red_1, 10 sources | 98.9%, 3.89 s | 97.7%, 3.98 s | 61.5%, 2.94 s | 61.5%, 2.94 s |
| green, 10 sources | 99.1%, 3.88 s | 98.5%, 3.81 s | 61.1%, 2.83 s | 61.1%, 2.83 s |
| purple_5, 10 sources | 98.9%, 3.97 s | 98.4%, 3.99 s | 60.0%, 2.93 s | 60.0%, 2.93 s |
| blue_1, 10 sources | 99.0%, 3.96 s | 98.1%, 3.94 s | 61.4%, 2.94 s | 61.4%, 2.94 s |
| yellow_4, 10 sources | 99.2%, 3.88 s | 98.4%, 3.86 s | 60.9%, 2.89 s | 60.9%, 2.89 s |
| black, 10 sources | 99.3%, 3.89 s | 98.3%, 3.89 s | 61.0%, 2.87 s | 61.0%, 2.87 s |
| pink_3, 10 sources | 99.2%, 3.85 s | 98.6%, 3.86 s | 60.6%, 2.83 s | 60.6%, 2.83 s |

### 1,000 nodes, and 1 to 10 buoys (seeds 330-339)

| Comparison | Cases | Delivery higher / lower (Holm) | Mean change in delivery (points) | Range over cases | Delay shorter / longer (Holm) | Mean change in delay (s) | Slowest 10% of packets (s) | Energy | Energy per delivered packet | First-node lifetime |
|---|---|---|---|---|---|---|---|---|---|---|
| LAQR-E v4 vs QLFR (published, P_th 0.95) | 8 | **8 / 0** | +21.78 ± 2.12 | +14.0 to +33.8 | 3 / 2 | +0.27 ± 0.12 | +0.54 ± 0.25 | 0.70-1.30× (mean 0.90) | 0.56-1.02× | 0.65-1.54× |
| QLFR + the same add-ons vs QLFR (published, P_th 0.95) | 8 | **8 / 0** | +19.82 ± 1.64 | +13.8 to +26.4 | 1 / 5 | +0.56 ± 0.14 | +1.07 ± 0.28 | 0.70-1.28× (mean 0.89) | 0.60-1.01× | 0.68-1.56× |
| QLFR (published, P_th 0.95) vs QLFR (published) | 8 | **0 / 0** | -0.02 ± 0.14 | -0.4 to +0.2 | 0 / 0 | +0.00 ± 0.00 | -0.00 ± 0.01 | 1.00-1.01× (mean 1.00) | 1.00-1.01× | 1.00-1.00× |
| LAQR-E v4 vs QLFR (published) | 8 | **8 / 0** | +21.76 ± 2.18 | +13.6 to +33.8 | 3 / 2 | +0.28 ± 0.12 | +0.54 ± 0.25 | 0.70-1.30× (mean 0.90) | 0.56-1.02× | 0.65-1.53× |

| Case | LAQR-E v4 | QLFR + the same add-ons | QLFR (published, P_th 0.95) | QLFR (published) |
|---|---|---|---|---|
| 1000 nodes, 11 buoys, K = 9 | 99.5%, 4.18 s | 98.5%, 4.38 s | 75.4%, 3.12 s | 75.4%, 3.12 s |
| 1000 nodes, 11 buoys, no fading | 99.0%, 3.98 s | 98.8%, 4.06 s | 77.6%, 2.61 s | 77.6%, 2.61 s |
| 300 nodes, 1 buoy, K = 9 | 95.7%, 3.50 s | 88.3%, 4.27 s | 62.0%, 3.25 s | 62.0%, 3.25 s |
| 300 nodes, 1 buoy, no fading | 96.2%, 3.09 s | 91.0%, 3.65 s | 66.0%, 2.92 s | 66.0%, 2.92 s |
| 300 nodes, 3 buoys, K = 9 | 99.7%, 2.57 s | 98.6%, 2.83 s | 80.4%, 2.56 s | 80.4%, 2.56 s |
| 300 nodes, 3 buoys, no fading | 99.6%, 2.07 s | 99.0%, 2.25 s | 82.3%, 2.35 s | 82.3%, 2.35 s |
| 300 nodes, 10 buoys, K = 9 | 99.8%, 2.11 s | 99.7%, 2.25 s | 85.7%, 2.23 s | 85.4%, 2.22 s |
| 300 nodes, 10 buoys, no fading | 99.9%, 1.64 s | 99.8%, 1.69 s | 85.9%, 1.88 s | 86.3%, 1.88 s |

### 1 to 3 buoys (seeds 360-369)

| Comparison | Cases | Delivery higher / lower (Holm) | Mean change in delivery (points) | Range over cases | Delay shorter / longer (Holm) | Mean change in delay (s) | Slowest 10% of packets (s) | Energy | Energy per delivered packet | First-node lifetime |
|---|---|---|---|---|---|---|---|---|---|---|
| LAQR-E v4 vs QLFR (published, P_th 0.95) | 7 | **7 / 0** | +29.33 ± 2.22 | +19.0 to +39.0 | 0 / 1 | +0.31 ± 0.18 | +0.80 ± 0.35 | 0.76-1.05× (mean 0.89) | 0.56-0.67× | 0.91-1.38× |
| QLFR + the same add-ons vs QLFR (published, P_th 0.95) | 7 | **7 / 0** | +24.38 ± 1.55 | +17.9 to +32.2 | 0 / 7 | +0.93 ± 0.23 | +1.97 ± 0.44 | 0.75-1.01× (mean 0.87) | 0.57-0.66× | 0.95-1.44× |
| QLFR (published, P_th 0.95) vs QLFR (published) | 7 | **0 / 0** | +0.00 ± 0.00 | +0.0 to +0.0 | 0 / 0 | +0.00 ± 0.00 | +0.00 ± 0.00 | 1.00-1.00× (mean 1.00) | 1.00-1.00× | 1.00-1.00× |
| LAQR-E v4 vs QLFR (published) | 7 | **7 / 0** | +29.33 ± 2.22 | +19.0 to +39.0 | 0 / 1 | +0.31 ± 0.18 | +0.80 ± 0.35 | 0.76-1.05× (mean 0.89) | 0.56-0.67× | 0.91-1.38× |

| Case | LAQR-E v4 | QLFR + the same add-ons | QLFR (published, P_th 0.95) | QLFR (published) |
|---|---|---|---|---|
| 300 nodes, 1 buoy | 93.6%, 3.74 s | 86.9%, 4.44 s | 61.0%, 3.37 s | 61.0%, 3.37 s |
| 300 nodes, 2 buoys | 98.6%, 2.87 s | 96.4%, 3.27 s | 74.6%, 2.88 s | 74.6%, 2.88 s |
| 300 nodes, 3 buoys | 99.8%, 2.50 s | 98.7%, 2.83 s | 80.8%, 2.62 s | 80.8%, 2.62 s |
| 300 nodes, 1 buoy, no fading | 94.2%, 3.30 s | 87.2%, 4.11 s | 63.4%, 2.94 s | 63.4%, 2.94 s |
| 500 nodes, 1 buoy | 91.9%, 5.09 s | 85.0%, 6.02 s | 52.8%, 3.83 s | 52.8%, 3.83 s |
| 500 nodes, 2 buoys | 96.5%, 4.11 s | 93.9%, 4.74 s | 67.4%, 3.56 s | 67.4%, 3.56 s |
| 300 nodes, 1 buoy, cables, 3 source vehicles | 93.1%, 2.05 s | 84.9%, 2.60 s | 62.2%, 2.27 s | 62.2%, 2.27 s |

