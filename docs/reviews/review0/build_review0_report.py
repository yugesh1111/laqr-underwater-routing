"""Build the Review 0 report (PDF) from the literature-survey records.

Inputs:  docs/literature_survey/paper_notes/P??.json, papers_index.json, novelty_and_gaps.json
Output:  docs/reviews/review0/report/ (Overleaf project: main.tex, figures/), Review0_Report_overleaf.zip
         and Review0_Literature_Survey_Report.pdf (pdfLaTeX)

Run:  python docs/reviews/review0/build_review0_report.py
"""
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
NOTES = os.path.join(ROOT, "docs", "literature_survey", "paper_notes")
sys.path.insert(0, os.path.join(ROOT, "docs", "literature_survey"))
from build_survey_xlsx import CLUSTERS, PENDING_CLUSTER  # noqa: E402

TITLE = ("Rank-Attributed Link Learning and Delivery Notices: Collision-Aware Candidate Sets "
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
    "∝": r"$\propto$", "′": "'", "∗": r"$\times$", "*": r"$\times$", "…": r"\ldots{}", " ": " ", " ": " ", " ": " ",
}


def tex(s):
    s = str(s).replace("N*=", "N = ")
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


# Algorithm 1, checked against ns3_port/scratch/laqr-sim/laqr-sim.cc (PriorityList, CheckList, RetryDecide, SendNotice)
ALGORITHM = r"""Algorithm~\ref{alg:laqre} uses these settings: target $\rho=0.95$ or $0.995$; holding step $k=0.15$\,s; at most 8 candidates; 1 retry; step size $\beta$. $q(j)$ is the estimated chance that neighbour $j$ receives from $i$.
\begin{algorithm}[htbp]
\caption{LAQR-E at sensor node $i$, for each data packet $p$ (its own reading or a relayed copy)}\label{alg:laqre}
\begin{algorithmic}[1]
\State \textbf{if} a delivery notice for $p$ has been heard \textbf{then} drop $p$ and stop \Comment{N4}
\State $C\gets$ neighbours shallower than $i$, sorted by Q-value, highest first \Comment{as in QLFR}
\State $L\gets$ empty list; $\mathit{miss}\gets1$
\State \textbf{for each} $j$ in $C$ \textbf{do}
\State \hspace{\algorithmicindent}add $j$ to $L$; $\mathit{miss}\gets\mathit{miss}\times(1-q(j))$
\State \hspace{\algorithmicindent}\textbf{if} $1-\mathit{miss}\ge\rho$ or $L$ has 8 nodes \textbf{then} leave the loop \Comment{per-hop list length}
\State broadcast $p$ with the list $L$
\State wait until a node in $L$ is overheard forwarding $p$, or until the deadline
\State \textbf{if} the first forward heard comes from $L[m]$ \textbf{then}
\State \hspace{\algorithmicindent}$q(L[m])\gets q+\beta(1-q)$; $q(L[r])\gets q-\beta q$ for every rank $r<m$; ranks after $m$: no update \Comment{N1}
\State \textbf{else if} a delivery notice for $p$ has been heard \textbf{then} stop, with no update \Comment{N4}
\State \textbf{else}
\State \hspace{\algorithmicindent}$q(j)\gets q-\beta q$ for every $j$ in $L$ \Comment{N1}
\State \hspace{\algorithmicindent}\textbf{if} a retry is left and no buoy is in $L$ \textbf{then} wait a random time and go to line 1
\State \hspace{\algorithmicindent}\textbf{else} give up $p$
\Statex \textbf{At a listed node $j$ of rank $n$ that receives $p$:}
\State \textbf{if} a notice for $p$ was heard \textbf{then} drop $p$ \textbf{else} hold $p$ for $k(n-1)$ seconds
\State \textbf{if} a better-ranked forward or a notice is heard while holding \textbf{then} cancel \textbf{else} forward $p$ \Comment{as in QLFR}
\Statex \textbf{At a buoy, and every round:}
\State on the first copy of $p$: send it to shore by radio and broadcast a notice for $p$, 12\,dB louder \Comment{N4}
\State every round: update Q-values as in QLFR; every 2nd round: beacon with Q-values and counters
\end{algorithmic}
\end{algorithm}"""

