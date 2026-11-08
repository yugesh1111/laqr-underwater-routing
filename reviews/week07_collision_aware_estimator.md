# Week 7: Why LAQR v1 fails under collisions, and the collision-aware estimator

## Goal

Diagnose the delivery gap from week 6 and close it without adding control packets.

## Diagnosis (development seeds 101–103)

| Variant | PDR (spread out / simultaneous) | Mean list length |
|---|---|---|
| QLFR | 0.822 / 0.733 | 5.4 |
| LAQR v1 | 0.580 / 0.249 | 1.9 |
| **LAQR v1 with lists forced to 8** | **0.844 / 0.771** | 5.5 |

LAQR's neighbour ranking is fine: with long lists it matches QLFR. **The entire gap is list sizing.** LAQR v1 estimates link quality from beacons. Beacons are spread over 6 s and almost never collide, so p̂ ≈ 0.9 and two candidates look sufficient. Data packets, though, meet collisions that the beacons never see.

## The fix: LAQR-CA, a collision-aware estimator

Holding-time forwarding has a useful structure. Candidate n forwards only if it received the packet and did not first overhear a higher-ranked candidate forwarding. So when the sender first hears rank m forwarding:

- **ranks 0 … m−1 missed the packet**: had any of them received it, it would have forwarded earlier. Failure samples.
- **rank m received it.** Success sample.
- **ranks after m were suppressed**, so their outcome is unknown and no sample is taken (censored).
- **no forward heard:** every listed candidate is a failure sample.

These data-time samples drive the list size, at **zero extra packets**. An optional variant re-broadcasts once when no forward is heard (R). The same retransmission was also given to QLFR, so the comparison is fair.

Configurations were frozen on development seeds:
- LAQR-CA uses ρ = 0.9999;
- LAQR-CA+R uses ρ = 0.95 with 1 retry.

## Results: evaluation seeds 0–9, 100–500 nodes, 600 runs per MAC ([`docs/08_collision_aware_estimator.md`](../docs/08_collision_aware_estimator.md))

| Comparison | ALOHA (spread / simultaneous) | UanMacCw (spread / simultaneous) |
|---|---|---|
| LAQR-CA vs LAQR v1 | **+0.221 / +0.454** | **+0.231 / +0.438** |
| LAQR-CA vs QLFR | −0.007 / +0.000 (equal) | −0.001 / +0.000 (equal) |
| LAQR-CA+R vs QLFR + R | **+0.025** / +0.004 | **+0.032 / +0.022** |

**The gap is closed under both MACs.** With retransmission, LAQR-CA beats QLFR, at 4–13% more energy.

## Honest assessment

In this collision-dominated setting, LAQR-CA **matches** QLFR rather than beating it. Week 8 measures why: candidates really receive only about 40% of packets here, so long lists are optimal and both protocols converge on them. The open question for the journal version is whether LAQR-CA saves energy when collisions are lighter. That is the load sweep in week 8.

## Next week

Add a classic baseline (DBR), test mobility and offered load, and measure the estimator against ns-3 ground truth.
