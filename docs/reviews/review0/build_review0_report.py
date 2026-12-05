"""Build the Review 0 report (PDF) from the literature-survey records.

Inputs:  docs/literature_survey/paper_notes/P??.json, papers_index.json, novelty_and_gaps.json
Output:  docs/reviews/review0/Review0_Literature_Survey_Report.pdf  (via tectonic, or latexmk -xelatex)

Run:  python docs/reviews/review0/build_review0_report.py
"""
import glob
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
NOTES = os.path.join(ROOT, "docs", "literature_survey", "paper_notes")
sys.path.insert(0, os.path.join(ROOT, "docs", "literature_survey"))
from build_survey_xlsx import CLUSTERS, PENDING_CLUSTER  # noqa: E402

TITLE = ("Learning How Many Forwarders Each Hop Needs: Collision-Aware Candidate Sets "
         "for Q-Learning Anypath Routing in Underwater Acoustic Sensor Networks")

UNI = {
    "≥": r"$\geq$", "≤": r"$\leq$", "×": r"$\times$", "≈": r"$\approx$", "→": r"$\rightarrow$",
    "←": r"$\leftarrow$", "±": r"$\pm$", "−": "-", "∑": r"$\sum$", "∏": r"$\prod$", "√": r"$\surd$",
    "∞": r"$\infty$", "≠": r"$\neq$", "∈": r"$\in$", "°": r"\textdegree{}", "·": r"$\cdot$",
    "α": r"$\alpha$", "β": r"$\beta$", "γ": r"$\gamma$", "δ": r"$\delta$", "ε": r"$\epsilon$",
    "θ": r"$\theta$", "λ": r"$\lambda$", "μ": r"$\mu$", "ρ": r"$\rho$", "σ": r"$\sigma$",
    "τ": r"$\tau$", "φ": r"$\phi$", "ϕ": r"$\phi$", "ω": r"$\omega$", "η": r"$\eta$", "κ": r"$\kappa$",
    "π": r"$\pi$", "ψ": r"$\psi$", "χ": r"$\chi$", "ξ": r"$\xi$", "ζ": r"$\zeta$", "ν": r"$\nu$",
    "Δ": r"$\Delta$", "Σ": r"$\Sigma$", "Ω": r"$\Omega$", "Φ": r"$\Phi$", "Γ": r"$\Gamma$",
    "Λ": r"$\Lambda$", "Π": r"$\Pi$", "Θ": r"$\Theta$", "Ψ": r"$\Psi$",
    "²": r"$^2$", "³": r"$^3$", "¹": r"$^1$", "⁻": r"$^-$", "₀": r"$_0$", "₁": r"$_1$", "₂": r"$_2$",
    "ᵢ": r"$_i$", "ⱼ": r"$_j$", "∼": r"$\sim$", "≪": r"$\ll$", "≫": r"$\gg$", "⇒": r"$\Rightarrow$",
    "∝": r"$\propto$", "′": "'", "∗": "*", "…": r"\ldots{}", " ": " ", " ": " ", " ": " ",
}


def tex(s):
    s = str(s)
    s = (s.replace("\\", r"\textbackslash{}").replace("&", r"\&").replace("%", r"\%")
          .replace("$", r"\$").replace("#", r"\#").replace("_", r"\_").replace("{", r"\{")
          .replace("}", r"\}").replace("~", r"\textasciitilde{}").replace("^", r"\textasciicircum{}")
          .replace("<", r"\textless{}").replace(">", r"\textgreater{}"))
    s = s.replace(r"\textbackslash\{\}", r"\textbackslash{}")
    s = s.replace("/", r"/\allowbreak{}").replace("-", r"-\allowbreak{}")
    return "".join(UNI.get(ch, ch) for ch in s)


def items(lst, n=None):
    lst = list(lst or [])[:n] if n else list(lst or [])
    return r"\newline ".join(r"$\bullet$\," + tex(x) for x in lst)


def bare_doi(d):
    return re.sub(r"^https?://(dx\.)?doi\.org/", "", d or "").strip()