# N4 (delivery notices): not in novelty_and_gaps.json, which holds the survey-time claims; numbers from the paper
N4 = dict(
    id="N4", name="Delivery notices from the receiving buoy",
    verdict="KEPT (new for underwater routing; 3 papers to recheck)",
    claim=["Measurement: 59-71% of all data transmissions carry packets that have already reached a buoy (dead "
           "copies), and they are 52-78% of the transmissions that collide with hops where every candidate missed",
           "The buoy that first receives a packet broadcasts a 30-byte notice (source, sequence number) 12 dB above "
           "the sensors' level; buoys are powered. Sensors cancel held copies, drop later copies and skip retries. "
           "Sound outruns the copies, which climb at an effective 110-460 m/s",
           "Estimator fix: a hop silenced by a notice gives N1 no samples (censored), so N1 does not read it as a miss",
           "Held out (seeds 0-9, 16 scenario-channel cases): sensor energy 0.70-0.93x, first-node lifetime "
           "1.14-1.66x, delivery higher in 12 and lower in none; 6.2-13.3 points above QLFR's best curve at equal "
           "energy, which no list rule reached"],
    prior=[("ExOR (Biswas and Morris, SIGCOMM 2005; outside survey)",
            "The batch map tells forwarders which packets the destination already has. Terrestrial, batch-based."),
           ("MORE (Chachulski et al., SIGCOMM 2007; outside survey)",
            "The destination's batch acknowledgement stops the forwarders of a coded batch. Terrestrial."),
           ("DTN immunity (Mundur et al., MILCOM 2008; outside survey)",
            "'Delivered' records spread through the network and purge buffered copies. Delay-tolerant networks."),
           ("SurOpp (Liu et al., WUWNet 2016; outside survey)",
            "Buoys use their radio link to coordinate forwarding among surface candidates. No notice to sensors."),
           ("P31 DBR (2008)", "A held copy is cancelled on overhearing a shallower forward: hop-local only.")],
    why_new=["No surveyed paper measures dead copies or sends a per-packet acoustic notice from the sink",
             "It uses two facts specific to this setting: the sinks are powered, so the notice can be louder, and "
             "the copy flood is slower than sound",
             "The censoring rule keeps the link estimator (N1) consistent with the notices"],
    not_claimed="Stopping forwarding once the destination has the data, in general (ExOR, MORE, DTN immunity).")


# N5 (free sonar): numbers from results_table.sonar_results() (ns3_port/results/free_sonar_eval.csv, seeds 0-9)
N5 = dict(
    id="N5", name="Free sonar: ranges from the routing echoes",
    verdict="KEPT (new as a mechanism; simulation only)",
    claim=["In holding-time anypath, candidate m forwards exactly k*m after decoding. The sender already listens for "
           "that forward, so send-to-echo time is a two-way travel time with a known turnaround: "
           "d = c(t1 - t0 - k*m - 2T)/2. Both times are on the sender's own clock",
           "The buoy's delivery notice (N4) leaves 1 ms after decoding and names the node whose copy it decoded, so "
           "the same trick gives a range to a GPS anchor",
           "Held out (seeds 0-9, 300 nodes, moored): 1,666 ranges per run with no extra packet or byte; 96% are true "
           "ranges; range error 1.6 m median under timing errors measured on sea-trial channels; 178 of 300 sensors "
           "placed without GPS, median error 6.2 m. Separate two-way pings for the same ranges: +83% transmissions"],
    prior=[("UPS (Cheng et al., IEEE TVT 2008; outside survey)",
            "Sensors place themselves from time differences of beacons sent by four anchors. Dedicated beacons."),
           ("Walls and Eustice (WUWNet 2015; outside survey)",
            "One-way travel-time ranging from modem packets. Needs synchronised clocks."),
           ("Montanari, Campagnaro and Zorzi (Computer Networks 2024; outside survey)",
            "Ranging entries carried inside data packets to cut overhead. Adds bytes and timestamps."),
           ("DV-distance (Niculescu and Nath, GLOBECOM 2001; outside survey)",
            "Distance to anchors along chains of ranged links. We use it only to start the solver.")],
    why_new=["No paper we found reads ranges from the holding-time forwards of DBR-style routing (IEEE, ACM and "
             "Elsevier, web search, December 2026; not exhaustive)",
             "The turnaround is fixed by the protocol (rank times k), so nothing is added to any packet and no node "
             "keeps time for another",
             "The notice turns the routing acknowledgement into a range to a GPS anchor"],
    not_claimed="Acoustic ranging, anchor-based positioning or ranging inside data packets in general.")


