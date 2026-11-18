# 08e. Final LAQR-E: beating the base paper

This is the final protocol. It replaces the first LAQR-E (doc 08d), which lost to QLFR at 5 m/s.

All numbers come from `ns3_port/results/ns3_summary_er.md`, which is built by:

- `run_eval_er.sh`: evaluation seeds 0–9 and fresh seeds 200–209;
- `run_eval_er_cw.sh`: the UanMacCw MAC;
- `run_stress_er.sh`: stress and sensitivity;
- `report_er.py`: tables and statistics.

The paper figure is `docs/paper/overleaf/figures/eval_er.pdf`.

## 1. The protocol

| Part | How | Cost |
|---|---|---|
| Per-hop lists from data feedback | LAQR-CA's rank-attributed implicit ACKs, list sized to ρ = 0.95 | Zero |
| State in data headers | Overhearing a data packet refreshes the sender's neighbour entry, as a beacon would | Zero |
| Sparse beacons | Each node beacons every 2nd round; entries live 2 rounds | Halves QLFR's largest cost (beacons are 45–53% of its energy) |
| Learned link survival g(a) | Success rate of candidates whose information is a rounds old, relative to fresh ones; non-increasing | One 16-entry table per node |
| One implicit-ACK retransmission | If no forward is overheard and no sink was listed, rebuild the list and broadcast once more | One timer; at most one extra transmission per hop |

Command line: `--protocol=laqr --ackMode=3 --ackWait=0.5 --rho=0.95 --ageModel=1 --helloEvery=2 --freshRounds=2 --retx=1`.

## 2. How the settings were chosen

All settings were chosen on development seeds 101–103 only (`results/ns3_retx_dev.csv`); evaluation seeds were not used. The deciding observation: at 5 m/s, the first LAQR-E (no retransmission, ρ = 0.9999) lost 5.2 ± 2.5 points to QLFR. With sparse beacons, a list sometimes names only candidates that have drifted out of range.

- The retransmission repairs that case.
- A lower ρ (0.95) pays for the retransmission by keeping lists short.

Things tried on development seeds and **not** adopted:

- **Adaptive fast beaconing / adaptive retransmission** (`--adaptBeacon`, `--adaptRetx`). The per-node g(1) signal is too noisy to switch on reliably (`ns3_adapt_dev.csv`, `ns3_fast_dev.csv`).
- **LAQR-TS: a Bayesian censored bandit** (Beta posterior per candidate, Thompson-sampled lists; `--thompson`, `ns3_ts_dev.csv`).
  - Re-ranking by sampled values lost up to 25 points, because a worse-ranked first candidate delays every forward behind it.
  - Sizing from the posterior without re-ranking matched plain LAQR-E.

## 3. Evaluation design

| Item | Setting |
|---|---|
| Baselines | QLFR as published (P_th = 0.90, beacon every round); QLFR + the same retransmission (QLFR+R, a stronger baseline we built) |
| Scenarios | Density 100–500 nodes × spread-out / simultaneous traffic; 1, 2, 5, 10 sources (300 nodes); 1 and 5 m/s |
| Seeds | Evaluation 0–9, **and fresh 200–209 never used before** |
| Statistics | Paired by seed and topology; mean ± 95% CI (t, 9 d.o.f.). A difference counts only if its CI excludes 0 (ΔPDR) or 1 (ratios) |
| Harness check | The 90 QLFR runs on seeds 0–9 reproduce the earlier committed results exactly |
| Regression | `regression_test.sh` re-runs four rows of `ns3_eval_er.csv` and requires identical output (13/13 pass) |
| Mechanism checks | `check_mechanisms.sh`: 10/10 pass |

## 4. Results (ALOHA, evaluation seeds 0–9)

