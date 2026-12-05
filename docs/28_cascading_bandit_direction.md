# A new direction: holding-time anypath routing as a cascading bandit (Dec 2026)

**Short version.** Holding-time anypath routing produces exactly the feedback studied in a well-developed branch of machine learning, *cascading bandits* (learning to rank). Nobody we can find has connected the two. The connection:
- gives our estimator (N1) a theory with regret guarantees;
- forces us to cite that work as prior art for N1's core;
- opens model extensions that the bandit literature does not have, and that our own measurements (N2) supply.

## 1. The bridge

| Cascading bandits (learning to rank) | Holding-time anypath routing (one hop) |
|---|---|
| Ranked list of items shown to a user | Ranked candidate list in the packet header |
| Item is attractive with probability w | Candidate receives the packet with probability p |
| User scans in order and clicks the first attractive item | Candidates wait k·rank; the first receiver forwards, and the rest overhear and cancel |
| Items above the click: not attractive (observed 0) | Better-ranked candidates did not receive (rank attribution) |
| Items below the click: unobserved | Worse-ranked candidates: censored |
| Disjunctive reward: 1 if at least one item is attractive | Hop succeeds if at least one candidate receives |
| Cost per examined item (cost-aware cascading bandits) | Energy and holding delay of each extra candidate |

## 2. What already exists (verified Dec 2026)

**Cascading bandits:**
- **The model:** Kveton, Szepesvári, Wen and Ashkan, ICML 2015 (PMLR 37:767–776).
- **Combinatorial version:** Kveton et al., NeurIPS 2015, pp. 1450–1458. Its *conjunctive* form is used to pick a single network path, where only the first broken link is observed. A later arXiv revision of the same paper (1507.04208v3, "Stochastic Reset Pathfinding") studies path-level regret for mesh, quantum-repeater and payment networks. Both are about single paths, not candidate lists.
- **Further variants:** cost-aware (Zhou et al., IJCAI 2018, doi:10.24963/ijcai.2018/448; IEEE TSP 2020), Thompson sampling (Zhong, Cheung, Tan, JMLR 22(218), 2021), non-stationary (Li and de Rijke, IJCAI 2019), feature-based for correlated items (Zong et al., UAI 2016).
- **Noisy observations:** Kaluguri and Karamchandani, arXiv:2610.29381, Oct 2026. Each item has a binary channel with false negatives and false positives. Items are independent, and the applications are LLM cascades and recommendation.

**Learning inside opportunistic routing:**
- d-AdaptOR (IEEE/ACM ToN 2012), TSOR (IEEE TWC 2021), DSEE anypath (ICMLCN 2024). These learn delivery probabilities from *observed receptions*; DSEE assumes the full reception vector.
- **TSOR's full text could not be read** (IEEE is unreachable from this machine). Its abstract does not say what it observes.

## 3. What we could not find anywhere

**Where we searched:** web search, the arXiv API ("opportunistic routing" AND bandit; anypath AND bandit; "cascade model" AND "opportunistic routing"; "cascading bandit" AND wireless), and OpenAlex.

**None of the following appears:**
1. Anypath / opportunistic candidate lists formulated as a (disjunctive) cascading bandit.
2. A **common shock**: one event that makes every item in the list fail together. Our measured common-mode floor, π = 0.084–0.130 under load, is exactly this. Every cascading-bandit paper assumes independent items, and Zong et al. use shared features, not shared failures.
3. **Suppression-coupled lossy observation:** a "click" that may go unseen *after* it has already removed all lower items. In the noisy-observation model, a missed reading lets the scan continue; in anypath it does not.
4. **Repeated pulls with temporal persistence:** the sender's retry, where the second draw is correlated with the first (κ = 0.43–0.50). Cascading bandits assume rounds are i.i.d.
5. Any cascading-bandit work on underwater or acoustic networks.

## 4. What this means for our novelty

- **N1 must be narrowed.** The rank attribution itself is the cascade observation model (Kveton et al. 2015), and the paper now cites it. What remains ours:
  - recognising that holding-time anypath produces cascade feedback for free;
  - Theorem 1's bias analysis for a missed forward that has already suppressed the lower candidates;
  - its correction from beacon counters;
  - validation under real MAC collisions.
- **N2 is unchanged**, and it becomes more valuable: it is the empirical basis for extensions 2 and 4 above.

## 5. The opportunity: a candidate third contribution (N3)

**A common-shock, suppression-observed cascading bandit for anypath routing.**

**Model.** A hop with list (c₁…c_L):
- fails with probability π (a common shock);
- otherwise succeeds if at least one candidate receives;
- feedback is cascade feedback seen through overhearing probabilities q, where a missed forward is indistinguishable from a full failure;
- each listed candidate costs energy;
- a retry is a second pull whose shock persists with probability κ.

**Questions to answer:**
1. **Offline optimum.** From Theorem 2, adding candidate L+1 gains p_{L+1}(F₁ − π). So the optimal list stops when that falls below the per-candidate cost, and the optimal retry decision depends on κ. Derive the closed form.
2. **Identifiability.** Can π be learned online once the p-estimates are bias-corrected (Theorem 1 plus counters)? Earlier attempts failed only because the estimates were pessimistic.
3. **Algorithm.** A CascadeUCB or Thompson-sampling variant that uses corrected estimates, estimates π, and decides list length and retry together.
4. **Regret bound** under the common shock.
5. **ns-3 evaluation** against LAQR-E.

**Expected practical gain, stated honestly.** N2 already shows that no hop-local list rule beats the best fixed length *at convergence*. So the gain is not mainly higher final delivery. It is:
- provable learning guarantees;
- faster warm-up (LAQR-E needs 10–15 rounds today);
- principled, π-aware list stopping and retry decisions that save energy.

**Risks:**
- Read TSOR in full first; if it uses forwarding-order feedback, item 1 of section 3 is weaker.
- A regret proof under common shocks may be hard.
- Simulation gains may be small.

**Plan:**
1. Read TSOR, and the cascading-bandit papers in full.
2. Derive the offline optimum and the π identifiability argument (1–2 weeks).
3. Implement the algorithm as a list rule in the simulator, screen it on development seeds, then run it held-out.
4. Attempt the regret bound with the guide.

## Sources

- [Kveton et al., Cascading Bandits, ICML 2015](https://arxiv.org/abs/1502.02763)
- [Kveton et al., Combinatorial Cascading Bandits, NeurIPS 2015](https://arxiv.org/abs/1507.04208)
- [Zhou et al., Cost-aware Cascading Bandits, IJCAI 2018](https://arxiv.org/abs/1805.08638)
- [Zhong, Cheung, Tan, Thompson Sampling Algorithms for Cascading Bandits, JMLR 2021](https://jmlr.org/papers/volume22/20-447/20-447.pdf)
- [Zong et al., Cascading Bandits for Large-Scale Recommendation Problems, UAI 2016](https://arxiv.org/abs/1603.05359)
- [Kaluguri and Karamchandani, Cascading Bandits with Noisy Observations, arXiv 2026](https://arxiv.org/abs/2610.29381)
- [Nourzad and Krishnamachari, DSEE-based anypath routing, 2024](https://arxiv.org/abs/2405.10377)
- [Huang, Xu, Pan, TSOR, IEEE TWC 2021](https://doi.org/10.1109/TWC.2021.3082080)
