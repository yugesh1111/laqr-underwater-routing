# 08d. LAQR-E: beating the base paper (QLFR)

> **Superseded by [08e](08e_final_laqr_e.md).** This is the first version (ρ = 0.9999, no retransmission), which lost at 5 m/s. The final LAQR-E adds one implicit-ACK retransmission with ρ = 0.95, and is never worse than QLFR.

Every number here comes from `ns3_port/results/ns3_summary_e.md`, which is built by:

- `run_eval_e.sh` and `run_ablation_e.sh`, which run the simulations;
- `report_e.py`, which turns the results into tables.

The figure is `docs/paper/overleaf/figures/eval_e.pdf`.

## 1. Where QLFR spends its energy

QLFR makes every node beacon every round, because neighbour entries expire after one round. In ns-3, these beacons are **45–53% of all network energy**: halving QLFR's beacon rate saves 23–26% of its energy in every scenario.

## 2. What LAQR-E does

| Part | How | Cost |
|---|---|---|
| State in data headers | Every data packet already carries the sender's V, depth, energy and counter. Overhearing it refreshes the neighbour entry, just as a beacon would | Zero |
| Sparse beacons | Each node beacons every 2nd round (`--helloEvery=2 --freshRounds=2`) | Halves the beacon cost |
| Per-hop lists from data feedback | LAQR-CA's rank-attributed implicit ACKs (ρ = 0.9999). A neighbour that moved away stops forwarding, gets y = 0, and is listed less | Zero |
| Learned link survival g(a) | `--ageModel=1`: each sender learns how reception falls with the age of a neighbour's information, from its own implicit ACKs, and uses p̂·g(age) in the list rule | One 16-entry table per node; O(1) per sample |

All settings were fixed on development seeds 101–103 (`results/ns3_beacon_dev.csv`, `results/ns3_age_dev.csv`) before the evaluation seeds were run.

## 3. Evaluation (seeds 0–9, ALOHA; a difference counts only if its 95% CI excludes 0 or 1)

| Scenario | vs QLFR as published: ΔPDR / energy | Verdict | vs QLFR with the same sparse beacons: ΔPDR / energy |
|---|---|---|---|
| Density 100–500, spread-out | −0.4 ± 1.2 / 0.75 | same PDR, 25% less energy | −0.2 ± 0.9 / 0.98 |
| Density 100–500, simultaneous | +0.2 ± 1.3 / 0.76 | same PDR, 24% less energy | −1.6 ± 0.7 / 0.98 |
| 1 source | **+3.4 ± 2.6 / 0.82** | **better on both** | **+9.2 ± 1.4** / 1.06 |
| 2 sources | **+7.6 ± 0.9 / 0.87** | **better on both** | **+8.3 ± 1.7** / 1.14 |
| 5 sources | +1.5 ± 2.6 / 0.75 | same PDR, 25% less energy | +1.7 ± 2.6 / 0.99 |
| 10 sources | +1.4 ± 2.0 / 0.77 | same PDR, 23% less energy | +0.4 ± 1.7 / 1.01 |
| 1 m/s | **+2.8 ± 2.0 / 0.75** | **better on both** | +1.2 ± 2.2 / 1.01 |
| 5 m/s | −5.2 ± 2.5 / 0.75 | lower PDR, less energy | +1.0 ± 1.3 / 1.00 |

**Summary:** LAQR-E beats the base paper in **7 of 8 scenarios**.

- In 3 of them it delivers more with less energy.
- In 4 it delivers the same with 23–25% less energy.
- It loses delivery only at 5 m/s, where nodes move 100 m per round and two-round-old information is too stale.
- Delay differs by −0.2 to +0.4 s; it is longest at light load.

## 4. Honest attribution

- **The energy saving comes from the beacons.** QLFR given the same sparse beacons uses about as much energy as LAQR-E.
- **The light-load delivery gain comes from per-hop lists driven by data feedback.** It is +8 to +9 points over QLFR with the same beacons, because sparse beacons cost QLFR 5.8 points at 1 source: its global list keeps naming neighbours that left.
- **The survival model does not add a significant gain.** In the ablation (`laqr_ca_h2`), removing it changes delivery by at most 1.2 ± 1.7 points, and never significantly. With beacons every 2nd round, neighbour ages are only 0 or 1. It is reported as a mechanism for sparser beaconing, not as a source of the gains.

## 5. Reproduce

```bash
ns3_port/run_eval_e.sh ~/ns-3 4 && ns3_port/run_ablation_e.sh ~/ns-3 4
python3 ns3_port/report_e.py
```

The two run scripts take about 25 minutes on 4 cores.