| Scenario | vs QLFR: ΔPDR / energy / J per pkt | Verdict | vs QLFR+R: ΔPDR / energy / J per pkt | Verdict |
|---|---|---|---|---|
| Density, spread-out | +9.3 ± 0.8 / 0.97 / 0.89 | better on both | +2.3 ± 0.5 / 0.83 / 0.81 | better on both |
| Density, simultaneous | +14.4 ± 0.9 / 1.03 / 0.89 | higher PDR, less J/pkt | +0.9 ± 1.0 / 0.79 / 0.78 | same PDR, 21% less energy |
| 1 source | +0.8 ± 3.8 / 0.72 / 0.72 | same PDR, 28% less energy | +0.2 ± 3.7 / 0.72 / 0.72 | same PDR, 28% less energy |
| 2 sources | +6.9 ± 2.0 / 0.84 / 0.78 | better on both | +4.7 ± 1.6 / 0.90 / 0.86 | better on both |
| 5 sources | +9.4 ± 2.0 / 0.97 / 0.87 | better on both | +4.6 ± 1.4 / 0.84 / 0.79 | better on both |
| 10 sources | +14.2 ± 1.9 / 1.14 / 0.93 | higher PDR, less J/pkt | +0.5 ± 1.0 / 0.81 / 0.81 | same PDR, 19% less energy |
| 1 m/s | +10.2 ± 2.0 / 0.96 / 0.86 | better on both | +6.7 ± 0.7 / 0.86 / 0.80 | better on both |
| 5 m/s | +5.3 ± 1.9 / 0.96 / 0.91 | better on both | +0.9 ± 0.8 / 0.83 / 0.82 | better on both |

On the **fresh seeds 200–209** every verdict is the same or stronger, with one exception. Against QLFR, one source becomes "better on both" (+2.6 ± 2.2 points at 0.71× the energy). Against QLFR+R, 7 of 8 scenarios are "better on both". The exception is 5 m/s against QLFR+R, where the delivery difference is not significant (same PDR, 20% less energy).

**Over all 32 comparisons:**

- never worse in delivery or energy (but see lifetime in section 5);
- higher delivery and less energy in 23;
- higher delivery and less energy per delivered packet in 4;
- same delivery with 19–28% less energy in 5;
- energy per delivered packet 7–32% lower in every one.

Over all 320 paired runs, LAQR-E:

- delivers more than QLFR in 97% of runs and spends less per delivered packet in 98%;
- spends less per delivered packet than QLFR+R in 100% of runs.

**Absolute example (2 sources, 300 nodes):** LAQR-E delivers 96.3%, against QLFR's 89.4%. Each delivered packet costs 24.7 J, against QLFR's 32.0 J.

## 5. Honest costs

- **Network lifetime (time until the most-drained node dies): worse than QLFR under load.**

  | Scenario | LAQR-E vs QLFR (eval / fresh) |
  |---|---|
  | 1 source | 1.27 / 1.31 (better) |
  | 2 sources | 1.06 / 1.00 |
  | 5 sources, 1 m/s, 5 m/s | 0.94–0.99 |
  | Density, spread-out | 0.91 / 0.89 (worse) |
  | Density, simultaneous | 0.82 / 0.80 (worse) |
  | 10 sources | 0.81 / 0.82 (worse) |
  | UanMacCw | 0.92 / 0.85 (worse) |

  LAQR-E saves energy on beacons, which every node pays equally. It sends more data transmissions per packet than QLFR (e.g. 45.0 vs 37.5), and those land on the nodes of active paths, so the busiest node drains faster. Against QLFR+R it lives 1.03–1.32× longer, except at 2 sources (0.89–0.98).
- **Against the strongest baseline, QLFR + sparse beacons + retransmission (QLFR-SR; `run_eval_h2r.sh`, 420 runs), the energy advantage disappears.** QLFR-SR's energy is within 0.89–1.07× of LAQR-E's (LAQR-E uses 1.16× at 1 m/s). LAQR-E still delivers more at light and medium load (+6.6, +6.9 and +4.1 points with 1, 2 and 5 sources; +6.5 at 1 m/s), but not under heavy load (simultaneous traffic −0.1 ± 0.7, 10 sources +0.6 ± 1.6). The beacon saving can be copied; per-hop list sizing cannot.
- **Most of the delivery gain over QLFR comes from the retransmission.** QLFR+R closes most of that gap; against QLFR+R, LAQR-E's advantage is mainly energy (6–30% less), with delivery gains of 0.5–6.7 points.

- **Delay.** Delivered packets take 0.2–1.6 s longer than QLFR's, and −0.3 to +0.6 s compared with QLFR+R. Two things cause it: the retransmission waits for the ACK window, and LAQR-E delivers packets across congested hops that QLFR loses. It suits sensing traffic, not latency-critical traffic.
- **Total energy at heavy load.** In two scenarios (simultaneous traffic, 10 sources), total energy is 3% and 14% higher than QLFR's. This is because LAQR-E delivers 14 points more packets; each delivered packet still costs 7–12% less.
- **Survival model.** In the ablation (first LAQR-E), removing g(a) changed nothing significantly. It is kept as the mechanism that makes sparser beaconing safe, not claimed as a source of gain.

