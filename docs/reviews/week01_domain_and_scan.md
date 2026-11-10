# Week 1: Domain, problem and broad literature scan

## Goal

Understand underwater acoustic sensor networks (UASNs) well enough to pick a routing problem worth a journal paper, and map what has been published recently.

## Background: why routing underwater is hard

| Property | Terrestrial radio network | Underwater acoustic network | Consequence for routing |
|---|---|---|---|
| Signal speed | 3 × 10⁸ m/s | about 1,500 m/s | Propagation takes up to 0.1 s per 150 m hop, longer than a packet's airtime, so collisions are hard to avoid |
| Bandwidth | MHz | a few kHz (our modem: 20 kbit/s) | Every extra transmission is expensive |
| Energy | often rechargeable | battery, rarely replaced | Network lifetime is a primary metric |
| Topology | fairly stable | nodes drift with currents (1–5 m/s) | Routes must adapt; geographic positions are costly to know |

**The routing task.** Sensors spread through a 3-D volume send data upward to sinks on the surface. Each sensor knows its own depth (from a pressure sensor) and hears its neighbours. Depth-based and opportunistic ("anypath") routing let several neighbours act as candidate forwarders, with the best one forwarding first.

## What we did

1. **Broad scan of 2024–2026 work.** We collected 155 entries on UASN routing, MAC, localisation, security, AUV data collection and simulators.
   - Original list: [`literature_survey/scan_155_original.md`](../literature_survey/scan_155_original.md).
2. **Machine verification.** `scripts/verify_scan.py` resolved every entry against publisher metadata:
   - by arXiv ID, DOI or ScienceDirect PII where the link has one;
   - otherwise by Crossref title search, accepted only on a near-exact match.

   Results:
   - **125 verified.** Exact title, authors, year and venue come from Crossref or arXiv.
   - **1 wrong link** (#133 points to a different paper).
   - **29 unverifiable**, marked "do not cite".

   Output: [`literature_survey/scan_verified.md`](../literature_survey/scan_verified.md).
3. **Tool choice.** Simulation only; no hardware.
   - **ns-3** (open, standard, with an underwater UAN module) for the main evaluation.
   - A **Python** simulator for fast protocol design and for reproducing the base paper.

## What the scan says

- Q-learning and deep RL routing for UASNs is the most active line (2024–2026). Most new protocols add terms to a Q-learning reward: energy, depth, link quality, voids.
- Opportunistic and anypath routing with holding times is the dominant forwarding style. DBR (2008), QELAR (2010) and QLFR (2021) are the classic references.
- **Most papers evaluate in custom MATLAB or Python simulators without a MAC layer.** That point becomes central in week 6.

## Problems and fixes

The first scan was built from search-engine snippets, and 52 entries had only a description instead of an exact title. That was caught by the verification pass rather than left in.

## Next week

Narrow down to IF ≥ 5 journals, find the research gap, and choose a base paper to re-implement.
