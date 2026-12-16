"""Build literature_survey_v3.xlsx from the per-paper reading records.

Inputs:  paper_notes/P??.json (one record per paper we read in full)
         paper_notes/papers_index.json (the 64-paper list; used only for papers whose PDF we don't have yet)
         paper_notes/novelty_and_gaps.json (novelty decision and survey gaps)
Output:  literature_survey_v3.xlsx  (column B links each paper to its annotated PDF on GitHub)

Run:  python build_survey_xlsx.py   (needs openpyxl)
"""
import glob
import json
import os
import re

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
NOTES = os.path.join(HERE, "paper_notes")
OUT = os.path.join(HERE, "literature_survey_v3.xlsx")
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))

# Links open the files in the project's GitHub repository.
REPO = "https://github.com/yugesh1111/laqr-underwater-routing"
BRANCH = "main"
SURVEY = "docs/literature_survey"
LINK_FONT = Font(color="0563C1", underline="single")


def gh(path):
    """GitHub URL of a repository file (opens in GitHub's viewer)."""
    assert os.path.exists(os.path.join(ROOT, path)), path
    return f"{REPO}/blob/{BRANCH}/{path}"


def link(cell, url, text):
    cell.value = text
    cell.hyperlink = url
    cell.font = LINK_FONT



FILL = {
    "base": PatternFill("solid", fgColor="BDD7EE"),    # blue: base paper
    "green": PatternFill("solid", fgColor="E2EFDA"),   # close to our work
    "yellow": PatternFill("solid", fgColor="FFF2CC"),  # further away, reference only
}
HEAD_FILL = PatternFill("solid", fgColor="D9D9D9")
CLUSTER_FILL = PatternFill("solid", fgColor="44546A")

# Cluster order and one-line summaries (what the cluster does, what it typically misses)
CLUSTERS = [
    ("RL/Q-learning opportunistic (anypath) routing",
     "Learning ranks a candidate set; holding timers pick the forwarder. Our family (QLFR, RLOR, LQ-T2OR ...).",
     "Link quality modelled or ignored; independent losses; global or fixed list length; no MAC."),
    ("RL/Q-learning single-path or multipath routing",
     "Learning picks one next hop or explicit relays/paths (QELAR, CARMA, QLAR, IR2P ...).",
     "No anypath diversity; implicit ACK only for one designated next hop; small static networks."),
    ("Non-learning opportunistic and depth/pressure routing",
     "Depth, pressure, geometry, game theory or coding choose candidates (DBR, VAPR, HydroCast, BGOR ...).",
     "Link probability from formulas; hidden-candidate duplicates; independent-loss reliability."),
    ("Other routing (link-quality, layered, SDN, void-avoidance, cross-medium)",
     "Routing designs outside the two OR families: layered, SDN, guiding networks, opto-acoustic.",
     "Mostly single-path; link quality from tables or SNR; collisions rarely modelled."),
    ("MAC, scheduling and cross-layer",
     "Medium access, link scheduling and power allocation for acoustic networks.",
     "Not routing; useful for the collision and MAC model we run under."),
    ("AUV-assisted data collection and localisation",
     "AUVs collect data or localise nodes; trajectory and resource optimisation.",
     "Different problem (no multi-hop forwarding); reference only."),
    ("Surveys, architectures and simulators",
     "Surveys of routing/IoUT, network architectures, simulators (Aqua-Sim FG).",
     "Map of the field; few numbers; some acronyms and titles wrong (P08)."),
    ("Other UASN applications (tracking, trust, security, signal processing)",
     "Target tracking, trust models, modulation recognition, pollution tracking.",
     "Little to do with routing; reference only."),
]
CLUSTER_ORDER = {c[0]: i for i, c in enumerate(CLUSTERS)}
THIN = Side(style="thin", color="A6A6A6")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical="top")


def bullets(items):
    if not items:
        return ""
    if isinstance(items, str):
        items = [items]
    return "\n".join(f"• {x}" for x in items)


def bare_doi(d):
    return re.sub(r"^https?://(dx\.)?doi\.org/", "", d or "").strip()


