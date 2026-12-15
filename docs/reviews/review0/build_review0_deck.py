"""Build the Zeroth Review deck from the VIT SENSE template.

Input:  review0_template_structured.pptx  (the official template with its format-instruction and Thank You
        slides removed: nine slides, same layout and styling)
        ../../literature_survey/paper_notes/*.json  (survey records)
        ../../../ns3_port/results/*.csv  (through results_table.py)
        survey_figures/*.png  (figures cropped from the five closest papers' PDFs)
Output: Review0_LAQR-E.pptx  (speaker notes on each slide)
        Review0_speaking_points.pdf  (the same speaker notes, one section per slide, plus likely questions)
        Review0_speech.pdf           (the same notes as a script to read aloud, with start times)

Slide order is the template's: guide-signed title, Introduction (with the five closest surveyed papers, one
slide each, and a gaps-and-novelty slide), Problem Statement, Objectives, Proposed Methodology, Expected
Outcomes, Tools/Technologies, Project Timeline, References.
References are numbered in order of first citation, and only cited works are listed.

Run:  python docs/reviews/review0/build_review0_deck.py   (needs python-pptx)
"""
import copy
import glob
import json
import os
import re

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Pt

import diagrams

HERE = os.path.dirname(os.path.abspath(__file__))
NOTES = os.path.abspath(os.path.join(HERE, "..", "..", "literature_survey", "paper_notes"))
SRC = os.path.join(HERE, "review0_template_structured.pptx")
OUT = os.path.join(HERE, "Review0_LAQR-E.pptx")
SPEAK = os.path.join(HERE, "Review0_speaking_points.pdf")
SPEECH = os.path.join(HERE, "Review0_speech.pdf")
FIGS = os.path.join(HERE, "survey_figures")
RESULTS = os.path.abspath(os.path.join(HERE, "..", "..", "..", "ns3_port", "results"))

NAVY = RGBColor(0x1D, 0x2F, 0x82)
LIGHT = RGBColor(0xE8, 0xEC, 0xF7)
ALT = RGBColor(0xF5, 0xF7, 0xFC)
GREEN = RGBColor(0xC6, 0xEF, 0xCE)
GREY = RGBColor(0x59, 0x59, 0x59)
BLACK = RGBColor(0, 0, 0)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

TITLE = ("Rank-Attributed Link Learning and Delivery Notices: Collision-Aware Candidate Sets "
         "for Q-Learning Anypath Routing in Underwater Acoustic Sensor Networks")

# Works the slides may cite: survey id (IEEE entry built from the survey record) or a fixed IEEE string.
BIB = {
    "QLFR": 4, "LQ-T2OR": 1, "DBR": 31, "HydroCast": 27, "QELAR": 7, "CARMA": 9, "BGOR": 15,
    "QLAR": 5, "LQARP": 2, "AI routing survey": 8, "PCQR": 19, "RLOR": 6,
    "kappa": "K. Srinivasan, M. Jain, J. I. Choi, T. Azim, E. S. Kim, P. Levis, and B. Krishnamachari, “The κ "
             "factor: Inferring protocol performance using inter-link reception correlation,” in Proc. ACM "
             "MobiCom, 2010, pp. 317–328, doi: 10.1145/1859995.1860032.",
    "ns-3": "G. F. Riley and T. R. Henderson, “The ns-3 network simulator,” in Modeling and Tools for "
            "Network Simulation, Springer, 2010, pp. 15–34, doi: 10.1007/978-3-642-12331-3_2.",
    "UWA": "Z. Li, M. Chitre, D. A. Cuji, J. Preisig, A. C. Singer, M. Stojanovic, and P. van Walree, "
           "“Underwater acoustic channel library,” arXiv:2609.03207, 2026; data: doi: 10.5281/zenodo.21287414.",
    "Cascading": "B. Kveton, C. Szepesvári, Z. Wen, and A. Ashkan, “Cascading bandits: Learning to rank in the "
                 "cascade model,” in Proc. 32nd Int. Conf. Machine Learning (ICML), PMLR vol. 37, 2015, "
                 "pp. 767–776.",
    "MORE": "S. Chachulski, M. Jennings, S. Katti, and D. Katabi, “Trading structure for randomness in wireless "
            "opportunistic routing,” in Proc. ACM SIGCOMM, 2007, pp. 169–180, doi: 10.1145/1282380.1282400.",
    "UPS": "X. Cheng, H. Shu, Q. Liang, and D. H.-C. Du, “Silent positioning in underwater acoustic sensor "
           "networks,” IEEE Trans. Veh. Technol., vol. 57, no. 3, pp. 1756–1766, May 2008, "
           "doi: 10.1109/TVT.2007.912142.",
    "Montanari": "A. Montanari, F. Campagnaro, and M. Zorzi, “An adaptive MAC-agnostic ranging scheme for "
                 "underwater acoustic mobile networks,” Computer Networks, vol. 247, Art. no. 110430, 2024, "
                 "doi: 10.1016/j.comnet.2024.110430.",
}
TOKEN = re.compile(r"⟦([^⟧]+)⟧")

# The five surveyed papers closest to ours (similarity score in literature_survey_v3.xlsx), one slide each.
# Figures are cropped from the papers' PDFs (survey_figures/, 300 dpi). Text checked against the PDFs and
# the survey records in paper_notes/.
TOP5 = [
    dict(key="QLFR", title="QLFR, Our Base Paper", who="Y. Zhou, T. Cao and W. Xiang, IEEE Internet of Things Journal, 2021",
         figs=["QLFR_Algorithm2.png", "QLFR_Algorithm1.png"], layout="row",
         fig_note="Algorithm 2 (left): forwarding one packet. Algorithm 1 (right): the sink sets the list length.",
         does=["Q-learning ranks the shallower neighbours; the reward uses residual energy and depth gain",
               "The sender lists the top N; rank n waits k(n − 1) and drops its copy if it hears a better rank "
               "forward (Algorithm 2)",
               "One N for the whole network: the sink lengthens or shortens it each round from its delivery "
               "ratio (Algorithm 1)"],
         tested="100–500 nodes; no MAC and no collisions modelled; baselines DBR, EEDBR, DVOR, QELAR",
         gap=["No link-quality term; collisions never modelled",
              "The same list length at every hop, and no retry: a lost hop is a lost packet",
              "Copy suppression assumes the listed nodes hear each other"],
         ours=["N1: learn each neighbour's reception chance from overheard forwards, and size the list per hop",
               "N2: add one retry, because some losses hit every listed node at once",
               "N4: the buoy's delivery notice cancels the copies that suppression misses"]),
    dict(key="CARMA", title="CARMA", who="V. Di Valerio et al., IEEE J. Sel. Areas Commun., 2019",
         figs=["CARMA_Algorithms1-2.png"], layout="row",
         fig_note="Algorithm 1: relays chosen for each attempt. Algorithm 2: what a listening node does.",
         does=["Reinforcement learning picks how many relays and which ones, for every retransmission attempt "
               "(Algorithm 1)",
               "Link quality = share of a neighbour's packets that were heard, over a sliding window",
               "Any relay's overheard forward counts as an acknowledgement; up to K = 3–8 attempts"],
         tested="6–40 static nodes with a CSMA MAC, plus a short sea trial",
         gap=["Assumes relays lose packets independently",
              "Counts are not tied to the relay's rank; the header carries all link estimates (up to 30 bytes)",
              "Chooses among all subsets of neighbours; small, static networks"],
         ours=["N1: one overheard forward updates several candidates by rank, with no new header field",
               "Theorem 1: the estimate is never over-optimistic",
               "N2: losses that hit all relays at once, measured and modelled; tested at 100–500 moving nodes"]),
    dict(key="LQ-T2OR", title="LQ-T2OR", who="W. Xie et al., IEEE Trans. Green Commun. Netw., 2026",
         figs=["LQ-T2OR_Fig1.png"], layout="row",
         fig_note="Fig. 1: the network the protocol is designed for (the paper has no flowchart).",
         does=["Holding-time opportunistic routing: data broadcast, then the winner sends a short "
               "forwarding-intent beacon",
               "Fast time scale: naive Bayes (LNB-2) learns the risk of a routing void from two-hop evidence",
               "Slow time scale: Q-learning with a risk barrier; a random timer set from the Q-value"],
         tested="100–350 static nodes, one source and one sink; no MAC or collision model described",
         gap=["Learns void risk, not per-link delivery; link success comes from a physical formula, so "
              "collisions are never seen",
              "Random timer: the best candidate is only more likely to win",
              "No retransmission; static nodes only"],
         ours=["N1: per-link delivery learnt from overheard forwards, collisions included",
               "A fixed rank order, a list sized per hop, and one retry",
               "We re-implemented it in ns-3 and test against it (Expected Outcomes)"]),
    dict(key="PCQR", title="PCQR", who="X. Chen et al., IEEE Internet of Things Journal, 2026",
         figs=["PCQR_Fig4.png", "PCQR_Fig5.png"], layout="col",
         fig_note="Fig. 4 (top): the routing framework. Fig. 5 (bottom): the two competing forwarders.",
         does=["A delay gradient built from the sink's HELLO keeps routes loop-free",
               "A Pareto filter (energy, delay, noise level, queue delay) limits the Q-value choice",
               "Two competing forwarders: C1 sends at once, C2 waits and cancels if it hears C1"],
         tested="10–50 nodes (100 in a stress test) in Aqua-Sim-FG (ns-3) with a CSMA MAC",
         gap=["No per-link delivery estimate; the noise level stands in for it",
              "Always two forwarders, not sized to a reliability target; correlated losses not analysed",
              "C2 must hear C1 to cancel its copy"],
         ours=["N1 gives per-link estimates, so each hop's list is sized to reach the target ρ",
               "N2 shows when a backup or a retry pays off",
               "N4: the buoy's notice, sent 12 dB louder, also cancels copies at nodes that missed the forward"]),
    dict(key="RLOR", title="RLOR", who="Y. Zhang, Z. Zhang, L. Chen and X. Wang, IEEE Trans. Veh. Technol., 2021",
         figs=["RLOR_Fig10.png"], layout="row",
         fig_note="Fig. 10: the flowchart of RLOR.",
         does=["Candidates: shallower, above-average neighbours with enough energy",
               "Q-learning reward from depth gain, link success, neighbours above and energy; link success "
               "comes from the Thorp and BPSK formulas",
               "Waiting time falls as Q rises; a recovery mode forwards downward at voids; a handshake asks "
               "neighbours for their Q-values"],
         tested="50–600 nodes; MAC not described",
         gap=["Link success from a formula, never learnt from traffic; collisions not modelled",
              "Candidate set from fixed filters, not from a reliability target",
              "An extra handshake at every hop"],
         ours=["N1: link quality learnt from data traffic, with no handshake or extra packet",
               "Each hop's list sized to reach the target ρ",
               "Tested in ns-3 with a real MAC and collisions"]),
]


