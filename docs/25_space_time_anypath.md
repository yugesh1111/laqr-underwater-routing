# Holding-time anypath is an accidental flood: audibility gating and progress memory (27 Nov 2026)

> **Novelty status (Dec 2026, after Review 0 and [doc 26](26_novelty_verification.md)):** audibility gating and progress memory are adaptations of known duplicate suppression (DBR, HydroCast, VAPR, ORDT, LQ-T2OR). They are components of LAQR-E, not new contributions. The ~33-forwarders measurement is an observation. The paper's claimed novelty is N1 (rank-attributed censored estimator) and N2 (correlated candidate losses in underwater anypath).

Code: `ns3_port/scratch/laqr-sim/laqr-sim.cc`.

- **Options:** `--gate`, `--gateRelease`, `--gateAttempts` and `--progressMemory`.
- **Where:** `HeardAhead()`, `DropAsDuplicate()` and `MayForward()`. The sender's attempt number travels in the high nibble of the packet-type byte.
- **Defaults:** all new options are off by default.
- **Checks:**
  - the 13 regression configurations reproduce exactly (13/13 PASS on Linux);
  - `check_mechanisms.sh` passes 18/18;
  - completed held-out and development rows reproduce bit-for-bit with the final binary.
- **Reports:** `python3 report_st.py [st|pm]`.
- **Paper:** table from `tex_space_time.py`, figure from `fig_space_time.py`.

## 1. The finding that started this: anypath is an accidental flood

A new diagnostic counts how many distinct nodes forward each packet (`fwdNodes`, the sum over nodes of the packets each forwarded). Setup: one development run, 300 nodes, 5 sources, 3 m/s, Rician K = 9, seed 101.

| Protocol | Delivery | Distinct forwarders per packet | Retries |
|---|---|---|---|
| QLFR as published | 0.840 | 33.1 | 0 |
| QLFR-SR | 0.896 | 34.2 | 2,116 |
| LAQR-E | 0.960 | 33.2 | 2,305 (59% spurious) |

A shortest path from the sea floor to the surface needs about 5–6 hops, yet every packet is forwarded by about 33 nodes.

**How often a candidate cannot hear a better-ranked one.** A read-only counter (`hiddenShare`) checks, at every candidate reception, each better-ranked sensor in the list. It counts the sensor as hidden if it is not fresh in the candidate's neighbour table. Same run:

| Protocol | Better-ranked sensors hidden from the candidate |
|---|---|
| LAQR-E | 39% |
| QLFR-SR | 38% |
| QLFR as published | 52% |

Geometry predicts the 38–39% of LAQR-E and QLFR-SR. Under a hard-range model, two points drawn uniformly in a sphere of radius R are more than R apart with probability exactly 17/32. For candidates in the upper half-sphere (shallower than the sender), a Monte Carlo of 2 × 10⁶ pairs gives 0.38. If each candidate must also gain at least R/4 or R/2 in depth, it gives 0.29 or 0.16.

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

## 6. Progress memory: drop copies of packets that are already ahead (`--progressMemory`, `results/ns3_pm_dev.csv`)

**A second source of duplicates.** Every node already records the depth of the sender of each copy it hears; the header carries it. A candidate is often handed a copy of a packet it has *already* heard from a node shallower than that copy's sender. This happens 4,000–4,900 times per run, i.e. 16–20 times per packet: `candBehind`, same run as section 1. There are two causes:
- the sender missed the forward that carried the packet on, and retries;
- the copy is a lagging fork.

**Rule.** With progress memory, a candidate ignores such a copy, because the packet is already ahead of its sender.
- **Overhead:** none. The depth is already in the header.
- **Where it applies:** at the candidate, so it works for any holding-time anypath protocol.
- **It never discards the packet's most advanced copy.** It drops a copy only after hearing another copy sent from a node shallower than that copy's sender.