PENDING_CLUSTER = {36: "MAC, scheduling and cross-layer", 51: "Other UASN applications (tracking, trust, security, signal processing)"}


def load():
    recs = {}
    for f in glob.glob(os.path.join(NOTES, "P[0-9][0-9].json")):
        j = json.load(open(f))
        recs[j["id"]] = j
    index = {x["id"]: x for x in json.load(open(os.path.join(NOTES, "papers_index.json")))}
    pending = []
    for i, x in index.items():
        if i in recs:
            continue
        sim = x.get("relevance", 0)
        pending.append({
            "id": i, "year": x["year"], "authors": x["authors"],
            "title": re.sub(r"\s*\([A-Z0-9-]+\)\s*$", "", x["title"]),
            "venue": x["venue"], "doi": x["doi"], "similarity": sim,
            "similarity_reason": "Estimate from abstract; PDF not yet read",
            "group": "green" if sim >= 60 else "yellow",
            "problem": [], "method": [], "data_source": [], "eval_setup": [],
            "key_results": [], "gaps": ["PDF pending: not yet read in full"],
            "how_we_fill": [], "expected_gain": [],
            "code_available": "Not checked", "data_available": "Not checked",
            "best_finding": "", "annotated_pdf": "", "_pending": True,
            "method_name": "", "architecture": [], "algorithm": [],
            "cluster": PENDING_CLUSTER.get(i, CLUSTERS[4][0]),
        })
    return recs, pending


def survey_sheet(ws, recs, pending):
    cols = [
        ("#", 5), ("Annotated PDF", 15), ("Year", 7), ("Similarity\n(0-100)", 11), ("Group", 10),
        ("Cluster", 24), ("Method name", 16), ("Authors", 24), ("Title", 38),
        ("Venue", 22), ("DOI", 24), ("Problem", 34), ("Architecture", 36),
        ("Algorithm", 40), ("Method details", 40), ("Data source & set-up", 40),
        ("Key results (real outputs)", 42), ("Their gap", 42), ("How we fill it", 42),
        ("How much better", 36), ("Code available", 18), ("Data available", 18),
        ("Best finding for us", 36),
    ]
    for c, (h, w) in enumerate(cols, 1):
        cell = ws.cell(row=1, column=c, value=h)
        cell.font = Font(bold=True)
        cell.fill = HEAD_FILL
        cell.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
        cell.border = BORDER
        ws.column_dimensions[get_column_letter(c)].width = w
    ws.freeze_panes = "J2"

    rows = list(recs.values()) + pending
    base = [r for r in rows if r.get("group") == "base"]
    rest = [r for r in rows if r.get("group") != "base"]
    # base first, then green (close), then yellow (reference); newest first, then most similar
    rest.sort(key=lambda r: (r["group"] != "green", -int(r["year"]), -int(r["similarity"]), r["id"]))

    for n, r in enumerate(base + rest, 2):
        group = r.get("group", "yellow")
        sim = r["similarity"]
        vals = [
            f"P{r['id']:02d}", "", r["year"],
            f"{sim} (est.)" if r.get("_pending") else sim,
            {"base": "BASE", "green": "Close", "yellow": "Reference"}[group],
            r.get("cluster", ""), r.get("method_name", ""),
            r["authors"], r["title"], r["venue"], bare_doi(r["doi"]),
            bullets(r["problem"]), bullets(r.get("architecture", [])),
            bullets(r.get("algorithm", [])), bullets(r["method"]),
            bullets(list(r["data_source"]) + list(r.get("eval_setup", []))),
            bullets(r["key_results"]), bullets(r["gaps"]),
            bullets(r["how_we_fill"]), bullets(r["expected_gain"]),
            r["code_available"], r["data_available"], r["best_finding"],
        ]
        for c, v in enumerate(vals, 1):
            cell = ws.cell(row=n, column=c, value=v)
            cell.alignment = WRAP
            cell.border = BORDER
            cell.fill = FILL[group]
            if group == "base":
                cell.font = Font(bold=(c <= 9))
            elif c == 7:
                cell.font = Font(bold=True)
        if r.get("_pending"):
            ws.cell(row=n, column=2, value="No PDF yet")
        else:
            link(ws.cell(row=n, column=2),
                 gh(f"{SURVEY}/paper_downloads/pdfs/annotated/P{r['id']:02d}_annotated.pdf"), "Open annotated")
    ws.auto_filter.ref = f"A1:{get_column_letter(len(cols))}{len(rows) + 1}"
    return base + rest