## 6. Fixing lifetime: LAQR-E+S

`ns3_port/results/ns3_summary_es.md`, from `run_eval_es.sh` and `report_es.py`.

**Diagnosis.** In a traced heavy-load run, the most-drained nodes spend 70–75% of their energy *receiving* neighbours' transmissions. So lifetime is set by how much traffic flows nearby, not by who is ranked first.

**Tried on development seeds 101–103:**

| Idea | Result | Adopted |
|---|---|---|
| Drain-aware ranking (`--drainW`, `ns3_drain_dev.csv`) | Lifetime 0.81 → 0.86 at 14–18% more energy | no |
| Beacons every 3rd round (`ns3_life_dev.csv`) | Good at heavy load, −4 to −5 points at light load and 5 m/s | no |
| **Data-driven beacon suppression** (`--suppressHello=2`, `ns3_supp_dev.csv`) | Skip a beacon if this node sent data in this or the previous round | **yes** |

**Evaluation (LAQR-E+S vs QLFR as published, seeds 0–9; fresh seeds agree):**

| Scenario | ΔPDR | J/pkt | Lifetime | LAQR-E's lifetime |
|---|---|---|---|---|
| Density, spread-out | +6.7 ± 0.8 | 0.84 | 1.05 | 0.91 |
| Density, simultaneous | +10.7 ± 1.0 | 0.83 | 0.98 | 0.82 |
| 1 source | +0.2 ± 3.9 | 0.71 | 1.31 | 1.27 |
| 2 sources | +8.2 ± 1.5 | 0.75 | 1.13 | 1.06 |
| 5 sources | +8.1 ± 2.4 | 0.84 | 1.06 | 0.96 |
| 10 sources | +12.6 ± 2.1 | 0.88 | 0.91 | 0.81 |
| 1 m/s | +9.0 ± 1.6 | 0.81 | 1.05 | 0.94 |
| 5 m/s | +5.3 ± 1.9 | 0.85 | 1.09 | 0.98 |

- The heavy-load lifetime gap shrinks from 18–20% to 2–9%. Everywhere else lifetime is 1.02–1.34× QLFR's.
- The price: up to 4 points less delivery than LAQR-E. Under simultaneous traffic it delivers 2–3 points less than QLFR+R, at 0.73× the energy and 1.4× the lifetime.
- **LAQR-E (delivery first) and LAQR-E+S (lifetime first) are two operating points.** Neither dominates the other.

## 7. Generality and stress

**Second MAC (UanMacCw, seeds 0–9, no re-tuning):**

| Traffic | vs QLFR | vs QLFR+R |
|---|---|---|
| Spread-out | +8.6 ± 1.2 points at 0.96× energy (better on both) | +2.9 ± 0.8 at 0.88× (better on both) |
| Simultaneous | +12.8 ± 1.6 at 1.01× energy, 0.89× J/pkt | +2.3 ± 0.5 at 0.80× (better on both) |

**Stress tests (seeds 0–9, 300 nodes):**

| Stress | vs QLFR | vs QLFR+R |
|---|---|---|
| 7 m/s | +2.8 ± 1.7 at 0.91× (better on both) | −0.7 ± 1.4 at 0.77× (same PDR, 23% less energy) |
| 20 sources | +11.6 ± 1.1 at 1.25×, 0.96× J/pkt | +1.9 ± 1.0 at 0.88× (better on both) |
| 100 rounds | +9.7 ± 1.5 at 0.97× (better on both) | +4.5 ± 0.8 at 0.84× (better on both) |

**Sensitivity (5 sources, one setting changed at a time, vs QLFR):**

| Setting | PDR | Energy ratio | Verdict |
|---|---|---|---|
| default (ρ 0.95, beacon every 2, 1 retx) | 0.938 | 0.97 | better on both |
| ρ = 0.9 | 0.888 | 0.88 | better on both |
| ρ = 0.99 | 0.952 | 1.02 | higher PDR, less J/pkt |
| beacon every 3 rounds | 0.911 | 0.77 | better on both |
| 2 retransmissions | 0.965 | 1.23 | higher PDR, more energy |

No setting or stress case is worse than either baseline.
