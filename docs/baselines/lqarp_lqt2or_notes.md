# LQARP and LQ-T2OR: reading notes for the ns-3 baselines

Notes from the full texts that Dr. Sivakumar sent on 2 Dec 2026. The PDFs are in `docs/literature_survey/paper_downloads/pdfs/` (the repository has been public since 9 Dec 2026; see `docs/submission/README.md`, point 7). Equation numbers below refer to each paper.

---

## 1. LQARP (Liu, Zhou, Ji, Qu, Qiao; IEEE IoTJ 13(17), 39561–39576, 2026)

### What it is
- **Single-path (unicast) Q-learning routing**, not anypath. Each hop picks one next hop: the candidate with the highest Q value.
- **Link quality comes from a precomputed physical model, not from traffic.** Before the simulation, Bellhop is run on a measured sound-speed profile for every node pair. A multipath transmission loss is computed and stored in a lookup table. At run time, a node reads its SNR to each neighbour from that table.
- **Simulator.** Aqua-Sim NG on ns-3, with a "BellhopDataLoader" added. The MAC is **ALOHA**.
- Footnote 1 of the paper says ALOHA collisions are "a MAC layer issue and will be considered in future work". So **LQARP's link quality never sees collisions.** This is exactly the gap our collision-aware estimator fills.

### Algorithm
1. **Link model (Eqs. 17–27).**
   - For each Bellhop ray p: amplitude = geometric loss × absorption, where d_p = 1500 m/s × τ_p.
   - The rays are summed coherently with their phases and delays to give H_eq(f).
   - The gain is averaged over the band in 1 Hz bins.
   - TL = 10 log10(Ḡ).
   - SNR = SL + TL − NL + DI (Eq. 32), with Wenz-type noise (Eqs. 4–8) and DI = 0.
2. **Candidate set (Eqs. 28–33).** A neighbour j is a candidate if all three hold:
   - d(i, j) < range;
   - SNR_ij > SNR_threshold;
   - depth_j < depth_i.
3. **Reward (Eq. 34).** R = c_ene(j) · c_del(i, j) · c_nei(j) / c_lin(i, j), where:
   - c_lin = log(1 / P_succ), with P_succ = (1 − p_e)^l. The bit error rate p_e is the M-QAM/PSK erfc formula (Eq. 36); BPSK, M = 2.
   - c_ene = (2/π) arctan((E_j − E_avg) / E_ini). E_avg is the mean energy over the candidates.
   - c_del = (E_j / E_ini) · (depth_i − depth_j).
   - c_nei = exp(number_j), where number_j is the count of j's feasible forwarding neighbours, carried in the header.
4. **Q update (Eq. 16).** Q ← (1−α)Q + α(r + γ V_j), with V_j read from j's header. All Q values start at 0. The next hop is argmax Q, and the node's own V = max Q.
5. **Header.** Position, residual energy, V value and neighbour count. Neighbours overhear these. One initialization broadcast per node at start-up; no other control packets.
6. **Reception.** The packet is received if its SNR ≥ threshold (Eq. 42); otherwise it is dropped.

### Parameters (Table II)

| Parameter | Value |
|---|---|
| Area | 10 × 6 × 6 km |
| Sink | (5000, 3000, 40) m |
| Range | 4 km |
| Data rate | 1000 bit/s |
| Packet size | 400 bits |
| Modulation | BPSK |
| Centre frequency | 24 kHz |
| Shipping factor s | 0.2 |
| Wind w | 2 m/s |
| Learning rate α | 0.9 |
| P_tx / P_rx / P_idle | 10 / 3 / 0.8 W |
| SNR threshold | 8.68 dB |
| Source level | 185 dB |

Scenarios:
- Density sweep: 200 s, 200 J per node, up to 70 nodes.
- Long runs: 400–1600 s, 1000 J, 70 nodes; also 30 nodes; ablation at 50 nodes.

### Reported results
| Setting | LQARP | QLFR |
|---|---|---|
| PDR at 70 nodes | 99.63 % | 95.97 % |
| Energy per bit at 70 nodes | 8.23 % lower than QLFR | — |
| PDR, long run | stays near 90 % | — |

- Over RLOR, LQARP gains about 11 % PDR in long runs.
- Fig. 14 is a fairer test: RLOR and ROEVA are given the same multipath link model. LQARP's PDR advantage then shrinks to 1.06 % over RLOR and 0.03 % over ROEVA. **Most of LQARP's PDR gain comes from the channel model, not from its routing.**

