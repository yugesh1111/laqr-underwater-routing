<!-- Draft. Fill in every [bracket], then paste into the journal's submission system or a letterhead PDF. -->

[Date]

The Editor-in-Chief
*Computer Networks* [or: *Ad Hoc Networks* / *IEEE Sensors Journal*]

Dear Editor,

We submit our manuscript, **"Rank-Attributed Link Learning and Delivery Notices: Collision-Aware Candidate Sets for Q-Learning Anypath Routing in Underwater Acoustic Sensor Networks"**, for consideration as a regular research article.

**The problem.** Q-learning anypath routers for underwater acoustic sensor networks decide how many candidate forwarders to name at each hop, from each candidate's reception probability. We show in ns-3 with real acoustic MAC protocols that the usual estimates, learned from beacons, miss the collisions that data packets suffer. A reliability-targeted router built on them therefore delivers 23–45 percentage points fewer packets than its base protocol.

**What we contribute.**
- A zero-overhead link estimator that reads the order of overheard forwards as censored implicit acknowledgements. We prove when it is unbiased, give its bias otherwise, and check it against 7.3 million per-packet ground-truth samples.
- The first measurement, to our knowledge, of candidate-loss correlation in underwater anypath routing. A second theorem explains why spatial diversity stops paying at a common-mode floor and why one retransmission escapes it; it is validated on held-out simulation seeds.
- A protocol, LAQR-E, evaluated against the base protocol, two strengthened variants of it and a 2025 competitor: 320 paired, Holm-corrected comparisons on held-out and fresh seeds, with channels calibrated on measured sea-trial data.
- An ablation and stress tests (real modem power, longer packets, ocean-current mobility, sparse networks, routing holes and heavy node failures) that show where the gain holds and where it does not.

**Why it fits *[journal]*.** [One or two sentences on the journal's scope, e.g. its interest in routing, wireless sensor networks and reproducible network simulation.]

We report the costs and limits openly: a longer delay tail, a warm-up of 10–15 rounds, a gain over the strongest baseline that needs dense networks, and no recovery from routing voids. The simulators, scripts, raw results and a regression test will be released openly on acceptance, and are available to the editor and reviewers on request now.

This manuscript is original, has not been published, and is not under consideration elsewhere. All authors have approved it and agree to its submission. The authors declare no competing interests. [Edit if any.]

[Suggested reviewers, if requested: name, affiliation, e-mail, reason — 3 to 5, with no conflict of interest.]

Yours sincerely,

[Corresponding author name]
[Affiliation, address]
[E-mail, ORCID]
On behalf of all authors: Amritha S, Yugeshwaran P [, supervisor if any]
