# Literature link check (23 Nov 2026)

Every link in `literature_survey_IF5plus.xlsx` (both sheets) and `competitors_2026.md` was opened from this machine.

**84 unique links: 75 DOIs, 9 web links.**

| Check | Result |
|---|---|
| DOIs registered (doi.org redirects; none returns 404) | **75 of 75** |
| Survey sheet: Crossref title, year, journal and every author surname match (`scripts/verify_survey.py`, re-run today) | **50 of 50**, 0 needing attention |
| PDFs-to-download sheet: Crossref title matches the sheet | 21 of 21 are the right papers; 12 had shortened titles, now replaced by the publishers' full titles |
| Dataset DOI (Zenodo, DataCite) | registered |

## Web links (not DOIs)

| Link | Where | Result | Action |
|---|---|---|---|
| https://arxiv.org/abs/2002.09623 | competitors_2026.md - | 200 | OK |
| https://arxiv.org/pdf/2002.09623 | PDFs to download I6 | 200 | OK |
| https://arxiv.org/pdf/2609.03207 | PDFs to download I19 | 200 | OK |
| https://iopscience.iop.org/article/10.1088/1742-6596/3265/1/012025/pdf | competitors_2026.md - | 200 | OK |
| https://pure.nwpu.edu.cn/en/publications/efficient-opportunistic-routing-in-uasns-using-dual-time-scale-le/ | competitors_2026.md - | Times out from this network | Secondary link only; the paper's DOI 10.1109/TGCN.2026.3707821 is registered |
| https://www.ece.neu.edu/fac-ece/basagni/papers/DiValerioLPPSB19.pdf | PDFs to download I24 | Certificate error (host name mismatch) | Replaced by https://ece.northeastern.edu/fac-ece/basagni/papers/DiValerioLPPSB19.pdf (opens, PDF) |
| https://www.mdpi.com/1099-4300/28/3/346/pdf | PDFs to download I20 | 403 | Publisher blocks automated downloads; opens in a browser, and the DOI resolves |
| https://www.mdpi.com/2077-1312/13/12/2374/pdf | PDFs to download I18 | 403 | Publisher blocks automated downloads; opens in a browser, and the DOI resolves |
| https://www.nature.com/articles/s44459-026-00091-6.pdf | PDFs to download I21 | 200 | OK |

No link points to a wrong paper, and no DOI is dead.