def c(*names):
    """A citation placeholder; numbers are given in order of first appearance once all slides are filled."""
    for n in names:
        assert n in BIB, n
    return "⟦" + "|".join(names) + "⟧"

# ---------------------------------------------------------------- text helpers
def shape(slide, name):
    for sh in slide.shapes:
        if sh.name == name:
            return sh
    raise KeyError(name)


def set_text(sh, text, size=None, bold=None, color=None):
    tf = sh.text_frame
    p0 = tf.paragraphs[0]
    for p in tf.paragraphs[1:]:
        p._p.getparent().remove(p._p)
    runs = p0.runs
    for r in runs[1:]:
        r._r.getparent().remove(r._r)
    r = runs[0] if runs else p0.add_run()
    r.text = text
    if size:
        r.font.size = Pt(size)
    if bold is not None:
        r.font.bold = bold
    if color is not None:
        r.font.color.rgb = color


def set_bullets(sh, items, size=15, space=6, sub_color=GREY):
    """items: str | (label, text) | ('-', text) for a sub-bullet."""
    tf = sh.text_frame
    tf.word_wrap = True
    proto = copy.deepcopy(tf.paragraphs[0]._p)
    body = tf._txBody
    for p in list(body.findall(qn("a:p"))):
        body.remove(p)
    for it in items:
        p = copy.deepcopy(proto)
        for r in p.findall(qn("a:r")):
            p.remove(r)
        body.append(p)
        para = tf.paragraphs[-1]
        sub = isinstance(it, tuple) and it[0] == "-"
        ppr = para._p.get_or_add_pPr()
        if sub:
            ppr.set("marL", "457200")
            ppr.set("indent", "-177800")
            bu = ppr.find(qn("a:buChar"))
            if bu is not None:
                bu.set("char", "–")
        spc = ppr.find(qn("a:spcAft"))
        if spc is not None:
            spc.find(qn("a:spcPts")).set("val", str(space * 100))
        if isinstance(it, tuple) and not sub:
            label, text = it
            r = para.add_run()
            r.text = label + " "
            r.font.bold = True
            r.font.color.rgb = NAVY
            r.font.size = Pt(size)
            r.font.name = "Calibri"
            r2 = para.add_run()
            r2.text = text
            r2.font.size = Pt(size)
            r2.font.name = "Calibri"
            r2.font.color.rgb = BLACK
        else:
            r = para.add_run()
            r.text = it[1] if sub else it
            r.font.size = Pt(size - 1 if sub else size)
            r.font.name = "Calibri"
            r.font.color.rgb = sub_color if sub else BLACK
        # keep end-paragraph properties consistent
        end = para._p.find(qn("a:endParaRPr"))
        if end is not None:
            para._p.remove(end)
            para._p.append(end)


def add_table(slide, x, y, w, rows, col_w, size=11, head_size=None, row_h=None, fills=None):
    nrows, ncols = len(rows), len(rows[0])
    h = row_h * nrows if row_h else Emu(300000 * nrows)
    gt = slide.shapes.add_table(nrows, ncols, Emu(x), Emu(y), Emu(w), Emu(h))
    t = gt.table
    tot = sum(col_w)
    for j, cw in enumerate(col_w):
        t.columns[j].width = Emu(int(w * cw / tot))
    for i, row in enumerate(rows):
        if row_h:
            t.rows[i].height = Emu(row_h)
        for j, val in enumerate(row):
            cell = t.cell(i, j)
            cell.margin_left = cell.margin_right = Emu(60000)
            cell.margin_top = cell.margin_bottom = Emu(30000)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf = cell.text_frame
            tf.word_wrap = True
            tf.text = ""
            lines = val if isinstance(val, list) else [val]
            for k, line in enumerate(lines):
                p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
                bold = False
                if isinstance(line, tuple):
                    line, bold = line
                r = p.add_run()
                r.text = str(line)
                r.font.name = "Calibri"
                r.font.size = Pt(head_size or size) if i == 0 else Pt(size)
                r.font.bold = (i == 0) or bold
                r.font.color.rgb = WHITE if i == 0 else BLACK
            cell.fill.solid()
            if i == 0:
                cell.fill.fore_color.rgb = NAVY
            elif fills and fills[i - 1] is not None:
                cell.fill.fore_color.rgb = fills[i - 1]
            else:
                cell.fill.fore_color.rgb = ALT if i % 2 == 0 else WHITE
    return t


# ---------------------------------------------------------------- draw.io diagrams
DIAGRAMS = os.path.join(HERE, "diagrams")  # PNGs exported from plan_flowchart.drawio (render_drawio.js)


def drawio_picture(slide, key, alt):
    """Place the draw.io export where the diagram sits on the slide (1 draw.io pixel = 9525 EMU)."""
    b = json.load(open(os.path.join(DIAGRAMS, "bounds.json")))[key]
    pic = slide.shapes.add_picture(os.path.join(DIAGRAMS, key + ".png"), Emu(int(b["x"] * 9525)),
                                   Emu(int(b["y"] * 9525)), Emu(int(b["width"] * 9525)),
                                   Emu(int(b["height"] * 9525)))
    pic.name = f"Diagram: {key}"
    pic._element.nvPicPr.cNvPr.set("descr", alt)
    return pic


def new_slide(prs, like, title, index):
    """A new slide framed like `like` (title, slide number, VIT logo), moved to position `index` (0-based)."""
    from pptx.opc.constants import RELATIONSHIP_TYPE as RT
    s = prs.slides.add_slide(like.slide_layout)
    for sh in list(s.shapes):
        sh._element.getparent().remove(sh._element)
    for name in ("Text 0", "Text 1", "Image 0"):
        el = copy.deepcopy(shape(like, name)._element)
        if name == "Image 0":
            blip = el.find(".//" + qn("a:blip"))
            part = like.part.related_part(blip.get(qn("r:embed")))
            blip.set(qn("r:embed"), s.part.relate_to(part, RT.IMAGE))
        s.shapes._spTree.append(el)
    set_text(shape(s, "Text 1"), title)
    lst = prs.slides._sldIdLst
    el = lst[-1]
    lst.remove(el)
    lst.insert(index, el)
    return s


def text_box(slide, x, y, w, h, items, size=13, space=6):
    """Bulleted text box: items are (bold lead, text) pairs."""
    tb = slide.shapes.add_textbox(Emu(x), Emu(y), Emu(w), Emu(h))
    tf = tb.text_frame
    tf.word_wrap = True
    for k, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        p.space_after = Pt(space)
        for txt, bold, col in ((lead, True, NAVY), (body, False, BLACK)):
            if not txt:
                continue
            r = p.add_run()
            r.text = txt + (" " if bold else "")
            r.font.size = Pt(size)
            r.font.name = "Calibri"
            r.font.bold = bold
            r.font.color.rgb = col
    return tb


def methods_chart(slide, x, y, w, h):
    """Stacked bar chart: the 64 papers by methodology family, split by implementation platform."""
    from pptx.chart.data import CategoryChartData
    from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION
    mp = json.load(open(os.path.join(NOTES, "methods_platforms.json")))
    fam, plat = mp["families"], mp["platforms"]
    short_f = ["Tabular Q-learning / RL routing", "Deep / multi-agent RL", "Rule-based / geometric / game theory",
               "Optimisation & metaheuristics", "Deep learning (physical layer)", "Surveys & architectures"]
    short_p = ["ns-2 / ns-3 / Aqua-Sim / QualNet (with MAC)", "Custom MATLAB", "Custom Python / DL",
               "Custom, tool not named", "No experiments (survey)", "Not read yet"]
    assert len(short_f) == len(fam) and len(short_p) == len(plat)
    pf = {i: k for k, v in plat.items() for i in v}
    cd = CategoryChartData()
    cd.categories = list(reversed(short_f))
    for sp, pk in zip(short_p, plat):
        cd.add_series(sp, [sum(1 for i in ids if pf[i] == pk) for ids in reversed(list(fam.values()))])
    gf = slide.shapes.add_chart(XL_CHART_TYPE.BAR_STACKED, Emu(x), Emu(y), Emu(w), Emu(h), cd)
    ch = gf.chart
    ch.has_legend = True
    ch.legend.position = XL_LEGEND_POSITION.BOTTOM
    ch.legend.include_in_layout = False
    ch.legend.font.size = Pt(10)
    ch.font.name = "Calibri"
    ch.category_axis.tick_labels.font.size = Pt(11)
    ch.value_axis.tick_labels.font.size = Pt(10)
    ch.value_axis.has_major_gridlines = True
    ch.value_axis.major_gridlines.format.line.color.rgb = RGBColor(0xD9, 0xD9, 0xD9)
    ch.plots[0].gap_width = 60
    cols = [NAVY, RGBColor(0xC0, 0x50, 0x4D), RGBColor(0x4B, 0xAC, 0xC6), RGBColor(0xA6, 0xA6, 0xA6),
            RGBColor(0xF7, 0x96, 0x46), RGBColor(0xD9, 0xD9, 0xD9)]
    for ser, col in zip(ch.series, cols):
        ser.format.fill.solid()
        ser.format.fill.fore_color.rgb = col
    for ser in ch.series:  # value labels on the non-zero segments only
        for k, v in enumerate(ser.values):
            if v:
                dlab = ser.points[k].data_label
                dlab.position = XL_LABEL_POSITION.CENTER
                tf = dlab.text_frame
                tf.text = str(int(v))
                f = tf.paragraphs[0].runs[0].font
                f.size = Pt(11)
                f.bold = True
                f.color.rgb = WHITE if ser.name != "Not read yet" else BLACK
    gf.name = "Chart: methodology families"
    fams = {f: len(ids) for f, ids in fam.items()}
    sim = len(plat[list(plat)[0]])
    return fams, sim, len(mp["real_water_data"]["ids"]), fam, plat, pf


