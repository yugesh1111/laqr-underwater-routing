# Week 2: Focused survey of IF ≥ 5 journals, research gap, base paper

## Goal

Build a citable, verified survey of high-impact work, identify the gap, and choose one recent, closely related paper to re-implement as our base.

## What we did

1. **Excel survey:** [`literature_survey/literature_survey_IF5plus.xlsx`](../literature_survey/literature_survey_IF5plus.xlsx).
   - 50 papers from journals with impact factor ≥ 5, including IEEE IoTJ, IEEE TMC, IEEE JSAC, *Computer Networks* and *Ocean Engineering*.
   - Columns: year, title, authors, journal, impact factor, relevance (%), research gap, how our work addresses it, link.
   - Colour-graded (darker green means more relevant) and sorted by year, then impact factor.
   - Built reproducibly by `scripts/build_lit_xlsx.py`.
2. **Verified three times:**
   - by hand when built;
   - in a re-audit ([`audit_2026-10-31.md`](../literature_survey/audit_2026-10-31.md));
   - automatically against Crossref with `scripts/verify_survey.py`: **50/50 rows match** on title, authors, year and journal ([`verification_report.md`](../literature_survey/verification_report.md)).

   A negative-control test planted 4 errors in a copy of the sheet; the checker caught all 4.
3. **State-of-the-art and patent search** (`scripts/sota_search.py`; raw results in `literature_survey/sota_search/`).
4. **Base paper chosen: QLFR.** Y. Zhou, T. Cao, W. Xiang, "Anypath Routing Protocol Design via Q-Learning for Underwater Sensor Networks," *IEEE IoTJ* 8(10), 2021, doi:10.1109/JIOT.2020.3042901.

## How QLFR works

- Each node learns a Q-value per neighbour from a reward that combines depth progress and residual energy.
- When forwarding, it ranks its shallower neighbours by Q-value and puts the top L into a **candidate list** in the packet header.
- Candidate n waits a holding time k(n − 1) and forwards unless it first overhears a better-ranked candidate forwarding.
- **List length L is global:** it grows or shrinks according to whether the end-to-end delivery ratio is above a threshold P_th.

## The gap

| What exists | What is missing |
|---|---|
| Q-learning anypath routing (QLFR, QELAR) | **Per-hop** sizing of the candidate list from measured link reliability. QLFR uses one global length driven by end-to-end feedback |
| Candidate-set sizing to a reliability target (PRO, IEEE/ACM ToN 2018; Naderi et al., *Computer Networks* 2026), in vehicular networks | Reliability estimates that survive **MAC collisions** in underwater networks |
| Many RL routers evaluated without a MAC | Open, reproducible ns-3 evaluation with a real MAC |

The honest novelty assessment, with all prior art, is in [`docs/09_research_dossier.md`](../docs/09_research_dossier.md), Section 3.

## Problems and fixes

- Early rows had wrong author lists and links. They were fixed in the audit, and one unconfirmable row was dropped.
- After the design changed (week 5), 20 "how our work addresses it" cells still described the old design. They were rewritten for LAQR.

## Next week

Re-implement QLFR from its full text and check it against the paper's figures.
