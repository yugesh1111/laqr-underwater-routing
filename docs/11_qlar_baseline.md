# QLAR (JMSE 2025) as a recent baseline in our ns-3

Paper: X. Li, Y. Wu, M. Zhu, J. Ren, "A Q-Learning-Based Link-Aware Routing Protocol for Underwater Wireless Sensor Networks", *J. Mar. Sci. Eng.* 13(12), 2374, Dec 2025, doi:10.3390/jmse13122374. Its own ns-3 evaluation compares it against QLFR.

## What is implemented (`--protocol=qlar`), from the paper

| Paper element | Our implementation |
|---|---|
| Energy metric `F1 = E_res/E_init` (Eq. 3) | Residual energy from the neighbour's last packet; a sink counts as 1. |
| Distance metric `F2 = D(i,sink) − D(j,sink)` (Eq. 4) | Euclidean distance to the nearest surface sink, using j's predicted position. |
| Link metric `F3 = LET` (Eq. 6) | Closed-form time until the predicted distance exceeds R, assuming constant relative velocity. |
| Normalisation, entropy weights, reward (Eqs. 7–12) | As written, with α^k = 1/3 and δ = 1e−6. R_max applies when the next hop is a sink; R_min when the next hop advertises no neighbours. |
| Q update (Eq. 2), α = 0.9, γ = 0.3 | At forwarding time, for every valid neighbour (Alg. 2, lines 7–12); argmax Q is the next hop. |
| Initial Q = −⌈D(j,sink)/R⌉ (Eq. 13) | On the first hello from j. |
| Hello carries position and velocity; T_H = τ·min LET, τ = 0.3 (Eq. 14) | Self-rescheduling hello timer per node. The hello is 24 bytes longer (6 floats). |
| Neighbours with LET ≤ 0 are removed (Alg. 1, lines 25–26) | At every routing decision and every hello. |
| EKF mobility prediction (Eqs. 15–27) | Linear extrapolation from the last hello's exact position and velocity. An EKF fed exact observations reduces to this, so it is at least as accurate as QLAR's predictor. |
| Single-path: only the named next hop forwards (Sec. 5.4) | Candidate list of length 1. |
| Implicit ACK, timeout, retransmission up to a limit (Alg. 2, lines 21–28) | Our implicit-ACK machinery, with retransmissions up to `--retx`. |
| Routing hole: cache and retry (Alg. 2, lines 14–15) | Retry every `qlarHoleWait` = 2 s, up to `qlarHoleTries` = 5 times. |

## What the paper leaves open, and how we settle it (in QLAR's favour where it matters)

| Open point | Choice | Why |
|---|---|---|
| Action set | Only neighbours that advance toward a sink (all neighbours if none does), `--qlarAdvance=1` | Without it packets loop: **0.4%** delivery on a 300-node development run. The paper's Fig. 1 shows monotone paths. |
| R_max, R_min | 2, −1 | R_max must exceed every regular reward, which lies in [2/3, 1]. |
| Hello interval bounds | Tuned on development seeds: `qlarHmin` ∈ {5, 10, 20}, Hmax = 8·Hmin | Not given in the paper. min LET is dominated by edge neighbours, so without bounds hellos would flood the channel. |
| Range R used in LET | Tuned: {150, 120, 100, 80} m | The paper uses R = 200 m with a binary-range channel. |
| Retransmission limit | Tuned: {1, 3} | Not given. |
| Same or next-best next hop on retransmission | Option `--qlarReselect` | Not given. Barely matters (+0–3 points). |
| Sink hop (a sink never forwards, so no implicit ACK arrives) | Literal reading: resend up to the limit, `--qlarSinkRetx=1` | Turning it off barely matters. |
| Timeout randomisation | Option `--retxJitter=x`: U(0, x) s added to the timeout | See the diagnosis below. Available to every protocol. |

## Diagnosis: why the first QLAR runs delivered so little

| Step | Development result (seeds 101–103) | Finding |
|---|---|---|
| All neighbours as actions | 0.4% (300 nodes, 3 m/s) | Routing loops. |
| Advance-only | 12–18% (300 nodes, 3 m/s); 22–29% with Gauss–Markov | Half of all hops fail. 12% of next hops are already beyond 250 m when chosen, because positions are stale. |
| QLAR-like scenario: 40 nodes, 1 sink, R ≈ 200 m, Gauss–Markov 0.85, 2 m/s | 43–60% (QLFR 73–85%, LAQR-E 83–88%) | Implementation suspected, since QLAR reports ~91% here. |
| Same, static, **1 source** | **100%** | The routing logic is correct. |
| Same, static, 5 sources | 53–87% | The losses come from contention. |
| + randomised timeout (`--retxJitter=1`–3) | Static 76–100%; mobile 50–72% | Senders that collided retried after **identical** fixed timeouts and collided again. |

**Lesson for every protocol.** The implicit-ACK timeout was deterministic for QLFR+R and LAQR-E too. `run_jitter_dev.sh` checks, on development seeds, whether randomising it helps them. If it does, it will be adopted for every retransmitting protocol, ours and the baselines alike, before any re-evaluation.

## Remaining caveat

Our mobility moves nodes once per round (20 s), as QLFR's paper does. For QLAR, whose LET assumes continuous motion, this adds prediction error that its own continuous Gauss–Markov evaluation does not have. We therefore also report QLAR under Gauss–Markov, and we state the caveat in the paper.

Files:
- tuning: `ns3_port/run_qlar_dev.sh` → `results/ns3_qlar_dev.csv`;
- jitter screen: `ns3_port/run_jitter_dev.sh` → `results/ns3_jitter_dev.csv`.