# ---------------------------------------------------------------- data
def load():
    recs = {}
    for f in glob.glob(os.path.join(NOTES, "P[0-9][0-9].json")):
        j = json.load(open(f))
        recs[j["id"]] = j
    idx = {x["id"]: x for x in json.load(open(os.path.join(NOTES, "papers_index.json")))}
    ng = json.load(open(os.path.join(NOTES, "novelty_and_gaps.json")))
    return recs, idx, ng


def ieee(r):
    authors = [a.strip() for a in re.split(r",\s*(?:and\s+)?|\s+and\s+", r["authors"]) if a.strip()]
    if len(authors) > 6:
        a = authors[0] + " et al."
    elif len(authors) > 1:
        a = ", ".join(authors[:-1]) + ", and " + authors[-1]
    else:
        a = authors[0]
    venue = r["venue"]
    yr = str(r["year"])
    v = venue if yr in venue else f"{venue}, {yr}"
    doi = re.sub(r"^https?://(dx\.)?doi\.org/", "", r.get("doi") or "")
    return f"{a}, “{r['title']},” {v}, doi: {doi}."


# ---------------------------------------------------------------- citations, notes
def number_citations(prs):
    """Replace ⟦name⟧ placeholders by [n], numbering works in order of first appearance. Returns the order."""
    runs = []
    for s in prs.slides:
        for sh in s.shapes:
            frames = []
            if sh.has_text_frame:
                frames.append(sh.text_frame)
            if sh.has_table:
                frames += [cell.text_frame for row in sh.table.rows for cell in row.cells]
            for tf in frames:
                runs += [r for p in tf.paragraphs for r in p.runs]
    order = []
    for r in runs:
        for grp in TOKEN.findall(r.text):
            for n in grp.split("|"):
                if n not in order:
                    order.append(n)
    num = {n: i + 1 for i, n in enumerate(order)}
    for r in runs:
        if "⟦" in r.text:
            r.text = TOKEN.sub(lambda m: "[" + ", ".join(str(k) for k in sorted(num[n] for n in m.group(1).split("|")))
                               + "]", r.text)
    return order


def place_figures(slide, files, layout, x, y, w, h, gap=150000, max_up=1.8):
    """Place the cropped figures inside (x, y, w, h), side by side ("row") or stacked ("col"), at one common
    scale; returns the right edge and the bottom of what was placed."""
    from PIL import Image
    nat = []
    for f in files:
        px_w, px_h = Image.open(os.path.join(FIGS, f)).size
        nat.append((px_w / 300 * 914400, px_h / 300 * 914400))   # cropped at 300 dpi
    n = len(nat)
    if layout == "row":
        scale = min((w - gap * (n - 1)) / sum(a for a, _ in nat), h / max(b for _, b in nat), max_up)
    else:
        scale = min(w / max(a for a, _ in nat), (h - gap * (n - 1)) / sum(b for _, b in nat), max_up)
    cx, cy, right, bottom = x, y, x, y
    for f, (a, b) in zip(files, nat):
        pw, ph = int(a * scale), int(b * scale)
        px = cx if layout == "row" else x
        pic = slide.shapes.add_picture(os.path.join(FIGS, f), Emu(px), Emu(cy), Emu(pw), Emu(ph))
        pic.line.color.rgb = RGBColor(0xBF, 0xBF, 0xBF)
        pic.line.width = Pt(0.75)
        pic.name = "Figure: " + f[:-4]
        right, bottom = max(right, px + pw), max(bottom, cy + ph)
        if layout == "row":
            cx += pw + gap
        else:
            cy += ph + gap
    return right, bottom


def set_notes(slide, text):
    ns = slide.notes_slide
    if ns.notes_text_frame is None:   # the template's notes master has no body placeholder: add one
        from pptx.oxml import parse_xml
        sp = parse_xml(
            '<p:sp xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
            'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><p:nvSpPr>'
            '<p:cNvPr id="3" name="Notes Placeholder 2"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr>'
            '<p:nvPr><p:ph type="body" idx="1"/></p:nvPr></p:nvSpPr><p:spPr><a:xfrm><a:off x="685800" '
            'y="4400550"/><a:ext cx="5486400" cy="3600450"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/>'
            '</a:prstGeom></p:spPr><p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:endParaRPr lang="en-US"/></a:p>'
            '</p:txBody></p:sp>')
        ns.shapes._spTree.append(sp)
    ns.notes_text_frame.text = text


def remove(slide, name):
    el = shape(slide, name)._element
    el.getparent().remove(el)


def caption(slide, x, y, w, h, text, size=11):
    cap = slide.shapes.add_textbox(Emu(x), Emu(y), Emu(w), Emu(h))
    cap.text_frame.word_wrap = True
    r = cap.text_frame.paragraphs[0].add_run()
    r.text = text
    r.font.size = Pt(size)
    r.font.name = "Calibri"
    r.font.italic = True
    r.font.color.rgb = GREY
    return cap


def tex(t):
    """Plain text to LaTeX (pdfLaTeX, utf8)."""
    for a, b in (("&", "\\&"), ("%", "\\%"), ("$", "\\$"), ("#", "\\#"), ("_", "\\_"), ("{", "\\{"),
                 ("}", "\\}"), ("~", "\\textasciitilde{}"), ("^", "\\textasciicircum{}")):
        t = t.replace(a, b)
    return t


PREAMBLE = [r"\documentclass[11pt,a4paper]{article}",
            r"\usepackage[T1]{fontenc}\usepackage[utf8]{inputenc}\usepackage{mathptmx}",
            r"\usepackage[scaled=0.92]{helvet}\renewcommand{\familydefault}{\sfdefault}",
            r"\usepackage[margin=2cm]{geometry}\usepackage{enumitem}\usepackage{titlesec}",
            r"\usepackage{xcolor}\definecolor{navy}{HTML}{1D2F82}",
            r"\titleformat{\section}{\large\bfseries\color{navy}}{}{0pt}{}",
            r"\titlespacing*{\section}{0pt}{10pt}{3pt}",
            r"\setlist[itemize]{leftmargin=1.2em,itemsep=2pt,topsep=2pt}",
            r"\ifdefined\DeclareUnicodeCharacter",  # pdfLaTeX; XeTeX (tectonic) is Unicode already
            r"\DeclareUnicodeCharacter{03C1}{$\rho$}\DeclareUnicodeCharacter{00D7}{$\times$}",
            r"\DeclareUnicodeCharacter{03BA}{$\kappa$}\DeclareUnicodeCharacter{00B7}{$\cdot$}",
            r"\DeclareUnicodeCharacter{2265}{$\geq$}\DeclareUnicodeCharacter{2212}{$-$}",
            r"\fi",
            r"\setlength{\parindent}{0pt}\pagestyle{plain}"]
BYLINE = (r"Amritha S (23BEC1368), Yugeshwaran P (23BEC1404). Guide: Dr. Sivakumar S, SENSE, VIT Chennai.")


def seconds(time):
    return float(time.split()[0]) * (60 if "min" in time else 1)


def pdflatex(body, path):
    import shutil
    import subprocess
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        with open(os.path.join(d, "x.tex"), "w", encoding="utf-8") as f:
            f.write("\n".join(body) + "\n")
        if shutil.which("pdflatex"):
            for _ in range(2):
                r = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "x.tex"], cwd=d,
                                   capture_output=True, text=True)
                assert r.returncode == 0, r.stdout[-2000:]
        else:  # tectonic runs as many passes as it needs
            r = subprocess.run(["tectonic", "--keep-logs", "x.tex"], cwd=d, capture_output=True, text=True)
            assert r.returncode == 0, (r.stdout + r.stderr)[-2000:]
        with open(os.path.join(d, "x.pdf"), "rb") as f, open(path, "wb") as g:
            g.write(f.read())


def speaking_points_pdf(notes, ask, path):
    """The speaker notes as a short PDF: one section per slide with its time, then likely questions."""
    secs = sum(seconds(t) for _, t, _ in notes)
    body = PREAMBLE + [r"\begin{document}",
            r"{\LARGE\bfseries\color{navy} Review 0: Speaking Points}\par\smallskip",
            "{\\small " + tex(TITLE) + r"\\ " + BYLINE + r"\\ " +
            tex(f"One section per slide, about {round(secs / 60)} minutes in all. The same text is in the speaker "
                f"notes of Review0_LAQR-E.pptx; both are written by build_review0_deck.py from the result files.")
            + "}\\par"]
    for k, (title, time, lines) in enumerate(notes, 1):
        body += [r"\section{" + f"{k}. {tex(title)} " + r"\normalfont\small\color{gray}(" + tex(time) + ")}",
                 r"\begin{itemize}"] + [r"\item " + tex(x) for x in lines] + [r"\end{itemize}"]
    body += [r"\section{If asked}", r"\begin{itemize}"]
    body += [r"\item \textbf{" + tex(q) + "} " + tex(a) for q, a in ask]
    body += [r"\end{itemize}", r"\end{document}"]
    pdflatex(body, path)


