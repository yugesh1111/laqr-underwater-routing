# Novelty points (final list, Dec 2026)

Checked against the 64-paper survey (62 read in full; Review 0) and against work outside it: terrestrial opportunistic routing, learning-based routing and correlated-loss research. Evidence and DOIs: [doc 26](26_novelty_verification.md).

## Main novelty

### 1. Learning link quality from the order of overheard forwards

Also called the rank-attributed, censored implicit-acknowledgement estimator.

**What it is.** Candidates wait in rank order. So when the sender overhears the first forward, it learns about several candidates at once:
- the forwarder **received** the packet;
- every better-ranked candidate **did not**;
- worse-ranked candidates are **unknown** (censored).

**What it costs and catches.** No extra packets or header bytes. Unlike beacon-based estimates, it sees real data-packet collisions.

**Proof.** Theorem 1: the estimate is unbiased when forwards are overheard, and never over-optimistic otherwise. The overhearing loss is corrected with counters already carried in beacons.

**Evidence.**
- Against 7.3 million ns-3 ground-truth samples, the bias falls from about −0.2 to within +0.1.
- It closes the 23–45 point delivery gap that beacon-based estimates cause.

**Prior art to cite (found Dec 2026, [doc 28](28_cascading_bandit_direction.md)).** The rank attribution itself is the *cascade model* of learning to rank: cascading bandits (Kveton et al., ICML 2015). There a user scans a ranked list and clicks the first good item.

**What is ours:**
- recognising that holding-time anypath produces this feedback for free;
- the bias analysis (Theorem 1) when the sender misses a forward that has *already* suppressed the lower candidates;
- its correction from beacon counters;
- validation under real MAC collisions.

None of the 62 survey papers, the closest routing works (CARMA, QELAR, d-AdaptOR, TSOR, DSEE), or the cascading-bandit papers does this.

### 2. Correlated losses in underwater anypath routing, measured and modelled

Also called the common-mode loss floor (Theorem 2).

**What it is.** Under heavy traffic, all candidates often lose the same packet together:
- a whole hop fails up to 2.4× more often than independent losses predict;
- up to 13% of copies are lost this way.

**The model (Theorem 2).** It explains why adding candidates stops helping while one retransmission still halves hop failure. Its persistence parameter is fitted at 0.43–0.50, and it predicts retry failure on held-out seeds twice as accurately as an independent or a fully persistent retry model.

**Why it is new.** Every reliability formula in the underwater literature assumes candidates fail independently. Correlated losses are known in terrestrial networks (κ and β factors, link-correlation-aware opportunistic routing). So the claim is **the first measurement and model in underwater anypath routing**.

## Candidate third contribution (in progress)

**A common-shock, suppression-observed cascading bandit for anypath routing ([doc 28](28_cascading_bandit_direction.md)).**

Searches of the web, arXiv and OpenAlex found none of the following:
- anypath routing formulated as a cascading bandit;
- cascading bandits with a common shock that makes every item fail together;
- cascading bandits where a missed observation comes after suppression;
- retries with temporal persistence.

Our measurements (N2) supply exactly those features. This would give LAQR a learning algorithm with a regret guarantee, faster warm-up, and principled list stopping and retry decisions.

## Supporting work (shown, not claimed as novel)

- **Per-hop forwarder count** sized to a reliability target. Prior art: BGOR, CARMA, CAMP.
- **One randomised retransmission**, sparse beacons and retry suppression.
- **Duplicate-forward control** (audibility gating, progress memory), adapted from DBR and HydroCast. The "about 33 forwarders per packet" result is an observation.
- **Evaluation:**
  - ns-3 with real collisions, and fading calibrated on measured sea-trial channels;
  - the base paper re-implemented, plus seven baselines including the 2026 protocols;
  - held-out seeds with paired confidence intervals;
  - all code released.

## Keywords

collision-aware link estimation, implicit acknowledgement, censored feedback, holding-time anypath, Q-learning routing, correlated packet loss, common-mode loss floor, underwater acoustic sensor networks, ns-3

## One-line version

> We show that holding-time anypath gives each sender cascade feedback for free, estimate every candidate's link quality from it with a bias analysis and correction for missed forwards, and give the first measurement and model of correlated candidate losses in underwater anypath routing.

## Still open

Read TSOR (IEEE TWC 2021) in full through the VIT library, to confirm it does not infer receptions from forwarding order.
