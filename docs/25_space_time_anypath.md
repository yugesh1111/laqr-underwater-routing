# Space-time anypath: audibility-gated forwarding with retry release (27 Nov 2026)

Code: `ns3_port/scratch/laqr-sim/laqr-sim.cc` (`--gate`, `--gateRelease`; `MayForward()` and the candidate branch of `Receive()`). All new options are off by default, and the 13 regression configurations are unchanged (13/13 PASS on Linux after the change).

## 1. The finding that started this: anypath is an accidental flood

A new diagnostic counts how many distinct nodes forward each packet (`fwdNodes`, the sum over nodes of the packets each forwarded). Setup: one development run, 300 nodes, 5 sources, 3 m/s, Rician K = 9, seed 101.

| Protocol | Delivery | Distinct forwarders per packet | Retries |
|---|---|---|---|
| QLFR as published | 0.840 | 33.1 | 0 |
| QLFR-SR | 0.896 | 34.2 | 2,116 |
| LAQR-E | 0.960 | 33.2 | 2,305 (59% spurious) |

A shortest path from the sea floor to the surface needs about 5–6 hops, yet every packet is forwarded by about 33 nodes.

The cause is in holding-time anypath itself. A candidate suppresses its forward only if it overhears a better-ranked candidate forwarding first. Candidates sit anywhere within the sender's range, so they are often out of range of each other. A candidate that cannot hear a better-ranked one forwards a duplicate whenever both received. The two copies then travel separate paths and fork again at later hops.

That redundancy is never chosen; it is a side effect of the geometry. It costs transmit energy and listening energy at about 34 neighbours per transmission. It also adds interference, the source of the common-mode floor in Theorem 2.

## 2. The mechanism

1. **Audibility gating (candidate side).** When candidate j receives a data packet at rank r, it checks its own neighbour table for each better-ranked sensor. A better-ranked sensor counts as *hidden* if it is not a fresh entry there, so j could not overhear its forward.
   - Gate 1: j stays silent if any better-ranked sensor is hidden.
   - Gate 2: j stays silent if the top-ranked sensor is hidden.
   - Gate 3: j stays silent if two or more are hidden.
   - Sinks never forward and are ignored.
2. **Retry release.** j remembers which sender's copy it declined. Two later events settle it:
   - **The same sender sends the packet again.** That sender heard no forward, so nobody it could hear forwarded the packet, and j is released and forwards.
   - **Another node is heard forwarding the packet.** The packet has moved on, so j forgets it.
3. **Time diversity instead of forks.** With forks gone, the redundancy has to come from the sender's retries. These are capped at 2–3 and use retry suppression, so a retry is cancelled when a shallower node is overheard with the packet. Theorem 2 explains why this works: a retry breaks the common-mode floor, which no number of extra candidates can.

**Overhead: zero.** j uses only the neighbour table it already keeps. The released forward replaces a duplicate that would have been sent anyway, and the retry is the sender's existing implicit-ACK retransmission. No bytes are added to any packet.

**Applies to any holding-time anypath protocol.** The rule lives entirely at the candidate, so QLFR can use it as well as LAQR. The evaluation gives it to both.

## 3. Development screens (seeds 101–103 only; nothing here was used for the held-out evaluation)

Common setup: Rician K = 9, 300 nodes, 3 m/s, ALOHA, randomised retry timeout. Scenarios: 2, 5 and 10 sources (spread-out traffic), and 5 sources with simultaneous traffic.

### Screen 1: gating with one retry (`results/ns3_gate_dev.csv`)

| Variant (mean of 4 scenarios × 3 seeds) | Delivery | Energy (J) | Forwarders / packet |
|---|---|---|---|
| LAQR-E | 0.905 | 4,274 | 30.8 |
| Gate 1 | 0.289 | 1,903 | 4.3 |
| Gate 2 | 0.659 | 2,731 | 11.2 |
| Gate 3 | 0.692 | 2,650 | 11.3 |

- Gating removes forks, but the forks were carrying the reliability, so delivery collapses.
- On the same run (seed 101, 5 sources), retry release lifted gate 2 from 0.704 to 0.808.
- Most declined copies were later cleared because the packet visibly moved on (2,230 of 3,241 in that run). The remaining loss is end-to-end: without forks, a failure at a later hop is no longer covered.