def load():
    recs = {}
    for f in glob.glob(os.path.join(NOTES, "P[0-9][0-9].json")):
        j = json.load(open(f))
        recs[j["id"]] = j
    index = {x["id"]: x for x in json.load(open(os.path.join(NOTES, "papers_index.json")))}
    for i, x in index.items():
        if i not in recs:
            recs[i] = {"id": i, "year": x["year"], "authors": x["authors"],
                       "title": re.sub(r"\s*\([A-Z0-9-]+\)\s*$", "", x["title"]), "venue": x["venue"],
                       "doi": x["doi"], "similarity": x.get("relevance", 0), "group": "yellow",
                       "cluster": PENDING_CLUSTER.get(i, CLUSTERS[4][0]), "method_name": "",
                       "algorithm": [], "key_results": [], "gaps": ["PDF pending: not yet read"],
                       "_pending": True}
    ng = json.load(open(os.path.join(NOTES, "novelty_and_gaps.json")))
    return recs, ng


def density_tex():
    """The density-sweep table and its caption paragraph, computed from the Linux held-out runs."""
    from results_table import NODES, density_rows, lead_at, r2
    dr = density_rows()
    lines = [r"\begin{center}\small", r"\begin{tabular}{@{}l" + "c" * len(NODES) + r"@{}}\toprule",
             r"Delivery ratio (density sweep, ns-3; nodes) & " + " & ".join(map(str, NODES)) + r" \\\midrule"]
    for _, label, ours, m in dr:
        cells = [tex(label)] + [r2(m[n]) for n in NODES]
        if ours:
            cells = [r"\textbf{" + x + "}" for x in cells]
        lines.append(" & ".join(cells) + r" \\")
    lines[-1] += r"\bottomrule"
    lines += [r"\end{tabular}\end{center}"]
    def above():
        # from which network size do both of our configurations beat every baseline?
        ours = [m for _, _, o, m in dr if o]
        base = [m for _, _, o, m in dr if not o]
        ok = [n for n in NODES if min(x[n] for x in ours) > max(x[n] for x in base)]
        tail = [n for n in NODES if all(k in ok for k in NODES if k >= n)]
        return (f"From {tail[0]} nodes up both of our configurations deliver more than every baseline."
                if tail else "No single protocol leads at every size.")

    lead, top = lead_at(dr, 100)
    small = (f"{lead[0]} delivers most ({top:.2f})" if len(lead) == 1 else
             f"{' and '.join(lead)} are level (about {top:.2f})")
    have2026 = any(v.startswith(("lqt2or", "lqarp")) for v, *_ in dr)
    note = ("The two 2026 protocols are shown with and without the same implicit-ACK retransmission LAQR-E uses. "
            if have2026 else "The two 2026 protocols are still being evaluated on these seeds. ")
    lines.append(tex("Linux ns-3 runs without fading, evaluation seeds 0-9, 5 sources, 3 m/s "
                     "(ns3_eval_v2.csv, ns3_eval_er.csv, ns3_eval_pm.csv, ns3_eval_2026_heldout.csv). ") + tex(note) +
                 tex(f"{above()} At 100 nodes, where each hop has few candidates, {small}."))
    return "\n".join(lines)


def cluster_table(members):
    rows = []
    for r in members:
        name = tex(r.get("method_name") or "")
        tag = {"base": r"\textbf{BASE}", "green": "Close", "yellow": "Ref."}[r.get("group", "yellow")]
        rows.append(
            rf"P{r['id']:02d} & \textbf{{{name}}}\newline {r['year']}\newline {tag}, {r['similarity']} & "
            rf"{items(r.get('algorithm'), 3)} & {items(r.get('key_results'), 2)} & {items(r.get('gaps'), 2)} \\ \midrule"
        )
    return "\n".join(rows)


