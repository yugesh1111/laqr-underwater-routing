**Subject:** Project topic (draft): Q-learning anypath routing for underwater sensor networks, NS-3

Dear Sir,

Before the semester starts, we wanted to share where we are. We have done a literature survey on routing for underwater acoustic sensor networks (UASNs), mainly Q-learning and opportunistic (anypath) routing evaluated in NS-3. The survey Excel is attached.

**Draft topic:** *Collision-aware candidate sets for Q-learning anypath routing in underwater acoustic sensor networks*

**Novelty points we think we can develop:**

1. **Link-quality estimation from data traffic.** Current protocols (QLFR, QLAR and the 2026 IEEE papers) learn link quality from beacons, which miss the collisions data packets face. We use the order in which neighbours forward a packet as a free implicit acknowledgement. This needs no extra overhead and comes with a proof that it is unbiased.
2. **How many forwarders each hop needs.** The candidate list length is set per hop from the learned link qualities instead of one global value. The aim is higher delivery ratio at lower energy.
3. **Why adding candidates stops helping.** Losses shared by all candidates create a floor that more candidates cannot lower, while one retransmission can. We have a simple model with a theorem for this.
4. **Cutting duplicate forwarding.** In holding-time anypath, about 30 nodes end up forwarding every packet, because candidates often cannot hear each other. Two simple rules, *audibility gating* and *progress memory*, cut energy by about 20% and extend network lifetime.
5. **Realistic evaluation.** NS-3 with real acoustic MAC protocols, fading calibrated from sea-trial data, node mobility and node failures, compared against the base paper (QLFR) and a 2025 protocol (QLAR).

We have early NS-3 results for these, and we can walk you through them whenever it suits you.

This is still a draft, and we would really value your input on the topic and on which of these points to focus on.

Thank you,
Amritha S and Yugeshwaran P

**Attachment:** `literature_survey_IF5plus.xlsx`