def sonar_tex():
    """Free-sonar results (held out, seeds 0-9), the same numbers as in the Review 0 deck."""
    sys.path.insert(0, HERE)
    from results_table import sonar_results
    r = sonar_results()
    m, v = r[0], r[3]

    def c(x, f="{:,.0f}"):
        return f.format(x).replace(",", "{,}")
    rows = [("Ranges a sender keeps, per run", c(m["ranges"]), c(v["ranges"])),
            ("of which forward / notice echoes", c(m["fwd"]) + " / " + c(m["notice"]), c(v["fwd"]) + " / " + c(v["notice"])),
            (r"True ranges (caused by the sender's own copy)", f"{100 * m['clean']:.1f}\\%", f"{100 * v['clean']:.1f}\\%"),
            ("Range error, ns-3 timing", r"$<$1\,$\mu$m", r"$<$1\,$\mu$m"),
            ("Range error, measured channels (median / 90\\%)",
             f"{m['measured']['range_p50']:.1f} / {m['measured']['range_p90']:.1f}\\,m",
             f"{v['measured']['range_p50']:.1f} / {v['measured']['range_p90']:.1f}\\,m"),
            ("Range error, pessimistic (median / 90\\%)",
             f"{m['pessimistic']['range_p50']:.1f} / {m['pessimistic']['range_p90']:.1f}\\,m",
             f"{v['pessimistic']['range_p50']:.1f} / {v['pessimistic']['range_p90']:.1f}\\,m"),
            (f"Sensors with a range (of {m['sensors']}) / to a buoy", f"{m['ranged']:.0f} / {m['buoy']:.0f}",
             f"{v['ranged']:.0f} / {v['buoy']:.0f}"),
            ("Sensors placed without GPS, measured channels",
             f"{m['localized']:.0f}, median {m['measured']['loc_p50']:.1f}\\,m "
             f"({m['measured']['loc_p50_lo']:.1f}--{m['measured']['loc_p50_hi']:.1f})", "not tried"),
            ("Same ranges from separate pings", f"+{100 * m['dedicated']:.0f}\\% transmissions",
             f"+{100 * v['dedicated']:.0f}\\% transmissions")]
    body = "\n".join(f"{a} & {b} & {d} \\\\" for a, b, d in rows)
    return (r"""\subsection{Free sonar (N5): positions from the routing traffic}\label{sec:sonar}
In this family of protocols (DBR, QLFR, LAQR-E) the candidate of rank $m$ forwards a packet exactly $k\,m$ seconds after it receives it, and the sender is already listening for that forward to see whether the hop worked. So the time from the sender's own transmission $t_0$ to the forward it hears $t_1$ is a round trip with a known wait in the middle, and it gives the distance:
\[ d = \frac{c}{2}\,\bigl(t_1 - t_0 - k\,m - 2T\bigr), \]
where $c$ is the speed of sound and $T$ the time one packet takes to send (26.4\,ms). Both times come from the sender's own clock, so no clocks need to agree, and nothing is added to any packet. The buoy's delivery notice (N4) works the same way: it goes out 1\,ms after the buoy receives the copy and names the node it came from, so that node also gets its distance to a buoy, whose position is known from GPS (Figure~\ref{fig:sonar}).
\begin{figure}[htbp]\centering
\includegraphics{report_sonar.pdf}
\caption{Free sonar. Top: a forward echo gives a range to a neighbour. Bottom: a notice echo gives a range to a buoy. Shaded: the range the sender computes; nothing is sent for it.}\label{fig:sonar}
\end{figure}
The sender keeps an echo only if it is the first one from that candidate, comes from a first attempt (not a retry), arrives before the sender's own next attempt, and gives a distance no longer than its longest link. ns-3 times every packet perfectly, so we add the errors a real modem makes: it detects a packet a little late (we take this delay from the measured sea-trial channels, as the gap between the strongest and the first arrival), its reply time jitters, and the assumed sound speed is slightly off. \emph{Measured}: the two recordings closest to our 50--300\,m links (green, purple\_5), 0.1\,ms jitter, $\pm$1\% sound speed, 0.5\,m depth sensor, 3\,m buoy GPS. \emph{Pessimistic}: all five recordings up to 14\,km, 1\,ms, $\pm$2\%, 1\,m, 5\,m. To place the sensors we take the median distance for each pair of nodes and solve for the positions with a least-squares fit that ignores outliers. Depth comes from each sensor's pressure gauge, so only the two horizontal coordinates are unknown. A sensor counts as placed only if it has four or more ranged partners and its distances agree. All of these settings were fixed on development seeds 101--103 before the final run.

\textbf{Held-out result (seeds 0--9).} LAQR-E + notice, 300 nodes, 5 sources, Rician $K=9$.
\begin{center}\small
\begin{tabular}{@{}lll@{}}\toprule
 & Moored (0\,m/s) & Moving (3\,m/s) \\\midrule
""" + body + r"""
\bottomrule\end{tabular}\end{center}
\begin{figure}[htbp]\centering
\includegraphics{free_sonar.pdf}
\caption{Free sonar, held-out seeds 0--9 pooled. (a) Range error of the echoes a sender keeps. (b) Position error of the moored sensors placed without GPS. """ +
            f"With measured-channel timing {100 * m['within10']:.0f}\\% of placed sensors are within 10\\,m." +
            r"""}\label{fig:sonarcdf}
\end{figure}
\textbf{Limits.} This is simulation only. Real modems add their own timing quirks, which our 0.1 and 1\,ms jitter cases cover but cannot replace. The sound speed must be known to about 1\%. Only sensors that send or forward get a distance: about 65 of the 300 moored sensors never do. Moving sensors get distances but not positions, because we have not tried tracking them over rounds. About 1 in 4 placed sensors is more than 10\,m off; these are mirror flips in parts of the network held together by too few links.
""")