def base_sheet(ws, recs):
    b = recs[4]
    ws.column_dimensions["A"].width = 34
    ws.column_dimensions["B"].width = 110
    rows = [
        ("Base paper", f"{b['authors']}, \"{b['title']}\", {b['venue']}, DOI {bare_doi(b['doi'])}"),
        ("Why this is the base paper", bullets(b.get("base_justification", []))),
        ("How we beat it (measured, ns-3)", bullets(b.get("how_we_beat", []))),
        ("Its gaps", bullets(b["gaps"])),
        ("How we fill them", bullets(b["how_we_fill"])),
        ("Where its data comes from", bullets(b["data_source"] + b["eval_setup"])),
        ("Its headline results", bullets(b["key_results"])),
        ("Fairness notes for our paper", bullets([
            "Our 'QLFR as published' beacons every round: 45-53% of its energy",
            "The paper says Hello overhead is negligible; state this when comparing energy",
            "P_th = 0.90 chosen to match its lifetime trend; 0.97 reproduces its 0.97 PDR",
            "Our PDF is the arXiv preprint; published IEEE version also in pdfs/ (P04_published.pdf)",
        ])),
        ("Independent support", bullets([
            "P19 PCQR (IoTJ 2026) re-implements QLFR in ns-3 with CSMA collisions",
            "There QLFR delivers ~0.53 vs PCQR 0.65 at 50 nodes",
            "P16 SQAR (IoTJ 2023) also uses QLFR as a baseline",
        ])),
        ("Annotated copy", "paper_downloads/pdfs/annotated/P04_annotated.pdf (69 annotations, 7 'HOW WE BEAT IT' notes)"),
    ]
    for n, (k, v) in enumerate(rows, 1):
        a = ws.cell(row=n, column=1, value=k)
        a.font = Font(bold=True)
        a.fill = FILL["base"]
        for cell in (a, ws.cell(row=n, column=2, value=v)):
            cell.alignment = WRAP
            cell.border = BORDER


def _table(ws, head, widths, rows, fills=None):
    for c, (h, w) in enumerate(zip(head, widths), 1):
        cell = ws.cell(row=1, column=c, value=h)
        cell.font = Font(bold=True)
        cell.fill = HEAD_FILL
        cell.border = BORDER
        cell.alignment = WRAP
        ws.column_dimensions[get_column_letter(c)].width = w
    for n, row in enumerate(rows, 2):
        for col, v in enumerate(row, 1):
            cell = ws.cell(row=n, column=col, value=v)
            cell.alignment = WRAP
            cell.border = BORDER
            if fills and fills[n - 2]:
                cell.fill = fills[n - 2]
    ws.freeze_panes = "B2"


def novelty_sheet(ws, ng):
    """Novelty decision after reading every paper: what we claim, what we do not."""
    keep = PatternFill("solid", fgColor="C6EFCE")
    drop = PatternFill("solid", fgColor="F8CBAD")
    rows, fills = [], []
    for c in ng["contributions"]:
        rows.append((f"{c['id']}. {c['name']}", c["verdict"], bullets(c["claim"]),
                     bullets([f"{a}: {b}" for a, b in c["prior"]]),
                     bullets(c["why_new"]), c["not_claimed"]))
        fills.append(keep)
    for d in ng["dropped"]:
        rows.append((d["name"], d["verdict"], "", bullets(d["why"]), "", d["kept_as"]))
        fills.append(drop)
    _table(ws, ["Contribution", "Verdict", "What we claim", "Closest prior work (PDFs read in full; outside-survey entries marked)",
                "Why it is still new", "Not claimed / kept as"],
           [34, 18, 55, 70, 50, 45], rows, fills)