Matched comparison: development seeds 101–103, the 4 scenarios of screen 2, K = 9, 12 runs per row. Each row compares a variant with and without progress memory.

| Variant | Delivery (points) | Energy | First-node lifetime | Delay | Forwarders / packet |
|---|---|---|---|---|---|
| LAQR + 3 retries + suppression | −0.1 | −6.4% | +12.5% | −0.21 s | 39.9 → 29.7 |
| QLFR-97 + 3 retries + suppression | −0.1 | −11.2% | +25.8% | −0.22 s | 43.2 → 29.1 |
| LAQR + 2 retries + suppression | −0.7 | −12.0% | +25.3% | −0.23 s | 35.8 → 24.7 |
| LAQR-E (1 retry) | −2.2 | −19.4% | +38.6% | −0.31 s | 30.8 → 19.2 |
| LAQR + gate 3 + release + 3 retries | −0.5 | −1.2% | +9.1% | +0.35 s | 21.5 → 17.6 |
| QLFR-97 + gate 3 + release + 3 retries | −0.7 | −3.2% | +13.4% | +0.17 s | 24.0 → 18.8 |

What the screen shows:

1. **With 3 retries, progress memory costs nothing measurable.** Energy falls 6–11%, lifetime rises 13–26% and delay falls 0.2 s, at the same delivery, in both families.
2. **The cost rises as retries fall.** With fewer retries, the dropped duplicates were carrying part of the reliability: −0.7 points with 2 retries, −2.2 with 1.
3. **Lifetime gains exceed energy savings.** The relays near the sinks hear most of the duplicates, so they gain most.
4. **It largely overlaps with gating.** On top of gating it adds 1–3% energy saving.
5. **It is a better rule than gating at high delivery.** It drops a copy only when the packet has demonstrably moved on, so it never strands a declined copy, which was half of gating's losses (section 5). The development frontier:

| Variant | Delivery | Energy (J) |
|---|---|---|
| LAQR + 2 retries + memory | 0.956 | 4,300 |
| Gating, attempts 1–2 | 0.954 | 4,442 |
| LAQR + 3 retries + memory | 0.966 | 5,193 |
| No gating, 3 retries, no memory | 0.967 | 5,589 |

**Frozen for the held-out evaluation** (`SET=pm ./run_eval_st.sh`):
- `laqr_pm3` and `q97_pm3`: 3 retries + suppression + memory. Their no-memory controls, `laqr_r3s` and `q97_r3s`, are already in the space-time evaluation.
- `laqr_pm2`: 2 retries, the balanced operating point.

Both are compared with LAQR-E, QLFR-97-SR, QLFR as published and QLAR.

## 7. Held-out evaluation of gating (`results/ns3_eval_st.csv`, 1,920 runs; full tables `results/ns3_summary_st.md`)

**Setup.**
- `run_eval_st.sh`: evaluation seeds 0–9, all 8 scenarios, at the measured fading level (Rician K = 9) and without fading.
- Design frozen on the development seeds before any of these runs.
- Both families get the same mechanisms.
- The earlier rows for LAQR-E, QLFR-SR, QLFR and QLAR are reused unchanged (same seeds, same scenarios).

**Pooled, K = 9:**

