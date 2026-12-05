# Project proposal (draft of 1 Dec 2026)

`proposal.tex` and `LAQR_proposal_draft.pdf` are kept exactly as written on 1 Dec 2026. That is the version that asked the guide for the LQ-T2OR and LQARP full texts, which he sent on 2 Dec. **Review 0 supersedes it**, after all 62 survey papers were read in full:

| Item | Proposal (1 Dec) | Current (Review 0, `docs/reviews/review0/`) |
|---|---|---|
| Title | Collision-Aware Forwarder Selection for Q-Learning Based Opportunistic Routing in Underwater Acoustic Sensor Networks | **Learning How Many Forwarders Each Hop Needs: Collision-Aware Candidate Sets for Q-Learning Anypath Routing in Underwater Acoustic Sensor Networks** |
| Novelty | Four points: link estimation from data traffic, per-hop forwarder count, loss floor, fewer duplicate copies | **Two:** N1, the rank-attributed censored link estimator; N2, the common-mode loss floor measured in underwater anypath, with Theorem 2. Per-hop forwarder count and duplicate suppression are components built on known ideas (BGOR, CARMA, DBR, HydroCast …). See `docs/26_novelty_verification.md`. |
| Survey | 64 papers, 25 PDFs missing | 64 papers, 62 read in full and annotated (`literature_survey_v3.xlsx`) |
| 2026 baselines | Not yet implemented | LQ-T2OR and LQARP implemented; full held-out evaluation done: 8 scenarios, 10 unseen seeds, with and without fading (`ns3_port/results/ns3_summary_2026.md`) |