def main():
    recs, ng = load()
    allr = list(recs.values())
    read = [r for r in allr if not r.get("_pending")]
    base = recs[4]
    code = [r for r in read if str(r.get("code_available", "")).startswith("Yes")]
    years = [int(r["year"]) for r in allr]
    close = [r for r in allr if r.get("group") in ("base", "green")]

    L = []
    A = L.append
    A(r"""\documentclass[11pt,a4paper]{article}
\usepackage[margin=2cm]{geometry}
\usepackage{fontspec}
\usepackage{longtable,booktabs,array,xcolor,enumitem,hyperref,colortbl,tabularx}
\setmainfont{texgyretermes}[Extension=.otf,UprightFont=*-regular,BoldFont=*-bold,ItalicFont=*-italic,BoldItalicFont=*-bolditalic]
\setsansfont{texgyreheros}[Extension=.otf,UprightFont=*-regular,BoldFont=*-bold,ItalicFont=*-italic,BoldItalicFont=*-bolditalic]
\definecolor{base}{HTML}{BDD7EE}\definecolor{close}{HTML}{E2EFDA}\definecolor{refc}{HTML}{FFF2CC}
\definecolor{head}{HTML}{44546A}\definecolor{keep}{HTML}{C6EFCE}\definecolor{drop}{HTML}{F8CBAD}
\hypersetup{colorlinks,linkcolor=head,urlcolor=head}
\setlist{nosep,leftmargin=1.2em}
\setlength{\emergencystretch}{3em}\setlength{\parskip}{4pt}\setlength{\parindent}{0pt}
\renewcommand{\arraystretch}{1.15}
\newcolumntype{P}[1]{>{\raggedright\arraybackslash}p{#1}}
\begin{document}
\begin{titlepage}
\centering
{\large VIT Chennai \par}
\vspace{1.2cm}
{\Large\bfseries Review 0: Literature Survey and Research Gap\par}
\vspace{1cm}
{\LARGE\bfseries """ + tex(TITLE) + r"""\par}
\vspace{1.5cm}
{\large Amritha S (23BEC1368) \quad and \quad Yugeshwaran P (23BEC1404)\par}
\vspace{0.4cm}
{\large Guide: Dr.\ Sivakumar S\par}
\vspace{1.5cm}
\begin{tabular}{ll}
Papers in the survey & """ + str(len(allr)) + r""" \\
Read in full and annotated & """ + str(len(read)) + r""" \\
Close to our work & """ + str(len(close)) + r""" (base paper + """ + str(len(close) - 1) + r""" close) \\
Years covered & """ + f"{min(years)}--{max(years)}" + r""" \\
Clusters & """ + str(len(CLUSTERS)) + r""" \\
\end{tabular}
\vfill
{\small All survey data (one record per paper, annotated PDFs, Excel sheet) is in the project repository under \texttt{docs/literature\_survey/}.\par}
\end{titlepage}
\tableofcontents
\newpage
""")

    # 1. Problem
    A(r"""\section{The problem we work on}
Sensors on the sea floor send readings to buoys at the surface. Radio does not travel underwater, so nodes use sound: links run at a few kbit/s, sound travels at about 1{,}500\,m/s, packets collide easily, nodes drift with currents and batteries are rarely replaced. Packets therefore hop sensor to sensor, and at every hop the network must decide \emph{which neighbours should forward the packet}.

\emph{Opportunistic} (anypath) routing lets several neighbours act as candidate forwarders: the sender lists them in the header, each waits a holding time set by its rank, and the best one that received the packet forwards first while the others overhear it and cancel. Q-learning anypath routers such as QLFR (our base paper) learn the ranking. Two questions decide how well this works: \textbf{how likely is each candidate to receive the packet}, and \textbf{how many candidates does each hop need}. Both need per-candidate reception probabilities that remain correct when real MAC collisions happen. This survey asks what the literature already does about these two questions and what it leaves open.

\section{How the survey was done}
\begin{enumerate}
\item \textbf{Broad scan.} 155 entries on underwater routing, MAC, localisation, security, AUV data collection and simulators (2008--2026, mostly 2024--2026). Each entry was resolved against publisher metadata (DOI, arXiv, Crossref title match); 125 verified, 29 unverifiable entries dropped, 1 wrong link fixed.
\item \textbf{Focused list.} Papers from journals with impact factor $\geq 5$ (IEEE IoTJ, TMC, JSAC, TCOMM, TGCN, \emph{Computer Networks}, \emph{Ocean Engineering}, ACM CSUR \ldots), plus the classic baselines (DBR 2008, QELAR 2010, HydroCast 2010, VAPR 2013) and the newest 2026 competitors. Result: """ + str(len(allr)) + r""" papers, numbered P01--P""" + f"{max(recs):02d}" + r""".
\item \textbf{Full text.} PDFs obtained through the VIT Chennai library (myLOFT access to IEEE Xplore, ScienceDirect, SpringerLink and ACM DL). """ + str(len(read)) + r""" of """ + str(len(allr)) + r""" were read in full; """ + str(len(allr) - len(read)) + r""" (P36, P51; both reference-only) are still being obtained.
\item \textbf{One record per paper.} For each paper we recorded: method name, architecture, algorithm, problem, data source (simulator, channel model, dataset or sea trial), evaluation set-up, real results with the figure or table they come from, code and data availability, gaps, how our work fills them, and a similarity score to our work (0--100).
\item \textbf{Annotated PDFs.} Every PDF was highlighted: \colorbox{yellow!60}{method}, \colorbox{green!25}{data source}, \colorbox{blue!20}{results}, \colorbox{orange!40}{gaps we exploit}, with a note on each highlight and a summary note on page 1. The base paper carries """ + "69" + r""" annotations, covering every equation and parameter we use.
\item \textbf{Verification pass.} Each record was re-checked against its PDF: method names, algorithm steps and every reported number (with its figure/table) were confirmed, and wrong entries were corrected.
\item \textbf{Clustering and scoring.} Each paper was placed in one of eight clusters by what its method does. Papers with similarity $\geq 60$ are \colorbox{close}{close to our work}; the rest are \colorbox{refc}{reference only}; the base paper is \colorbox{base}{blue}.
\end{enumerate}
\begin{center}\small
\begin{tabular}{@{}ll@{}}\toprule
Similarity & Meaning \\\midrule
90--100 & Q-learning/RL anypath routing for UASNs that learns links or sizes candidate sets \\
70--89 & RL/Q-learning UASN routing, or opportunistic routing with link-quality modelling \\
50--69 & Non-RL underwater routing baselines, simulators, routing surveys \\
30--49 & MAC, cross-layer, energy, data collection touching routing \\
$<30$ & Underwater work with little to do with routing \\\bottomrule
\end{tabular}\end{center}
""")

    # 3. Clusters overview
    A(r"""\section{The survey by cluster}
\subsection{Overview}
\begin{center}\small
\begin{longtable}{@{}P{5.2cm}rrP{7.8cm}@{}}\toprule
Cluster & Papers & Close & Typical gap \\\midrule\endhead
""")
    for name, what, miss in CLUSTERS:
        m = [r for r in allr if r.get("cluster") == name]
        c = sum(1 for r in m if r.get("group") in ("base", "green"))
        A(rf"{tex(name)} & {len(m)} & {c} & {tex(miss)} \\")
    A(rf"\midrule Total & {len(allr)} & {len(close)} & \\ \bottomrule" + "\n\\end{longtable}\\end{center}\n")
    A(r"Each table below lists, per paper: the method's own name, year, group and similarity; its core algorithm; its real reported results (with the figure or table they come from); and its main gaps. Full records, with architecture, data source and code availability, are in the Excel sheet.")

    for k, (name, what, miss) in enumerate(CLUSTERS, 1):
        m = [r for r in allr if r.get("cluster") == name]
        m.sort(key=lambda r: (r.get("group") != "base", -int(r["similarity"]), -int(r["year"])))
        A(rf"\subsection{{Cluster {k}: {tex(name)} ({len(m)} papers)}}")
        A(tex(what) + r" \textit{Typical gap:} " + tex(miss))
        A(r"""{\footnotesize
\begin{longtable}{@{}P{0.9cm}P{2.0cm}P{4.2cm}P{4.1cm}P{4.1cm}@{}}\toprule
\# & Method & Algorithm & Real results & Gaps \\\midrule\endhead""")
        A(cluster_table(m))
        A(r"\end{longtable}}")

    # 4. Base paper
    A(r"""\section{Base paper: QLFR}
\textbf{""" + tex(base["authors"]) + r"""}, ``""" + tex(base["title"]) + r"""'', \emph{""" + tex(base["venue"]) + r"""}, DOI """ + tex(bare_doi(base["doi"])) + r""".

\textbf{Why we chose it}
\begin{itemize}""" + "".join(r"\item " + tex(x) for x in base.get("base_justification", [])) + r"""\end{itemize}
\textbf{How it works}
\begin{itemize}""" + "".join(r"\item " + tex(x) for x in base.get("algorithm") or base["method"]) + r"""\end{itemize}
\textbf{Its gaps}
\begin{itemize}""" + "".join(r"\item " + tex(x) for x in base["gaps"]) + r"""\end{itemize}
\textbf{How we beat it (ns-3, real MAC)}
\begin{itemize}""" + "".join(r"\item " + tex(x) for x in base.get("how_we_beat", [])) + r"""\end{itemize}
Our re-implementation matches its published delay within 0.005--0.022\,s. Independent support: PCQR (P19, IEEE IoTJ 2026) re-implements QLFR in ns-3 with CSMA collisions and also finds its delivery falls (about 0.53 at 50 nodes).
""")

    # 5. What we learned
    A(r"""\section{What we learned from the survey}
\begin{enumerate}
\item \textbf{Learning-based routing is the most active line}, and most new protocols add terms to a Q-learning reward (energy, depth, link quality, voids). Holding-time anypath forwarding, from DBR (2008) through QLFR (2021) to LQ-T2OR (2026), is the dominant forwarding style.
\item \textbf{Link quality is rarely measured.} Most papers compute it from a channel formula (Thorp + BPSK), an offline table or beacons. A formula cannot see a collision. P02 shows the effect directly: with the same link model for every protocol, its gain over RLOR shrinks to about 1\%.
\item \textbf{Most evaluations have no MAC layer.} Custom MATLAB/Python simulators with i.i.d.\ error rates dominate; where a MAC is added (P19, Aqua-Sim FG with CSMA) QLFR's delivery falls sharply.
\item \textbf{Learning from overheard data traffic exists, but only for one next hop or by receiver counting.} QELAR (2010), IR2P (2026) and CAMP (2025) use the designated next hop's overheard forward as an implicit ACK; CARMA (2019) counts all packets overheard from each neighbour and ships the estimates back in headers. None attributes one forward to the ranks of several candidates.
\item \textbf{Candidate-set sizing to a reliability target is already known} (BGOR 2025, CARMA 2019, CAMP 2025, ORDT 2023), but always with $1-\prod(1-p_i)$, i.e.\ independent candidate losses. No surveyed paper measures or models losses shared by all candidates.
\item \textbf{Duplicate forwarding by hidden candidates is a known problem} (DBR, HydroCast, VAPR, ORDT, TROR, LQ-T2OR); fixes need two-hop maps, extra packets, special geometry or hardware.
\item \textbf{Reproducibility is poor.} Only """ + str(len(code)) + r""" of """ + str(len(read)) + r""" papers release code (""" + ", ".join(tex(f"P{r['id']:02d}") for r in code) + r"""); none releases routing code. Many test 40--100 static nodes against old baselines.
\end{enumerate}
""")

    # 6. Gaps
    A(r"""\section{Research gaps we target}
{\small
\begin{longtable}{@{}P{0.7cm}P{3.9cm}P{2.2cm}P{4.3cm}P{4.2cm}@{}}\toprule
\# & Gap & Papers & How our work fills it & How much better (ns-3) \\\midrule\endhead
""")
    for g in ng["gaps"]:
        A(rf"{g['id']} & {tex(g['gap'])} & {tex(', '.join(g['papers']))} & {tex(g['ours'])} & {tex(g['how_much'])} \\ \midrule")
    A(r"\end{longtable}}")

    # 7. Our work and novelty
    A(r"""\section{Our work: LAQR-E}
\textbf{Title.} """ + tex(TITLE) + r"""

\textbf{What it is.} LAQR-E (Link-Aware Q-learning Anypath Routing, Enhanced) keeps QLFR's Q-learning ranking and holding-time forwarding and changes how each hop's candidate list is built:
\begin{enumerate}
\item \textbf{Link estimation from the order of overheard forwards.} When a packet is forwarded, the sender hears which candidate forwarded first. That candidate received the packet; every better-ranked candidate did not (it would have forwarded earlier); worse-ranked candidates are censored (unknown). These outcomes update a per-neighbour reception estimate, with a bias correction from transmission counters already carried in beacons. No extra packet or header byte is needed, and the estimate counts data-time collisions.
\item \textbf{Per-hop candidate list} sized to a reliability target $\rho$ (0.95 for energy, 0.995 for reliability) from those estimates, instead of QLFR's one global length.
\item \textbf{One implicit-ACK retransmission} with a randomised timeout, routing state carried in data headers, beacons every second round.
\item \textbf{Duplicate control}: audibility gating (a candidate that cannot hear its better-ranked peers declines, released by the sender's retry) and progress memory (ignore copies already heard further ahead).
\end{enumerate}
\textbf{Evaluation.} ns-3.44 UAN module: Thorp loss, ambient noise, ALOHA and UanMacCw MAC with real collisions, Rician/Rayleigh fading calibrated on measured sea-trial channels (Underwater Acoustic Channel Library), 3-D random-walk mobility, 100--500 nodes, 5 sinks. Baselines: QLFR, QLFR+R, QLFR-SR, QLAR (2025), LQ-T2OR (2026), LQARP (2026), DBR. Settings fixed on development seeds; results on held-out seeds with paired 95\% confidence intervals.

""" + density_tex() + r"""
Across the final evaluation LAQR-E is never worse than QLFR in 64 paired comparisons, delivers 15--51 points more than QLAR, and at the fading measured on real channels is never worse than any baseline. Its costs: up to about 2\,s more delay and a shorter first-node lifetime under heavy load.

\subsection{Novelty: what we claim and what we do not}
After reading every paper we keep only the contributions that no surveyed paper already makes.
""")
    for c in ng["contributions"]:
        A(r"\begin{center}\colorbox{keep}{\parbox{0.96\textwidth}{\textbf{" + tex(c["id"] + ". " + c["name"]) +
          r"} \hfill \textit{" + tex(c["verdict"]) + r"}}}\end{center}")
        A(r"\textbf{Claim}\begin{itemize}" + "".join(r"\item " + tex(x) for x in c["claim"]) + r"\end{itemize}")
        A(r"\textbf{Closest prior work}\begin{itemize}" +
          "".join(r"\item \textbf{" + tex(a) + "}: " + tex(b) for a, b in c["prior"]) + r"\end{itemize}")
        A(r"\textbf{Why it is still new}\begin{itemize}" + "".join(r"\item " + tex(x) for x in c["why_new"]) + r"\end{itemize}")
        A(r"\textit{Not claimed:} " + tex(c["not_claimed"]))
    for d in ng["dropped"]:
        A(r"\begin{center}\colorbox{drop}{\parbox{0.96\textwidth}{\textbf{" + tex(d["name"]) +
          r"} \hfill \textit{" + tex(d["verdict"]) + r"}}}\end{center}")
        A(r"\begin{itemize}" + "".join(r"\item " + tex(x) for x in d["why"]) + r"\end{itemize}")
        A(r"\textit{Kept as:} " + tex(d["kept_as"]))

    A(r"""\section{Next steps}
\begin{itemize}
\item Obtain and read P36 and P51 (both reference-only).
\item Report implicit-ACK accuracy against ground truth in the paper (HydroCast notes passive overhearing can be unreliable).
\item Re-frame the paper's contribution list around N1 and N2; describe per-hop sizing, retry and duplicate control as components, citing BGOR, CARMA, DBR, HydroCast and LQ-T2OR.
\item Extend the baseline set where code or full specification allows (CARMA, BGOR).
\end{itemize}
""")

    # Appendix: paper list
    A(r"""\appendix
\section{All papers in the survey}
{\footnotesize
\begin{longtable}{@{}P{0.9cm}P{0.8cm}P{14.3cm}@{}}\toprule
\# & Year & Reference \\\midrule\endhead
""")
    for r in sorted(allr, key=lambda r: r["id"]):
        col = {"base": "base", "green": "close", "yellow": "refc"}[r.get("group", "yellow")]
        note = r" \textit{(PDF pending)}" if r.get("_pending") else ""
        A(rf"\cellcolor{{{col}}}P{r['id']:02d} & {r['year']} & {tex(r['authors'])}, ``{tex(r['title'])}'', \emph{{{tex(r['venue'])}}}, DOI {tex(bare_doi(r['doi']))}.{note} \\")
    A(r"\bottomrule\end{longtable}}")
    A(r"\end{document}")

    texf = os.path.join(HERE, "Review0_Literature_Survey_Report.tex")
    open(texf, "w").write("\n".join(L))
    if shutil.which("tectonic"):
        subprocess.run(["tectonic", "--keep-logs", texf], cwd=HERE, check=True)
    else:  # same output with a TeX Live install (fontspec needs XeLaTeX)
        subprocess.run(["latexmk", "-xelatex", "-interaction=nonstopmode", "-halt-on-error", texf],
                       cwd=HERE, check=True, stdout=subprocess.DEVNULL)
        subprocess.run(["latexmk", "-c", texf], cwd=HERE, check=True, stdout=subprocess.DEVNULL)
    print("wrote", texf.replace(".tex", ".pdf"))


if __name__ == "__main__":
    main()