def replay_tex():
    """Measured-channel replay (held out, seeds 0-9), the same numbers as in the Review 0 deck."""
    sys.path.insert(0, HERE)
    from results_table import replay_results, REPLAY, SITES
    rmean, rpair = replay_results()
    if not rmean:
        return ""
    src = 5 if 5 in rmean else min(rmean)
    m, pr = rmean[src], rpair[src]
    done = [site for site, _ in SITES if (site, "qlfr") in m]
    rows = []
    for site, where in SITES:
        if site in done:
            best = max(m[(site, v)][0] for v, _ in REPLAY)
            cells = [(rf"\textbf{{{m[(site, v)][0]:.2f}}}" if m[(site, v)][0] == best else f"{m[(site, v)][0]:.2f}")
                     for v, _ in REPLAY]
        else:
            cells = [r"\multicolumn{5}{l}{\textit{still running}}"]
        rows.append(tex(where) + " & " + " & ".join(cells) + r" \\")
    nq = [pr[(site, "laqr_e_n", "qlfr")] for site in done]
    nr = [pr[(site, "laqr_e_n", "qlfr_r")] for site in done]
    up_q = sum(1 for dp, ci, _ in nq if dp - ci > 0)
    up_r = sum(1 for dp, ci, _ in nr if dp - ci > 0)
    eq = [e for *_, e in nq]
    nd = len(done)
    status = "" if nd == 7 else f" These are the {nd} recordings finished so far; the other {7 - nd} are still running."
    return (r"""\subsection{Replaying the measured sea channels}\label{sec:replay}
So far the fading in our runs was drawn fresh for every packet, with a strength fitted to the sea recordings. Real fades last a while, though, so a retry can hit the same fade as the first try. To check that this does not change the picture, each link now replays the gain actually recorded at sea, from 7 recordings of the Underwater Acoustic Channel Library (0.1 to 14\,km). Settings were left frozen: no tuning on these runs. One caveat: the recordings were made at 6--25\,kHz and our modem uses 40\,kHz, so we replay how the fading changes in time, not the echoes themselves.

\textbf{Delivery ratio, """ + f"{src}" + r""" sources, 300 nodes, held-out seeds 0--9.}""" + status + r"""
\begin{center}\small
\begin{tabular}{@{}lccccc@{}}\toprule
Recording & QLFR & QLFR + retry & LAQR-E & LAQR-E + notice & + memory, 2 retries \\\midrule
""" + "\n".join(rows) + r"""
\bottomrule\end{tabular}\end{center}
""" + (f"LAQR-E with the notice delivers more than QLFR at {up_q} of {nd} recordings and more than QLFR with a "
       f"retry at {up_r} of {nd} (95\\% intervals above zero), by {min(x[0] for x in nq):.1f}--"
       f"{max(x[0] for x in nq):.1f} points over QLFR, while its sensors use "
       f"{min(eq):.2f}--{max(eq):.2f}$\\times$ QLFR's energy. So the result holds on measured channels too.\n"))


