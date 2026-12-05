**Subject:** Final-year project – literature survey and draft topic for your input

Dear Dr. Sivakumar,

Before the semester starts, we wanted to share the research we have done for our final-year project.

We have completed a literature survey of 64 papers on routing in underwater acoustic sensor networks (2008–2026, mainly high-impact IEEE journals), 62 of them read in full; the Excel sheet is attached. We have also built an ns-3 simulation and re-implemented our base paper, QLFR (IEEE IoT Journal, 2021).

**Draft topic:** Learning How Many Forwarders Each Hop Needs: Collision-Aware Candidate Sets for Q-Learning Anypath Routing in Underwater Acoustic Sensor Networks

**Novelty points we can develop:**

1. **Collision-aware link estimation** – nodes learn how reliable each neighbour is from the order in which they overhear data packets being forwarded, with no extra control packets. Existing methods use formulas or beacons, which miss real packet collisions.
2. **Correlated losses under heavy traffic** – we found that under load a whole hop fails together far more often than current models assume. This explains why adding more forwarders stops helping while a retransmission still helps.

**Supporting parts** (from existing work, not claimed as new): per-hop forwarder selection, one retransmission, and suppression of duplicate forwards.

**Evaluation:** ns-3 with real packet collisions and fading based on measured sea-trial data, compared with QLFR and three recent protocols (QLAR 2025, LQ-T2OR 2026, LQARP 2026).

This topic is still a draft, and we would value your input on it and on which direction to focus. We would be happy to meet and show you our work.

Regards,
Amritha S (23BEC1368)
Yugeshwaran P (23BEC1404)

**Attachment:** `docs/literature_survey/literature_survey_v3.xlsx`
