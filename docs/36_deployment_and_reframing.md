# 36. Which nodes are fixed, which move, and what the algorithm really needs (20 Dec 2026)

**Status: all planned runs are finished: 8,920 simulations, 0 failed.** Full tables: [`ns3_summary_v4.md`](../ns3_port/results/ns3_summary_v4.md).

**In short**

- Most nodes of a real network do not travel: buoys and floor sensors are fixed, relays swing on cables, only vehicles move by themselves. The simulator now has these types, including three vehicles at 1, 2 and 3 m/s.
- LAQR-E v4 delivers more than QLFR in 88 of 88 cases (six separate tests), by 17 to 29 points on average per test.
- Nearly all of that comes from the recovery part (retries, delivery notices, sparse beacons, full lists). With 3 or more buoys, QLFR with the same add-ons comes within about 1 point on average.
- The learning pays in two situations: **1 or 2 buoys** (+2.2 to +8.2 points over QLFR with the same add-ons) and **short candidate lists** (+11.6 points on average).

## 1. Which nodes are fixed and which move

**In our earlier results:** the 5 buoys are fixed. Every sensor, sources included, walks at 3 m/s (60 m per 20 s round, in a new random direction). Sources stay on the sea floor. This is the model of the base paper QLFR (random walk, 1–5 m/s, sinks stationary on the surface, 5 sources at the bottom).

**In real deployments** most nodes do not travel:

| Node | Moves? | Speed or range | Source |
|---|---|---|---|
| Surface buoy (sink) | No, moored | – | QLFR 2021; Heidemann et al. 2012 |
| Floor sensor (source) | No, anchored on the seabed | 0 | IR2P 2026 (P12); EEGNBR 2022 (P25) |
| Relay on a cable | Swings around its anchor | 50–150 m radius in a 2 km cube (P11); within a circle (P24); negligible with anchor chains (LQARP 2026, P02) | P02, P11, P24 |
| Relay without a cable | Drifts with the current | 0.3 m/s (P15, P27, P30) | Hydrocast 2010, VAPR 2013, P15 |
| Vehicle (AUV) | Yes, own propulsion | 0.25–2.8 m/s, best at about 1.5 m/s (REMUS); gliders about 0.25 m/s | REMUS and glider pages, section 11 |

Heidemann, Stojanovic and Zorzi name the same groups: static networks (docks, anchored buoys, sea floor), semi-mobile networks hung from buoys, and mobile networks of vehicles, gliders and drifters.

So 3 m/s for **every** sensor is harsher than any real deployment. It is a stress test, not a picture of reality.

## 2. The number three

Sir's remark about at least three nodes is not written down anywhere in this project, so the exact wording still has to be asked. The literature has three meanings, and the simulator now covers the two that concern routing:

| Meaning | What the papers say | In our work |
|---|---|---|
| Three **types** of nodes | Anchored nodes on the seabed, relay nodes at several depths, sink at the surface (IR2P 2026, P12) | Built: floor sensors, relays, buoys |
| Three **moving** nodes with their own velocity | Networks with AUVs among fixed sensors (P10, P14, P17) | Built: `--nMobile=3 --mobileSpeed=1, 2 or 3`, as sources or as relays |
| Three **reference** nodes with a known position | A sensor that knows its depth needs three non-collinear anchor nodes to find its position, four without the depth (Sensors 2020, PMC7435906) | Not needed: LAQR-E uses only the depth from a pressure sensor, never a position |

## 3. What was built (`--deploy=1`)

| Type | Behaviour | Options |
|---|---|---|
| Buoys | Fixed | `--nSinks` |
| Floor sensors (sources) | Fixed | `--sources` |
| Relays on cables | The cable tilts with the square of the local current, so a relay swings sideways and dips. The swing grows with the length of the cable | `--current=0.3`, `--moorTilt=15` |
| Floating relays | Drift with the same current, at constant depth | `--floatShare` |
| Vehicles | Travel at constant speed to random points of the volume | `--nMobile`, `--mobileSpeed`, `--mobileSrc` |

- The current is the meandering current of Caruso et al. (INFOCOM 2008), already used in `docs/22`.
- Positions change every 5 s instead of once per 20 s round.
- **An assumption, not a measurement:** the largest cable angle, 15°. No source gave a number. It leads to swings of up to about 120 m for the longest cables, inside the 50–150 m range of P11. A stronger case (30°, 1 m/s) is tested too.
- With `--deploy=0` the output is byte-identical to the build used for all earlier results.
- Checks: 9 new ones (5 for the node types, 4 for the Q-learning) in `ns3_port/check_mechanisms.sh`; `scripts/check_node_types.py` reads the positions from ns-3's own trace. All 46 checks of the script pass.

## 4. What every part of v3 really does