| Protocol | Delivery | Energy (J) | J / delivered packet | First-node lifetime (s) | Forwarders / packet | Delay (s) |
|---|---|---|---|---|---|---|
| QLFR as published | 0.768 | 4,227 | 24.7 | 52,679 | – | 2.31 |
| QLFR-SR (1 retry) | 0.877 | 4,144 | 21.1 | 46,505 | – | 3.09 |
| QLFR-97-SR (1 retry) | 0.909 | 4,476 | 22.0 | 42,445 | 36.8 | 3.18 |
| QLAR (2025) | 0.472 | 4,376 | 42.7 | 44,693 | – | 4.75 |
| LAQR-E (1 retry) | 0.899 | 4,174 | 20.6 | 47,078 | – | 3.23 |
| QLFR-97 + 3 retries, no gating | 0.951 | 5,119 | 23.6 | 36,061 | 39.5 | 3.75 |
| LAQR + 3 retries, no gating | 0.967 | 5,227 | 23.3 | 37,086 | 38.3 | 3.90 |
| QLFR-97 + gating + 3 retries | 0.943 | 4,022 | 18.9 | 45,231 | 23.6 | 4.20 |
| **LAQR + gating + 2 retries** | 0.900 | **3,357** | **16.7** | **58,042** | **17.2** | 3.92 |
| **LAQR + gating + 3 retries** | **0.941** | 3,866 | 18.1 | 49,708 | 20.6 | 4.35 |

**Pooled, no fading:**

| Protocol | Delivery | Energy (J) | J / delivered packet | First-node lifetime (s) | Forwarders / packet | Delay (s) |
|---|---|---|---|---|---|---|
| QLFR as published | 0.783 | 4,309 | 24.2 | 51,370 | – | 2.01 |
| QLFR-SR (1 retry) | 0.876 | 4,212 | 21.2 | 45,977 | – | 2.72 |
| QLFR-97-SR (1 retry) | 0.917 | 4,838 | 23.2 | 39,924 | 45.7 | 2.92 |
| QLAR (2025) | 0.507 | 3,974 | 36.9 | 48,979 | – | 3.99 |
| LAQR-E (1 retry) | 0.912 | 4,540 | 21.3 | 45,318 | – | 2.88 |
| QLFR-97 + 3 retries, no gating | 0.946 | 5,484 | 25.2 | 33,870 | 48.8 | 3.52 |
| LAQR + 3 retries, no gating | 0.960 | 5,591 | 24.4 | 37,212 | 46.5 | 3.59 |
| QLFR-97 + gating + 3 retries | 0.943 | 4,024 | 18.5 | 45,514 | 27.4 | 2.94 |
| **LAQR + gating + 2 retries** | 0.936 | **3,474** | **16.2** | **56,652** | **21.2** | 2.72 |
| **LAQR + gating + 3 retries** | **0.946** | 3,802 | 17.3 | 51,772 | 23.3 | 2.94 |

**Paired results.** Per seed, 8 scenarios; delivery verdicts are Holm-corrected within each comparison. Each cell gives K = 9 / no fading. Delivery and energy figures are means over the 8 scenarios.

| LAQR + gating + 3 retries against | Delivery (points) | Energy | First-node lifetime | Better on both | Same delivery, less energy | Lower delivery |
|---|---|---|---|---|---|---|
| QLFR-SR | +6.4 / +7.0 (+3.0 to +9.5; higher in 8 / 7 scenarios) | 0.93× / 0.90× | 1.07× / 1.12× | 6 / 5 | 0 / 1 | 0 / 0 |
| LAQR-E | +3.5 / +2.8 | 0.92× / 0.85× | 1.06× / 1.16× | 5 / 5 | 2 / 2 | 0 / 0 |
| QLFR-97-SR | +2.8 / +2.6 | 0.86× / 0.78× | 1.19× / 1.32× | 4 / 5 | 3 / 2 | 0 / 0 |
| QLFR as published | +14.4 / +13.6 | 0.88× / 0.86× | 1.02× / 1.07× | 7 / 6 | 0 / 1 | 0 / 0 |
| QLAR | +43.6 / +41.1 | 0.83× / 0.89× | 1.18× / 1.14× | 7 / 5 | 0 / 0 | 0 / 0 |
| QLFR-97 + gating + 3 retries (same bundle) | −0.1 / +0.4 | 0.96× / 0.94× | 1.10× / 1.14× | 0 / 1 | 6 / 5 | 0 / 0 |
| LAQR + 3 retries, no gating | −2.5 / −1.2 | 0.76× / 0.72× | 1.36× / 1.44× | 0 / 1 | 2 / 0 | 5 / 7 |
| *QLFR-97 gating vs QLFR-97 3 retries, no gating* | −0.6 / 0.0 | 0.80× / 0.74× | 1.25× / 1.34× | 0 / 1 | 4 / 4 | 2 / 2 |

