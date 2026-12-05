# Novelty verification beyond the literature survey (Dec 2026)

**Question.** Has any of our work been done before, and what can we honestly present as new?

**Two checks.**
1. **Review 0 survey.** 64 underwater papers; 62 read in full and searched as full text. See `docs/reviews/review0/` and `docs/literature_survey/literature_survey_v3.xlsx`.
2. **Outside search (this document).** The survey only covers underwater networking, so the closest ideas could sit in terrestrial wireless networking. Where we looked:
   - terrestrial opportunistic routing;
   - learning-based routing;
   - link-quality estimation;
   - correlated-loss literature.

   How we looked:
   - web searches;
   - OpenAlex and Crossref metadata searches;
   - full text where it was reachable (IEEE Xplore was not reachable from the build machine).

## Verdict

| Contribution | Verdict | Closest prior work | What is new |
|---|---|---|---|
| **N1. Rank-attributed, censored implicit-ACK link estimator** | **New in its anypath form (main contribution; narrowed again, see [doc 28](28_cascading_bandit_direction.md))** | The observation model itself is the cascade model of learning-to-rank bandits (Kveton et al., ICML 2015; NeurIPS 2015). Learning link quality from overheard data traffic: CARMA (JSAC 2019), QELAR (TMC 2010), IR2P (IoTJ 2026), CAMP (IoTJ 2025). Learning delivery probabilities inside opportunistic routing: d-AdaptOR (ToN 2012), TSOR (TWC 2021), DSEE anypath (ICMLCN 2024). | One overheard forward, read through the holding-time order, updates several candidates at once: forwarder received, better-ranked did not, worse-ranked censored. Proved unbiased under perfect overhearing, never biased upwards otherwise. Validated on 7.3 M ns-3 ground-truth samples under real MAC collisions. |
| **N2. Common-mode loss floor and Theorem 2** | **New for underwater anypath routing only (supporting contribution)** | The effect is known in terrestrial networks: κ factor (MobiCom 2010), β factor (SenSys 2008), link-correlation-aware OR (INFOCOM 2012; TWC 2014). Underwater path-diversity OR (Sensors 2018) uses *path* overlap, not measured loss correlation. | First measurement in underwater anypath routing: a hop fails up to 2.4× more often than independence predicts. A persistence model (Theorem 2) explains why a retry escapes the floor while extra candidates do not, and why hop-local list sizing saturates. |
| Per-hop forwarder count to a reliability target | **Not new**: a component | BGOR (TCOMM 2025), CARMA (2019), CAMP (2025), ORDT (2023); Li et al. 2018 (vehicular); Naderi et al. 2026. | Driven by N1's estimates. |
| Duplicate suppression (audibility gating, progress memory) | **Not new in kind**: components | DBR (2008), HydroCast (2010), VAPR (2013), ORDT (2023), HRT-TCOR (2026), LQ-T2OR (2026). | Zero-byte, candidate-side variants. The "about 33 forwarders per packet" figure is a measured observation, not a claim. |
| One implicit-ACK retransmission, sparse beacons | **Not new**: components | QELAR, IR2P, QLAR (implicit-ACK retransmission); common practice. | Randomised timeout and retry suppression are engineering choices. |

## Evidence for N1