### Screen 2: gating with release and 2–3 retries, with controls (`results/ns3_st_dev.csv`, `ns3_st_dev_qlfr97.csv`, `ns3_st_dev_qlfr_gate.csv`)

| Variant (mean of 4 scenarios × 3 seeds) | Delivery | Energy (J) | J / delivered packet | Lifetime (s) | Forwarders / packet | Delay (s) |
|---|---|---|---|---|---|---|
| LAQR-E (1 retry) | 0.905 | 4,274 | 19.5 | 44,440 | 30.8 | 3.33 |
| LAQR + 2 retries + suppression, no gating | 0.963 | 4,861 | 20.4 | 39,633 | 35.8 | 3.76 |
| LAQR + 3 retries + suppression, no gating | 0.967 | 5,589 | 22.6 | 35,435 | 39.9 | 4.51 |
| **LAQR + gate 3 + release + 2 retries + suppression** | 0.908 | **3,556** | **16.0** | **55,285** | **18.2** | 4.09 |
| **LAQR + gate 3 + release + 3 retries + suppression** | **0.946** | 4,160 | 17.4 | 47,443 | 21.5 | 4.67 |
| LAQR + gate 2 + release + 3 retries + suppression | 0.943 | 4,260 | 17.8 | 46,035 | 22.1 | 5.12 |
| LAQR + gate 1 + release + 3 retries + suppression | 0.904 | 3,833 | 17.1 | 53,122 | 16.3 | 6.94 |
| QLFR-SR (1 retry) | 0.877 | 4,193 | 19.9 | 44,999 | 32.1 | 3.18 |
| QLFR-SR + 3 retries + suppression | 0.898 | 4,719 | 20.9 | 41,175 | 31.1 | 4.08 |
| QLFR-97-SR (target 0.97, 1 retry) | 0.912 | 4,468 | – | 39,400 | 37.2 | 3.24 |
| QLFR-97 + 3 retries + suppression | 0.955 | 5,559 | – | 32,055 | 43.2 | 4.26 |
| **QLFR-97 + gate 3 + release + 3 retries + suppression** | **0.946** | 4,212 | – | 43,477 | 24.0 | 4.44 |
| QLFR-90 + gate 3 + release + 3 retries + suppression | 0.896 | 3,913 | – | 50,089 | 20.3 | 4.32 |

### What the screens show

1. **Gating halves the forks.** Forwarders per packet fall from 31–43 to 18–24.
2. **More delivery, or the same for much less energy.** Gating combined with retries gives either:
   - the same delivery for 17% less energy and 24% longer lifetime (LAQR, 2 retries, against LAQR-E); or
   - within 1–2 delivery points of the no-gating 3-retry variant for 24–26% less energy and 34–36% longer lifetime (QLFR-97: −0.9 points; LAQR: −2.1 points).
3. **The gain belongs to the mechanism, not to LAQR.** QLFR-97 given the same bundle matches LAQR given it: 0.946 at 4,212 J against 0.946 at 4,160 J. Once both have the bundle, LAQR's per-hop lists add about 1 point at most. The paper must state this plainly. The contribution is a general fix for holding-time anypath routing, including the base paper's protocol.
4. **Extra retries help LAQR more than QLFR without gating**: +5.8 against +2.1 points with 2–3 retries at QLFR's 0.90 target. QLFR adapts its list length towards a 90% delivery target, so it shortens lists as delivery rises; at a 0.97 target the difference disappears.
5. **Cost: delay.** The delay rises by +0.8 to +1.4 s, because a released forward waits for the sender's retry. In a gated hop, the retry replaces a duplicate that would otherwise have gone out about 1 s earlier.

**Frozen for the held-out evaluation:** gate 3, release on, suppression on, 3 retries (main) and 2 retries (energy-first). Every other parameter is unchanged from LAQR-E.

## 4. A negative result kept for the record: the floor-aware list stop (`--floorEta`)

Theorem 2 suggests stopping list growth once the list-removable share (1 − π)Q is small compared with the floor π. Each sender would use an online estimate of π.