def speech_pdf(notes, ask, path):
    """The same notes as a script to read aloud: larger type, prose, a cue per slide with its start time."""
    secs = sum(seconds(t) for _, t, _ in notes)
    body = PREAMBLE + [r"\usepackage{setspace}\setstretch{1.25}\setlength{\parskip}{6pt}", r"\begin{document}",
            r"{\LARGE\bfseries\color{navy} Review 0: Speech}\par\smallskip",
            "{\\small " + tex(TITLE) + r"\\ " + BYLINE + r"\\ " +
            tex(f"About {round(secs / 60)} minutes. Grey line: slide number, title, start time and length. "
                f"Same words as the speaker notes in Review0_LAQR-E.pptx.") + "}\\par\\medskip", r"\large"]
    t = 0
    for k, (title, time, lines) in enumerate(notes, 1):
        body += [r"\par\vspace{8pt}{\normalsize\color{navy}\bfseries Slide " + f"{k}: {tex(title)}" +
                 r"\hfill\normalfont\color{gray}" + f"{int(t // 60)}:{int(t % 60):02d} · {tex(time)}" + r"}\par",
                 r"\nopagebreak " + " ".join(tex(x) for x in lines) + r"\par"]
        t += seconds(time)
    body += [r"\par\vspace{8pt}{\normalsize\color{navy}\bfseries If asked}\par"]
    body += [r"\textbf{" + tex(q) + "} " + tex(a) + r"\par" for q, a in ask]
    body += [r"\end{document}"]
    pdflatex(body, path)