- **Survey:** no surveyed paper infers several candidates' outcomes from one holding-time forward order. A full-text search of all 62 PDFs finds no "censor" and no rank-attributed implicit ACK.
- **CARMA:** counts every packet a receiver overhears and ships the counts back in a header. It has no rank attribution and needs extra header bytes.
- **QELAR, IR2P, CAMP:** use an overheard forward as an implicit ACK for one designated next hop only.
- **DSEE anypath** (Nourzad and Krishnamachari, ICMLCN 2024, [10.1109/ICMLCN59089.2024.10624789](https://doi.org/10.1109/ICMLCN59089.2024.10624789)), read in full:
  - It assumes the sender observes "the joint vector indicating which of the neighboring nodes received a packet".
  - It assumes independent links and has no MAC or collision model.
  - It does no censoring or partial-observation analysis.
  - It names TSOR as its closest prior work.
- **TSOR** (Huang, Xu, Pan, IEEE TWC 2021, [10.1109/TWC.2021.3082080](https://doi.org/10.1109/TWC.2021.3082080)): learns link metrics while routing, with regret bounds. **Only the abstract could be read.** Its feedback model is not stated there. → **Open check:** read the full text through the VIT library and confirm that it does not infer receptions from forward order.
- **d-AdaptOR** (Bhorkar et al., IEEE/ACM ToN 2012, [10.1109/TNET.2011.2159844](https://doi.org/10.1109/TNET.2011.2159844)): adaptive opportunistic routing that learns while routing, in terrestrial networks. Abstract only.
- **Keyword searches** (OpenAlex): "anypath" + "implicit acknowledgment" + estimation gives 0 hits. "Opportunistic routing" + "forwarding order" + link estimation gives 8 hits, none an estimator.

## Evidence for N2

- **Terrestrial work, cited as prior work:**
  - Basalamah et al., INFOCOM 2012 ([10.1109/INFCOM.2012.6195754](https://doi.org/10.1109/INFCOM.2012.6195754)), and Wang et al., IEEE TWC 2014 ([10.1109/TWC.2014.2329568](https://doi.org/10.1109/TWC.2014.2329568)). Correlated receptions reduce opportunistic-routing gain, and forwarders are chosen to avoid correlated links.
  - κ factor: Srinivasan et al., MobiCom 2010 ([10.1145/1859995.1860032](https://doi.org/10.1145/1859995.1860032)). Inter-link reception correlation.
  - β factor: Srinivasan et al., SenSys 2008 ([10.1145/1460412.1460416](https://doi.org/10.1145/1460412.1460416)). Burstiness over time; it motivates waiting before a retransmission.
- **Underwater:**
  - No surveyed paper measures or models losses shared by all candidates. Every reliability formula multiplies independent candidate failures (QLFR, CARMA, CAMP, ORDT, HydroCast, SectOR, ETTOR, BGOR).
  - The path-diversity opportunistic routing paper (Sensors 2018, [10.3390/s18041293](https://doi.org/10.3390/s18041293)) prefers candidates whose *paths* overlap little. That is a geometric criterion, not a loss measurement.
- **So N2 must be stated as:** *first measurement and model in underwater anypath routing, under real MAC collisions*. Not as the discovery of correlated losses.

## What to say, in one paragraph

> We propose a zero-overhead link estimator for underwater Q-learning anypath routing that reads each overheard forward through the holding-time order. The forwarder received the packet, better-ranked candidates did not, and worse-ranked ones are censored. We prove the estimate unbiased under perfect overhearing. As a second result, we give the first measurement of correlated candidate losses in underwater anypath routing, with a model explaining why a retransmission helps where more candidates cannot. Per-hop list sizing, retransmission and duplicate suppression are components built on existing ideas, which we cite.

## Is this enough for a research project and a paper?

- **Final-year project:** yes. There is one clear technical novelty (N1) with a proof and large-scale validation, a supporting measurement (N2), a re-implemented base paper and seven baselines.
- **Journal paper:** plausible, if the paper leads with N1 and N2 and states the components as prior art.

**Residual risks to close before submission:**
1. Read TSOR (and d-AdaptOR) in full.
2. The evidence is simulation-only. There are no sea trials, although the fading is calibrated on measured channels.
3. N2 is modest as theory: Theorem 2 is a two-state mixture model. Its value is the measurement and the explanation it gives.
4. LQ-T2OR given the same retry delivers more than LAQR-E in two places: at 100 nodes (0.83 against 0.79; density sweep without fading) and with one or two sources (up to 4.4 points). Everywhere else LAQR-E is level or ahead, and LQ-T2OR + retry always costs about twice the energy (10 unseen seeds, all 8 scenarios).