On development runs, the online π̂ (the mixture fit from observed "no forward heard" outcomes) sat at about 0.005 with the raw estimator. The estimates are pessimistic enough to hide the floor; this is the same failure the paper reports for any online learner of π. The rule therefore rarely fired. When forced (η = 1–2 at 10 sources), it cut energy by 2–7% but lost 3–4 delivery points. It is not adopted. The option stays in the code, off by default.

## 5. Where gated packets die, and which attempts to gate (`results/ns3_fate_dev.csv`, `results/ns3_ga_dev.csv`)

A packet-fate diagnostic labels every lost packet by its fate, using read-only counters; results are bit-identical with and without it. The labels:

- **Gate-held:** the copy's holder ran out of retries while a gated candidate still held the copy it had declined from that holder.
- **Exhausted:** the holder ran out of retries and no candidate held a declined copy.
- **Held at a cancelled retry:** the holder cancelled a retry while a candidate still held a declined copy.
- **Other:** none of these.

Setup: development seeds 101–103; 5 and 10 sources at 3 m/s and 5 sources at 5 m/s; Rician K = 9.

| Variant | Delivery | Lost / run | Gate-held | Exhausted | Held at a cancelled retry | Other |
|---|---|---|---|---|---|---|
| LAQR + 3 retries + suppression, no gating | 0.954 | 18.6 | 0 | 16.1 | 0 | 2.4 |
| LAQR + gate 3 + release + 3 retries + suppression | 0.931 | 24.7 | 12.2 | 6.7 | 1.6 | 4.2 |
| QLFR-97 + the same | 0.923 | 27.1 | 13.0 | 9.8 | 0.4 | 3.9 |

**Half of gating's losses (49%) are copies that a gated candidate declined and nothing ever released.** Plain exhaustion is rarer with gating, 6.7 against 16.1 lost packets per run: fewer transmissions mean less interference, so retries succeed more often. How the 4,696 declines per run (4 scenarios × 3 seeds) were settled:

- 70.5% were cleared, because the candidate heard the packet move on;
- 13.8% were released by the sender's retry;
- 15.6% never heard anything again.

A copy declined on the sender's *last* attempt can never be released (211 per run). The sender therefore now stamps its attempt number in the high nibble of the type byte, which adds no bytes. With `--gateAttempts=N`, only the first N attempts are gated.

Results on the 4 scenarios × 3 development seeds of screen 2, with 3 retries and suppression:

| Variant | Delivery | Energy (J) | Lifetime (s) | Forwarders / packet | Gate-held lost / run |
|---|---|---|---|---|---|
| Gate all 4 attempts (frozen design) | 0.946 | 4,160 | 47,443 | 21.5 | 8.7 |
| Gate attempts 1–3, last attempt open | 0.948 | 4,325 | 46,104 | 22.8 | 6.4 |
| Gate attempts 1–2 | 0.954 | 4,442 | 44,240 | 24.0 | 4.2 |
| Gate the first attempt only | 0.960 | 4,643 | 43,454 | 26.4 | 2.5 |
| No gating, 2 retries | 0.963 | 4,861 | 39,633 | 35.8 | – |
| No gating, 3 retries | 0.967 | 5,589 | 35,435 | 39.9 | – |

Opening the last attempt alone buys only 0.2 points. Most held copies are stuck because the gated candidate missed the sender's later attempts, not because the last attempt was gated. Opening more attempts moves along one smooth delivery–energy curve that ends at the no-gating variants.

So `--gateAttempts` is a tuning knob along the frontier, not a jump beyond it. It stays in the code, off by default; the frozen design is unchanged.

The published configurations sit well inside that curve:

| Configuration | Delivery | Energy (J) |
|---|---|---|
| LAQR-E | 0.905 | 4,274 |
| Gating, frozen design | 0.946 | 4,160 |
| QLFR-97-SR | 0.912 | 4,468 |
| Gating, attempts 1–2 | 0.954 | 4,442 |

Gating delivers 4 points more than LAQR-E for slightly less energy, and 4 points more than QLFR-97-SR for the same energy.

## 6. Progress memory (results pending)

## 7. Held-out evaluation

`run_eval_st.sh`: 1,920 runs on evaluation seeds 0–9, all 8 scenarios, at K = 9 and without fading. Report: `report_st.py` → `results/ns3_summary_st.md`, `results/ns3_st_frontier.png`. Results are added when the runs finish.