def gaps_sheet(ws, ng, recs):
    def names(ids):
        out = []
        for p in ids:
            r = recs.get(int(p[1:]))
            out.append(f"{p} {r.get('method_name') or ''}".strip() if r else p)
        return bullets(out)
    rows = [(g["id"], g["gap"], names(g["papers"]), g["evidence"], g["ours"], g["how_much"])
            for g in ng["gaps"]]
    _table(ws, ["#", "Gap found in the survey", "Papers with this gap", "Evidence",
                "How LAQR-E fills it", "How much better (our ns-3 results)"],
           [5, 40, 28, 50, 50, 45], rows)


def cluster_sheet(ws, ordered):
    """Every paper grouped by cluster; within a cluster most similar first."""
    head = ["#", "Year", "Similarity", "Group", "Method name", "Title", "Algorithm", "Key results", "Their gap"]
    widths = [6, 7, 10, 10, 18, 50, 45, 45, 45]
    for c, (h, w) in enumerate(zip(head, widths), 1):
        cell = ws.cell(row=1, column=c, value=h)
        cell.font = Font(bold=True)
        cell.fill = HEAD_FILL
        cell.border = BORDER
        cell.alignment = WRAP
        ws.column_dimensions[get_column_letter(c)].width = w
    n = 2
    for name, what, miss in CLUSTERS:
        members = [r for r in ordered if r.get("cluster") == name]
        members.sort(key=lambda r: (r["group"] != "base", -int(r["similarity"]), -int(r["year"])))
        ws.merge_cells(start_row=n, start_column=1, end_row=n, end_column=len(head))
        cell = ws.cell(row=n, column=1, value=f"{name}  ({len(members)} papers): {what}  Typical gap: {miss}")
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = CLUSTER_FILL
        cell.alignment = WRAP
        ws.row_dimensions[n].height = 32
        n += 1
        for r in members:
            g = r.get("group", "yellow")
            vals = [f"P{r['id']:02d}", r["year"], r["similarity"],
                    {"base": "BASE", "green": "Close", "yellow": "Reference"}[g],
                    r.get("method_name", ""), r["title"], bullets(r.get("algorithm", [])),
                    bullets(r["key_results"]), bullets(r["gaps"])]
            for c, v in enumerate(vals, 1):
                cell = ws.cell(row=n, column=c, value=v)
                cell.alignment = WRAP
                cell.border = BORDER
                cell.fill = FILL[g]
            n += 1
    ws.freeze_panes = "A2"


def cluster_summary_sheet(ws, ordered):
    rows = []
    for name, what, miss in CLUSTERS:
        m = [r for r in ordered if r.get("cluster") == name]
        close = sum(1 for r in m if r.get("group") in ("base", "green"))
        rows.append((name, len(m), close, what, miss,
                     ", ".join(f"P{r['id']:02d} {r.get('method_name') or ''}".strip()
                               for r in sorted(m, key=lambda r: -int(r["similarity"])))))
    rows.append(("Total", sum(r[1] for r in rows), sum(r[2] for r in rows), "", "", ""))
    _table(ws, ["Cluster", "Papers", "Close to us", "What the cluster does", "What it typically misses", "Papers (most similar first)"],
           [40, 8, 10, 55, 55, 80], rows)


