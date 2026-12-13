# Ocean-current mobility (24 Nov 2026; reviewer item 5)

> **Linux rerun (13 Dec 2026).** The numbers below are from the first run, on macOS; that data is now in `ns3_port/results/macos/`. The paper uses the Linux rerun of the same scripts (`ns3_port/results/`). On Linux: LAQR-E leads QLFR-SR by 3.3–6.0 points at 300 nodes in every mobility model (all significant) and is within 1.4 points (not significant) at 100 nodes; QLAR trails LAQR-E by 20–51 points.

Raw data: `ns3_port/results/ns3_mobility.csv` (720 runs, `run_mobility.sh`). Tables: `ns3_port/results/ns3_summary_mobility.md` (`report_mobility_sparse.py`).

## Question

The paper moves nodes with an independent 3-D random walk. Real sensors drift with currents: neighbours move together, and some regions move fast while others barely move. Does the ranking survive realistic drift, and does QLAR, which predicts neighbour positions from velocity, catch up when motion is predictable?

## Setup

- **Three mobility models:**
  - `rw`: the paper's random walk.
  - `gm`: Gauss-Markov with memory 0.85, the model QLAR's own evaluation uses.
  - `mcm`: the **meandering-current model** of Caruso, Paparella, Vieira, Erol and Gerla (INFOCOM 2008), new option `--mcm=1`.
    - It uses the paper's stream function and constants (A = 1.2, c = 0.12, k = 2π/7.5, ω = 0.4, ε = 0.3).
    - One meander wavelength spans the 500 m area. It is periodic along the jet and reflects at the side walls.
    - `--speed` is the jet's peak speed. Depth drifts in a random walk at 0.1 m/s. Integration is midpoint (RK2) in 1 s steps.
    - Checked on a trace: horizontal speed peaks at the set speed and averages 0.36 of it at 1 m/s. Nodes inside the jet are carried along together; nodes outside it hardly move.
- Each model at 100 and 300 nodes, and at 1 and 3 m/s.
- 5 sources, ALOHA, Rician K = 9, 50 rounds of 20 s, seeds 0–9.
- Six protocols: QLFR, QLFR+R, QLFR-SR, QLAR (frozen settings), LAQR-E, and LAQR-E with retry suppression.
- Paired by seed, 95% CI.
- The option is off by default; all 13 regression configurations are unchanged.

## Delivery

| Mobility, nodes, speed | QLFR | QLFR-SR | QLAR | LAQR-E | LAQR-E + supp. |
|---|---|---|---|---|---|
| random walk, 300, 1 m/s | 0.837 | 0.899 | 0.749 | 0.959 | 0.960 |
| random walk, 300, 3 m/s | 0.832 | 0.898 | 0.493 | 0.932 | 0.937 |
| Gauss-Markov, 300, 1 m/s | 0.834 | 0.898 | 0.727 | 0.961 | 0.960 |
| Gauss-Markov, 300, 3 m/s | 0.829 | 0.898 | 0.604 | 0.940 | 0.945 |
| **current, 300, 1 m/s** | 0.830 | 0.898 | 0.722 | **0.949** | **0.957** |
| **current, 300, 3 m/s** | 0.835 | 0.894 | 0.689 | **0.952** | **0.954** |
| random walk, 100, 3 m/s | 0.536 | 0.796 | 0.308 | 0.793 | 0.795 |
| Gauss-Markov, 100, 3 m/s | 0.530 | 0.811 | 0.341 | 0.800 | 0.807 |
| **current, 100, 1 m/s** | 0.524 | 0.830 | 0.482 | 0.815 | 0.841 |
| **current, 100, 3 m/s** | 0.524 | 0.816 | 0.416 | 0.808 | 0.828 |

All 12 configurations are in the summary file.

## LAQR-E against the baselines (paired, points)

| | 300 nodes (6 configurations) | 100 nodes (6 configurations) |
|---|---|---|
| LAQR-E vs QLFR | +10.0 to +12.7, all significant | +25.7 to +29.1, all significant |
| LAQR-E vs QLFR-SR | **+3.4 to +6.3, all significant**, at 1.02–1.08× energy | −1.5 to −0.2, none significant, at 0.95–1.00× energy |
| LAQR-E + supp. vs QLFR-SR | **+3.9 to +6.1, all significant**, at 0.90–0.99× energy | −0.4 to +2.4, none significant, at **0.92–0.96× energy** (all significant) |
| LAQR-E vs QLAR | +21.0 to +43.9, all significant | +33.4 to +48.5, all significant |

## Reading

1. **The ranking does not depend on the mobility model.** Under the meandering current, LAQR-E's lead over QLFR-SR at 300 nodes (+5.0 and +5.8) is the same as under the random walk (+6.0 and +3.4) and Gauss-Markov (+6.3 and +4.2).
2. **Drift that moves neighbours together barely hurts anyone.** Delivery under the current is within 3 points of the random walk for every protocol except QLAR (within 2 at 300 nodes).
3. **QLAR does not catch up, even with predictable motion.** QLAR does best under the current and Gauss-Markov (0.60–0.73 at 300 nodes, against 0.49 under the random walk at 3 m/s), as its position prediction intends. It still trails LAQR-E by 21–49 points, because it estimates links from beacons, which the paper shows are optimistic under fading.
4. **New, honest finding: per-hop lists only pay off in dense networks.**
   - At 100 nodes LAQR-E and QLFR-SR are tied under every mobility model.
   - LAQR-E with suppression then gives the same delivery for 4–8% less energy, and nothing more.
   - At 300 nodes there are enough candidates for per-hop sizing to matter, and it gains 3–6 points. `docs/23_sparse_holes_failures.md` confirms the density effect (+1.5 at 150 nodes, about 0 at 60–100).
5. **First-node lifetime against QLFR** is 0.65–0.76× at 100 nodes, where LAQR-E delivers 26–29 points more and so carries far more traffic. Against QLFR-SR it is 0.88–1.10×.

## For the paper

- One table (three mobility models at 300 nodes) and one sentence for 100 nodes.
- State the density dependence openly: the per-hop list gain needs enough neighbours. At low density, LAQR-E's estimator and retry match the strongest baseline, and suppression saves energy.