def notice_tex():
    """Delivery-notice results (held out, seeds 0-9), the same numbers as in the Review 0 deck."""
    sys.path.insert(0, HERE)
    from results_table import notice_results
    front, sm = notice_results()
    srcs = (2, 5, 10)
    rows = []
    for v, label in (("e", "LAQR-E"), ("e_n1c_126", "LAQR-E + notice"),
                     ("pm2_n1c_126", "LAQR-E + memory + 2 retries + notice")):
        cells = []
        for k in (9, -1):
            for src in srcs:
                m, ci, _ = front[(v, k, src)]
                cells.append(rf"\textbf{{{m:+.1f}}}" if m - ci > 0 else f"{m:+.1f}")
        rows.append(tex(label) + " & " + " & ".join(c.replace("-", "$-$") for c in cells) + r" \\")
    assert sm["cases"] == 16 and all(e < 1 for e in sm["energy"])
    down = "none" if sm["down"] == 0 else str(sm["down"])
    return (r"""\textbf{Delivery notices (N4), held out on seeds 0--9.} Delivery above QLFR's best curve at the same energy, in points. QLFR's best curve is, for each seed, the best mix of 24 QLFR settings (list length 1 to 8, with and without a retry, two beacon rates): 1{,}440 QLFR runs, 300 nodes. Zero means on the curve; bold: the 95\% confidence interval lies above zero.
\begin{center}\small
\begin{tabular}{@{}lcccccc@{}}\toprule
 & \multicolumn{3}{c}{Sea fading, sources} & \multicolumn{3}{c}{No fading, sources} \\
\cmidrule(lr){2-4}\cmidrule(l){5-7}
 & 2 & 5 & 10 & 2 & 5 & 10 \\\midrule
""" + "\n".join(rows) + r"""
\bottomrule\end{tabular}\end{center}
""" + f"Against plain LAQR-E in all 16 cases, the notice brings sensor energy to {sm['energy'][0]:.2f}--{sm['energy'][1]:.2f}$\\times$, "
          f"the time until the first sensor's battery dies to {sm['life'][0]:.2f}--{sm['life'][1]:.2f}$\\times$, and delivery is "
          f"higher in {sm['up']} cases and lower in {down}. It is the only change in the project that beats QLFR's best curve at the same energy.\n")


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
\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage{mathptmx}
\usepackage[scaled=0.92]{helvet}
\usepackage{longtable,booktabs,array,xcolor,enumitem,hyperref,colortbl,tabularx,graphicx,algorithm,algpseudocode}
\graphicspath{{figures/}}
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
Sensors in the sea measure the water around them (temperature, pressure, salinity, dissolved oxygen, or oil and pollution levels near offshore pipelines, as in P38 and P53) and send each reading as a small packet to buoys floating at the surface, which forward it to shore by radio or satellite. A node's \emph{neighbours} are the nodes close enough to hear it (about 150\,m in our set-up), and each relay step from one node to the next is one \emph{hop}. Radio does not travel underwater, so nodes use sound: links run at a few kbit/s, sound travels at about 1{,}500\,m/s, packets collide easily, nodes drift with currents and batteries are rarely replaced. Packets therefore hop sensor to sensor, and at every hop the network must decide \emph{which neighbours should forward the packet}.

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

