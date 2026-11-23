# Overhead and complexity (23 Nov 2026)

Measured numbers come from the paper's final evaluation (`ns3_port/results/ns3_eval_v2.csv` and, for QLFR as published, `ns3_eval_er.csv`): evaluation seeds 0–9, no fading, all 16 scenario rows, 160 runs per protocol, Linux. Packet sizes and per-node state come from the code (`ns3_port/scratch/laqr-sim/laqr-sim.cc`).

## 1. Control traffic and transmissions (measured)

| Protocol | Beacons per node per round | Beacon size | Control bytes per node per round | Transmissions per delivered packet | Mean end-to-end delay |
|---|---|---|---|---|---|
| QLFR as published | 1.02 | 30 B | 30.6 | 34.2 | — |
| QLFR+R | 1.02 | 30 B | 30.6 | 45.3 | 2.55 s |
| QLFR-SR | 0.51 | 30 B | 15.3 | 43.5 | 2.72 s |
| **LAQR-E** | **0.51** | 30 B | **15.3** | 46.4 | 2.88 s |
| QLAR | 0.90 | 54 B (position + velocity) | 48.5 | 19.3 | 3.99 s |

- Beacons are counted for sensors and sinks together, which is why "every round" reads as 1.02.
- QLAR's low transmission count reflects its single next hop. It is not an efficiency gain: QLAR delivers 15–49 points less.
- **The estimator adds no packets and no header bytes.** Its records come from forwards that are overheard anyway, and LAQR-CB's correction reads the transmission counter every header already carries. All protocols use the same 30-byte header: type, source, packet id, sender, counter, V, depth and energy, plus 4 bytes per listed candidate inside the 63-byte data packet.
- The only extra transmission LAQR-E adds is the single retry. Retry suppression cancels about 37% of retries (Sec. L of the paper).

## 2. State per node (from the code, sized for a real modem)

Fields are counted at the sizes a firmware implementation would use (2-byte node ids, 4-byte floats), not the simulator's doubles. *d* is the number of shallower neighbours: about 17 at 300 nodes, from the volume (500 m)³ and range 150 m.

| Protocol | Per neighbour | Per node | Per packet in flight |
|---|---|---|---|
| QLFR | id, Q, V, depth, energy, last-heard round: **20 B** | current list length L | — |
| QLFR+R / QLFR-SR | 20 B | L | list copy (≤ 8 ids, 16 B) + 1 timer |
| **LAQR-E** | QLFR's 20 B + estimate p̂ (4 B) + sample count (1 B): **25 B** | survival table g(age), 16 × 4 B; observed/predicted rates, 8 B | list copy (16 B) + 1 timer |
| LAQR-CB (variant) | + overheard / sent counters and last beacon counter: **37 B** | as LAQR-E | as LAQR-E |
| QLAR | id, Q, energy, position, velocity, time: **≈ 40 B** | hello timer | retry state |

At *d* ≈ 17, LAQR-E needs about 425 B of neighbour state, against 340 B for QLFR and 680 B for QLAR. That is well within the few kilobytes of RAM in acoustic modem controllers.

## 3. Computation per packet

| Step | QLFR | LAQR-E | QLAR |
|---|---|---|---|
| Q-update | O(*d*) per round | O(*d*) per round (same as QLFR) | O(*d*) per decision |
| Build the list | sort by Q: O(*d* log *d*), take L | sort by Q: O(*d* log *d*), then a running product over at most 8 candidates: O(L) | arg max Q: O(*d*), plus position prediction and link-expiry time per neighbour: O(*d*) |
| After sending | — | one timer; when it fires, at most L estimate updates: O(L) | one timer |
| Retry suppression (optional) | — | one set lookup: O(log k) | — |

LAQR-E's extra work over QLFR is O(L) ≤ 8 multiplications per packet and ≤ 8 averaging updates per timer. That is negligible next to an acoustic packet's 25 ms of airtime.

## 4. Not yet measured

- **Time to converge** after a cold start or a topology change: this needs round-by-round learning curves (reviewer item 3).
- **LQ-T2OR and LQARP:** their overhead can only be filled in once they are implemented from their full texts.
