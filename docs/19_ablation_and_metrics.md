# Ablation of LAQR-E and richer metrics (23 Nov 2026; reviewer items 1 and 8)

> **Linux rerun (13 Dec 2026).** The numbers below are from the first run, on macOS; that data is now in `ns3_port/results/macos/`. The paper uses the Linux rerun of the same scripts (`ns3_port/results/`). On Linux the ablation keeps every conclusion: lists on beacon estimates collapse (0.265), removing the estimator costs 47 points and the retry 31, per-hop lists beat QLFR-SR by 2.9 points (5 of 8 significant) at 0.99× energy, and sparse beacons save about 26% energy. Two differences: the link-survival model is significant in one scenario (−1.0 points, density with simultaneous traffic), and sparse beacons cost 5.4 points at 5 m/s.

Raw data: `ns3_port/results/ns3_ablation_final.csv` (2,240 runs, `run_ablation_final.sh`). Tables: `ns3_port/results/ns3_summary_ablation.md` (`report_ablation.py`).

## Setup

- Rician K = 9, the lowest fading measured at sea.
- Evaluation seeds 0–9; nothing tuned here.
- The 8 final-evaluation scenarios (the five densities averaged per seed), ALOHA.
- 14 variants, all on one platform (macOS), so every comparison is like with like.
- Paired by seed, 95% CI; delivery verdicts are Holm-corrected within each table.
- Every packet (hello or data) refreshes the sender's neighbour entry for every protocol, so "state in data headers" is not a separate switch. What LAQR-E adds is beaconing every second round on top of it.

## Absolute means (8 scenarios pooled)

| Variant | PDR | J / delivered packet | First-node life (s) | Half-node life (s) | Delay p50 / p99 (s) | Jain fairness |
|---|---|---|---|---|---|---|
| QLFR as published | 0.794 | 27.4 | 52,014 | 79,387 | 2.09 / 4.93 | 0.952 |
| + per-hop lists, beacon estimates | 0.262 | 56.1 | 93,656 | 128,060 | 0.92 / 1.53 | 0.977 |
| + rank-attributed estimator | 0.644 | 29.1 | 65,209 | 94,477 | 1.76 / 4.26 | 0.962 |
| + beacons every 2nd round | 0.553 | 23.2 | 95,887 | 144,539 | 1.80 / 4.18 | 0.957 |
| + link-survival model | 0.598 | 21.8 | 91,400 | 139,267 | 1.90 / 4.37 | 0.955 |
| + one retry (fixed timeout) | 0.887 | 21.3 | 53,975 | 90,851 | 2.70 / 6.96 | 0.929 |
| **+ random retry delay (= LAQR-E)** | **0.908** | **21.9** | 50,940 | 87,471 | 2.76 / 7.74 | 0.921 |
| + spurious-retry suppression | 0.916 | 19.9 | 56,477 | 94,941 | 2.70 / 8.19 | 0.927 |
| QLFR-SR (LAQR-E without per-hop lists) | 0.879 | 22.7 | 50,320 | 87,886 | 2.63 / 7.41 | 0.918 |
| QLFR+R | 0.875 | 30.2 | 41,608 | 65,511 | 2.61 / 7.48 | 0.939 |

## What each part buys

| Part | Cumulative (added to the step before) | Leave one out (removed from LAQR-E) |
|---|---|---|
| Per-hop lists from **beacon** estimates | **−53.2 points**, lower in 8/8 | — |
| **Rank-attributed estimator** | **+38.2**, higher in 8/8 | **−46.9**, lower in 8/8 (lists collapse without it) |
| **Per-hop lists** (with the estimator) | — | **−2.9** (lower in 5/8: −1.7 to −6.0) at **0.99×** energy, i.e. per-hop sizing beats QLFR's global list at equal energy |
| Beacons every 2nd round | −9.1 before the retry, at 0.65× energy | **+0.9** (n.s.) at **1.37×** energy and 0.79× first-node lifetime, i.e. with the retry it is free |
| Link-survival model | +4.5 before the retry | −0.7, n.s. in 8/8; 3% energy |
| **One retry** | **+28.9**, higher in 8/8 | **−31.0**, lower in 8/8 |
| Random retry delay | +2.1, higher in 3/8 | — |
| Retry suppression | +0.8 (higher in 1/8), **0.92×** energy in 8/8, 1.10× first-node lifetime | — |

## Reading

1. **The estimator is what makes per-hop sizing possible.** With beacon estimates the lists are far too short and delivery collapses (0.26). The estimator restores it. This answers "the gain might come from the add-ons": take the estimator out of the full protocol and LAQR-E loses 47 points.
2. **Per-hop sizing adds a measurable, equal-energy gain over the strongest baseline.** With the same sparse beacons, retry and random delay, LAQR-E beats QLFR's global list (QLFR-SR) by 2.9 points on average, significant in 5 of 8 scenarios, at 0.99× the energy. At this fading level, the "costs more energy than QLFR-SR" weakness of the no-fading evaluation does not appear.
3. **The retry carries the bulk of the delivery.** This is consistent with the loss floor and partial time diversity in Sec. L.
4. **Sparse beacons are the energy part.** Once the retry is there, beaconing every second round costs no delivery and saves 27% energy.
5. **The survival model can be dropped** for a simpler protocol: it is not significant in any scenario. Keep it as an option, not a claimed contribution.
6. **Per-hop lists without the retry lose to QLFR** (−15 points, 8/8). Under correlated losses a per-hop rule alone cannot beat a long global list; with the retry, it does. That is the paper's story in one row.

## Richer metrics (item 8)

| | QLFR | LAQR-E | LAQR-E + suppression |
|---|---|---|---|
| First-node lifetime vs QLFR | 1 | 0.95× (mean of per-scenario paired ratios) | **1.09×** (pooled means) |
| **Half-node lifetime** vs QLFR | 1 | **1.07×** (pooled means 87,471 vs 79,387 s) | **1.20×** |
| Delay p50 | 2.09 s | 2.76 s | 2.70 s |
| **Delay p99** | 4.93 s | **7.74 s** | 8.19 s |
| Energy fairness (Jain) | 0.952 | 0.921 | 0.927 |

- **The lifetime weakness is confined to the busiest node.** By half-node lifetime LAQR-E lasts longer than QLFR, and with suppression even its first node does.
- **New honest cost: the delay tail.** The retry adds a 1–2.5 s wait, so the slowest 1% of packets take about 3 s longer than under QLFR. The mean understates this.
- Energy use is slightly less even across nodes (Jain 0.92 vs 0.95), because relays near the sinks carry the retries.