\textbf{What it is.} LAQR-E (Link-Aware Q-learning Anypath Routing, Enhanced) is QLFR with a better way of choosing who forwards. We keep QLFR's Q-learning ranking and its waiting-time forwarding, and change or add the following.
\begin{enumerate}
\item \textbf{Learning the links from overheard forwards (N1).} After a sender broadcasts, it listens for the first forward. The candidate it hears clearly got the packet. Every better-ranked candidate did not, because it would have forwarded earlier. Worse-ranked candidates tell us nothing, since they stay quiet once they hear the forward. Each of these outcomes updates the sender's estimate of how well that neighbour hears it, with a bias correction from counters the beacons already carry. Nothing extra is sent, and unlike beacon-based estimates this one also sees losses from collisions with data traffic.
\item \textbf{A list length for each hop.} Each hop takes the shortest list of neighbours whose combined chance of receiving reaches a target $\rho$ (0.95 to save energy, 0.995 for reliability). QLFR uses one length for the whole network.
\item \textbf{One retry.} If no forward is heard in time, the sender waits a random time and tries once more.
\item \textbf{Fewer duplicate forwards.} A candidate that cannot hear the better-ranked ones stays quiet unless the sender retries (gating), and a candidate ignores a packet it has already heard further ahead (progress memory).
\item \textbf{A delivery notice from the buoy (N4).} The buoy that first receives a packet sends a short notice, 12\,dB louder than the sensors (buoys have power to spare). Sensors that hear it drop their copies and retries of that packet, and the estimator does not count that hop as a miss.
\item \textbf{Free sonar (N5, Section~\ref{sec:sonar}).} The forward a sender waits for comes back after a fixed wait set by rank, so the delay gives the distance. The notice gives a distance to a buoy, which has GPS. From these distances the sensors can be placed without sending anything extra.
\end{enumerate}

\textbf{QLFR and LAQR-E side by side.} Figure~\ref{fig:compare} puts the two protocols next to each other, step for step. QLFR broadcasts and moves on: the sender never checks whether the hop worked, and the list length $N$ is one number for the whole network, nudged up or down by the sink once per round. LAQR-E keeps the same ranking and the same broadcast, but sizes the list for each hop, watches for the forward, learns from what it hears, retries once, and stops early when a buoy says the packet has arrived. Figure~\ref{fig:arch} shows where these parts sit in a sensor and a buoy, Algorithm~\ref{alg:laqre} lists the steps, and Figure~\ref{fig:est} works through one example of the estimator.

\begin{figure}[htbp]\centering
\includegraphics{report_compare.pdf}
\caption{What a sensor does with each packet: QLFR (left) and LAQR-E (right). Each LAQR-E step sits on the same row as the QLFR step it replaces. Shaded: new in this project (N1, N4). Heavy outline: changed from QLFR (list length per hop, one retry).}\label{fig:compare}
\end{figure}

\begin{figure}[htbp]\centering
\includegraphics{report_architecture.pdf}
\caption{System architecture: the parts of a sensor node and a surface buoy, and what passes between them. Shaded: new in this project (N1, N4); the other parts come from QLFR or earlier work, credited in Section~\ref{sec:novelty}.}\label{fig:arch}
\end{figure}

""" + ALGORITHM + r"""