Found while checking each part, on development seeds 101-110 and on the part-removal runs (seeds 320-329):

1. **Q-learning had no effect in v3.** The depth rule (`--rankTime=250`) had replaced the Q-values. Changing the Q-learning weight from 0 to 5 gives byte-identical output.
2. **With full lists (8 candidates), learning shows no gain in delivery.** "Shallowest first, nothing learned" is level with v3 (-0.10 ± 0.45 points over 5 cases) at 8% less energy (`ns3_ablation_order.csv`).
3. **With short lists it is worth a lot.** The same rule is 10.1 ± 0.4 points worse than v3 over lists of 2 to 6 (0 higher, 7 lower of 8).
4. **Why learned links cost energy with full lists:** there are 17-36% more data transmissions with them. The likely reason is that they prefer shorter, safer hops; hop lengths were not measured.
5. **The gain over QLFR comes from the recovery part:** retries, delivery notices, sparse beacons and full lists.

## 5. LAQR-E v4: one rule instead of three

v4 replaces the depth rule, the dead-end flag and the mixed use of learned links by one Q-learning rule. The value V_i is minus the time, in seconds, that a packet at node i still needs to reach a buoy.

- Expected time through candidate j: `Q_i(j) = -(0.1 s + k / p_ij) + F_j + 0.8 (V_j - F_j)`, with F_j = -depth_j / 250.
- Update once per round: `V_i <- 0.5 V_i + 0.5 max_j Q_i(j)`. A node without a candidate uses -30 s, so dead ends show in the values of their neighbours.
- Candidates are sent in the order of Q. V travels in the V field that QLFR's header already has, so v4 adds no bytes and drops v3's flag.
- p_ij in Q comes from the beacons. The links learned from data choose which candidates enter the list when there are more than it holds.
- The learning rate 0.5 and the discount 0.8 are QLFR's own values. Discounts 0.5 and 1 were also tried on development seeds; the differences were within the error. Learned links inside Q gave 1.4 points more with lists of 3, for 6-10% more energy in every case; that version was not chosen.
- With discount 0, v4's order is exactly v3's depth rule (checked: byte-identical output with the same links).

Development result against v3 (seeds 101-106, 54 paired networks; these seeds were used to choose v4, so they are **not** evidence): full lists +0.79 ± 0.50 points at the same delay and energy; lists of 3 +2.0 ± 2.1 points, +0.14 s. Final tests: seeds 340-369, never used before v4 was frozen. On seeds 330-339 the older versions ran first; v4 was not tuned on them.

## 6. Results of v4

Delivery counts are cases that are significantly higher / lower after Holm correction, 10 seeds per case, every protocol on the same networks. "Same add-ons" = QLFR with the same retries, notices, sparse beacons and full lists.

**Against QLFR as published**

| Test | Cases | Higher / lower | Delivery (points) | Delay (s) | Energy, mean |
|---|---|---|---|---|---|
| Main cases, seeds 350-359 | 16 | **16 / 0** | +19.3 ± 0.5 | +0.17 | 0.79× |
| Realistic deployments, seeds 340-349 | 20 | **20 / 0** | +23.7 ± 2.3 | +0.20 | 0.91× |
| Carrier sensing instead of ALOHA, seeds 330-339 | 16 | **16 / 0** | +17.2 ± 0.6 | -0.04 | 0.75× |
| Fading recorded at 7 sea sites, seeds 330-339 | 21 | **21 / 0** | +21.1 ± 0.7 | +0.29 | 0.84× |
| 1,000 nodes; 1, 3 and 10 buoys, seeds 330-339 | 8 | **8 / 0** | +21.8 ± 2.2 | +0.28 | 0.90× |
| 1 to 3 buoys, seeds 360-369 | 7 | **7 / 0** | +29.3 ± 2.2 | +0.31 | 0.89× |

Energy is lower on average, not in every case: the range is 0.64× to 1.30×, above 1 mostly in sparse networks, where QLFR loses packets early and so spends little. Per delivered packet v4 uses 0.56× to 0.70×, except with 1,000 nodes (0.90× with fading, 1.02× without).

**Against QLFR with the same add-ons**

| Test | Cases | Higher / lower | Delivery (points) | Delay shorter / longer | Delay (s) | Energy, mean |
|---|---|---|---|---|---|---|
| Main cases | 16 | 4 / 0 | +0.7 ± 0.3 | 7 / 0 | -0.12 | 1.02× |
| Realistic deployments | 20 | 0 / 1 | +0.6 ± 0.3 | 8 / 0 | -0.12 | 1.04× |
| Carrier sensing | 16 | 1 / 0 | +0.5 ± 0.3 | 7 / 0 | -0.07 | 1.03× |
| Sea recordings | 21 | 0 / 0 | +0.6 ± 0.3 | 3 / 0 | -0.07 | 1.02× |
| **1 to 3 buoys (new seeds)** | 7 | **7 / 0** | **+5.0 ± 1.4** | 7 / 0 | **-0.62** | 1.03× |
| **Lists of 2, 3, 4 or 6** | 8 | **8 / 0** | **+11.6 ± 1.2** | 1 / 1 | +0.04 | 1.11× |