# Methodology families: what the method is, how the papers in it are implemented, what they miss.
FAMILY_INFO = {
    "Tabular Q-learning / RL routing": (
        "A Q-table per node; reward from energy, depth and link terms; picks one next hop or ranks a candidate list.",
        "Half run a packet-level simulator (ns-2/ns-3/Aqua-Sim); the rest custom MATLAB or Python.",
        "Link success from formulas or beacons; losses independent; one fixed or global list length."),
    "Deep / multi-agent RL": (
        "Neural-network RL (DQN, PPO, SAC, MADDPG, QMIX) for AUV paths, MAC slots, power or sensor fusion.",
        "Custom Python/PyTorch or Gym environments; channel often ideal; a few lake or pool tests.",
        "Not multi-hop routing; heavy training; no packet-level MAC or collisions."),
    "Rule-based, geometric or game-theoretic forwarding": (
        "Depth, pressure, hop count, geometry, fuzzy scores or bargaining games choose the forwarders (DBR, HydroCast, BGOR).",
        "Mix of QualNet/ns-2/ns-3 and custom MATLAB; many do not name the simulator.",
        "Fixed rules do not learn; link probability from physics formulas; duplicate copies from hidden candidates."),
    "Optimisation and metaheuristics (ACO, PSO, Lyapunov, GA, scheduling)": (
        "Ant colony, particle swarm, Lyapunov drift, genetic or graph algorithms solve routing, AUV paths or slot schedules.",
        "Mostly custom MATLAB or unnamed numerical simulation; one Aqua-Sim study.",
        "Central or offline solvers; small static networks; no online learning from traffic."),
    "Deep learning for the physical layer (DNN, CNN, federated)": (
        "Neural receivers and modulation classifiers trained on measured or simulated channels.",
        "PyTorch/TensorFlow link-level tests on sea and reservoir recordings.",
        "Physical layer only; no routing."),
    "Surveys, architectures and analytical models": (
        "Surveys, network architectures (SDN, digital twin), simulators and stochastic-geometry models.",
        "No experiments, or simulators and analytical Monte Carlo; Aqua-Sim FG has lake and sea trials.",
        "Map of the field; no new protocol to compare against."),
}


def methods_sheet(ws, ws2, ordered):
    """Methodology families x implementation platform, with a stacked bar chart."""
    from openpyxl.chart import BarChart, Reference
    mp = json.load(open(os.path.join(NOTES, "methods_platforms.json")))
    fam, plat = mp["families"], mp["platforms"]
    sea = set(mp["real_water_data"]["ids"])
    names = {r["id"]: (r.get("method_name") or "").strip() for r in ordered}
    pf = {i: k for k, v in plat.items() for i in v}
    short = ["Network simulator with MAC", "MATLAB", "Python / DL", "Unnamed custom", "Survey (none)", "Not read"]
    bold = Font(bold=True)
    ws["A1"] = "How the 64 papers work (methodology) and how they were implemented (simulator / platform)"
    ws["A1"].font = Font(bold=True, size=13)
    # cross-tab
    r0 = 3
    head = ["Methodology family", "Papers"] + short + ["Real water data"]
    for c, h in enumerate(head, 1):
        cell = ws.cell(row=r0, column=c, value=h)
        cell.font = bold
        cell.fill = HEAD_FILL
        cell.border = BORDER
        cell.alignment = WRAP
    for n, (f, ids) in enumerate(fam.items(), r0 + 1):
        vals = [f, len(ids)] + [sum(1 for i in ids if pf[i] == k) for k in plat] + [sum(1 for i in ids if i in sea)]
        for c, v in enumerate(vals, 1):
            cell = ws.cell(row=n, column=c, value=v)
            cell.border = BORDER
            cell.alignment = WRAP
    tot = r0 + 1 + len(fam)
    ws.cell(row=tot, column=1, value="Total").font = bold
    for c in range(2, len(head) + 1):
        L = get_column_letter(c)
        cell = ws.cell(row=tot, column=c, value=f"=SUM({L}{r0 + 1}:{L}{tot - 1})")
        cell.font = bold
        cell.border = BORDER
    widths = [44, 8, 14, 10, 11, 12, 10, 9, 11]
    for c, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(c)].width = w
    # stacked bar chart: one bar per family, stacked by platform
    ch = BarChart()
    ch.type = "bar"
    ch.grouping = "stacked"
    ch.overlap = 100
    ch.title = "64 papers by methodology and implementation"
    ch.y_axis.title = "Papers"
    data = Reference(ws, min_col=3, max_col=3 + len(plat) - 1, min_row=r0, max_row=tot - 1)
    cats = Reference(ws, min_col=1, min_row=r0 + 1, max_row=tot - 1)
    ch.add_data(data, titles_from_data=True)
    ch.set_categories(cats)
    ch.height, ch.width = 11, 30
    ch.legend.position = "b"
    ws.add_chart(ch, f"A{tot + 2}")
    # family descriptions (second sheet, so the wide text columns do not stretch the table above)
    ws = ws2
    r1 = 3
    ws.cell(row=r1 - 1, column=1, value="What each family does, how it is implemented, what it misses").font = Font(bold=True, size=12)
    dh = ["Methodology family", "What the method is", "How it is implemented", "What it typically misses", "Papers"]
    dw = [44, 60, 50, 50, 70]
    for c, h in enumerate(dh, 1):
        cell = ws.cell(row=r1, column=c, value=h)
        cell.font = bold
        cell.fill = HEAD_FILL
        cell.border = BORDER
        cell.alignment = WRAP
    for n, (f, ids) in enumerate(fam.items(), r1 + 1):
        what, how, miss = FAMILY_INFO[f]
        papers = ", ".join(f"P{i:02d} {names.get(i, '')}".strip() for i in ids)
        for c, v in enumerate([f, what, how, miss, papers], 1):
            cell = ws.cell(row=n, column=c, value=v)
            cell.border = BORDER
            cell.alignment = WRAP
    for c, w in enumerate(dw, 1):
        cur = ws.column_dimensions[get_column_letter(c)].width or 0
        ws.column_dimensions[get_column_letter(c)].width = max(cur, w)
    # per-paper list
    r2 = r1 + len(fam) + 3
    ws.cell(row=r2 - 1, column=1, value="Every paper").font = Font(bold=True, size=12)
    ff = {i: k for k, v in fam.items() for i in v}
    for c, h in enumerate(["Paper", "Method", "Methodology family", "Implementation", "Real water data"], 1):
        cell = ws.cell(row=r2, column=c, value=h)
        cell.font = bold
        cell.fill = HEAD_FILL
        cell.border = BORDER
    for n, i in enumerate(range(1, 65), r2 + 1):
        for c, v in enumerate([f"P{i:02d}", names.get(i, ""), ff[i], pf[i], "yes" if i in sea else ""], 1):
            cell = ws.cell(row=n, column=c, value=v)
            cell.border = BORDER
            cell.alignment = WRAP