### Gaps and ambiguities we must decide on (record each choice)
1. **c_lin = log(1/P_succ) → 0 as P_succ → 1**, so dividing by it blows up the reward on a perfect link. We need a floor, for example P_succ ≤ 1 − 1e-6. The paper gives none.
2. **c_ene can be negative.** The product then flips the sign of the reward, so a below-average-energy node with a good link gets a large *negative* reward. We implement it as written.
3. **The discount factor γ is not given.** Only α = 0.9 is. We use γ = 0.9 and say so.
4. **"Feasible forwarding neighbour" (number_j) is only loosely defined:** a neighbour that is shallower, alive and has SNR above threshold. We use exactly that.
5. **Retransmissions, ACKs, and the void "detour mechanism":** the abstract claims these, but the method section only gives c_nei. We implement no explicit detour. A packet at a node with an empty candidate set is dropped.
6. **Bellhop is out of scope.** We give LQARP the SNR from *our* propagation model (Thorp + Wenz + our calibrated fading mean) as its prior link table. This is fair: it is the same channel every protocol runs on, and LQARP gets the true mean link quality for free. That is an advantage, not a handicap.

---

## 2. LQ-T2OR (Xie, Shen, Wang, Sun, Yan, Wang; IEEE TGCN 10, 3527–3540, 2026)

### What it is
- **Opportunistic routing** with a holding-time competition and a short "forwarding intent beacon" (FIB). This is the same family as QLFR.
- **Two learners:**
  - **Fast:** a naive-Bayes "LNB-2" estimator of whether candidate j can forward onward without hitting a void.
  - **Slow:** Q-learning over a cost-shaped reward.
- **Simulator:** MATLAB, with Thorp attenuation and BPSK. No MAC or collision model is described.
- **The link success probability p_ij comes from the physical model.** The paper says explicitly that LNB-2 does **not** learn p_ij. Its labels are about voids, not losses.

### Algorithm
1. **Void (RVR) nodes (Eq. 3).** deg(i) ≤ 1, or no neighbour closer to the sink than i.
2. **Candidate set (Eq. 12).** j ∈ Γ(i), d(j, S) < d(i, S), E_j ≥ E_min, and j is not a void node.
3. **LNB-2 prior p_novoid_ij (Eqs. 13–22).**
   - Common neighbours N_ij = Γ(i) ∩ Γ(j). These split into PCN (closer to the sink than j) and NCN (the rest).
   - Weight ω_u = min(p_iu, p_uj) / deg(u)^γω.
   - K1 = Σω over PCN; K2 = Σω over NCN; K3 = number of j's downstream neighbours with p_jk > ρ.
   - Each K is binned. Per node and per bin, success and failure counts are kept. θ = (n1 + α_RVR) / (n1 + n0 + 2α_RVR) (KT smoothing), and θ is tracked with step β_t.
   - Λ = logit(π0) + logit(θ1) − logit(θ2) + logit(θ3); p_novoid = σ(Λ).
   - **Label Y_ij:** after i hands the packet to j, i listens for a window T_obs. Y = 1 if j sends a FIB, forwards the DATA or reaches the sink; Y = 0 on timeout or if j reports an empty candidate set.
4. **Reward (Eqs. 23–29).**
   - Success: R_suc = −g − φ(p_novoid) · [α1(C_E + C_B) + α2 C_D + α3 C_T].
   - Failure: R_fail = −g − φ(p_novoid) · [β1 C_E(i) + β2 C_T].
   - C_E(i) = 1 − E_i/E0; C_E(i, j) is the mean of C_E(i) and C_E(j).
   - C_B = (E_i − E_j)/E0.
   - C_D = 1 − (d(i,S) − d(j,S))/R.
   - C_T = (t_prop + t_tx)/t0, with t0 = R/c + t_tx.
   - φ(p) = min(φmax, 1 + η(−ln(p + κ))).
5. **Q update (Eq. 30).** Standard TD with α_t and γ. The slow scale updates only after a forwarding outcome, and T_s = K·T_f.
6. **Holding time (Eqs. 31–37).**
   - At candidate j: V_j = max_k Q(s_j, a_k).
   - π_j = σ(θ(V_j − V̄)); rate μ_j = μ0 + μ1 π_j.
   - T_j ~ Exp(μ_j); T_hold = T_min + T_guard + T_j, where T_guard = R/c + t_tx(L_FIB) and T_min = δ·R/c.
   - The first timer to expire sends the FIB, and the others cancel when they hear it.
   - **The timer is random:** a better candidate is only *more likely* to win.

### Parameters (Table I)

