# 33. Journal plan: 20 steps and where each stands

Last updated 12 Dec 2026. The journal version is in `docs/paper/journal/` (IEEEtran, 10 pages). The long version stays in `docs/paper/overleaf/`. Numbers still waiting on runs are printed in red in the journal PDF (`\pend{}`).

## A. One story

| # | Step | Status |
|---|---|---|
| 1 | Main claim: LAQR-E + delivery notices | Drafted that way in the journal version. Needs your and the guide's OK. |
| 2 | Free sonar (N5) to its own short paper | Left out of the journal version; still in the long version. Letter draft (3 pages): `docs/paper/sonar_letter/main.pdf`. Needs your OK to submit it separately. |
| 3 | Cut to about 12 pages | Journal version: 10 pages, about 6,500 words. |
| 4 | New title | Both drafts now carry the project title, "Rank-Attributed Link Learning and Delivery Notices: Collision-Aware Candidate Sets for Q-Learning Anypath Routing in Underwater Acoustic Sensor Networks". |
| 5 | LAQR-E + notice as the protocol, main tables rerun | Main table (`sections/tab_main.tex`) is generated from the 20-seed report by `make_tables.py`. All rows on seeds 0–19. |

## B. Reviewer gaps

| # | Step | Status |
|---|---|---|
| 6 | Read TSOR, SurOpp, 2021 COMST survey in full | Blocked: needs the PDFs (library access). |
| 7 | Notice power +0/+6/+12 dB; a real modem | Runs done (`ns3_port/results/ns3_summary_notice_db.md`). The claim about commercial modem source levels was removed (19 Dec 2026): no datasheet with a figure was found. The text now gives the acoustic power of a 126 dB source (33 µW) from the standard formula. |
| 8 | Notices under carrier sensing (`UanMacCw`) | Done: 2,240 runs, seeds 0–9. LAQR-E+N beats QLFR, QLFR+R and QLFR-SR in 15, 15 and 16 of 16 cases after Holm, less in none; notice vs LAQR-E 7 / 0 (ALOHA 11 / 0). Journal `sec:cw` and long paper filled. |
| 9 | Rerun the macOS sections (VI-L, VI-M) on Linux | Done: 10,240 runs on Linux (plus the 40 conditional runs, served from the result cache). The suppression runs without suppression are bit-identical to the main evaluation (1,440 of 1,440). Conclusions hold, with two new losses now stated in the paper: after half the sensors fail, and with a 200 m hole at 100 nodes, LAQR-E is 4.2 and 2.9 points below QLFR-SR. macOS data kept in `ns3_port/results/macos/`. |
| 10 | Second simulator | Done with our own independent simulator (`second_sim/`, no shared code with the ns-3 port): 480 held-out runs, same ranking as ns-3 with either interference rule (`second_sim/results/sim2_summary_eval.md`, `_permin.md`). A third-party simulator (DESERT, Aqua-Sim) is still open. |
| 11 | 1,000 nodes, more or fewer sinks | Done: 480 runs, seeds 0–9. LAQR-E+N beats QLFR in 10 of 10 cells, QLFR+R and QLFR-SR in 8 of 10 (the single-sink network is the exception), loses none; with 1,000 nodes it uses 1.09–1.16× QLFR's energy. Journal `sec:scale` and long paper filled. |
| 12 | Holm correction and 20 seeds for the headline | Done on seeds 0–19 for every baseline (`ns3_port/results/ns3_summary_headline20.md`): LAQR-E+N beats QLFR, QLFR+R and QLFR-SR in 15, 15 and 16 of 16 cases after Holm and loses in none; LQARP+R and QLAR in 16; LQ-T2OR+R in 12, losing 3 at one or two sources (3.7–5.2 points) at 0.23–0.58× its energy. Equal-energy test on seeds 0–19: LAQR-E+N above QLFR's 24-configuration hull in all 6 settings after Holm, +6.9 to +13.2 points (`ns3_notice_frontier_eval20.md`). |

## C. Presentation

| # | Step | Status |
|---|---|---|
| 13 | One main figure (delivery vs energy with QLFR's hull) | Done: `figures/notice_frontier.pdf`. |
| 14 | Abstract and intro around the contributions | Drafted in the journal version (four contributions). |
| 15 | Related work as a comparison table | Done: Table I in both versions, from the full texts. |
| 16 | Language pass and number check | Journal draft in plain wording. Every number in it matches the long version, except those still marked red. |

## D. Your decisions

| # | Step | Status |
|---|---|---|
| 17 | Remove the publisher PDFs from the public repo | Waiting on you. 127 files under `docs/literature_survey/paper_downloads/pdfs/` are still on the public `main`. |
| 18 | Patent decision | Waiting on you. Repo public since 9 Dec 2026. |
| 19 | Authors and declarations | Waiting on you. |
| 20 | Guide review, then submit | After the above. |

## Order of the remaining runs

`/home/user/rerun_linux/run_all.sh` (resumable) runs: notice_db, ext, ext2026, frontier_ext, cw, scale, then the `linux_*` stages. Progress: `/home/user/rerun_linux/progress.log`.