The rest of each row is scenarios where delivery is higher but more energy is spent, delivery is higher at less energy per delivered packet, or no difference is significant. The more-energy cases are all at 10 sources. There, gating with 3 retries delivers about 9 points more than LAQR-E or the QLFR variants for about 1.1× the energy, and 28–30 points more than QLFR as published for 1.3–1.4×.

**What the held-out evaluation confirms.**

1. **Against the protocols as published and tuned, gating improves both axes.**
   - It delivers more than QLFR-SR in every scenario: significantly in 8 of 8 at K = 9 and 7 of 8 without fading.
   - It uses 7–10% less energy, and is better on both in 5–6 scenarios.
   - Against LAQR-E and QLFR-97-SR it is better on both, or equal in delivery for less energy, in 7 of 8 scenarios.
2. **Within a family, gating is a frontier move, not a free gain.** With the same 3 retries, it cuts energy to 0.72–0.80× and lengthens first-node lifetime 1.25–1.44×. In exchange, delivery falls 0–2.5 points; LAQR is significantly lower in 5 (K = 9) and 7 (no fading) of 8 scenarios.
3. **The gain belongs to the rule, not to LAQR.** Given the same bundle, LAQR and QLFR-97 deliver the same: within 0.5 points pooled, and significantly different in only 1–2 scenarios, where LAQR is higher. LAQR uses 4–6% less energy and lasts 10–14% longer.
4. **Delay.** At K = 9, gating with 3 retries adds 1.1 s against LAQR-E (4.35 s against 3.23 s) and 0.45 s against 3 retries without gating. Without fading the delay is unchanged against LAQR-E (2.94 s against 2.88 s) and 0.65 s *lower* than 3 retries without gating, because fewer forks mean less contention.

## 8. Held-out evaluation of progress memory (`results/ns3_eval_pm.csv`, 960 runs; full tables `results/ns3_summary_pm.md`)

**Setup.** `SET=pm ./run_eval_st.sh` ran `laqr_pm3`, `q97_pm3` and `laqr_pm2` on the same seeds 0–9, the same 8 scenarios, and both seed sets (K = 9 and no fading). The design was frozen on the development seeds (section 6) before any of these runs.

**Pooled (K = 9 / no fading):**

| Protocol | Delivery | Energy (J) | J / delivered packet | First-node lifetime (s) | Forwarders / packet | Delay (s) |
|---|---|---|---|---|---|---|
| LAQR-E (1 retry) | 0.899 / 0.912 | 4,174 / 4,540 | 20.6 / 21.3 | 47,078 / 45,318 | – | 3.23 / 2.88 |
| QLFR-SR (1 retry) | 0.877 / 0.876 | 4,144 / 4,212 | 21.1 / 21.2 | 46,505 / 45,977 | – | 3.09 / 2.72 |
| QLFR-97-SR (1 retry) | 0.909 / 0.917 | 4,476 / 4,838 | 22.0 / 23.2 | 42,445 / 39,924 | 36.8 / 45.7 | 3.18 / 2.92 |
| **LAQR + 2 retries + memory** | **0.945 / 0.952** | **4,029 / 4,354** | **18.7 / 19.5** | **51,834 / 49,657** | 23.4 / 29.1 | **3.33 / 2.83** |
| LAQR + 3 retries + memory | 0.963 / 0.957 | 4,846 / 5,237 | 21.8 / 23.0 | 42,178 / 41,131 | 28.0 / 34.8 | 3.78 / 3.36 |
| LAQR + 3 retries, no filter | 0.967 / 0.960 | 5,227 / 5,591 | 23.3 / 24.4 | 37,086 / 37,212 | 38.3 / 46.5 | 3.90 / 3.59 |
| QLFR-97 + 3 retries + memory | 0.951 / 0.942 | 4,684 / 4,976 | 21.5 / 22.8 | 42,619 / 41,134 | 28.1 / 34.2 | 3.57 / 3.20 |
| QLFR-97 + 3 retries, no filter | 0.951 / 0.946 | 5,119 / 5,484 | 23.6 / 25.2 | 36,061 / 33,870 | 39.5 / 48.8 | 3.75 / 3.52 |
| LAQR + gating + 3 retries | 0.941 / 0.946 | 3,866 / 3,802 | 18.1 / 17.3 | 49,708 / 51,772 | 20.6 / 23.3 | 4.35 / 2.94 |