def notes_sheet(ws, ordered, pending):
    ws.column_dimensions["A"].width = 28
    ws.column_dimensions["B"].width = 110
    n_read = sum(1 for r in ordered if not r.get("_pending"))
    code = [f"P{r['id']:02d}: {r['code_available']}" for r in ordered
            if str(r["code_available"]).startswith("Yes")]
    rows = [
        ("What this is", f"{len(ordered)} papers; {n_read} read in full and annotated, {len(pending)} PDFs pending"),
        ("Sort order", "Literature survey sheet: base paper first, then Close (green), then Reference (yellow); "
                       "within each, newest year first, then highest similarity first. "
                       "Clusters sheet: grouped by cluster, most similar first."),
        ("Clusters", "\n".join(f"{i + 1}. {c[0]}" for i, c in enumerate(CLUSTERS))),
        ("Colours", "Blue = base paper (QLFR)\nGreen = close to our work (similarity >= 60)\nYellow = further away, kept for reference"),
        ("Similarity score", bullets([
            "90-100: Q-learning/RL anypath OR for UASNs that learns links or sizes candidates",
            "70-89: RL/Q-learning UASN routing, or OR with link-quality modelling",
            "50-69: non-RL underwater OR/routing baselines, simulators, routing surveys",
            "30-49: MAC, cross-layer, energy, data collection touching routing",
            "<30: underwater work with little to do with routing",
        ])),
        ("Annotated PDFs", "paper_downloads/pdfs/annotated/ (one highlighted copy per paper we read in full)\n"
                           "Yellow = method, Green = data source, Blue = results, Orange = gaps we exploit"),
        ("Annotated PDF links", "Column B of the survey sheet opens that paper's annotated PDF on GitHub."),
        ("Public code found", "\n".join(code) or "none"),
        ("PDFs still pending", "\n".join(f"P{r['id']:02d}: {r['title']} ({bare_doi(r['doi'])})" for r in pending)),
        ("Source records", "paper_notes/P??.json (one per paper); rebuild with build_survey_xlsx.py"),
    ]
    for n, (k, v) in enumerate(rows, 1):
        a = ws.cell(row=n, column=1, value=k)
        a.font = Font(bold=True)
        for cell in (a, ws.cell(row=n, column=2, value=v)):
            cell.alignment = WRAP
            cell.border = BORDER