The single loss: 100 nodes on cables without vehicles, 94.8% against 95.8%.

**Three moving vehicles as sources** (2 fixed floor sensors send too; relays on cables; 0.3 m/s current):

| Nodes | Vehicle speed | v4, vehicles' packets | v4, all packets | QLFR + same add-ons | QLFR |
|---|---|---|---|---|---|
| 300 | 1 m/s | 99.4% | 99.6%, 1.21 s | 99.4%, 1.34 s | 88.4%, 1.47 s |
| 300 | 2 m/s | 99.3% | 99.6%, 1.22 s | 99.1%, 1.37 s | 87.2%, 1.44 s |
| 300 | 3 m/s | 99.3% | 99.6%, 1.21 s | 99.3%, 1.37 s | 88.3%, 1.44 s |
| 100 | 1 m/s | 94.2% | 95.0%, 1.49 s | 93.0%, 1.61 s | 67.3%, 1.06 s |
| 100 | 2 m/s | 93.9% | 94.8%, 1.56 s | 94.9%, 1.66 s | 68.2%, 1.18 s |
| 100 | 3 m/s | 94.6% | 95.3%, 1.58 s | 94.0%, 1.69 s | 66.8%, 1.13 s |

Between 1 and 3 m/s the speed of three vehicles makes no visible difference. The number of nodes does.

**One buoy** (300 nodes, 5 sources, K = 9, seeds 360-369):

| | v4 | No Q-learning (fixed depth rule) | Ordered by QLFR's Q-value | QLFR + same add-ons | QLFR |
|---|---|---|---|---|---|
| Delivery | **93.6%** | 85.6% | 86.8% | 86.9% | 61.0% |
| Delay | **3.74 s** | 4.58 s | 4.56 s | 4.44 s | 3.37 s |

The likely reason: with many buoys, up is nearly always towards a buoy, so depth alone is a good guide. With one buoy a node can be shallow and still far from it sideways, and only a learned remaining time shows that. This test was added **after** one buoy had stood out on seeds 330-339, so it was run on seeds never used before.

**LQ-T2OR + 1 retry:** at 1 and 2 sources v4 delivers +1.0 ± 0.5 points (2 / 0 of 4 cases), 1.3 s sooner, at 0.26× energy. In the realistic deployments: +7.7 ± 1.1 points (19 / 0 of 20), 2.6 s sooner, 0.34× energy. LQ-T2OR has one retry here and none of the other add-ons, so this is not yet a like-for-like comparison.

**With 32 bytes of sensor data in every packet** long lists make the packet longer, but still deliver the most:

| | List of 2 | List of 3 | List of 4 | List of 8 |
|---|---|---|---|---|
| 100 nodes, v4 | 52.7%, 5.2 J | 66.2%, 4.9 J | 75.0%, 4.8 J | **80.1%**, 5.7 J |
| 100 nodes, QLFR + same add-ons | 37.6%, 6.0 J | 59.1%, 4.8 J | 70.6%, 4.7 J | 80.2%, 5.6 J |
| 300 nodes, v4 | 63.7%, 12.1 J | 80.9%, 11.0 J | 88.4%, 11.0 J | **96.2%**, 14.8 J |
| 300 nodes, QLFR + same add-ons | 42.5%, 15.9 J | 66.0%, 12.3 J | 80.5%, 11.4 J | 94.8%, 13.9 J |

(J = energy per delivered packet.) So a short list never wins on delivery. For v4, a list of 4 instead of 8 saves 16% to 26% of the energy per delivered packet and costs 5 to 8 points. With lists of 4, v4 delivers 4 to 8 points more than QLFR with the same add-ons.

## 7. Which parts stay

v4 without one part: 9 cases with 5 buoys (seeds 350-359), and 7 cases with 1 to 3 buoys (seeds 360-369) for the learning parts. Numbers are the change when the part is removed.