# ---------------------------------------------------------------- slides
def main():
    recs, idx, ng = load()
    prs = Presentation(SRC)
    S = list(prs.slides)
    assert len(S) == 15, "the template's nine sections; the Introduction has 5 paper slides and a novelty slide"
    s_title, s_intro, *s_papers, s_nov, s_prob, s_obj, s_meth, s_out, s_tools, s_time, s_ref = S
    assert len(s_papers) == len(TOP5)
    for n, s in enumerate(S, 1):
        set_text(shape(s, "Text 0"), str(n))

    # results used on the slides and in the notes (all held out: seeds 0-9, settings fixed beforehand)
    import results_table as rt
    dr = {v: (label, m) for v, label, ours, m in rt.density_rows()}
    big = (300, 400, 500)
    le_d = [dr["laqr_e"][1][n] for n in big]
    q_d = [dr["qlfr"][1][n] for n in big]
    d = rt.full_runs()
    fr = {v: m for v, label, ours, m in rt.full_rows(d)}
    energy = d[d.seedset == "kmeas9_eval"].groupby("variant").energy_used.mean()
    vs_q = rt.paired(d, "laqr_e", "qlfr")
    assert all(row[2] >= 0 for row in vs_q), "the slides say LAQR-E is never below QLFR"
    front, sm = rt.notice_results()
    assert all(e < 1 for e in sm["energy"]) and sm["down"] == 0
    so = rt.sonar_results()[0]
    rmean, rpair = rt.replay_results()
    rm, rp = rmean[5], rpair[5]
    sites = [s for s, _ in rt.SITES if (s, "laqr_e_n") in rm]
    assert len(sites) == 7, "all seven measured channels finished"
    rep_n = [rm[(s, "laqr_e_n")][0] for s in sites]
    rep_q = [rm[(s, "qlfr")][0] for s in sites]
    rep_r = [rm[(s, "qlfr_r")][0] for s in sites]
    up_q = sum(1 for s in sites if rp[(s, "laqr_e_n", "qlfr")][0] - rp[(s, "laqr_e_n", "qlfr")][1] > 0)
    up_r = sum(1 for s in sites if rp[(s, "laqr_e_n", "qlfr_r")][0] - rp[(s, "laqr_e_n", "qlfr_r")][1] > 0)
    rep_e = [rp[(s, "laqr_e_n", "qlfr")][2] for s in sites]

    def rng(xs, f="{:.2f}", sep="–"):
        lo, hi = f.format(min(xs)), f.format(max(xs))
        return lo if lo == hi else lo + sep + hi

    def r2s(xs):
        lo, hi = rt.r2(min(xs)), rt.r2(max(xs))
        return lo if lo == hi else f"{lo}–{hi}"

    lt_r_energy = energy["lqt2or_r"] / energy["laqr_e"]

    # 20 held-out seeds (0-19), Holm-corrected over 16 cases: the summary table of ns3_summary_headline20.md
    h20 = {}
    for ln in open(os.path.join(RESULTS, "ns3_summary_headline20.md"), encoding="utf-8"):
        cells = [x.strip() for x in ln.strip().strip("|").split("|")]
        if len(cells) == 8 and " vs " in cells[0] and cells[1] == "20":
            up, down = (int(x) for x in cells[4].strip("*").split(" / "))
            h20[cells[0]] = {"up": up, "down": down, "dpdr": cells[5], "energy": cells[6]}
    hq, hl = h20["LAQR-E+N vs QLFR"], h20["LAQR-E+N vs LQ-T2OR+R"]
    assert hq["down"] == 0, "the slide says LAQR-E + notice is never below QLFR on 20 seeds"

    # 1. Title slide (to be signed by the guide and scanned)
    head, tail = TITLE.split(": ", 1)
    t3 = shape(s_title, "Text 3")
    set_text(t3, head + ":", size=20)
    r0 = t3.text_frame.paragraphs[0].runs[0]._r
    r1 = copy.deepcopy(r0)
    r1.find(qn("a:t")).text = tail
    br = r0.makeelement(qn("a:br"), {})
    br.append(copy.deepcopy(r0.find(qn("a:rPr"))))
    r0.addnext(br)
    br.addnext(r1)
    t5 = shape(s_title, "Text 5")
    set_text(t5, "Amritha S (23BEC1368)", size=13)
    r = t5.text_frame.add_paragraph().add_run()
    r.text = "Yugeshwaran P (23BEC1404)"
    r.font.size = Pt(13)
    r.font.name = "Calibri"
    t5.top, t5.height = Emu(2990000), Emu(440000)
    set_text(shape(s_title, "Text 8"), "Dr. Sivakumar S, SENSE")
    set_text(shape(s_title, "Text 11"), "B.Tech, SENSE, VIT Chennai")
    set_text(shape(s_title, "Text 14"), "Zeroth Review  ·  16.12.2026 (Wednesday)")

    # 2. Introduction
    set_bullets(shape(s_intro, "Text 2"), [
        ("Background:", "sensors in the sea measure the water (temperature, pressure, salinity, oil leaks) "
                        "and send each reading as a small packet to floating buoys, which radio it to shore. "
                        "Radio does not travel through water, so sensors use sound and relay each packet "
                        "sensor to sensor: one hop is up to about 150 m."),
        ("-", "Sound is slow (about 1,500 m/s), links carry a few kbit/s, packets collide, nodes drift with "
              "the currents, and batteries are hard to replace."),
        ("Motivation:", "at every hop a node must choose which neighbours (nodes within hearing range) forward the packet, and how many. "
                        "Each lost or duplicated packet drains several batteries. Uses: ocean and climate "
                        "monitoring, offshore pipelines, tsunami warning, harbour security."),
        ("Existing work:", ""),
        ("-", f"Our base paper, QLFR {c('QLFR')}: Q-learning ranks the neighbours, the sender lists the top N "
              f"as forwarders, each waits by rank, and the first one that got the packet forwards it."),
        ("-", f"Anypath routing: DBR {c('DBR')}, HydroCast {c('HydroCast')}. Q-learning routing: "
              f"QELAR {c('QELAR')}, CARMA {c('CARMA')}, LQ-T2OR {c('LQ-T2OR')} (2026)."),
        ("-", f"How many forwarders a hop needs: BGOR {c('BGOR')}, CARMA {c('CARMA')}."),
        ("Literature survey:", "64 papers (2008–2026) from IEEE, Elsevier, Springer and ACM through the VIT "
                               "library; 62 read in full and annotated. The full table is in the report."),
    ], size=17, space=9)

    # 3-7. Literature survey: the five closest papers, one slide each, with their own figures
    for k, (s, pp) in enumerate(zip(s_papers, TOP5), 1):
        set_text(shape(s, "Text 1"), f"Literature Survey {k} of 5: {pp['title']}")
        sub = s.shapes.add_textbox(Emu(640080), Emu(960000), Emu(10500000), Emu(300000))
        sub.text_frame.margin_left = Emu(0)
        sub.text_frame.word_wrap = True
        sub.text_frame.paragraphs[0].alignment = PP_ALIGN.LEFT
        r = sub.text_frame.paragraphs[0].add_run()
        r.text = f"{pp['who']} {c(pp['key'])}"
        r.font.size, r.font.name, r.font.italic, r.font.color.rgb = Pt(13), "Calibri", True, GREY
        fx, fy, fw, fh = 640080, 1370000, 6300000, 4720000
        right, bottom = place_figures(s, pp["figs"], pp["layout"], fx, fy, fw, fh)
        caption(s, fx, bottom + 50000, right - fx, 420000, f"From {c(pp['key'])}. {pp['fig_note']}", size=10.5)
        body = shape(s, "Text 2")
        body.left, body.top = Emu(right + 300000), Emu(1330000)
        body.width, body.height = Emu(11550000 - right - 300000), Emu(5250000)
        body.text_frame.margin_top = Emu(0)
        items = [("What it does:", "")] + [("-", x) for x in pp["does"]]
        items += [("Tested on:", pp["tested"]), ("Gap:", "")] + [("-", x) for x in pp["gap"]]
        items += [("What we do differently:", "")] + [("-", x) for x in pp["ours"]]
        wide = body.width > 5800000
        set_bullets(body, items, size=15 if wide else 13.5, space=5 if wide else 3, sub_color=BLACK)

    # 8. Gaps and novelty: what is ours, what it fixes, what it builds on, and the proof
    import pandas as pd
    est = [ln for ln in open(os.path.join(RESULTS, "ns3_summary_cb.md"), encoding="utf-8")
           if re.match(r"\| (desync|sync) \| \d+ \| [\d,]+ \|", ln)]
    assert len(est) == 10, "estimator-accuracy table: 2 traffic patterns x 5 sizes"
    est_n = sum(int(ln.split("|")[3].replace(",", "")) for ln in est)
    est_b = [float(re.search(r"\(([+-][\d.]+)\) \|\s*$", ln).group(1)) for ln in est]
    cor = pd.read_csv(os.path.join(RESULTS, "ns3_correlation.csv")).groupby("sources")[["hopMiss", "hopPredTrue"]].mean()
    cm = cor.hopMiss / cor.hopPredTrue
    set_text(shape(s_nov, "Text 1"), "Literature Survey: Gaps and Our Novelty")
    nb = shape(s_nov, "Text 2")
    nb.height = Emu(420000)
    set_bullets(nb, [("How we decided:", "we claim only what none of the 64 surveyed papers does, credit the "
                                        "rest, and back each claim with a proof or a result file in our "
                                        "repository.")], size=14)
    rows = [["Our novelty", "Gap in the surveyed papers", "Why it is new (closest prior work)", "Evidence"],
            [[("N1. Link estimate from the order of overheard forwards", True)],
             "Link quality from formulas (RLOR, LQ-T2OR) or plain counts (CARMA, QELAR); none can tell which "
             "listed nodes missed the packet",
             f"Learning from overheard data is known {c('CARMA', 'QELAR')}; rank feedback comes from cascading "
             f"bandits {c('Cascading')}. Using it in routing, with a proof of its bias, is in none of the 64 papers",
             f"Theorem 1 (proof). Against ns-3 ground truth, {est_n / 1e6:.1f} million samples: within "
             f"{min(est_b):+.2f} to {max(est_b):+.2f} of the true rate"],
            [[("N2. Losses that hit every listed node at once", True)],
             "QLFR, CARMA and BGOR size the list as if listed nodes lost packets independently",
             f"Known in land networks (κ factor {c('kappa')}); first measured and modelled for underwater "
             f"anypath routing",
             f"Theorem 2. ns-3, 10 sources: hops fail {cm[10]:.1f}× as often as independent losses predict"],
            [[("N4. Delivery notice from the buoy", True)],
             "Copies keep flowing after delivery; cancelling them needs forwarders that hear each other "
             "(QLFR, PCQR, RLOR)",
             f"Stopping copies once delivered is known on land (MORE {c('MORE')}); a louder buoy notice for "
             f"underwater anypath routing is in none of the 64 papers",
             f"Held out, {sm['cases']} cases: sensor energy lower in all {sm['cases']}; delivery up in "
             f"{sm['up']}, never down"],
            [[("N5. Free sonar: ranges from the routing echoes", True)],
             f"Underwater ranging needs anchor beacons, synchronised clocks or extra fields "
             f"{c('UPS', 'Montanari')}",
             "Uses the waiting time the protocol already imposes, so it needs no extra packet or byte",
             f"Held out, 300 nodes: {so['ranges']:,.0f} ranges per run; median error "
             f"{so['measured']['range_p50']:.1f} m on measured channels"]]
    t = add_table(s_nov, 640080, 1900000, 10881360, rows, [22, 26, 30, 22], size=12, head_size=13,
                  row_h=1000000, fills=[GREEN] * 4)
    t.rows[0].height = Emu(400000)
    for i in range(1, 5):
        for j in (1, 2, 3):
            t.cell(i, j).fill.fore_color.rgb = WHITE if i % 2 else ALT
    caption(s_nov, 640080, 1900000 + 400000 + 4 * 1000000 + 100000, 10881360, 400000,
            "Not claimed: learning link quality from overheard data in general, choosing the list length per "
            "hop, and duplicate suppression; these are credited to the papers above.", size=11)

    # 9. Problem statement
    set_bullets(shape(s_prob, "Text 2"), [
        ("Problem definition:", "in Q-learning anypath routing each hop must choose which neighbours to list "
                                "as forwarders, and how many. For that a node needs to know how likely each "
                                "neighbour is to receive the packet, collisions included, and it should learn "
                                "this without extra messages."),
        ("Gaps found in the survey (62 papers read in full):", ""),
        ("-", "Link quality comes from formulas, fixed tables or beacons; none of them sees data packets "
              "colliding. In our ns-3 tests a beacon-based router delivers 23 to 45 points less than QLFR."),
        ("-", f"QLFR {c('QLFR')} uses one list length for every hop; the sizing rules in "
              f"{c('BGOR', 'CARMA')} assume forwarders lose packets independently."),
        ("-", "About 33 nodes forward each packet on a 5 to 6 hop path, and 59–71% of all data transmissions "
              "are copies of packets a buoy already has."),
        ("-", "Most papers test without a MAC layer, on small fixed networks; 2 of 62 share their code."),
        ("Scope:", "the routing layer of a 3-D network in ns-3 (UAN module), ALOHA and CW MAC, fading measured "
                   "at sea, moving nodes. Simulation only, no hardware."),
        ("Target size:", "100 to 500 nodes, more than the 100 most papers stop at, and 5 to 6 hops from the "
                         "sea floor to a buoy; a 150 to 200 node run is kept for the NetAnim view so every node "
                         "stays visible."),
    ], size=17, space=9)

    # 4. Objectives
    set_bullets(shape(s_obj, "Text 2"), [
        ("Main objective:", "design and test LAQR-E, a Q-learning anypath routing protocol that learns how "
                            "reliable each neighbour is from the data packets it overhears, with no extra "
                            "messages, and uses this to size each hop's list of forwarders. It must beat QLFR "
                            "in ns-3."),
        ("Specific objectives (measurable):", ""),
        ("-", "O1. Re-implement QLFR from its paper and match its published delay within 0.03 s."),
        ("-", "O2. Link estimate from overheard forwards: within 0.1 of the true reception rate in ns-3, with "
              "no extra packet or header byte."),
        ("-", "O3. Deliver at least 95% of packets at 300 to 500 nodes (ALOHA MAC), and never less than QLFR "
              "in any tested scenario."),
        ("-", "O4. Delivery notice from the buoy: less sensor energy in every tested case, with no loss of "
              "delivery."),
        ("-", "O5. Free sonar: node-to-node ranges from the routing echoes the sender already hears, with no "
              "extra packet; median range error under 5 m on measured sea channels."),
        ("-", f"O6. Compare with 7 baselines, including the 2026 protocols LQ-T2OR and LQARP {c('LQARP')}, on "
              f"unseen seeds with 95% confidence intervals and on 7 measured sea channels; release all code."),
    ], size=17, space=9)

    # 11. Proposed methodology: two lines, then QLFR and LAQR-E side by side
    body = shape(s_meth, "Text 2")
    body.left, body.top, body.width, body.height = Emu(640080), Emu(1010000), Emu(10881360), Emu(560000)
    body.text_frame.margin_top = body.text_frame.margin_bottom = Emu(0)
    set_bullets(body, [
        ("Approach:", "keep QLFR's Q-learning ranking and timed forwarding; change how each hop builds its "
                      "forwarder list, and let the buoys cancel spare copies."),
        ("Modules:", "M1 reproduce QLFR · M2 link estimate from overheard forwards (N1) · M3 per-hop list "
                     "+ retry (N2) · M4 buoy notice (N4) · M5 free sonar (N5) · M6 tests"),
    ], size=12.5, space=2)
    remove(s_meth, "Diagram Area")
    a = diagrams.COMPARE_AREA
    assert body.top + body.height <= a["y0"] * 1e6, "text above the flowchart"
    drawio_picture(s_meth, "compare", "Two flowcharts side by side. Left, QLFR: rank neighbours by Q-value, take "
                   "the first N, broadcast, hop done with no check or retry. Right, LAQR-E: the same steps plus a "
                   "notice check, a list sized per hop to reach rho, a check for the overheard forward that updates "
                   "the link estimate, a notice check, a miss count and one retry.")
    caption(s_meth, 540000, 6470000, 9000000, 280000,
            "Flowchart drawn in draw.io; editable source: plan_flowchart.drawio (page “QLFR and LAQR-E side by side”).",
            size=9)

    # 6. Expected outcomes: deliverables and targets on the left, held-out results so far on the right
    body = shape(s_out, "Text 2")
    body.width = Emu(4300000)
    set_bullets(body, [
        ("Deliverables:", ""),
        ("-", "LAQR-E in ns-3 (C++), with all code, scripts and raw results"),
        ("-", "A journal paper (IEEE IoT Journal or IEEE TMC) and the project report"),
        ("-", "The 64-paper survey: annotated PDFs and the Excel sheet"),
        ("Target performance:", "at least 95% delivery at 300 to 500 nodes, never below QLFR, no more energy "
                                "per delivered packet than QLFR with a retry, at most 2 s extra delay."),
        ("Applications:", "longer-lasting seabed monitoring, and node positions for free from the routing "
                          "traffic (no extra hardware or messages)."),
        ("Still open:", "positions for moving nodes; tests at sea."),
    ], size=14, space=9)
    x_t, w_t = 5150000, 6400000
    res = [["Results so far (ns-3, unseen seeds)", "LAQR-E", "Compared with"],
           ["Delivery, 300–500 nodes, ALOHA MAC", r2s(le_d), f"QLFR {c('QLFR')}: {r2s(q_d)}"],
           ["Delivery, 8 scenarios, fading measured at sea", rt.r2(fr["laqr_e"]["pdr_k9"]),
            [f"QLFR {rt.r2(fr['qlfr']['pdr_k9'])} · LQ-T2OR {rt.r2(fr['lqt2or']['pdr_k9'])} · "
             f"QLAR {c('QLAR')} {rt.r2(fr['qlar']['pdr_k9'])} · LQARP {rt.r2(fr['lqarp']['pdr_k9'])}",
             f"LQ-T2OR + our retry {rt.r2(fr['lqt2or_r']['pdr_k9'])}, at {lt_r_energy:.1f}× our energy"]],
           ["Buoy delivery notice (N4), 16 cases", f"{rng(sm['energy'])}×",
            f"sensor energy against LAQR-E without it; delivery up in {sm['up']}, down in none"],
           ["Free sonar (N5), 300 nodes", f"{so['ranges']:,.0f} ranges",
            f"per run, 0 extra packets; median error {so['measured']['range_p50']:.1f} m on measured channels"],
           [f"7 measured sea channels {c('UWA')}, + notice", r2s(rep_n),
            f"QLFR {r2s(rep_q)}, QLFR + retry {r2s(rep_r)}; higher at {min(up_q, up_r)} of 7 sites, "
            f"energy {rng(rep_e)}×"],
           ["LAQR-E + notice, 20 seeds, Holm-corrected",
            f"{hq['up']} / 16 higher",
            f"vs QLFR, none lower ({hq['dpdr']} pts); vs LQ-T2OR + retry {hl['up']} higher, {hl['down']} "
            f"lower (1–2 sources), at {hl['energy']}× its energy"]]
    row_h = 610000
    t = add_table(s_out, x_t, 1325880, w_t, res, [28, 13, 59], size=12, head_size=13, row_h=row_h,
                  fills=[None] * (len(res) - 1))
    t.rows[0].height = Emu(420000)
    t.rows[2].height = Emu(860000)
    for i in range(1, len(res)):
        cell = t.cell(i, 1)
        for p in cell.text_frame.paragraphs:
            for r in p.runs:
                r.font.bold = True
        cell.fill.fore_color.rgb = GREEN
    y_cap = 5900000  # below the table as rendered (rows grow to fit their text)
    caption(s_out, x_t, y_cap, w_t, 480000,
            "Settings fixed on separate seeds before testing; first five rows on seeds 0–9, last row on seeds "
            "0–19. LQ-T2OR and LQARP are our re-implementations from their papers. Delivery = share of packets "
            "that reach a buoy.")

    # 7. Tools: one table, grouped by kind; every entry is used in the repository
    tools = [
        ("Hardware", "None", "Simulation study; runs on a laptop"),
        ("Simulator", f"ns-3.44 {c('ns-3')}, discrete-event network simulator (C++)",
         "The whole network: 100–500 sensors, 5 surface buoys"),
        ("ns-3 underwater (UAN) module", "UanChannel, UanPhyGen, UanNoiseModelDefault",
         "Acoustic channel, modem, packet collisions (SINR), ambient noise"),
        ("", "UanPropModelThorp + our fading model", "Thorp sound absorption; Rician / Rayleigh fading; "
                                                     "replay of measured sea channels"),
        ("", "UanMacAloha, UanMacCw", "MAC protocols (ALOHA and contention window)"),
        ("ns-3 energy and mobility", "AcousticModemEnergyModel, BasicEnergySource",
         "Battery per node (transmit, receive, idle): energy and lifetime"),
        ("", "MobilityHelper + our 3-D random walk", "Moving nodes (0–5 m/s)"),
        ("", "NetAnim, ns-3 real-time mode", "Watching runs live"),
        ("Protocol code", "C++17, built with CMake + Ninja", "QLFR, LAQR-E and baselines QLAR, LQ-T2OR, LQARP, "
                                                            "DBR as ns-3 code"),
        ("", "Python 3 simulator", "QLFR re-implemented to reproduce the base paper"),
        ("Analysis", "Python: NumPy, SciPy, pandas, matplotlib",
         "Statistics (paired 95% intervals), least-squares positioning, figures"),
        ("", "Bash + xargs, pytest, ruff", "Thousands of parallel runs; tests; regression check"),
        ("Data", f"Underwater Acoustic Channel Library {c('UWA')}, uwa-channels toolbox",
         "7 sea-trial recordings (0.1–14 km): fading and timing errors"),
        ("", "VIT library (myLOFT)", "IEEE Xplore, ScienceDirect, SpringerLink and ACM papers"),
        ("Documents", "Git + GitHub, LaTeX, draw.io, python-pptx, openpyxl",
         "Version control, report and paper, diagrams, slides, survey sheet"),
    ]
    remove(s_tools, "Text 2")
    fills, shade = [], True
    for cat, _, _ in tools:
        shade = (not shade) if cat else shade
        fills.append(ALT if shade else WHITE)
    rows = [["Kind", "Tool", "Used for"]] + [[(cat, True) if cat else "", tool, use] for cat, tool, use in tools]
    add_table(s_tools, 640080, 1280160, 10881360, rows, [20, 37, 43], size=11, head_size=12, row_h=300000,
              fills=fills)

    # 8. Timeline
    tbl = next(sh.table for sh in s_time.shapes if sh.has_table)
    plan = [
        ("Literature survey and problem identification (64 papers; QLFR reproduced)",
         "Oct 2026 – Dec 2026", "Zeroth Review"),
        ("Design and method finalisation (estimator, per-hop lists, Theorems 1–2)",
         "Dec 2026 – Jan 2027", "Review 1"),
        ("Implementation / development in ns-3 (LAQR-E and 7 baselines)", "Jan 2027 – Feb 2027", "Review 2"),
        ("Testing, validation and result analysis (held-out seeds, measured channels)",
         "Feb 2027 – Mar 2027", "Review 3"),
        ("Report, journal paper and final demonstration", "Mar 2027 – Apr 2027", "Final Review"),
    ]
    for i, (a_, b_, m_) in enumerate(plan, 1):
        for j, v in ((1, a_), (2, b_), (3, m_)):
            para = tbl.cell(i, j).text_frame.paragraphs[0]
            if para.runs:
                para.runs[0].text = v
                for rr in para.runs[1:]:
                    rr.text = ""
            else:
                rr = para.add_run()
                rr.text = v
                rr.font.name = "Calibri"
    for row in tbl.rows:
        row.height = Emu(400000)
        for cell in row.cells:
            for para in cell.text_frame.paragraphs:
                for rr in para.runs:
                    rr.font.size = Pt(11)
    nt = shape(s_time, "Note")
    set_text(nt, "A working ns-3 prototype already exists, with QLFR re-implemented, the estimator and a first "
                 "evaluation. The plan above tests it further and writes it up.")
    nt.top, nt.width = Emu(6000000), Emu(10500000)
    lab = s_time.shapes.add_textbox(Emu(640080), Emu(4080000), Emu(6000000), Emu(300000))
    lab.text_frame.margin_left = Emu(0)
    lr = lab.text_frame.paragraphs[0].add_run()
    lr.text = "How the work will run"
    lr.font.size = Pt(13)
    lr.font.bold = True
    lr.font.color.rgb = NAVY
    drawio_picture(s_time, "plan", "How the work will run: survey, reproduce, design, tune, test, write")


    # Extra slides asked for at Review 0: methodology clusters, more-than-feedback novelty, implementable + journal
    s_mc = new_slide(prs, s_nov, "Literature Survey: Methods and Implementation (64 Papers)", 2)
    fams, n_sim, n_sea, fam, plat, pf = methods_chart(s_mc, 500000, 1150000, 7300000, 5150000)
    custom = sum(len(v) for k, v in plat.items() if k.startswith("Custom"))
    read = 64 - len(plat["PDF not yet read"])
    qfam = fam["Tabular Q-learning / RL routing"]
    q_sim = sum(1 for i in qfam if pf[i].startswith("Packet-level"))
    text_box(s_mc, 7950000, 1250000, 3750000, 5000000, [
        ("Main methods:", f"tabular Q-learning ({fams['Tabular Q-learning / RL routing']}), deep RL "
                          f"({fams['Deep / multi-agent RL']}), rule-based or game-theoretic forwarding "
                          f"({fams['Rule-based, geometric or game-theoretic forwarding']}), optimisation "
                          f"({fams['Optimisation and metaheuristics (ACO, PSO, Lyapunov, GA, scheduling)']})."),
        ("Implementation:", f"only {n_sim} of {read} papers use a packet-level network simulator with a real MAC; "
                            f"{custom} use custom MATLAB, Python or unnamed code, where collisions are rarely "
                            f"modelled."),
        ("Real water data:", f"only {n_sea} papers use a sea, lake or pool test or measured channels."),
        ("Our cluster:", f"Q-learning routing, {q_sim} of {len(qfam)} in a network simulator. We use ns-3 with "
                         f"collisions plus measured sea channels."),
    ], size=13, space=8)
    caption(s_mc, 500000, 6330000, 11000000, 300000,
            "Per-paper classification: Excel sheets “Methods and implementation” and “Methods by family”.", size=10)

    s_mf = new_slide(prs, s_nov, "Literature Survey: Methodology Families", 3)
    import sys
    sys.path.insert(0, os.path.join(HERE, "..", "..", "literature_survey"))
    import build_survey_xlsx as bsx
    rows = [["Methodology family", "Papers", "What it does", "How it is implemented", "What it misses"]]
    for f, ids in fam.items():
        what, how, miss = bsx.FAMILY_INFO[f]
        rows.append([(f, True), str(len(ids)), what, how, miss])
    add_table(s_mf, 500000, 1150000, 11200000, rows, [17, 6.5, 27, 24.5, 25], size=12.5, head_size=13.5)

    s_nb = new_slide(prs, s_nov, "Why This Is More Than Adding a Feedback Mechanism",
                     [x.slide_id for x in prs.slides].index(s_nov.slide_id) + 1)
    nb_rows = [["Kind of contribution", "What we contribute", "Why it is new"],
               [("Theory (N1)", True),
                "Theorem 1: the order of overheard forwards is a censored observation of several candidates at "
                "once; proved unbiased when the forward is heard and never over-optimistic otherwise; checked "
                "against 7.3 million ns-3 ground-truth samples.",
                "Overhearing as feedback exists (CARMA, QELAR, IR2P). None reads the rank order, treats "
                "suppressed candidates as censored, or proves the bias."],
               [("Measurement + model (N2)", True),
                "First measurement of correlated losses in underwater anypath: a hop fails up to 2.4× more often "
                "than independence predicts. Theorem 2 (persistence 0.43–0.50) explains why more forwarders stop "
                "helping and one retry does.",
                "Every reliability formula in the survey, BGOR's included, assumes independent losses; we show "
                "where that breaks."],
               [("Protocol mechanism (N4)", True),
                "59–71% of transmissions carry packets a buoy already has. The buoy's notice, 12 dB louder, "
                f"stops them: sensor energy {rng(sm['energy'])}× with no delivery loss.",
                "Duplicate suppression is local; no surveyed paper measures post-delivery copies or stops them "
                "from the sink."],
               [("New capability (N5)", True),
                f"Free sonar: about {so['ranges']:,.0f} node-to-node ranges per run from the routing echoes, zero "
                f"extra packets; median error {so['measured']['range_p50']:.1f} m on measured channels.",
                "No paper found reads ranges from holding-time forwards."],
               [("Evaluation", True),
                "ns-3 with real collisions, 7 baselines, 20 held-out seeds with Holm correction, a second "
                "independent simulator, up to 1000 nodes, 7 measured sea channels.",
                f"{n_sim} of {read} surveyed papers use a network simulator with MAC; 2 share code."]]
    add_table(s_nb, 500000, 1150000, 11200000, nb_rows, [16, 46, 38], size=13, head_size=14)
    caption(s_nb, 500000, 6250000, 11200000, 350000,
            "Not claimed: per-hop sizing (BGOR, CARMA), duplicate suppression (DBR, HydroCast), learning from "
            "overheard data in general (CARMA, QELAR).", size=10.5)

    s_ij = new_slide(prs, s_nov, "Is It Implementable? Is There Journal Scope?", [x.slide_id for x in prs.slides].index(s_out.slide_id) + 1)
    ij_rows = [["Implementable: yes, already running", "Journal scope: yes"],
               [["• Full protocol in ns-3.44 (C++, about 3,800 lines); QLFR re-implemented from its paper "
                 "(delay within 0.005–0.022 s of it).",
                 "• 7 baselines in the same code: QLFR, QLFR + retry, QLFR sparse beacons, LQ-T2OR, LQARP, "
                 "QLAR, DBR.",
                 "• Results on 20 held-out seeds, Holm-corrected; confirmed in a second, independently written "
                 "simulator and at 1000 nodes.",
                 "• Needs only what a modem already does: overhear, wait, one header field. No extra packets.",
                 "• Limit: simulation only; no modem hardware."],
                ["• A 28-page journal draft already exists: 2 theorems, held-out statistics, ablation and "
                 "stress tests.",
                 "• Targets: Computer Networks, Ad Hoc Networks, IEEE Sensors Journal (base paper: IEEE "
                 "IoT Journal).",
                 "• What reviewers look for and we have: theory, held-out results, open reproducible code (only 2 "
                 "of 62 surveyed papers share code).",
                 "• Second output: free sonar as a short letter (3-page draft).",
                 "• Stated openly: longer delay tail, 10–15-round warm-up, gain over LQ-T2OR needs dense networks."]]]
    add_table(s_ij, 500000, 1200000, 11200000, ij_rows, [50, 50], size=18, head_size=19)
    for s_ in prs.slides:
        set_text(shape(s_, "Text 0"), str([x.slide_id for x in prs.slides].index(s_.slide_id) + 1))

    # 9. References (IEEE), numbered in order of first citation; only cited works are listed
    order = number_citations(prs)
    refs = [f"[{k}] " + (ieee(recs[BIB[n]]) if isinstance(BIB[n], int) else BIB[n]) for k, n in enumerate(order, 1)]
    rb = shape(s_ref, "Text 2")
    set_bullets(rb, refs, size=9.5, space=2)
    for p in rb.text_frame.paragraphs:
        ppr = p._p.get_or_add_pPr()
        bu = ppr.find(qn("a:buChar"))
        if bu is not None:
            ppr.remove(bu)
            ppr.insert(0, ppr.makeelement(qn("a:buNone"), {}))
        ppr.set("marL", "0")
        ppr.set("indent", "0")
    rb.top, rb.height = Emu(1100000), Emu(5000000)
    t3 = shape(s_ref, "Text 3")
    set_text(t3, "Full survey (64 papers, IEEE format) in the Review 0 report and literature_survey_v3.xlsx.")
    t3.top = Emu(6150000)
    leftover = [sh.name for s in prs.slides for sh in s.shapes if sh.has_text_frame and "⟦" in sh.text_frame.text]
    assert not leftover, leftover

    # speaker notes: one block per slide, also written to Review0_speaking_points.pdf and Review0_speech.pdf
    q_full = fr["qlfr"]["pdr_k9"]
    notes = [
        ("Title", "20 s", [
            "Good morning. We are Amritha S and Yugeshwaran P; our guide is Dr. Sivakumar S.",
            "Our project is about routing in underwater sensor networks: sensors on the sea floor measure the "
            "water and send each reading to buoys at the surface, relayed sensor to sensor. At every hop, which "
            "neighbours should pass the packet on, and how many of them?",
            "Everything is done in simulation, in ns-3.",
        ]),
        ("Introduction", "1 min", [
            "Sensors in the sea measure temperature, pressure, salinity, or oil and pollution levels near "
            "offshore pipelines. Each reading is a small packet; in our simulation, 63 bytes. We do not simulate "
            "the values, only whether the packet reaches a buoy, how late, and at what battery cost.",
            "A buoy floats on the surface; it hears the sensors by sound and sends the readings to shore by radio "
            "or satellite. Radio dies in water, so the sensors use sound.",
            "A sensor is heard only up to about 150 m, and the floor is 500 m down, so the packet is relayed: "
            "each relay step is one hop, about 5 to 6 hops in our runs. A node's neighbours are the nodes within "
            "that range; each round they say hello with their depth and energy.",
            "Sound is slow, the links are a few kbit/s, packets collide and batteries are hard to replace. "
            "So every wasted transmission costs network lifetime.",
            "The usual answer is anypath routing: the sender names several possible forwarders in rank order. "
            "Each one waits for its turn, and the first one that actually got the packet forwards it. The others "
            "hear that and stay quiet.",
            "Our base paper, QLFR, uses Q-learning to decide the ranking and always lists the top N.",
            "What is not settled is how many forwarders each hop needs. BGOR and CARMA try, but they assume "
            "forwarders fail independently.",
            "We surveyed 64 papers and read 62 of them in full. The next five slides are the five closest to "
            "our work, each with its own figure.",
        ]),
        ("Literature Survey 1: QLFR", "45 s", [
            "QLFR is our base paper. On the left is its own forwarding algorithm: rank the shallower neighbours "
            "by Q-value, list the top N, and each listed node waits k times its rank minus one.",
            "On the right, Algorithm 1: N is one number for the whole network. It starts at 3; after each round "
            "the sink lowers it by 1 if more than 90% of packets arrived, otherwise raises it by 1 (from 1 to 8).",
            "What is missing: no link quality, no collisions in the tests, no retry, and the same N at every hop.",
            "We keep its ranking and waiting, and change exactly those points: N1, N2 and N4.",
        ]),
        ("Literature Survey 2: CARMA", "45 s", [
            "CARMA is the closest to our estimator. It also learns link quality from overheard traffic, and it "
            "also picks how many relays to use, per retransmission attempt.",
            "But it counts packets without knowing the relay's rank, it sends all its estimates in the header, "
            "and it assumes relays fail independently. It was tested on at most 40 static nodes.",
            "Our N1 reads the order of the first forward, so one forward updates several candidates, with no new "
            "header field, and Theorem 1 proves the estimate is never too optimistic.",
        ]),
        ("Literature Survey 3: LQ-T2OR", "40 s", [
            "LQ-T2OR is from 2026. It learns on two time scales: naive Bayes for the risk of a void, and "
            "Q-learning for the long run. The figure is its network; the paper has no flowchart.",
            "It never learns per-link delivery, link success comes from a formula, and there is no MAC, no retry "
            "and no mobility in its tests.",
            "We learn per-link delivery from real forwards. We also re-implemented LQ-T2OR in ns-3 and compare "
            "against it later.",
        ]),
        ("Literature Survey 4: PCQR", "40 s", [
            "PCQR is also from 2026. Top figure: a Pareto filter over energy, delay, noise and queue limits the "
            "Q-learning choice. Bottom: always two forwarders, and the second cancels if it hears the first.",
            "It has no per-link delivery estimate and always uses two forwarders, whatever the link quality.",
            "With N1 we size the list to the links, N2 tells us when a backup or a retry pays off, and the buoy "
            "notice cancels copies even where forwarders cannot hear each other.",
        ]),
        ("Literature Survey 5: RLOR", "40 s", [
            "RLOR's flowchart: filter the candidates, compute Q from a reward, set a waiting time from Q, and "
            "forward; a recovery mode handles voids.",
            "Its link success is a formula from the Thorp and BPSK models, never learnt, and it adds a handshake "
            "at every hop. The MAC is not described.",
            "Ours learns link quality from the data traffic itself, with no extra packet, and is tested with a "
            "real MAC.",
        ]),
        ("Gaps and Our Novelty", "1 min", [
            "This slide is the summary: four things that are ours, the gap each one fills, what we credit to "
            "others, and the proof.",
            "N1, the rank-based link estimate: learning from overheard data is old, and the feedback model is "
            "from cascading bandits. Using it in routing, with Theorem 1, is new. Checked against ns-3 ground "
            "truth.",
            "N2: losses that hit every listed node at once. Known on land, first measured here for underwater "
            "anypath routing.",
            "N4, the buoy notice, and N5, free sonar: both tested on seeds we never tuned on. Every number on "
            "this slide comes from a result file in our repository.",
        ]),
        ("Problem Statement", "1 min", [
            "To list the right forwarders, a node has to know how likely each neighbour is to really receive "
            "the packet, and that includes collisions.",
            "Existing protocols guess this from formulas, tables or beacons. Beacons do not collide the way data "
            "does; in our tests a beacon-based router delivers 23 to 45 points less than QLFR.",
            "QLFR uses one list length for the whole network.",
            "We also measured a lot of waste: about 33 nodes forward each packet, and 59 to 71% of all data "
            "transmissions are copies of packets that already reached a buoy.",
            "And most papers test without a MAC layer and do not share code.",
            "Our scope is the routing layer only, in ns-3, with a real MAC, sea-measured fading and moving nodes. "
            "No hardware.",
            "Our target size is 100 to 500 nodes, more than the usual 100, with 5 to 6 hops from the floor to a buoy. "
            "For the visual demo in NetAnim we use 150 to 200 nodes so each node can be seen.",
        ]),
        ("Objectives", "45 s", [
            "The main objective is LAQR-E: learn each neighbour's reliability from data packets we already "
            "overhear, and use it to size the list at each hop.",
            "Every objective has a number we can check: O1 reproduce QLFR, O2 estimate accuracy within 0.1, "
            "O3 at least 95% delivery and never below QLFR, O4 the buoy notice must save energy everywhere, "
            "O5 free sonar ranges under 5 m error, O6 a fair comparison on unseen seeds and real sea channels.",
        ]),
        ("Proposed Methodology", "1.5 min", [
            "Left is QLFR. It ranks neighbours by Q-value, takes the first N, sends, and that is it. N is one "
            "number for the whole network. No check, no retry.",
            "Right is LAQR-E. The ranking is the same. Shaded boxes are new, thick boxes are changed.",
            "First, before sending, the node checks whether the buoy already announced the packet as delivered. "
            "If so, it drops its copy. That is N4.",
            "Second, the list length: we add candidates until the chance that at least one receives reaches "
            "the target, 95% or 99.5%.",
            "Third, after sending we listen. The first forward we hear tells us that this candidate got the "
            "packet and that the better-ranked ones missed it. Lower ones are unknown, so we leave them out. "
            "That is N1: a link estimate for free, collisions included. If nothing is heard, one retry.",
            "Free sonar, N5, uses the same forward: the forwarder waits a known time, so the rest of the delay "
            "is travel time, which gives a range. No extra packet.",
        ]),
        ("Expected Outcomes", "1.5 min", [
            "All numbers here are on seeds we never tuned on.",
            f"At 300 to 500 nodes LAQR-E delivers {r2s(le_d)} against {r2s(q_d)} for QLFR.",
            f"In the full test with sea-measured fading: {rt.r2(fr['laqr_e']['pdr_k9'])} against "
            f"{rt.r2(q_full)} for QLFR and {rt.r2(fr['lqt2or']['pdr_k9'])} for the 2026 protocol LQ-T2OR. "
            f"LQ-T2OR with our retry comes close, at {lt_r_energy:.1f} times our energy.",
            f"The buoy notice lowers sensor energy in all 16 cases, to {rng(sm['energy'])} times, and never "
            f"lowers delivery.",
            f"Free sonar gives about {so['ranges']:,.0f} ranges per run at zero cost, with a median error of "
            f"{so['measured']['range_p50']:.1f} m on measured channels.",
            f"On seven real sea channels LAQR-E with the notice delivers {r2s(rep_n)} against {r2s(rep_q)} for "
            f"QLFR, higher at all seven sites, at about {rng(rep_e)} times the energy.",
            f"Last row: we doubled the test to 20 seeds and corrected for testing 16 cases at once (Holm). "
            f"LAQR-E with the notice still delivers more than QLFR in {hq['up']} of 16 cases and less in none. "
            f"Against LQ-T2OR with a retry it wins {hl['up']} and loses {hl['down']}, all at one or two sources, "
            f"by 3.7 to 5.2 points, and there LQ-T2OR spends over 4 times our energy.",
            "Limits: this is simulation only, and the sea recordings were made at a lower frequency than our "
            "modem.",
        ]),
        ("Tools / Technologies", "30 s", [
            "The simulator is ns-3 with its underwater module: channel, modem, collisions, noise, energy.",
            "We wrote the protocols in C++, did the statistics in Python, and used measured sea channels from "
            "a public library. No hardware is needed.",
        ]),
        ("Project Timeline", "30 s", [
            "A working prototype already exists. Review 1 fixes the design, Review 2 the full implementation, "
            "Review 3 testing, and the final review the paper and report.",
        ]),
        ("References", "10 s", [
            "These are the works cited on the slides. The full 64-paper survey is in the report. Thank you; "
            "we are happy to take questions.",
        ]),
    ]
    S = list(prs.slides)
    extra = {
        s_mc.slide_id: ("Literature survey: methods and implementation", "1 min", [
            "Sir, this is the whole survey by method. Each bar is a family of methods; the colours show how the "
            "papers were implemented.",
            "The biggest families are tabular Q-learning, deep RL and rule-based forwarding.",
            "Only a quarter of the papers use a real network simulator with a MAC layer; most use their own MATLAB "
            "or Python code, where packet collisions are not simulated. Very few use any real water data.",
            "That is why we use ns-3 with collisions and replay measured sea channels.",
        ]),
        s_mf.slide_id: ("Literature survey: methodology families", "45 s", [
            "For each family: what the method is, how it is implemented and what it misses. Our work is in the "
            "first family, Q-learning routing; the full per-paper list is in the Excel sheet.",
        ]),
        s_nb.slide_id: ("More than a feedback mechanism", "1 min", [
            "Sir, overhearing a forward as feedback is not new, and we do not claim it.",
            "What is new is the theory around it: Theorem 1 shows how to read several neighbours from one "
            "forward, and when that estimate is unbiased, checked on 7.3 million ground-truth samples.",
            "Second, we measured that losses at one hop come together and modelled it in Theorem 2. This breaks "
            "the independence assumption of every reliability formula in the survey, BGOR's included.",
            "Third, the buoy's delivery notice and fourth, free sonar, which no paper does.",
        ]),
        s_ij.slide_id: ("Implementable and journal scope", "1 min", [
            "It is already implemented: the full protocol and seven baselines run in ns-3, and the results hold "
            "on unseen seeds, in a second simulator and at 1000 nodes.",
            "For a journal we already have a 28-page draft with two theorems and held-out statistics, aimed at "
            "Computer Networks, Ad Hoc Networks or IEEE Sensors Journal, plus a short letter on free sonar.",
            "The limit is that it is simulation only.",
        ]),
    }
    ids = [x.slide_id for x in S]
    for sid in sorted(extra, key=ids.index):
        notes.insert(ids.index(sid), extra[sid])
    assert len(notes) == len(S)
    for s, (_, _, lines) in zip(S, notes):
        set_notes(s, "\n".join(lines))
    ask = [
        ("Why not just add more forwarders?",
         "Under heavy traffic some losses hit every forwarder at once (Theorem 2). More forwarders do not help "
         "there; a retry a moment later does."),
        ("Is N1 really new?",
         "Learning link quality from overheard data is old (CARMA, QELAR). New is reading the order of the first "
         "forward to update several candidates at once, plus the fix for missed forwards. We checked all 64 "
         "papers and the closest outside work."),
        ("Are the results tuned to the test?",
         "No. Settings were fixed on separate seeds (101–103) and every number shown is on seeds 0–9; the last results row is on seeds 0–19."),
        ("Why not real sea tests?",
         "No hardware access. To get closer we replay channels recorded at sea at seven sites."),
        ("How good is free sonar?",
         f"Median range error {so['measured']['range_p50']:.1f} m on measured channels. About 1 in "
         f"{1 / (1 - so['within10']):.0f} placed sensors is more than 10 m off, where few links exist."),
    ]
    try:
        speaking_points_pdf(notes, ask, SPEAK)
        speech_pdf(notes, ask, SPEECH)
    except (AssertionError, FileNotFoundError) as e:  # these two PDFs need pdflatex; the deck does not
        print("speaking-point PDFs not rebuilt:", str(e).strip().splitlines()[-1] if str(e).strip() else e)

    prs.save(OUT)
    print("wrote", OUT, SPEAK, "and", SPEECH, "| references:", len(order))


if __name__ == "__main__":
    main()
