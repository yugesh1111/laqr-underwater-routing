# 08c. Better list rules, and a technical validation of the ns-3 set-up

This report follows [08b](08b_bias_corrected_estimator.md). The numbers come from:

- `ns3_port/results/ns3_summary_dev_models.md`, built by `report_dev_models.py`;
- `ns3_port/results/ns3_validation.md`, built by `validate_ns3.py`.

## 1. Is the ns-3 simulation technically right? (`validate_ns3.py`: 40/40 checks pass)

A small ns-3 program (`ns3_port/scratch/laqr-validate`) uses the same models and settings as `laqr-sim` and prints what ns-3 computes. `validate_ns3.py` compares every value with an independent calculation written from the textbook formulas:

| Quantity | Reference | Result |
|---|---|---|
| Path loss, 10 m – 5 km | 1.5·10·log₁₀d + d·α(40 kHz), Thorp in dB/km (Stojanovic 2007) | equal within 0.002 dB |
| Propagation delay | d / 1500 m/s | equal |
| Ambient noise, 1–100 kHz | Coates spectrum: turbulence, shipping 0, wind 1 m/s, thermal | equal within 0.001 dB |
| Bytes on the air | 63 payload + 3 MAC header | 66 bytes (26.4 ms) |
| Reception time at 150 m | propagation + airtime = 0.1264 s | equal |
| Energy for 100 packets | n · airtime · P: 5.28 J sending (2 W), 1.32 J receiving (0.5 W) | equal |
| Link delivery against distance | SNR > 10 dB threshold, then BPSK 0.5·erfc(√(Eb/N0)) over 528 bits | equal at all 11 distances; cutoff **159.5 m** (R = 150 m) |

**Protocol timing budget:**

- The holding-time step k = 0.15 s is longer than airtime plus the largest propagation difference between candidates (0.1264 s). A better-ranked forward therefore always starts before a worse-ranked candidate's timer expires; the margin is 23.6 ms.
- The 0.5 s implicit-ACK window covers the 0.253 s worst case.
- The LAQR header (30 + 4L bytes) fits in the 63-byte payload, so every data packet has the same airtime.

**Not modelled:** the ns-3 UAN channel has no small-scale fading or multipath. A link is either above the threshold and nearly error-free, or absent. In `laqr-sim`, losses therefore come from collisions, half-duplex conflicts, mobility and range. Fading is studied in the Python simulator. Both points are stated in the paper.

## 2. Three better list rules, screened on development seeds 101–103

Each rule was compared with QLFR's fixed-length curve of the same seed at equal energy.

| Rule (code option) | Idea | Outcome |
|---|---|---|
| **LAQR-CC** (`--ackMode=5`) | Learn an exponent θ so that P(hop fails) = Π(1 − p̂)^θ, using the sender's own "no forward heard" rate corrected for overhearing. Size lists with it | θ learned ≈ 1.0–1.1, i.e. no correction. Against the rule's own estimates, hops already fail *less* often than predicted (0.15 vs 0.19 at 5 sources). The correlation measured against *true* marginals is offset by the pessimism of censored, rarely sampled lower-ranked candidates |
| **LAQR-MU** (`--lambda`) | Marginal utility, the Lagrangian optimum under independence: add a candidate only while the failure it removes, miss·p̂ⱼ, is worth at least λ. Every hop buys reliability at the same price | 2 sources: −1.6 to +1.1 points (within noise). 5 sources: −0.8 to −5.3 points |
| **LAQR-CO** (`--coord`) | Coordinated sets: skip a candidate that the sender has heard duplicating an earlier-ranked forward (it cannot hear it), learned per pair from overheard forwards | Only 20–25% of later candidates duplicate. With coordination: −3.2 to −0.3 points; without: −2.6 to −0.2 |

None of the three beats the best global list length, so none was promoted to the evaluation seeds. Running them anyway would be fishing for a result.

All three options stay in the code (off by default) so the screening can be reproduced. The regression test still matches the committed results exactly.

## 3. What this means

Four rules have now been tried, each using a different kind of hop-local information:

- marginals (LAQR-CB);
- calibrated hop failure (LAQR-CC);
- equal marginal price (LAQR-MU);
- pairwise coordination (LAQR-CO).

All four land on QLFR's fixed-length curve or below it. That curve appears to be the limit of what hop-local information can reach under collisions.

The value of an extra candidate lies largely downstream, in the path diversity its duplicate copy creates. That copy survives the correlated collisions measured in 08b. A rule that beats the curve will need end-to-end or downstream information, for example from implicit acknowledgements two hops away.

The paper reports this as a measured limit, together with the fact that LAQR-CA is the only rule that reaches the curve at both light and heavy load.