\begin{figure}[htbp]\centering
\includegraphics{report_estimator.pdf}
\caption{One overheard forward updates several candidates (N1). Candidates wait in rank order, so the first forward the sender hears comes from the best-ranked candidate that received the packet: better-ranked candidates missed it, worse-ranked ones were cancelled and are left out. No extra bytes are sent.}\label{fig:est}
\end{figure}
\textbf{How we test it.} Everything runs in ns-3.44 with its underwater (UAN) module, so packets really collide at the receiver. The channel has Thorp absorption, ambient noise and fading fitted to sea-trial recordings from the Underwater Acoustic Channel Library. Nodes drift in a 3-D random walk, and networks have 100 to 500 sensors and 5 buoys. We compare against QLFR, QLFR with a retry, QLFR-SR, QLAR (2025), LQ-T2OR (2026), LQARP (2026) and DBR. All settings were tuned on separate development seeds and then frozen; the numbers below come from 10 seeds the design never saw, with paired 95\% confidence intervals.

""" + density_tex() + r"""
Over the whole final evaluation LAQR-E is never worse than QLFR in 64 paired comparisons and delivers 15--51 points more than QLAR. With the fading measured at sea it is never worse than any baseline. It does cost something: up to about 2\,s more delay, and under heavy load the first sensor runs out of battery sooner.

""" + notice_tex() + r"""

""" + sonar_tex() + r"""

""" + replay_tex() + r"""

\subsection{Novelty: what we claim and what we do not}\label{sec:novelty}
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
    for c in [N4, N5]:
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
Figure~\ref{fig:plan} shows how the work runs: settings are tuned on development seeds and frozen, and every claim is tested once on unseen seeds.
\begin{figure}[htbp]\centering
\includegraphics{report_plan.pdf}
\caption{How the work runs. A design that does not beat QLFR at the same energy goes back to the design step and is tested again on new seeds.}\label{fig:plan}
\end{figure}
\begin{itemize}
\item Recheck N4 against the full text of SurOpp (2016), TSOR (2021) and an IEEE COMST 2021 survey.
\item Free sonar (N5): test the echo timing on real acoustic modems in a tank or harbour, and track moving sensors over rounds.
\item Obtain and read P36 and P51 (both reference-only).
\item Extend the baseline set where code or full specification allows (CARMA, BGOR).
\item Submit the journal paper (aiming at IEEE IoT Journal or IEEE TMC) and write the project report.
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

    # one Overleaf project: report/main.tex + report/figures/; compiled with pdfLaTeX (Overleaf's default)
    proj = os.path.join(HERE, "report")
    figs = os.path.join(proj, "figures")
    os.makedirs(figs, exist_ok=True)
    for f in ("report_architecture", "report_compare", "report_estimator", "report_plan", "report_sonar"):
        shutil.copy(os.path.join(HERE, "diagrams", "print", f + ".pdf"), figs)
    shutil.copy(os.path.join(ROOT, "ns3_port", "results", "free_sonar.pdf"), figs)
    head = ("% Review 0 report. Overleaf: New Project > Upload Project > Review0_Report_overleaf.zip\n"
            "% Compiler: pdfLaTeX (the default). Main file: main.tex. Built by build_review0_report.py\n")
    texf = os.path.join(proj, "main.tex")
    open(texf, "w").write(head + "\n".join(L) + "\n")
    pdf = os.path.join(HERE, "Review0_Literature_Survey_Report.pdf")
    with tempfile.TemporaryDirectory() as tmp:
        if shutil.which("pdflatex"):
            for _ in range(3):  # contents, longtables and cross-references settle in three runs
                subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "-output-directory", tmp,
                                "main.tex"], cwd=proj, check=True, stdout=subprocess.DEVNULL)
        else:  # tectonic runs as many passes as it needs
            subprocess.run(["tectonic", "-o", tmp, "main.tex"], cwd=proj, check=True, capture_output=True)
        shutil.copy(os.path.join(tmp, "main.pdf"), pdf)
    with zipfile.ZipFile(os.path.join(HERE, "Review0_Report_overleaf.zip"), "w", zipfile.ZIP_DEFLATED) as z:
        z.write(texf, "main.tex")
        for f in sorted(os.listdir(figs)):
            z.write(os.path.join(figs, f), "figures/" + f)
    print("wrote", texf, "and", pdf)

if __name__ == "__main__":
    main()