def mac_sheet(ws, ordered):
    """Which of the 29 routing papers simulate MAC collisions, with the evidence from each paper."""
    mc = json.load(open(os.path.join(NOTES, "mac_check.json")))
    rec = {r["id"]: r for r in ordered}
    bold = Font(bold=True)
    ws["A1"] = "Do the routing papers simulate the MAC layer (packet collisions)? Checked paper by paper"
    ws["A1"].font = Font(bold=True, size=13)
    ws["A2"] = mc["basis"]
    ws["A2"].alignment = WRAP
    ws.merge_cells("A2:E2")
    ws.row_dimensions[2].height = 45
    r = 4
    for c, h in enumerate(["Class", "Papers", "Share"], 1):
        cell = ws.cell(row=r, column=c, value=h)
        cell.font = bold
        cell.fill = HEAD_FILL
        cell.border = BORDER
    papers = mc["papers"]
    for k, cl in enumerate(mc["classes"], r + 1):
        n = sum(1 for v in papers.values() if v["class"] == cl)
        for c, v in enumerate([cl, n, f"{n}/{len(papers)} ({100 * n / len(papers):.0f}%)"], 1):
            cell = ws.cell(row=k, column=c, value=v)
            cell.border = BORDER
    r = r + len(mc["classes"]) + 3
    for c, h in enumerate(["ID", "Protocol", "Title", "Class", "Evidence (from the paper's evaluation section)"], 1):
        cell = ws.cell(row=r, column=c, value=h)
        cell.font = bold
        cell.fill = HEAD_FILL
        cell.border = BORDER
    order = {cl: i for i, cl in enumerate(mc["classes"])}
    for k, (pid, v) in enumerate(sorted(papers.items(), key=lambda kv: (order[kv[1]["class"]], int(kv[0]))), r + 1):
        rr = rec.get(int(pid), {})
        for c, val in enumerate([f"P{int(pid):02d}", (rr.get("method_name") or "").strip(), rr.get("title", ""), v["class"], v["evidence"]], 1):
            cell = ws.cell(row=k, column=c, value=val)
            cell.border = BORDER
            cell.alignment = WRAP
    for col, w in zip("ABCDE", (7, 16, 60, 34, 80)):
        ws.column_dimensions[col].width = w


def main():
    recs, pending = load()
    wb = Workbook()
    ws = wb.active
    ws.title = "Literature survey"
    ordered = survey_sheet(ws, recs, pending)
    ng = json.load(open(os.path.join(NOTES, "novelty_and_gaps.json")))
    cluster_summary_sheet(wb.create_sheet("Cluster summary"), ordered)
    cluster_sheet(wb.create_sheet("By cluster"), ordered)
    methods_sheet(wb.create_sheet("Methods and implementation"), wb.create_sheet("Methods by family"), ordered)
    mac_sheet(wb.create_sheet("MAC check (routing papers)"), ordered)
    gaps_sheet(wb.create_sheet("Gaps we target"), ng, recs)
    novelty_sheet(wb.create_sheet("Novelty check"), ng)
    base_sheet(wb.create_sheet("Base paper (QLFR)"), recs)
    notes_sheet(wb.create_sheet("Notes"), ordered, pending)
    wb.save(OUT)
    print(f"wrote {OUT}: {len(ordered)} rows ({len(recs)} read, {len(pending)} pending)")


if __name__ == "__main__":
    main()
