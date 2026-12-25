# The paper

**Current draft, for LAQR-E v6: [`v6/main.pdf`](v6/main.pdf).** Build: `python3 v6/make_numbers.py`, then `tectonic -X compile main.tex` in `v6/`. Every number comes from the result files; text in red waits for
two related papers (SurOpp, TSOR) and a survey to be read in full. The files below and [`journal/`](journal/) describe earlier versions.

| File | What it is |
|---|---|
| [`laqr_paper.pdf`](laqr_paper.pdf) | Compiled manuscript (IEEE journal format) |
| [`laqr_paper_overleaf.zip`](laqr_paper_overleaf.zip) | The complete LaTeX project for Overleaf |
| [`overleaf/`](overleaf/) | The same project unzipped: `main.tex`, `sections/*.tex`, `refs.bib`, `figures/` |
| [`make_figures.py`](make_figures.py) | Regenerates every figure in `overleaf/figures/` from the result CSVs |
| [`build_bib.py`](build_bib.py) | Regenerates `refs.bib` from Crossref, so every reference with a DOI is publisher metadata |
| [`00_paper_outline.md`](00_paper_outline.md) | Section plan and the source of every number |
| [`02_related_work.md`](02_related_work.md) | Longer related-work notes |

## Editing on Overleaf

1. On overleaf.com: **New Project → Upload Project →** choose `laqr_paper_overleaf.zip`.
2. Menu → Settings: **Compiler: pdfLaTeX**, **Main document: `main.tex`**.
3. Each section is its own file in `sections/` (`introduction.tex`, `method.tex`, `results.tex`, …).
4. Add your affiliation and any co-authors in `main.tex` (the `\author{…}` line).

## Editing locally

```bash
sudo apt install texlive-publishers texlive-latex-extra texlive-science latexmk
cd docs/paper/overleaf && latexmk -pdf main.tex
```

## After changing results

```bash
python3 docs/paper/make_figures.py      # figures from the CSVs
python3 docs/paper/build_bib.py         # references from Crossref (internet needed)
cd docs/paper/overleaf && latexmk -pdf main.tex
cp main.pdf ../laqr_paper.pdf && latexmk -C && rm -f ../laqr_paper_overleaf.zip && zip -r ../laqr_paper_overleaf.zip main.tex sections refs.bib figures
```

Every number in `sections/results.tex` comes from the result summaries in `ns3_port/results/` and `qlfr_repro/results/`. Update the text when those change.
