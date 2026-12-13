# Learning curves and reaction to change (23 Nov 2026; reviewer item 3)

> **Linux rerun (13 Dec 2026).** The numbers below are from the first run, on macOS; that data is now in `ns3_port/results/macos/`. The paper uses the Linux rerun of the same scripts (`ns3_port/results/`). On Linux: LAQR-E settles at 0.939 (round 10), LAQR-E+S at 0.959 (round 15); in rounds 0–4 LAQR-E delivers 0.82 against 0.79–0.85 for QLFR-SR and QLFR+R. With an explicit rule (5-round centred mean above both QLFR+R and QLFR-SR in every later round, now in `report_learning.py`), LAQR-E leads for good from round 21 and LAQR-E+S from round 14. The "round 15 (11 with suppression)" stated below could not be reproduced from the stored curves; the same rule gives 14 and 12 on the macOS data.

Raw data: `ns3_port/results/ns3_learning.csv` (360 runs, `run_learning.sh`). Tables: `ns3_port/results/ns3_summary_learning.md`. Seed-averaged curves: `ns3_port/results/ns3_learning_curves.csv` (`report_learning.py`).

## Setup

- 300 nodes, 5 sources, 3 m/s, ALOHA, Rician K = 9, 50 rounds of 20 s.
- Seeds 0–19. Each seed gives 5 packets per round, so every point on a curve averages 100 packets.
- Delivery is logged per round of generation.
- **Events at round 25,** off by default (`--killRound`, `--killFrac`, `--killSink`):
  - 10% of the non-source sensors fail (30 nodes);
  - or one of the 5 surface sinks fails.
- The failed nodes are chosen with a separate random stream, so rounds 0–24 are identical to the run without the event (checked).
- A failed node stops sending and receiving at the protocol layer. Its radio is not switched off, so its receive energy is still counted.

## Cold start

| Protocol | Settled delivery (rounds 15–24) | Round reaching 97% of it | Delivery, rounds 0–4 |
|---|---|---|---|
| QLFR | 0.852 | 4 | 0.678 |
| QLFR+R | 0.893 | 3 | 0.854 |
| QLFR-SR | 0.895 | 3 | 0.814 |
| QLAR | 0.533 | 0 (flat) | 0.366 |
| **LAQR-E** | **0.952** | **11** | 0.776 |
| LAQR-E + suppression | 0.936 | 10 | 0.826 |

- **LAQR-E needs a warm-up.** It overtakes QLFR-SR and QLFR+R for good from round 15 (round 11 with suppression), i.e. after 220–300 s.
- Before that it is level with them, not worse: 0.73–0.84 in rounds 0–4, against 0.68–0.93 for QLFR-SR.
- The cause is the estimator. A link's data-plane estimate is trusted only after 3 samples, and censored lower-ranked candidates are sampled rarely, so the lists settle over 10–15 rounds.
- **This is a cost to report.** Faster warm-up is future work: a beacon-based prior that the data-plane estimate gradually replaces, or occasional reordering to sample censored candidates.

## Reaction to failures (loss = event minus no event, rounds 25–49, paired by seed, 95% CI)

| Protocol | 10% of sensors fail | One sink fails |
|---|---|---|
| QLFR | −0.0 ± 2.0 | +0.4 ± 2.2 |
| QLFR+R | +0.5 ± 1.2 | +0.4 ± 1.1 |
| QLFR-SR | −0.8 ± 1.0 | −0.2 ± 1.0 |
| QLAR | +0.6 ± 2.6 | −1.8 ± 3.8 |
| LAQR-E | +0.0 ± 1.0 | −1.5 ± 1.3 |
| LAQR-E + suppression | +0.0 ± 1.1 | −0.6 ± 1.5 |

- Every protocol is back at its settled level by round 25–27, i.e. within one or two rounds.
- **Honest reading: at 300 nodes these events are too mild to separate the protocols.** Losing 30 relays, or one of five sinks, leaves enough alternative forwarders.
- LAQR-E's −1.5 ± 1.3 after a sink failure is small and only just significant. Neighbour entries for the dead sink must expire (two rounds with sparse beacons) before the lists drop it.
- A real stress test needs sparse networks (100 nodes), larger failures (30–50%), and losing several sinks. That is planned together with reviewer item 6 (holes and low density).
