# Requests for the two 2026 competitor papers (drafts; send them yourselves)

**Who to write to.** Find the corresponding author's e-mail address on the paper itself:
- The IEEE Xplore article page lists the authors, and their affiliations under "Authors". Anyone can see that without logging in.
- The NWPU repository page for LQ-T2OR links to its authors' profiles.
- If no corresponding author is marked, write to the first author and copy (CC) the last, who is usually the senior author.

**How to send.** From your college e-mail address if you have one, which gets better replies than a personal address. Copy Yugeshwaran.

**Etiquette.** Keep it short, and ask for the PDF only. Don't ask for their code in the first message. If they offer it, thank them, and credit them in the paper if you use it.

---

## 1. LQ-T2OR (IEEE TGCN 2026)

**To:** [corresponding author's e-mail address]
**Subject:** Request for a copy: "Efficient Opportunistic Routing in UASNs Using Dual-Time-Scale Learning" (IEEE TGCN 2026)

Dear Dr. [Surname],

We are research students working on Q-learning opportunistic routing for underwater acoustic sensor networks, simulated in ns-3. Your recent paper, "Efficient Opportunistic Routing in UASNs Using Dual-Time-Scale Learning: Fast LNB-2 and Slow Q-Learning" (IEEE Transactions on Green Communications and Networking, vol. 10, pp. 3527–3540, 2026, doi:10.1109/TGCN.2026.3707821), is very close to our work. LQ-T2OR builds on the same QLFR family that our protocol extends.

Our institution does not have access to IEEE Xplore. Would you be willing to share a copy of the paper (the accepted version is fine)? We would like to describe LQ-T2OR accurately in our related work and, if possible, include it as a baseline in our comparison.

Thank you very much for your time.

Kind regards,
Amritha S and Yugeshwaran P
[Department, institution]
[E-mail]

---

## 2. LQARP (IEEE IoTJ 2026)

**To:** [corresponding author's e-mail address]
**Subject:** Request for a copy: "Link Quality-Aware Routing Protocol for Underwater Wireless Sensor Networks: A Reinforcement Learning Approach" (IEEE IoTJ 2026)

Dear Dr. [Surname],

We are research students working on link-quality estimation for Q-learning routing in underwater acoustic sensor networks, simulated in ns-3. Your paper, "Link Quality-Aware Routing Protocol for Underwater Wireless Sensor Networks: A Reinforcement Learning Approach" (IEEE Internet of Things Journal, vol. 13, no. 17, pp. 39561–39576, 2026, doi:10.1109/JIOT.2026.3706332), addresses a problem very close to ours.

Our institution does not have access to IEEE Xplore. Would you be willing to share a copy of the paper (the accepted version is fine)? We would like to describe how LQARP estimates link quality accurately, and, if possible, include it as a baseline in our comparison.

Thank you very much for your time.

Kind regards,
Amritha S and Yugeshwaran P
[Department, institution]
[E-mail]

---

**When the PDFs arrive:** put them in `docs/literature_survey/` (not in the public release, because of copyright). Then the next step is to implement both protocols in `laqr-sim.cc` and run them through the same evaluation (`docs/submission/README.md`, blocker 5).