**Paired results** (per seed, 8 scenarios; delivery verdicts Holm-corrected; K = 9 / no fading):

| Comparison | Delivery (points, mean) | Energy | First-node lifetime | Verdicts |
|---|---|---|---|---|
| LAQR, memory vs none (3 retries) | −0.1 / −0.2 | 0.94× / 0.96× | 1.13× / 1.11× | lower delivery in 1 / 1 scenario (≤ 0.9 points); otherwise level, mostly with less energy |
| QLFR-97, memory vs none (3 retries) | +0.1 / −0.1 | 0.92× / 0.91× | 1.17× / 1.21× | lower delivery in 0 / 2 (≤ 0.9 points); 7 / 3 level with less energy |
| LAQR + 2 retries + memory vs LAQR-E | +4.4 / +3.9 | 0.97× / 0.97× | 1.10× / 1.09× | **better on both in 5 / 6**; lower delivery in none |
| LAQR + 2 retries + memory vs QLFR-SR | +7.3 / +8.1 (+5.8 to +9.7) | 0.98× / 1.03× | 1.11× / 1.06× | higher delivery in every scenario; better on both in 6 / 3 |
| LAQR + 2 retries + memory vs QLFR-97-SR | +3.7 / +3.7 | 0.90× / 0.89× | 1.23× / 1.24× | better on both in 5 / 5; lower delivery in none |
| LAQR + 2 retries + memory vs LAQR + gating + 3 retries | +0.9 / +1.1 (n.s.) | 1.05× / 1.15× | 1.04× / 0.95× | no significant delivery difference; gating 5–13% cheaper, 1.0 s / 0.1 s slower |
| LAQR + 3 retries + memory vs QLFR-97 + 3 retries + memory | +1.5 / +1.5 | 1.03× / 1.03× | 0.98× / 0.99× | same rule in both families: LAQR keeps a small edge |

**What the held-out evaluation confirms.**

1. **Progress memory is close to a free gain for any retrying protocol.** With 3 retries it leaves average delivery unchanged (−0.2 to +0.1 points). It cuts energy by 4–9% and lengthens first-node lifetime by 11–21%, in both families and both channels. The few significant losses are at most 0.9 points.
2. **The best overall configuration is LAQR-E with progress memory and a second retry.** Against LAQR-E it delivers 4.0–4.6 points more, pooled, and it does so on every axis at once:
   - energy: 3.5–4% less (9% less per delivered packet);
   - first-node lifetime: 10% longer;
   - delay: no extra (3.33 s against 3.23 s; 2.83 s against 2.88 s).

   It delivers less in no scenario. Against QLFR-SR it delivers 5.8–9.7 points more in every scenario at similar energy.
3. **Gating and memory are alternatives, not a stack.** They reach the same delivery; gating spends 5–13% less energy and memory has up to 1 s less delay under fading. On development seeds, stacking them gave little (section 6).
4. **The rules are not LAQR-specific.** QLFR-97 gains as much from memory as LAQR does; LAQR keeps a 1.5-point edge with the same rule.
