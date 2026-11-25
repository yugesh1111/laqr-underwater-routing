# Submission package (24 Nov 2026; reviewer item 10)

**Default target: Elsevier *Computer Networks*.** Doc 17 rates it, *Ad Hoc Networks* and *IEEE Sensors Journal* as ready now.
- Both Elsevier journals accept any format for a first submission ("Your Paper Your Way"), so the IEEEtran manuscript can go as it is.
- IEEE Sensors Journal needs IEEEtran, which the manuscript already uses.
- Changing the target only changes the cover letter's first line and the house checklist.

## What is in this folder

| File | What it is | Status |
|---|---|---|
| `../paper/laqr_paper.pdf` | Manuscript, 18 pages (IEEEtran journal) | Ready, **after the blockers below** |
| `../paper/laqr_paper_overleaf.zip` | LaTeX source (pdfLaTeX, `main.tex`) | Ready |
| `cover_letter.md` | Cover letter to the editor | Draft: fill in names, affiliation, journal |
| `highlights.txt` | 5 highlights, each ≤ 85 characters (Elsevier rule) | Ready |
| `declarations.md` | Competing interests, funding, CRediT roles, data availability, generative-AI use | Draft: **authors must decide and sign** |
| `REPRODUCE.md` | Every table → script → raw CSV → summary file | Ready |
| `suggested_reviewers.md` | Reviewer shortlist with reasons | Draft: verify and check conflicts |
| `paper_requests.md` | E-mails asking the LQ-T2OR and LQARP authors for their papers | Draft: fill in addresses and send |

## Blockers: decisions only you (Amritha and Yugeshwaran) can make

1. ~~**The code link in the paper is wrong.**~~ **Decided 24 Nov 2026: release on acceptance.**
   - The paper, cover letter and data-availability statement now say that code and data will be released on acceptance and are available to reviewers on request. The non-existent `github.com/Amritha902/underwater` link is gone.
   - **To do when a reviewer asks:** give access to `yugesh1111/laqr-underwater-routing`. Access to a private repository needs a GitHub account, so make an anonymised snapshot if the journal is double-blind.
   - **To do on acceptance:** make the repository public, or deposit a frozen snapshot on Zenodo (it gives a DOI), and put the link in the camera-ready version. Check point 4 first.
2. **Authors.** Yugeshwaran P was added as second author on 24 Nov 2026 ("Amritha S and Yugeshwaran P"). Still missing: affiliations, e-mails, ORCIDs, the corresponding author, and any supervisor (`main.tex`, `\author{...}`).
3. **Generative-AI declaration.** Elsevier and IEEE require authors to declare AI assistance. Large parts of the code, simulation scripts, analysis and text were produced with Claude (Anthropic). `declarations.md` has honest wording; edit it to match what you did yourselves.
4. **Patent clock.** `docs/09_research_dossier.md` §7 assumes the work is already public, but the repository is private now.
   - If it has never been public, publishing the paper or the code starts the disclosure.
   - In the US this opens a 12-month grace period; elsewhere it very likely ends patentability.
   - Decide before submitting or releasing anything. This is not legal advice: ask a patent attorney if a patent matters to you.
5. **LQ-T2OR and LQARP (2026)** are not re-implemented. The paper says so. For IEEE IoTJ / TGCN they are required, and they need the full texts through the college IEEE login.
   - Checked again on 24 Nov 2026: there is still no public full text (no arXiv, ResearchGate or institutional copy). Only the NWPU repository lists LQ-T2OR, with its abstract. Implementing either protocol from its abstract would misrepresent it, so this waits for the PDFs.
   - 25 Nov 2026: neither author has IEEE Xplore access. Plan: submit to *Computer Networks*, which does not require these two baselines, and ask the corresponding authors for a copy of each paper. Authors are allowed to share their accepted versions on request. Implement both protocols if a reviewer asks, or before any IEEE IoTJ/TGCN submission.
6. **Suggested reviewers** (many journals ask for 3–5). `suggested_reviewers.md` has a shortlist of 9 people drawn from the cited work, with a suggested pick of five. Check their affiliations, e-mail addresses and any conflicts of interest yourselves before using it.

## Checked on 24 Nov 2026

- The paper compiles with no errors, no undefined references and no overfull boxes. Abstract: 250 words.
- Every number in Sections VI-L and VI-M was checked against the result files: `ns3_summary_*.md` and docs 18–24.
- Both theorems have reproducible checks: `scripts/check_estimator_theorem.py` and `scripts/check_floor_theorem.py` (both PASS).
- 75/75 cited DOIs resolved on 23 Nov (`docs/literature_survey/link_check_2026-11-23.md`). The two references added today (Caruso et al. 2008, and the EvoLogics S2CM-HS product sheet) were checked against Crossref and the sheet itself.

## Still open, not blocking

- **Retry suppression as default:** with realistic packets, LAQR-E's lead over QLFR-SR depends on it (Sec. VI-M D). The paper presents it as an option that a deployment should enable. Making LAQR-E+S *the* protocol would mean re-running the main tables with it; decide before acceptance, not before submission.
- **Two platforms:** Sections VI-L and VI-M were run on macOS, the rest on Linux. The paper says so, and conclusions reproduce across the two (`ns3_port/results/ns3_platform_check.md`).