| Parameter | Value |
|---|---|
| Region | 1000 × 1000 × 1000 m |
| Nodes | 100–350; 1 source, 1 sink |
| Range R | 300 m |
| E_init | 500 J |
| P_tx / P_rx | 3 / 0.8 W |
| Packet | 1024 bits |
| Beacon | 24 bits |
| Mean inter-arrival | 30 s (Poisson) |
| Channel rate | 5 kbit/s |
| Band | 7.5–12.5 kHz |
| π0, γω, α_RVR | 0.5, 1.13, 0.5 |
| φmax, η, κ | 6, 0.5, 1e-6 |
| g, α, γ, ε | 1, 0.1, 0.9, 0.05 (ε-greedy) |
| α1, α2, α3, β1, β2 | 0.33, 0.33, 0.33, 0.5, 0.5 |
| δ, θ, μ0, μ1 | 0.1, 1, 1, 4 |

### Reported results (read off Figs. 7–8)
| Nodes | PDR LQ-T2OR | PDR QLFR | Delay LQ-T2OR | Delay QLFR |
|---|---|---|---|---|
| 100 | ≈ 0.83 | ≈ 0.82 | ≈ 5.3 s | ≈ 4.8 s |
| 350 | ≈ 0.99 | ≈ 0.97 | ≈ 4.3 s | ≈ 4.4 s |

- **The PDR gain over QLFR is small (1–2 points).**
- **Delay is worse than QLFR at low and medium density.**
- Energy is similar to QLFR's.

### Gaps and ambiguities we must decide on
1. **Not given:**
   - the bin edges for K1–K3;
   - ρ;
   - T_obs;
   - E_min;
   - V̄ ("historical local benchmark");
   - the β_t schedule and K;
   - the beacon period;
   - how p_ij is computed.

   Our defaults:
   - **p_ij:** from our channel model, the same as LQARP. Wherever the paper uses p_ij, it is the physical link probability.
   - **Bins:** 4 equal-frequency bins per feature, re-estimated from the first 50 samples.
   - **ρ** = 0.5.
   - **T_obs** = 2·T_guard + max holding time.
   - **E_min** = 5 % of E_init.
   - **V̄:** EWMA of V_j (weight 0.1).
   - **β_t** = 0.5 fixed; **K** = 1 (update on every outcome, as Algorithm 1 implies).
2. **The sign of θ in logit(θ2).** K2 is "blocking evidence" and enters with a minus sign, so a bin with a high θ2 (often successful) *lowers* p_novoid. As written this is inconsistent: θ2 is itself P(success | bin). We implement Eq. (20) exactly, and also note the alternative.
3. **Which node's Q table.** The sender updates Q(s_i, a_j*) with the winner j*. Each candidate uses its own V_j for the timer. In a distributed simulation, i learns j* from the overheard FIB.
4. **Failure.** Algorithm 1 ends the route on the first failure, with no retransmission. We do the same, to match.

---

## 3. What this means for our paper

- **Neither protocol learns link quality from data traffic.**
  - LQARP uses an offline Bellhop table.
  - LQ-T2OR uses the physical p_ij and learns only *void risk*.
  - Neither models MAC collisions: LQARP runs on ALOHA with collisions left as future work, and LQ-T2OR runs in MATLAB with no MAC.
  - Our rank-attributed implicit-ACK estimator is therefore still novel against the two newest papers.
- **LQ-T2OR's FIB-overhearing label is the closest idea to ours.** Like ours, it gets feedback from overheard forwards with no dedicated ACK. But it labels *downstream forwarding capability*, not link delivery, and it does not attribute the label to a candidate's rank. Our related-work section must cite it and draw this distinction.
- **LQARP is single-path,** so against it the comparison is anypath vs single-path. It sits next to QLAR in our baseline set.
- **Both papers report only small PDR gains over QLFR** (LQARP's mostly from its channel model, LQ-T2OR's 1–2 points). In our ns-3 set-up with a real MAC, both may do *worse* than QLFR. Each paper attributes its gains to features our set-up does not reward (an oracle channel, no MAC).

## 4. As implemented (`--protocol=lqarp`, `--protocol=lqt2or`)

The other protocols are untouched. On this machine, QLFR, LAQR and QLAR give byte-identical output from the old and new binaries.

Note: `regression_test.sh` fails on this Mac for the old binary too. Its committed numbers came from the Linux machine, so the difference is floating point across platforms.