| Part | Delivery without it | Other cost without it | Decision |
|---|---|---|---|
| Up to 3 retries | -15.8 points, lower in 9 of 9 | 0.76× energy | Keep: the largest effect |
| Delivery notices from the buoys | -2.2, lower in 7 of 9 | +0.90 s, 1.52× energy | Keep |
| Beacons every 2nd round | -2.1, lower in 4 of 9 | 1.29× energy (but 0.08 s less delay) | Keep |
| Third retry instead of two | -1.5, lower in 2 of 9 | 0.96× energy | Keep |
| Random wait before a retry | -1.4, lower in 3 of 9 | 1.03× energy | Keep |
| Retry on the last hop | -0.9, lower in 2 of 9 | none | Keep |
| Full lists instead of stopping at 95% | -0.7, lower in 1 of 9 | +0.24 s, 0.96× energy | Keep |
| Notices repeat earlier deliveries | -0.5, not significant | +0.16 s, 1.16× energy | Keep, for energy |
| Memory of a packet's progress | +0.1, not significant | +0.10 s, 1.10× energy | Keep, for energy |
| Cancelling needless retries | -0.2, not significant | +0.05 s, 1.04× energy | Small; can go if the text needs to be simpler |
| **Learned remaining time (Q-learning)** | -0.8, not significant; **with 1-3 buoys -6.3, lower in 7 of 7** | +0.13 s; with 1-3 buoys +0.69 s | Keep, claim it for few buoys |
| **Links learned from data** | 0.0 with full lists; **-10.7 with short lists, lower in 6 of 8** | Removing them saves 5% energy with full lists, 10% with 1-3 buoys | Use with short lists only |
| Ageing of learned links | -0.1 with full lists; -2.7 with short lists, lower in 4 of 8 | +0.15 s with short lists | Use with short lists only |
| Discount 0.8 | 0.0; **with 1-3 buoys +1.15, higher in 2 of 7** | 1.03× energy; with 1-3 buoys 1.04× | **Not justified: drop** |

The last three rows show what v4 still gets wrong. A simpler version would use no discount, and links from beacons unless the list is short. It has not been built or tested. It would need new seeds (370 and above), because this table was made with seeds 350-369.

## 8. The reframed claim

1. **Main claim: the recovery method.** Retries with a random wait, delivery notices sent by the buoys, sparse beacons and full lists raise delivery by 17 to 29 points over QLFR. It is not tied to one routing rule: it raises QLFR by almost as much.
2. **Second claim: a learned remaining time where depth is a poor guide.** One Q-learning rule replaces three rules of v3, uses the header field QLFR already has, and gives +5.0 points and -0.62 s over QLFR with the same add-ons with 1 to 3 buoys.
3. **Third claim, narrow: links learned from the data traffic for short lists**, when the header or the modem allows only 2 to 4 candidates.

**What we must not claim:** that learning improves delivery in general. With 5 buoys and full lists, v4 and QLFR with the same add-ons differ by less than 1 point, significantly in only 5 of 73 cases for v4 and 1 against it.

## 9. The answer for Sir

- **"Do the nodes move?"** In the results shown so far: yes, every sensor moved at 3 m/s, as in the base paper; the buoys were fixed. The earlier answer that nothing moves was wrong.
- **Now:** buoys and floor sensors fixed, relays swinging on cables or drifting at 0.3 m/s, and three vehicles at 1, 2 or 3 m/s. v4 delivers 99.6% with 300 nodes and about 95% with 100 nodes.
- **Still to ask:** whether "three volatile nodes" means three moving nodes (built), three node types (built), or three reference nodes for finding positions (not needed, section 2).

## 10. What is not shown

- Simulation only, in one simulator (ns-3). No sea trial and no second simulator for v4.
- The cable angle of 15° is an assumption.
- The current is a model, and vehicles travel to random points instead of following a survey path.
- Failed nodes or buoys, empty areas, rough sea, clock and depth errors, and 20 to 50 sources were not tested with v4.
- LQ-T2OR has not been given the same add-ons.
- The paper draft and the slides still describe earlier versions.

Reproduce: `ns3_port/batch.py --set <name>` with the sets `v4_main`, `v4_light`, `v4_short`, `v4_ablation`, `v4_payload`, `v4_buoys`, `real`, `hard_cw`, `hard_trace`, `hard_scale`; then `ns3_port/report_v4.py`.

## 11. Sources outside the project's paper list

- Heidemann, Stojanovic, Zorzi, "Underwater sensor networks: applications, advances and challenges", Phil. Trans. R. Soc. A, 2012.
- Three or four reference nodes: Sensors 2020, [PMC7435906](https://pmc.ncbi.nlm.nih.gov/articles/PMC7435906/), doi 10.3390/s20154293.
- REMUS vehicles: [Rutgers University Marine Field Station](https://rumfs.marine.rutgers.edu/?p=5233); [Woods Hole, REMUS](https://www2.whoi.edu/site/osl/vehicles/remus-3000).
- Gliders: [Davis et al., "Autonomous buoyancy-driven underwater gliders"](https://pordlabs.ucsd.edu/rdavis/publications/4Gliders.pdf); [Memorial University, gliders](https://www.mun.ca/creait/autonomous-ocean-systems-centre/gliders--small-auvs/).