### Shared: model link quality
The papers use Bellhop (LQARP) and a Thorp/BPSK model (LQ-T2OR). Both baselines here get the **mean link quality of this simulator's own channel**:
- SNR = TxPower − Thorp loss − (N(f_c) + 10 log10 B), exactly as UanPhyGen computes it.
- p = P(SNR ≥ the 10 dB detection threshold) × (1 − BER)^bits, with BER = erfc(√SNR)/2.
- Under `--fadingK` and `--shadowDb`, p is averaged over a fixed sample of 256 gains.

This is oracle knowledge of the true mean, but without interference: neither baseline can see collisions.

### LQARP choices
| Gap in the paper | Our choice |
|---|---|
| Discount factor γ | 0.9 |
| P_succ → 1 | capped at 1 − 1e-12, so c_lin ≥ 1e-12 |
| All rewards tie at 0 at start (every candidate has the same energy, so c_ene = 0) | ties broken by the energy-free part c_del·c_nei/c_lin (about 5–16 % of decisions) |
| A sink in the candidate set | delivered to directly; the literal reward ranks it low because c_nei = e^0 |
| number_j | carried in an optional 4-byte header field; other protocols' packets keep their size |
| Detour mechanism | none; an empty candidate set drops the packet |
| Beacons | one per round, like every other protocol here |

### LQ-T2OR choices
| Gap in the paper | Our choice |
|---|---|
| How candidates are named | not listed in the header. Each receiver checks Eq. (12) itself against the sender's sink distance, carried in the optional field |
| FIB size | header-only, 34 B. The paper's 24-bit beacon cannot carry the packet id |
| Two-hop view (Γ(j), deg(u)) | read directly from neighbour tables; the paper does not say how it is obtained |
| Sinks | send a FIB at once after T_min, so other candidates stand down |
| Suppression | on a FIB for the same hop, or on a copy sent from closer to a sink than the candidate; not on the sender's own retry |
| V̄ (local benchmark) | EWMA (0.1) of the V values heard in data and FIBs |
| Candidate with an empty onward set | does not compete |
| Failure (no FIB within T_obs) | cost R_fail goes to the sender's highest-Q candidate; TD target is the sender's own max Q (Eq. 7) |
| Label Y | 1 if the winner's DATA forward is overheard within T_obs, else 0 |
| T_obs | T_min + 2T_guard + 3/μ0 + 2R/c + data airtime + 0.2 s ≈ 3.7 s |
| LNB-2 bins | 4 equal-frequency bins per feature, from each node's first 50 labelled samples. Before that, p_novoid = 0.5 |
| ρ, β, E_min, K | ρ = 0.5, β = 0.5, E_min = 5 % of E_init, K = 1 |
| ε-greedy | none: in holding-time forwarding the candidates decide, not the sender |

### First smoke test
300 nodes, seed 0:

| Protocol | PDR | Delay (s) | Tx per packet |
|---|---|---|---|
| QLFR | 0.81 | 2.1 | 41 |
| LQ-T2OR | 0.70 | 3.5 | 48 |
| LQARP | 0.36 | 0.86 | 6 |

The full density sweep is `ns3_port/run_eval_2026.sh`, which writes `results/ns3_eval_2026.csv`.

## 5. Original implementation plan

Protocols are selected with `--protocol`; QLAR is already in the simulator as a single-path baseline.

| Baseline | Reuse | New code |
|---|---|---|
| `--protocol=lqarp` | QLAR's unicast next-hop path, hello and position handling, hole drop | SNR table from the channel model; candidate filter (range, SNR, depth); reward Eq. 34; header fields (V, energy, neighbour count) |
| `--protocol=lqt2or` | QLFR's holding-time anypath forwarding and overhearing suppression | FIB control packet (24 bits); exponential timer (Eqs. 34–37); LNB-2 statistics and labels; cost reward (Eqs. 23–29); ε-greedy |

Then:
1. Run each baseline in its own paper's scenario as a sanity check against the published numbers. LQ-T2OR's scenario is easy to rebuild. LQARP's needs Bellhop, so we only check trends.
2. Add both to the main sweeps: density, sources, speed.

---

## Platform note (Dec 2026)

The first comparison, `ns3_port/results/ns3_eval_2026.csv`, used 3 seeds and was produced on another platform. Every protocol's numbers differ from the Linux build, LAQR-E and QLFR included (for example, LAQR-E at 300 nodes, seed 1: 0.956 there, 0.924 on Linux). The Linux build reproduces all 13 regression configurations exactly.

Standard-library random distributions differ between platforms, so results from the two must never be mixed. The held-out evaluation on Linux is `SET=y2026 ns3_port/run_eval_st.sh`, which writes `results/ns3_eval_2026_heldout.csv`: seeds 0–9, all 8 scenarios, at K = 9 and without fading.

