"""Build the Zeroth Review deck from the VIT SENSE template.

Input:  review0_template_structured.pptx  (the official template, with the format-instruction
        slide removed and extra content slides duplicated; same layout and styling)
        ../../literature_survey/paper_notes/*.json  (survey records, novelty and gaps)
Output: Review0_LAQR-E.pptx

Section order (as the template requires): guide-signed first slide, Introduction,
Problem Statement, Objectives, Proposed Methodology, Expected Outcomes,
Tools/Technologies, Project Timeline, References.

Run:  python docs/reviews/review0/build_review0_deck.py   (needs python-pptx)
"""
import copy
import glob
import json
import os
import re

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from pptx.util import Emu, Pt

import diagrams

HERE = os.path.dirname(os.path.abspath(__file__))
NOTES = os.path.abspath(os.path.join(HERE, "..", "..", "literature_survey", "paper_notes"))
SRC = os.path.join(HERE, "review0_template_structured.pptx")

# Slide wording. The report and the Excel keep the fuller technical text from novelty_and_gaps.json;
# the slides say the same thing in plain words.
DECK_OURS = {
    "G1": "N1: learn link quality from the data packets we overhear, so collisions are included",
    "G2": "ns-3 with the ALOHA and CW MAC, real collisions, and fading based on measured sea data",
    "G3": "N2: we measured how often all forwarders fail together and modelled it; a retry helps where "
          "extra forwarders cannot",
    "G4": "List length chosen per hop (an existing idea from BGOR and CARMA), using N1's estimates",
    "G5": "Two simple rules at the forwarders with no extra bytes (existing ideas, not claimed as new)",
    "G6": "100 to 500 moving nodes, 7 baselines including the 2026 protocols, unseen test seeds, "
          "confidence intervals, code released",
}
DECK_NOVELTY = {  # id -> (name, one-line description, verdict)
    "N1": ("Learning link quality from the order of overheard forwards",
           "The order in which candidates forward tells the sender which ones got the packet. We prove when "
           "this estimate is correct and fix the bias from missed forwards.",
           "New (narrowed)"),
    "N2": ("Forwarders failing together under heavy traffic",
           "First measurement and model of this in underwater routing (known in land networks). It explains "
           "why a retry beats extra forwarders.",
           "New for underwater routing"),
}
DECK_DROPPED = {  # name in novelty_and_gaps.json -> (name, description)
    "Adaptive (per-hop) forwarder count to a reliability target":
        ("Choosing the list length per hop", "Used in LAQR-E with N1's estimates"),
    "Duplicate suppression (audibility gating, progress memory)":
        ("Fewer duplicate forwards (gating, progress memory)",
         "Used in LAQR-E; the '33 forwarders per packet' figure is a measurement"),
}


OUT = os.path.join(HERE, "Review0_LAQR-E.pptx")

NAVY = RGBColor(0x1D, 0x2F, 0x82)
LIGHT = RGBColor(0xE8, 0xEC, 0xF7)
ALT = RGBColor(0xF5, 0xF7, 0xFC)
GREEN = RGBColor(0xC6, 0xEF, 0xCE)
RED = RGBColor(0xF8, 0xCB, 0xAD)
GREY = RGBColor(0x59, 0x59, 0x59)
BLACK = RGBColor(0, 0, 0)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

TITLE = ("Learning How Many Forwarders Each Hop Needs: Collision-Aware Candidate Sets "
         "for Q-Learning Anypath Routing in Underwater Acoustic Sensor Networks")

# Reference order = order of first citation in the slides. (survey id, short name) or a fixed string.
REFS = [
    (4, "QLFR"), (1, "LQ-T2OR"), (31, "DBR"), (27, "HydroCast"), (7, "QELAR"), (9, "CARMA"),
    (15, "BGOR"), (6, "RLOR"), (12, "IR2P"), (10, "CAMP"), (19, "PCQR"), (5, "QLAR"),
    (2, "LQARP"), (30, "VAPR"), (8, "AI routing survey"), (23, "Aqua-Sim FG"),
    "G. F. Riley and T. R. Henderson, “The ns-3 network simulator,” in Modeling and Tools for "
    "Network Simulation, Springer, 2010, pp. 15–34, doi: 10.1007/978-3-642-12331-3_2.",
    "Z. Li, M. Chitre, D. A. Cuji, J. Preisig, A. C. Singer, M. Stojanovic, and P. van Walree, "
    "“Underwater acoustic channel library,” arXiv:2609.03207, 2026; data: doi: 10.5281/zenodo.21287414.",
]
# Works outside the 64-paper survey that the slides cite (marked * on the slides), in IEEE format.
OUTSIDE = [
    ("Cascading", "B. Kveton, C. Szepesvári, Z. Wen, and A. Ashkan, “Cascading bandits: Learning to rank in the "
                  "cascade model,” in Proc. 32nd Int. Conf. Machine Learning (ICML), PMLR vol. 37, 2015, "
                  "pp. 767–776."),
    ("CombCascade", "B. Kveton, Z. Wen, A. Ashkan, and C. Szepesvári, “Combinatorial cascading bandits,” in "
                    "Advances in Neural Information Processing Systems 28 (NIPS), 2015, pp. 1450–1458."),
    ("TSOR", "Z. Huang, Y. Xu, and J. Pan, “TSOR: Thompson sampling-based opportunistic routing,” IEEE Trans. "
             "Wireless Commun., vol. 20, no. 11, pp. 7272–7285, Nov. 2021, doi: 10.1109/TWC.2021.3082080."),
    ("DSEE anypath", "N. Nourzad and B. Krishnamachari, “Smart routing with precise link estimation: DSEE-based "
                     "anypath routing for reliable wireless networking,” in Proc. IEEE ICMLCN, 2024, pp. 69–75, "
                     "doi: 10.1109/ICMLCN59089.2024.10624789."),
    ("d-AdaptOR", "A. A. Bhorkar, M. Naghshvar, T. Javidi, and B. D. Rao, “Adaptive opportunistic routing for "
                  "wireless ad hoc networks,” IEEE/ACM Trans. Netw., vol. 20, no. 1, pp. 243–256, Feb. 2012, "
                  "doi: 10.1109/TNET.2011.2159844."),
    ("Noisy", "Y. Kaluguri and N. Karamchandani, “Cascading bandits with noisy observations: Algorithms and regret "
              "bounds,” arXiv:2610.29381, 2026."),
    ("Basalamah", "A. Basalamah, S. M. Kim, S. Guo, T. He, and Y. Tobe, “Link correlation aware opportunistic "
                  "routing,” in Proc. IEEE INFOCOM, 2012, pp. 3036–3040, doi: 10.1109/INFCOM.2012.6195754."),
    ("Wang", "S. Wang, A. Basalamah, S. M. Kim, S. Guo, Y. Tobe, and T. He, “Link-correlation-aware opportunistic "
             "routing in wireless networks,” IEEE Trans. Wireless Commun., vol. 14, no. 1, pp. 47–56, Jan. 2015, "
             "doi: 10.1109/TWC.2014.2329568."),
    ("kappa", "K. Srinivasan, M. Jain, J. I. Choi, T. Azim, E. S. Kim, P. Levis, and B. Krishnamachari, “The κ "
              "factor: Inferring protocol performance using inter-link reception correlation,” in Proc. ACM "
              "MobiCom, 2010, pp. 317–328, doi: 10.1145/1859995.1860032."),
    ("beta", "K. Srinivasan, M. A. Kazandjieva, S. Agarwal, and P. Levis, “The β-factor: Measuring wireless link "
             "burstiness,” in Proc. ACM SenSys, 2008, pp. 29–42, doi: 10.1145/1460412.1460416."),
    ("Li", "N. Li, J.-F. Martínez-Ortega, V. H. Díaz, and J. A. S. Fernández, “Probability prediction-based "
           "reliable and efficient opportunistic routing algorithm for VANETs,” IEEE/ACM Trans. Netw., vol. 26, "
           "no. 4, pp. 1933–1947, Aug. 2018, doi: 10.1109/TNET.2018.2852220."),
    ("Naderi", "M. Naderi, M. Ghanbari, and A. Arghavani, “Adaptively tuning candidates forwarding set sizes via "
               "extended Q-learning in opportunistic vehicular routing schemes,” Computer Networks, vol. 279, "
               "Art. no. 112123, Apr. 2026, doi: 10.1016/j.comnet.2026.112123."),
    ("MORE", "S. Chachulski, M. Jennings, S. Katti, and D. Katabi, “Trading structure for randomness in wireless "
             "opportunistic routing,” in Proc. ACM SIGCOMM, 2007, pp. 169–180, doi: 10.1145/1282380.1282400."),
    ("Immunity", "P. Mundur, M. Seligman, and G. Lee, “Epidemic routing with immunity in delay tolerant "
                 "networks,” in Proc. IEEE MILCOM, 2008, pp. 1–7, doi: 10.1109/MILCOM.2008.4753334."),
    ("SurOpp", "M. Liu, F. Ji, Q. Guan, H. Yu, F. Chen, and G. Wei, “On-surface wireless-assisted opportunistic "
               "routing for underwater sensor networks,” in Proc. ACM WUWNet, 2016, pp. 1–5, "
               "doi: 10.1145/2999504.3001102."),
    ("UPS", "X. Cheng, H. Shu, Q. Liang, and D. H.-C. Du, “Silent positioning in underwater acoustic sensor "
            "networks,” IEEE Trans. Veh. Technol., vol. 57, no. 3, pp. 1756–1766, May 2008, "
            "doi: 10.1109/TVT.2007.912142."),
    ("Walls", "J. M. Walls and R. M. Eustice, “An architecture for cooperative localization in underwater acoustic "
              "networks,” in Proc. ACM WUWNet, 2015, doi: 10.1145/2831296.2831335."),
    ("Montanari", "A. Montanari, F. Campagnaro, and M. Zorzi, “An adaptive MAC-agnostic ranging scheme for "
                  "underwater acoustic mobile networks,” Computer Networks, vol. 247, Art. no. 110430, 2024, "
                  "doi: 10.1016/j.comnet.2024.110430."),
]
CITE = {name: i + 1 for i, r in enumerate(REFS) if isinstance(r, tuple) for name in [r[1]]}
CITE.update({name: len(REFS) + i + 1 for i, (name, _) in enumerate(OUTSIDE)})
CITE["ns-3"] = 17
CITE["UWA"] = 18


def c(*names):
    return "[" + ", ".join(str(CITE[n]) for n in names) + "]"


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


def set_bullets(sh, items, size=15, space=6):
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
            r.font.color.rgb = GREY if sub else BLACK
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


# ---------------------------------------------------------------- draw.io diagrams and Algorithm 1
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


# Algorithm 1, checked against ns3_port/scratch/laqr-sim/laqr-sim.cc (PriorityList, CheckList, RetryDecide,
# SendNotice). Entries: (line number or None, indent level, text with **bold** keywords, note on the right).
ALGORITHM = [
    (None, 0, "**Algorithm 1:** LAQR-E at sensor node i, for each data packet p (its own reading or a relayed copy)", ""),
    (None, 0, "Settings: target ρ = 0.95 or 0.995; holding step k = 0.15 s; at most 8 candidates; 1 retry; "
              "step size β.  q(j): estimated chance that neighbour j receives from i.", ""),
    (1, 0, "**if** a delivery notice for p has been heard **then** drop p **and stop**", "N4"),
    (2, 0, "C ← neighbours shallower than i, sorted by Q-value, highest first", "as in QLFR"),
    (3, 0, "L ← empty list;   miss ← 1", ""),
    (4, 0, "**for each** j **in** C **do**", ""),
    (5, 1, "add j to L;   miss ← miss × (1 − q(j))", ""),
    (6, 1, "**if** 1 − miss ≥ ρ **or** L has 8 nodes **then** leave the loop", "per-hop list length"),
    (7, 0, "broadcast p with the list L", ""),
    (8, 0, "wait until a node in L is overheard forwarding p, or until the deadline", ""),
    (9, 0, "**if** the first forward heard comes from L[m] **then**", ""),
    (10, 1, "q(L[m]) ← q + β(1 − q);   q(L[r]) ← q − βq for every rank r < m;   ranks after m: no update", "N1"),
    (11, 0, "**else if** a delivery notice for p has been heard **then** stop, with no update", "N4"),
    (12, 0, "**else**", ""),
    (13, 1, "q(j) ← q − βq for every j in L", "N1"),
    (14, 1, "**if** a retry is left **and** no buoy is in L **then** wait a random time **and go to** line 1", ""),
    (15, 1, "**else** give up p", ""),
    (None, 0, "**At a listed node j of rank n that receives p:**", ""),
    (16, 0, "**if** a notice for p was heard **then** drop p **else** hold p for k × (n − 1) seconds", ""),
    (17, 0, "**if** a better-ranked forward of p or a notice for p is heard while holding **then** cancel "
            "**else** forward p (line 1)", "as in QLFR"),
    (None, 0, "**At a buoy, and every round:**", ""),
    (18, 0, "on the first copy of p: send it to shore by radio and broadcast a notice for p, 12 dB louder", "N4"),
    (19, 0, "every round: update Q-values as in QLFR [1];   every 2nd round: beacon with Q-values and counters", ""),
]


def algorithm_box(slide, x, y, w, h, lines, size=12):
    """Algorithm 1 in a plain frame, laid out as a borderless table so the line numbers, the indented steps
    and the notes on the right stay in their columns."""
    frame = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Emu(x), Emu(y), Emu(w), Emu(h))
    frame.name = "Algorithm 1 frame"
    frame.fill.background()
    frame.line.color.rgb = BLACK
    frame.line.width = Pt(1)
    frame.shadow.inherit = False
    pad, row_h = 120000, 200000
    gt = slide.shapes.add_table(len(lines), 3, Emu(x + pad), Emu(y + 70000), Emu(w - 2 * pad),
                                Emu(row_h * len(lines)))
    gt.name = "Algorithm 1"
    tbl = gt.table
    tblpr = tbl._tbl.tblPr
    for attr in ("firstRow", "bandRow"):
        tblpr.set(attr, "0")
    sid = tblpr.find(qn("a:tableStyleId"))
    if sid is None:
        sid = tblpr.makeelement(qn("a:tableStyleId"), {})
        tblpr.append(sid)
    sid.text = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"  # built-in "No Style, No Grid"
    num_w, note_w = 420000, 1500000
    tbl.columns[0].width = Emu(num_w)
    tbl.columns[2].width = Emu(note_w)
    tbl.columns[1].width = Emu(w - 2 * pad - num_w - note_w)

    def put(cell, text, color=BLACK, italic=False, level=0):
        cell.fill.background()
        cell.margin_left, cell.margin_right = Emu(40000), Emu(20000)
        cell.margin_top = cell.margin_bottom = Emu(0)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf = cell.text_frame
        tf.word_wrap = True
        para = tf.paragraphs[0]
        para.alignment = PP_ALIGN.LEFT
        if level:
            para._p.get_or_add_pPr().set("marL", str(330000 * level))
        # an empty cell keeps the default 18 pt line height unless its end mark is sized too
        end = para._p.get_or_add_endParaRPr()
        end.set("sz", str(int(size * 100)))
        for i, part in enumerate(text.split("**")):
            if part:
                r = para.add_run()
                r.text = part
                r.font.size = Pt(size)
                r.font.name = "Calibri"
                r.font.bold = i % 2 == 1
                r.font.italic = italic
                r.font.color.rgb = color

    for i, (num, level, text, note) in enumerate(lines):
        tbl.rows[i].height = Emu(row_h + (50000 if num is None else 0))
        if num is None:
            tbl.cell(i, 0).merge(tbl.cell(i, 2))
            for j in (1, 2):
                put(tbl.cell(i, j), "")
            put(tbl.cell(i, 0), text)
        else:
            put(tbl.cell(i, 0), f"{num}:", color=GREY)
            put(tbl.cell(i, 1), text, level=level)
            put(tbl.cell(i, 2), note, color=GREY, italic=True)
    return gt


def box(slide, x, y, w, h, text, fill=LIGHT, line=NAVY, size=12, bold=False, color=BLACK,
        shape_type=MSO_SHAPE.ROUNDED_RECTANGLE):
    s = slide.shapes.add_shape(shape_type, Emu(x), Emu(y), Emu(w), Emu(h))
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    s.line.color.rgb = line
    s.line.width = Pt(1)
    s.shadow.inherit = False
    tf = s.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Emu(70000)
    tf.margin_top = tf.margin_bottom = Emu(30000)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    lines = text.split("\n")
    for k, line in enumerate(lines):
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = line
        r.font.size = Pt(size if k == 0 else size - 2)
        r.font.bold = bold if k == 0 else False
        r.font.name = "Calibri"
        r.font.color.rgb = color if k == 0 else (GREY if fill != NAVY else WHITE)
    return s


def arrow(slide, x1, y1, x2, y2, color=NAVY):
    con = slide.shapes.add_connector(1, Emu(x1), Emu(y1), Emu(x2), Emu(y2))
    con.line.color.rgb = color
    con.line.width = Pt(1.5)
    ln = con.line._get_or_add_ln()
    tail = ln.makeelement(qn("a:tailEnd"), {"type": "triangle", "w": "med", "len": "med"})
    ln.append(tail)
    return con


def note(sh, text, size=11):
    set_text(sh, text, size=size)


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


# ---------------------------------------------------------------- slides
def main():
    recs, idx, ng = load()
    prs = Presentation(SRC)
    S = list(prs.slides)
    (s_title, s_intro, s_lit, s_prob, s_gaps, s_obj, s_meth, s_cmp, s_arch, s_algo, s_alg, s_nov,
     s_out, s_full, s_notice, s_sonar, s_replay, s_tools, s_time, s_ref1, s_ref2, s_ref3, s_end) = S
    assert S.index(s_nov) + 1 == diagrams.NOVELTY_SLIDE, "the architecture legend names the novelty slide"
    for n, s in enumerate(S, 1):
        set_text(shape(s, "Text 0"), str(n))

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
    set_text(shape(s_title, "Text 5"), "Amritha S (23BEC1368)", size=14)
    t5 = shape(s_title, "Text 5")
    p = t5.text_frame.add_paragraph()
    r = p.add_run()
    r.text = "Yugeshwaran P (23BEC1404)"
    r.font.size = Pt(14)
    r.font.name = "Calibri"
    t5.top = Emu(2990000)
    t5.height = Emu(440000)
    for r in t5.text_frame.paragraphs[0].runs:
        r.font.size = Pt(13)
    t5.text_frame.paragraphs[1].runs[0].font.size = Pt(13)
    set_text(shape(s_title, "Text 8"), "Dr. Sivakumar S, SENSE")
    set_text(shape(s_title, "Text 11"), "B.Tech, SENSE, VIT Chennai")  # template text had a dash

    # 2. Introduction
    set_bullets(shape(s_intro, "Text 2"), [
        ("Background:", "underwater sensor networks send readings from the seabed to buoys at the surface. "
                        "Radio does not work under water, so the nodes use sound and pass each packet "
                        "from node to node."),
        ("-", "Sound is slow (about 1,500 m/s), links carry only a few kbit/s, packets collide easily, "
              "nodes drift with the currents and batteries are hard to replace."),
        ("Motivation and relevance:", "at every hop the network has to decide which neighbours should forward "
                                      "the packet. Every lost or duplicated packet wastes battery on several nodes."),
        ("-", "Applications: ocean and climate monitoring, offshore pipelines, tsunami and earthquake "
              "warning, harbour security."),
        ("Existing work in brief:", ""),
        ("-", f"Opportunistic (anypath) routing: the sender names several possible forwarders. Each waits "
              f"according to its rank, and the first one that got the packet forwards it "
              f"(DBR {c('DBR')}, HydroCast {c('HydroCast')}, VAPR {c('VAPR')})."),
        ("-", f"Q-learning routing learns which neighbours to rank first: QELAR {c('QELAR')}, "
              f"CARMA {c('CARMA')}, QLFR {c('QLFR')} (our base paper), RLOR {c('RLOR')}, PCQR {c('PCQR')}, LQ-T2OR {c('LQ-T2OR')}."),
        ("-", f"Choosing how many forwarders a hop needs: BGOR {c('BGOR')}, CARMA {c('CARMA')}."),
        ("-", f"Surveys and simulators: learning-based routing {c('AI routing survey')}, "
              f"Aqua-Sim FG {c('Aqua-Sim FG')}."),
    ], size=15, space=5)

    # 3. Introduction: literature survey at a glance
    set_text(shape(s_lit, "Text 1"), "Introduction: Literature Survey at a Glance")
    from_xlsx = __import__("importlib").import_module
    import sys
    sys.path.insert(0, os.path.abspath(os.path.join(NOTES, "..")))
    CLUSTERS = from_xlsx("build_survey_xlsx").CLUSTERS
    PENDING = from_xlsx("build_survey_xlsx").PENDING_CLUSTER
    allr = dict(recs)
    for i, x in idx.items():
        if i not in allr:
            allr[i] = {"id": i, "cluster": PENDING.get(i), "group": "yellow", "method_name": "",
                       "similarity": x.get("relevance", 0), "year": x["year"]}
    rows = [["Cluster (what the method does)", "Papers", "Close", "Representative methods"]]
    for name, what, miss in CLUSTERS:
        m = [r for r in allr.values() if r.get("cluster") == name]
        m.sort(key=lambda r: -int(r["similarity"]))
        names = []
        for r in m:
            mn = (r.get("method_name") or "").split(" (")[0].split(" / ")[0]
            if not mn or mn == "Survey" or "unnamed" in mn or len(mn) > 18:
                continue
            names.append(mn)
        reps = ", ".join(names[:5]) or "Surveys and unnamed schemes"
        close = sum(1 for r in m if r.get("group") in ("base", "green"))
        rows.append([name, str(len(m)), str(close), reps])
    n_read = len(recs)
    close_all = sum(1 for r in allr.values() if r.get("group") in ("base", "green"))
    rows.append([("Total", True), (str(len(allr)), True), (str(close_all), True), ""])
    body = shape(s_lit, "Text 2")
    body.height = Emu(700000)
    set_bullets(body, [
        ("How:", f"we collected {len(allr)} papers (2008 to 2026) from journals such as IEEE IoT Journal, "
                 f"IEEE TMC, IEEE JSAC and Computer Networks, through the VIT library. We read {n_read} in "
                 f"full, annotated each PDF (method, data, results, gaps) and checked every record against "
                 f"its paper."),
    ], size=14)
    add_table(s_lit, 640080, 2050000, 10881360, rows, [34, 7, 7, 52], size=12.5, row_h=400000)

    # 4. Problem statement
    set_bullets(shape(s_prob, "Text 2"), [
        ("Problem definition:", "in Q-learning anypath routing, each hop has to choose which neighbours to "
                                "list as forwarders, and how many. To do this well, a node must know how likely "
                                "each neighbour is to receive the packet, including losses from real collisions, "
                                "fading and node movement, and it should learn this without extra messages."),
        ("Limitations of existing solutions / gap identified:", ""),
        ("-", "Existing protocols take link quality from formulas, fixed tables or beacon messages, and none "
              "of these sees data packets colliding. In our ns-3 tests, a router that relies on beacons "
              "delivers 23 to 45 points less than QLFR."),
        ("-", f"QLFR {c('QLFR')} uses the same list length at every hop, and the sizing rules in "
              f"{c('BGOR', 'CARMA')} assume that forwarders lose packets independently."),
        ("-", "About 33 nodes end up forwarding each packet on a 5 to 6 hop path, because many forwarders "
              "cannot hear each other. In our traces 59–71% of all data transmissions are copies of packets "
              "that have already reached a buoy."),
        ("-", "Most papers test without a MAC layer, on small fixed networks, and only 2 of the 62 share "
              "their code."),
        ("Scope of the proposed work:", "the routing layer of a 3-D underwater network, simulated in ns-3 "
                                        "(UAN module) with the ALOHA and CW MAC protocols, fading based on "
                                        "measured sea data, moving nodes, and 100 to 500 nodes. Simulation "
                                        "only, no hardware."),
    ], size=15, space=5)

    # 5. Problem statement: gaps from the survey
    set_text(shape(s_gaps, "Text 1"), "Problem Statement: Gaps Found in the Survey")
    g = shape(s_gaps, "Text 2")
    g.height = Emu(380000)
    set_bullets(g, [("From 62 papers read in full:", "we found six recurring gaps. This project targets the first three.")], size=14)
    gl = [["#", "Gap in existing work", "Papers with the gap", "How our work fills it"]]
    for x in ng["gaps"]:
        names = []
        for pid in x["papers"]:
            r = recs.get(int(pid[1:]))
            names.append((r.get("method_name") if r and r.get("method_name") and len(r["method_name"]) < 14 else pid))
        gl.append([x["id"], x["gap"], ", ".join(names), DECK_OURS.get(x["id"], x["ours"])])
    add_table(s_gaps, 640080, 1780000, 10881360, gl, [4, 36, 22, 38], size=12, row_h=640000,
              fills=[LIGHT, LIGHT, LIGHT, None, None, None])

    # 6. Objectives
    set_bullets(shape(s_obj, "Text 2"), [
        ("Main objective:", "design and test a Q-learning anypath routing protocol (LAQR-E) that learns how "
                            "reliable each neighbour is from the data packets it overhears, without extra "
                            "messages, and uses this to choose each hop's forwarders. It should beat the base "
                            "paper, QLFR, in ns-3."),
        ("Specific objectives (clear and measurable):", ""),
        ("-", "O1. Re-implement QLFR from its paper and match its published delay within 0.03 s."),
        ("-", "O2. Build the link estimator from overheard forwards: within 0.1 of the true reception rate "
              "measured in ns-3, with no extra packet or header byte."),
        ("-", "O3. Deliver at least 95% of packets at 300 to 500 nodes with the ALOHA MAC, and never less "
              "than QLFR in any tested scenario."),
        ("-", "O4. Measure how often all forwarders lose a packet together, model it (Theorem 2) and check "
              "the model on unseen seeds."),
        ("-", "O5. Cut the copies sent after delivery with a 'delivered' notice from the receiving buoy: less "
              "sensor energy in every tested scenario, and more delivery than QLFR's best list length at the "
              "same energy."),
        ("-", "O6. Compare against at least six baselines (QLFR, QLFR+R, QLFR-SR, QLAR, LQ-T2OR, LQARP, DBR) "
              "on unseen seeds with 95% confidence intervals, and release all code."),
    ], size=15, space=6)

    # 7. Proposed methodology + per-packet flowchart
    set_bullets(shape(s_meth, "Text 2"), [
        ("Proposed approach:", "keep QLFR's Q-learning ranking and its waiting-time forwarding, and change "
                               "how each hop builds its list of forwarders."),
        ("Modules / stages of work:", ""),
        ("-", "M1  Re-implement QLFR (Python and ns-3)"),
        ("-", "M2  Link estimator from overheard forwards"),
        ("-", "M3  List length chosen per hop, plus one retry"),
        ("-", "M4  Fewer duplicate forwards (gating, progress memory)"),
        ("-", "M5  Delivery notice from the buoys (cancels copies)"),
        ("-", "M6  ns-3 evaluation against 7 baselines"),
        ("Design / algorithm:", "Q-learning (α = 0.5, γ = 0.8). Theorem 1: the estimator is never "
                                "over-optimistic. Theorem 2: losses that hit all forwarders at once."),
    ], size=14, space=4)
    dg = shape(s_meth, "Diagram Area")
    dg._element.getparent().remove(dg._element)
    drawio_picture(s_meth, "flowchart", "Flowchart of Algorithm 1: what a sensor does with each packet")

    # 8. QLFR and LAQR-E side by side (full width), so the changes are visible step for step
    set_text(shape(s_cmp, "Text 1"), "Proposed Methodology: QLFR and LAQR-E Side by Side")
    for name in ("Text 2", "Diagram Area"):
        el = shape(s_cmp, name)._element
        el.getparent().remove(el)
    drawio_picture(s_cmp, "compare", "Two flowcharts side by side. Left, QLFR: rank neighbours by Q-value, take "
                   "the first N, broadcast, hop done with no check or retry. Right, LAQR-E: the same steps plus a "
                   "notice check, a list sized per hop to reach rho, a check for the overheard forward that updates "
                   "the link estimate, a notice check, a miss count and one retry.")

    # 9. Proposed methodology: system architecture (full width)
    set_text(shape(s_arch, "Text 1"), "Proposed Methodology: System Architecture")
    for name in ("Text 2", "Diagram Area"):
        el = shape(s_arch, name)._element
        el.getparent().remove(el)
    drawio_picture(s_arch, "architecture", "System architecture: sensor node layers, surface buoy and channel")

    # 10. Proposed methodology: Algorithm 1 (the flowchart on slide 7 in pseudocode)
    set_text(shape(s_algo, "Text 1"), "Proposed Methodology: Algorithm")
    for name in ("Text 2", "Diagram Area"):
        el = shape(s_algo, name)._element
        el.getparent().remove(el)
    algorithm_box(s_algo, 640080, 1250000, 10881360, 5100000, ALGORITHM)

    # 11. Proposed methodology: the estimator and why the retry
    set_text(shape(s_alg, "Text 1"), "Proposed Methodology: Estimator and Analysis")
    body = shape(s_alg, "Text 2")
    body.width = Emu(5303520)
    set_bullets(body, [
        ("How the estimator works (M2):", "candidates wait in rank order, so the first forward the sender "
                                          "hears tells it about several candidates at once:"),
        ("-", "the candidate that forwarded received the packet"),
        ("-", "better-ranked candidates did not (they would have gone first)"),
        ("-", "worse-ranked candidates are unknown, so they are left out"),
        ("Theorem 1:", "the estimate is correct when every forward is overheard, and never too optimistic "
                       "otherwise. Counters already sent in beacons correct for missed forwards."),
        ("Theorem 2:", "under heavy traffic some losses hit every candidate at once, so adding candidates stops "
                       "helping. A retry still helps, because the second attempt is partly independent."),
        ("Prior work:", "the same kind of feedback is used in learning-to-rank (cascading bandits, Kveton et al. "
                        f"2015 {c('Cascading', 'CombCascade')}). New here is its use in routing, where a missed forward has already silenced "
                        "the lower candidates."),
    ], size=14, space=5)
    dg = shape(s_alg, "Diagram Area")
    x0, y0, W = dg.left, dg.top, dg.width
    dg._element.getparent().remove(dg._element)
    # worked example: sender S, candidates ranked 1..4, candidate 3 forwards first
    assert abs(x0 / 1e6 - diagrams.EST_AREA[0]) < 1e-4 and abs(y0 / 1e6 - diagrams.EST_AREA[1]) < 1e-4
    pic = drawio_picture(s_alg, "estimator", "Worked example: one overheard forward updates three candidates")
    t = s_alg.shapes.add_textbox(Emu(x0), Emu(pic.top + pic.height + 150000), Emu(W), Emu(1500000))
    t.text_frame.word_wrap = True
    for k, line in enumerate([
        "One overheard forward gives three updates and costs no extra bytes.",
        "Checked against 7.3 million packets with known outcomes in ns-3: the error drops from about "
        "-0.2 with the simple method to within +0.1.",
        "Settings: target ρ = 0.95 (saves energy) or 0.995 (more reliable), waiting step k = 0.15 s, "
        "at most 8 candidates.",
    ]):
        p = t.text_frame.paragraphs[0] if k == 0 else t.text_frame.add_paragraph()
        r = p.add_run()
        r.text = line
        r.font.size = Pt(12)
        r.font.bold = k == 0
        r.font.color.rgb = NAVY if k == 0 else BLACK
        p.space_after = Pt(4)

    # 12. Proposed methodology: what is new (novelty check against all papers)
    set_text(shape(s_nov, "Text 1"), "Proposed Methodology: What Is New After the Survey")
    nb = shape(s_nov, "Text 2")
    nb.height = Emu(380000)
    set_bullets(nb, [("How we decided:", "we claim only what none of the surveyed papers does, and credit "
                                         "everything else to the paper it comes from.")], size=14)
    rows = [["Contribution", f"Closest prior work ([{len(REFS) + 1}]–[{len(REFS) + len(OUTSIDE)}]: outside the 64-paper survey)", "Verdict"]]
    fills = []

    def short(name):
        # outside-survey entries carry long labels in the JSON; show "Name year [n]" on the slide
        if "outside survey" not in name:
            return name
        if name.startswith("kappa"):
            return f"κ / β factors 2008–10 {c('kappa', 'beta')}"
        if name.startswith("Link-correlation"):
            return f"Link-correlation-aware OR 2012–15 {c('Basalamah', 'Wang')}"
        year = re.search(r"(19|20)\d\d", name).group(0)
        base = name.split(" (")[0]
        keys = {"Cascading bandits": ("Cascading", "CombCascade"), "Noisy cascading bandits": ("Noisy",)}
        return f"{base} {year} {c(*keys.get(base, (base,)))}"

    for x in ng["contributions"]:
        prior = "; ".join(short(p[0]) for p in x["prior"])
        name, desc, verdict = DECK_NOVELTY[x["id"]]
        rows.append([[(f"{x['id']}. {name}", True), desc], prior, (verdict, True)])
        fills.append(GREEN)
    rows.append([[("N4. Delivery notices from the buoys", True),
                  "Most transmissions are copies of packets already delivered. The receiving buoy's notice "
                  "cancels them; on unseen seeds it beats QLFR's best curve at the same energy."],
                 f"MORE 2007 {c('MORE')}; DTN immunity 2008 {c('Immunity')}; SurOpp 2016 {c('SurOpp')}; "
                 f"DBR {c('DBR')}",
                 ("New for underwater routing (3 papers to recheck)", True)])
    fills.append(GREEN)
    rows.append([[("N5. Free sonar: ranges from the routing echoes", True),
                  "The holding time fixes when a listed node forwards, so the forward the sender already listens "
                  "for gives it a range. No clock sync, no extra packet or byte."],
                 f"UPS 2008 {c('UPS')}; Walls and Eustice 2015 {c('Walls')}; Montanari et al. 2024 "
                 f"{c('Montanari')}",
                 ("New (simulation only)", True)])
    fills.append(GREEN)
    for x in ng["dropped"]:
        pri = []
        for w in x["why"]:
            mm = re.match(r"(P\d+ [\w-]+(?: / P\d+ [\w-]+)?)", w)
            pri.append(mm.group(1) if mm else f"Li et al. 2018 {c('Li')}; Naderi et al. 2026 {c('Naderi')}")
        name, desc = DECK_DROPPED.get(x["name"], (x["name"], x["kept_as"]))
        rows.append([[(name, True), desc], "; ".join(pri), ("Not ours (cited)", True)])
        fills.append(RED)
    rows.append([[("Learning link quality from overheard data, in general", True),
                  "Only the rank-based form (N1) is ours"],
                 f"CARMA {c('CARMA')}; QELAR {c('QELAR')}; IR2P {c('IR2P')}; CAMP {c('CAMP')}",
                 ("Not ours (cited)", True)])
    fills.append(RED)
    add_table(s_nov, 640080, 1700000, 10881360, rows, [44, 38, 18], size=10.5, row_h=560000, fills=fills)

    # 13. Expected outcomes
    body = shape(s_out, "Text 2")
    body.width = Emu(5600000)
    set_bullets(body, [
        ("Expected results / deliverables:", ""),
        ("-", "The LAQR-E protocol in ns-3 (C++)"),
        ("-", "All code, scripts and raw results, with a test that reproduces every number"),
        ("-", "A journal paper (aiming at IEEE IoT Journal or IEEE TMC) and the project report"),
        ("-", "The literature survey: 64 papers, annotated PDFs and the Excel sheet"),
        ("Target performance:", "deliver at least 95% of packets at 300 to 500 nodes, never less than QLFR, "
                                "no more energy per delivered packet than QLFR with a retry, and at most "
                                "2 s extra delay."),
        ("Applications and benefits:", "longer-lasting, more reliable seabed monitoring without extra "
                                       "messages or hardware."),
    ], size=14, space=5)
    from results_table import density_rows, lead_at, r2
    cite = {"qlfr": "QLFR", "lqt2or": "LQ-T2OR", "lqt2or_r": "LQ-T2OR", "qlar": "QLAR", "lqarp": "LQARP", "lqarp_r": "LQARP"}
    dr = density_rows()
    res = [["Delivery ratio (ns-3, ALOHA)", "100", "300", "500 nodes"]]
    for v, label, ours, m in dr:
        if v in cite:  # add the reference number after the protocol name
            name = cite[v]
            label = label.replace(name, f"{name} {c(name)}", 1)
        res.append([(label, ours)] + [(r2(m[n]), ours) for n in (100, 300, 500)])
    nours = sum(1 for *_, ours, _ in dr if ours)
    add_table(s_out, 6450000, 1325880, 5100000, res, [49, 17, 17, 17], size=11.5, row_h=370000,
              fills=[GREEN] * nours + [None] * (len(res) - 1 - nours))
    cap = s_out.shapes.add_textbox(Emu(6450000), Emu(1325880 + len(res) * 370000 + 100000), Emu(5100000), Emu(700000))
    cap.text_frame.word_wrap = True
    r = cap.text_frame.paragraphs[0].add_run()
    lead, top = lead_at(dr, 100)
    at100 = (f"At 100 nodes {lead[0]} delivers most ({top:.2f})" if len(lead) == 1 else
             f"At 100 nodes {' and '.join(lead)} are level (about {top:.2f})")
    r.text = (f"Density sweep without fading, 5 sources, 10 unseen seeds. {at100}. LAQR-E is never worse "
              f"than QLFR in 64 paired comparisons; its cost is up to 2 s more delay.")
    r.font.size = Pt(11)
    r.font.italic = True
    r.font.color.rgb = GREY

    # 14. Expected outcomes (continued): the full held-out test against the 2026 protocols
    from results_table import full_runs, full_rows, paired
    d = full_runs()
    fr = {v: (label, ours, m) for v, label, ours, m in full_rows(d)}
    k9 = d[d.seedset == "kmeas9_eval"]
    energy = k9.groupby("variant").energy_used.mean()
    pm, le, lt, lt_r, la = (fr[v][2] for v in ("laqr_pm2", "laqr_e", "lqt2or", "lqt2or_r", "lqarp"))
    vs_lt = paired(d, "laqr_e", "lqt2or_r")
    vs_la = paired(d, "laqr_e", "lqarp_r")
    vs_q = paired(d, "laqr_e", "qlfr")
    def count(rows, sign):
        return sum(1 for row in rows if row[2] == sign)

    losses = [(lab, dp, er) for _, lab, sg, dp, er in vs_lt if sg < 0]
    assert losses and all(lab.endswith("src") for lab, _, _ in losses), losses  # the wording below assumes this
    srcs = sorted({int(lab.split()[0]) for lab, _, _ in losses})
    lo, hi = min(1 / er for *_, er in losses), max(1 / er for *_, er in losses)
    less_e = sum(1 for *_, er in vs_lt if er < 1)
    set_text(shape(s_full, "Text 1"), "Expected Outcomes: Full Test Against the 2026 Protocols")
    hdr = ["Protocol", "Delivery, sea fading", "Delivery, no fading", "Energy per delivered packet (J)", "Delay (s)"]
    res = [hdr]
    fills = []
    for v, (label, ours, m) in fr.items():
        if v in cite:
            name = cite[v]
            label = label.replace(name, f"{name} {c(name)}", 1)
        res.append([(label, ours), (r2(m["pdr_k9"]), ours), (r2(m["pdr_nf"]), ours),
                    (f"{m['jpp']:.1f}", ours), (f"{m['delay']:.1f}", ours)])
        fills.append(GREEN if ours else None)
    rh = 350000
    t = add_table(s_full, 640080, 1325880, 6900000, res, [37, 14, 14, 21, 14], size=11.5, head_size=11,
                  row_h=rh, fills=fills)
    t.rows[0].height = Emu(520000)
    cap = s_full.shapes.add_textbox(Emu(640080), Emu(1325880 + 520000 + (len(res) - 1) * rh + 90000),
                                    Emu(6900000), Emu(650000))
    cap.text_frame.word_wrap = True
    r = cap.text_frame.paragraphs[0].add_run()
    r.text = ("All 8 scenarios (network size, traffic load, node speed), 10 unseen seeds, 160 runs per protocol "
              "and channel. Energy and delay with sea-measured fading. LQ-T2OR and LQARP are our "
              "re-implementations from their papers; their retry is ours.")
    r.font.size = Pt(11)
    r.font.italic = True
    r.font.color.rgb = GREY
    body = shape(s_full, "Text 2")
    body.left, body.width = Emu(7800000), Emu(3850000)
    n = len(vs_lt)
    set_bullets(body, [
        ("Overall:", f"with sea-measured fading LAQR-E delivers {r2(le['pdr_k9'])} of packets, against "
                     f"{r2(lt['pdr_k9'])} for LQ-T2OR and {r2(la['pdr_k9'])} for LQARP. With progress memory "
                     f"and 2 retries we reach {r2(pm['pdr_k9'])}."),
        ("LQ-T2OR with our retry", f"comes close ({r2(lt_r['pdr_k9'])}), but uses "
                                   f"{energy['lqt2or_r'] / energy['laqr_e']:.1f}× our energy and its first node "
                                   f"dies {le['life'] / lt_r['life']:.1f}× sooner."),
        ("Where it beats us:", f"light traffic ({' or '.join(map(str, srcs))} sources), by up to "
                               f"{-100 * min(dp for _, dp, _ in losses):.1f} points, at {lo:.1f}–{hi:.1f}× our "
                               f"energy."),
        (f"Case by case ({n}: 8 scenarios × 2 channels):", f"against LQ-T2OR with the retry we deliver more in "
                                                           f"{count(vs_lt, 1)}, the same in {count(vs_lt, 0)} "
                                                           f"and less in {count(vs_lt, -1)}, with less energy in "
                                                           f"{'all ' + str(n) if less_e == n else less_e}. "
                                                           f"Against LQARP we deliver more in {count(vs_la, 1)} "
                                                           f"of {n}. Against QLFR we are never lower "
                                                           f"(more in {count(vs_q, 1)}, the same in "
                                                           f"{count(vs_q, 0)})."),
    ], size=14, space=8)
    assert count(vs_q, -1) == 0, "the QLFR wording above assumes LAQR-E is never worse"

    # 15. Expected outcomes (continued): delivery notices, held out on seeds 0-9
    from results_table import notice_results
    front, sm = notice_results()
    set_text(shape(s_notice, "Text 1"), "Expected Outcomes: Delivery Notices from the Buoys (New)")
    srcs = (2, 5, 10)
    res = [["Delivery above QLFR's best curve, same energy (points)"]
           + [f"Sea fading, {s} src" for s in srcs] + [f"No fading, {s} src" for s in srcs]]
    fills = []
    for v, label, ours in (("e", "LAQR-E", False), ("e_n1c_126", "LAQR-E + notice", True),
                           ("pm2_n1c_126", "LAQR-E + memory + 2 retries + notice", True)):
        row = [(label, ours)]
        for k in (9, -1):
            for s in srcs:
                m, ci, _ = front[(v, k, s)]
                if ours:
                    assert m - ci > 0, (v, k, s)  # the caption says every notice value excludes zero
                row.append((f"{m:+.1f}", ours))
        res.append(row)
        fills.append(GREEN if ours else None)
    lo = min(front[("e_n1c_126", k, s)][0] for k in (9, -1) for s in srcs)
    hi = max(front[("e_n1c_126", k, s)][0] for k in (9, -1) for s in srcs)
    e_lo = min(front[("e", k, s)][0] for k in (9, -1) for s in srcs)
    e_hi = max(front[("e", k, s)][0] for k in (9, -1) for s in srcs)
    rh = 420000
    t = add_table(s_notice, 640080, 1325880, 6900000, res, [34, 11, 11, 11, 11, 11, 11], size=12, head_size=10.5,
                  row_h=rh, fills=fills)
    t.rows[0].height = Emu(620000)
    cap = s_notice.shapes.add_textbox(Emu(640080), Emu(1325880 + 620000 + (len(res) - 1) * rh + 90000),
                                      Emu(6900000), Emu(900000))
    cap.text_frame.word_wrap = True
    r = cap.text_frame.paragraphs[0].add_run()
    r.text = (f"QLFR's best curve: for each seed, the best mix of 24 QLFR settings (list length 1 to 8, with and "
              f"without a retry, two beacon rates); 1,440 QLFR runs, 300 nodes, 10 unseen seeds. Zero means on "
              f"the curve: plain LAQR-E sits there ({e_lo:+.1f} to {e_hi:+.1f}). Every green value has a 95% "
              f"interval above zero.")
    r.font.size = Pt(11)
    r.font.italic = True
    r.font.color.rgb = GREY
    assert all(e < 1 for e in sm["energy"]), "the table says energy fell in every case"
    vs = [["LAQR-E + notice against plain LAQR-E", "16 unseen cases"],
          ["Sensor energy", f"{sm['energy'][0]:.2f}–{sm['energy'][1]:.2f}× (lower in all {sm['cases']})"],
          ["Time until the first sensor's battery dies", f"{sm['life'][0]:.2f}–{sm['life'][1]:.2f}× longer"],
          ["Delivery", f"higher in {sm['up']}, lower in {'none' if sm['down'] == 0 else sm['down']}"]]
    assert sm["cases"] == 16
    add_table(s_notice, 640080, 4420000, 6900000, vs, [55, 45], size=12, head_size=12, row_h=380000)
    body = shape(s_notice, "Text 2")
    body.left, body.width = Emu(7800000), Emu(3850000)
    set_bullets(body, [
        ("What we found:", "59–71% of data transmissions carry packets that already reached a buoy, and they "
                           "cause most of the collisions."),
        ("The fix:", "the buoy that receives a packet broadcasts a short 'delivered' notice, 12 dB louder "
                          "(buoys have power). Sound outruns the copies, so the sensors cancel them."),
        ("On 10 unseen seeds:", f"delivery up in {sm['up']} of {sm['cases']} cases and down in "
                                f"{'none' if sm['down'] == 0 else sm['down']}. It is the only change in the "
                                f"project that beats QLFR's best curve at the same energy."),
        ("Known on land:", f"stopping copies once delivered (MORE 2007 {c('MORE')}, DTN immunity 2008 "
                           f"{c('Immunity')}). Ours: the measurement, the buoy notice and the link-estimator fix."),
    ], size=13, space=7)

    # 16. Expected outcomes (continued): free sonar (N5), held out on seeds 0-9
    from results_table import sonar_results
    so = sonar_results()
    st, mv = so[0], so[3]
    set_text(shape(s_sonar, "Text 1"), "Expected Outcomes: Free Sonar from Routing Traffic (N5)")
    drawio_picture(s_sonar, "sonar", "Two rows of four boxes. Forward echo: sender i sends at t0; listed node c_m "
                                     "holds the packet for k times m; c_m forwards and i hears it at t1; range "
                                     "d = c (t1 - t0 - k m - 2T) / 2. Notice echo: the buoy decodes i's copy, "
                                     "sends the notice 1 ms later naming i, i hears it at t1, range to the buoy.")
    fmt = lambda x: f"{x:,.0f}"
    res = [["Held out: 10 unseen seeds, 300 nodes", "Moored", "Moving 3 m/s"],
           ["Ranges per run (extra packets: 0)", fmt(st["ranges"]), fmt(mv["ranges"])],
           ["Echoes that are true ranges", f"{100 * st['clean']:.0f}%", f"{100 * mv['clean']:.0f}%"],
           ["Range error on measured sea channels (median / 90%)",
            f"{st['measured']['range_p50']:.1f} / {st['measured']['range_p90']:.1f} m",
            f"{mv['measured']['range_p50']:.1f} / {mv['measured']['range_p90']:.1f} m"],
           ["Sensors with a range (with a buoy range)", f"{st['ranged']:.0f} ({st['buoy']:.0f})",
            f"{mv['ranged']:.0f} ({mv['buoy']:.0f})"],
           ["Sensors placed without GPS (median error)",
            f"{st['localized']:.0f} ({st['measured']['loc_p50']:.1f} m)", "not tried"]]
    rh = 330000
    add_table(s_sonar, 640080, 3760000, 6900000, res, [58, 21, 21], size=11.5, head_size=11, row_h=rh,
              fills=[None] * (len(res) - 1))
    cap = s_sonar.shapes.add_textbox(Emu(640080), Emu(3760000 + len(res) * rh + 80000), Emu(6900000), Emu(600000))
    cap.text_frame.word_wrap = True
    r = cap.text_frame.paragraphs[0].add_run()
    r.text = (f"LAQR-E + notice, Rician K = 9, 5 sources, settings fixed on seeds 101–103. Measured channels: the "
              f"late arrival of a peak detector on the two short-range recordings (0.27 and 1 km), 0.1 ms modem "
              f"jitter, sound speed known to 1%. Placing: depth from a pressure sensor, buoys by GPS.")
    r.font.size = Pt(11)
    r.font.italic = True
    r.font.color.rgb = GREY
    body = shape(s_sonar, "Text 2")
    body.left, body.width = Emu(7800000), Emu(3850000)
    set_bullets(body, [
        ("The idea:", "a listed node forwards exactly k·m after it hears the packet, and the sender already "
                      "listens for that forward. So the delay gives the distance. The buoy's notice does the "
                      "same with a node that has GPS."),
        ("Cost:", f"nothing. The same ranges from separate pings would add {100 * st['dedicated']:.0f}% to the "
                  f"data transmissions."),
        ("Before us:", f"positions from anchor beacons {c('UPS')}, ranges from synchronised clocks {c('Walls')} or "
                       f"from ranging fields added to data packets {c('Montanari')}. Ours needs none of these."),
        ("Limits:", f"simulation only. 1 in {1 / (1 - st['within10']):.0f} placed sensors is more than 10 m off "
                    f"(mirror flips where few links exist). Moving nodes get ranges, positions not yet tried."),
    ], size=12.5, space=6)

    # 17. Expected outcomes (continued): measured channels replayed, held out on seeds 0-9
    from results_table import replay_results, REPLAY, SITES
    rmean, rpair = replay_results()
    set_text(shape(s_replay, "Text 1"), "Expected Outcomes: Replaying Measured Sea Channels (7 Sites)")
    src = 5 if 5 in rmean else (min(rmean) if rmean else None)
    body = shape(s_replay, "Text 2")
    body.left, body.width = Emu(7800000), Emu(3850000)
    bl = [("What changed:", "before, fading was drawn anew for every packet (Rician K = 9, the worst measured "
                            "hydrophone). Now each link replays the gain recorded at sea, so a fade lasts as long "
                            "as it did there and a retry can meet the same fade."),
          ("Data:", f"Underwater Acoustic Channel Library {c('UWA')}: 7 recordings, 0.1 to 14 km. Frozen "
                    f"settings, no tuning.")]
    if src is not None:
        m, pr = rmean[src], rpair[src]
        done = [site for site, _ in SITES if (site, "qlfr") in m]
        nd = len(done)
        res = [["Delivery, " + f"{src} sources, 300 nodes"] + [lab for _, lab in REPLAY]]
        for site, where in SITES:
            row = [where]
            if site in done:
                best = max(m[(site, v)][0] for v, _ in REPLAY)
                row += [(f"{m[(site, v)][0]:.2f}", m[(site, v)][0] == best) for v, _ in REPLAY]
            else:
                row += ["running"] + [""] * (len(REPLAY) - 1)
            res.append(row)
        add_table(s_replay, 640080, 1325880, 6900000, res, [25, 13, 15, 13, 16, 18], size=11.5, head_size=10,
                  row_h=360000)
        n_q = [pr[(site, "laqr_e_n", "qlfr")] for site in done]
        n_r = [pr[(site, "laqr_e_n", "qlfr_r")] for site in done]
        up_q = sum(1 for dp, ci, _ in n_q if dp - ci > 0)
        up_r = sum(1 for dp, ci, _ in n_r if dp - ci > 0)
        dn = sum(1 for dp, ci, _ in n_q + n_r if dp + ci < 0)
        eq = [e for *_, e in n_q]
        def span(xs, f, sep):
            lo, hi = f.format(min(xs)), f.format(max(xs))
            return lo if lo == hi else lo + sep + hi
        er = [e for *_, e in n_r]
        vs = [[f"LAQR-E + notice against ({nd} of 7 sites done)", "QLFR", "QLFR + retry"],
              ["Delivery (points)", span([x[0] for x in n_q], "{:+.1f}", " to "),
               span([x[0] for x in n_r], "{:+.1f}", " to ")],
              ["Sites where it is higher (95% interval)", f"{up_q} of {nd}", f"{up_r} of {nd}"],
              ["Sensor energy", span(eq, "{:.2f}", "–") + "×", span(er, "{:.2f}", "–") + "×"]]
        add_table(s_replay, 640080, 1325880 + 8 * 360000 + 220000, 6900000, vs, [50, 25, 25], size=11.5,
                  head_size=11, row_h=340000)
        bl.append(("Result:", f"LAQR-E + notice delivers more than QLFR at {up_q} of {nd} finished sites and more "
                              f"than QLFR with a retry at {up_r} of {nd}, using {span(eq, '{:.2f}', '–')}× QLFR's "
                              "energy" + (". It is lower nowhere." if dn == 0 else f"; lower in {dn} comparisons.")))
        if nd < 7:
            bl.append(("Status:", f"{nd} of 7 sites done (10 seeds each); the rest are still running."))
    else:
        bl.append(("Status:", "the replay runs are still going; the table follows when a site has 10 seeds."))
    bl.append(("Caveat:", "the recordings were made at 6–25 kHz and our modem uses 40 kHz. We replay the measured "
                          "fading in time, not the measured echoes."))
    set_bullets(body, bl, size=12.5, space=6)

    # 18. Tools: one table, grouped by kind; every entry is used in the repository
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
    body = shape(s_tools, "Text 2")
    body._element.getparent().remove(body._element)
    fills, shade = [], True
    for cat, _, _ in tools:
        shade = (not shade) if cat else shade
        fills.append(ALT if shade else WHITE)
    rows = [["Kind", "Tool", "Used for"]] + [[(cat, True) if cat else "", tool, use] for cat, tool, use in tools]
    add_table(s_tools, 640080, 1280160, 10881360, rows, [20, 37, 43], size=11, head_size=12, row_h=300000,
              fills=fills)

    # 19. Timeline
    tbl = None
    for sh in s_time.shapes:
        if sh.has_table:
            tbl = sh.table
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
    for i, (a, b, m) in enumerate(plan, 1):
        for j, v in ((1, a), (2, b), (3, m)):
            cell = tbl.cell(i, j)
            para = cell.text_frame.paragraphs[0]
            if para.runs:
                para.runs[0].text = v
                for r in para.runs[1:]:
                    r.text = ""
            else:
                rr = para.add_run()
                rr.text = v
                rr.font.size = Pt(12)
                rr.font.name = "Calibri"
    for row in tbl.rows:
        row.height = Emu(400000)
        for cell in row.cells:
            for para in cell.text_frame.paragraphs:
                for rr in para.runs:
                    rr.font.size = Pt(11)
    for sh in s_time.shapes:
        if sh.has_text_frame and sh.text_frame.text.startswith("Edit the phases"):
            set_text(sh, "A working ns-3 prototype already exists, with QLFR re-implemented, the estimator "
                         "and a first evaluation. The plan above tests it further and writes it up.")
            sh.top, sh.width = Emu(6000000), Emu(10500000)
    # small flowchart: how the work will run (same boxes as plan_flowchart.drawio)
    lab = s_time.shapes.add_textbox(Emu(640080), Emu(4080000), Emu(6000000), Emu(300000))
    lab.text_frame.margin_left = Emu(0)
    lab.text_frame.word_wrap = True
    lab.text_frame.paragraphs[0].alignment = PP_ALIGN.LEFT
    lr = lab.text_frame.paragraphs[0].add_run()
    lr.text = "How the work will run"
    lr.font.size = Pt(13)
    lr.font.bold = True
    lr.font.color.rgb = NAVY
    drawio_picture(s_time, "plan", "How the work will run: survey, reproduce, design, tune, test, write")

    # 19-21. References (IEEE)
    refs = []
    for k, r in enumerate(REFS, 1):
        if isinstance(r, tuple):
            refs.append(f"[{k}] " + ieee(recs[r[0]]))
        else:
            refs.append(f"[{k}] " + r)
    half = 9
    outside = [f"[{len(REFS) + k}] {r}" for k, (_, r) in enumerate(OUTSIDE, 1)]
    for s, part, sz in ((s_ref1, refs[:half], 11.5), (s_ref2, refs[half:], 11.5), (s_ref3, outside, 10.5)):
        set_bullets(shape(s, "Text 2"), part, size=sz, space=3)
        for p in shape(s, "Text 2").text_frame.paragraphs:
            ppr = p._p.get_or_add_pPr()
            bu = ppr.find(qn("a:buChar"))
            if bu is not None:
                ppr.remove(bu)
                ppr.insert(0, ppr.makeelement(qn("a:buNone"), {}))
            ppr.set("marL", "0")
            ppr.set("indent", "0")
    set_text(shape(s_ref2, "Text 1"), "References (continued)")
    set_text(shape(s_ref3, "Text 1"), "References: Work Outside the 64-Paper Survey")
    for s in (s_ref1, s_ref2):
        set_text(shape(s, "Text 3"), "Full survey (64 papers, IEEE format) in the Review 0 report and "
                                     "literature_survey_v3.xlsx.")
    set_text(shape(s_ref3, "Text 3"), "Learning-to-rank, land-network and DTN work that we compare against or "
                                      "build on.")
    # every reference listed must be cited on the slides (template rule)
    deck_text = "\n".join(sh.text_frame.text for s in prs.slides if s not in (s_ref1, s_ref2, s_ref3)
                          for sh in s.shapes if sh.has_text_frame)
    deck_text += "\n".join(cell.text for s in prs.slides for sh in s.shapes if sh.has_table
                           for row in sh.table.rows for cell in row.cells)
    cited = {int(n) for grp in re.findall(r"\[(\d+(?:,\s*\d+)*)\]", deck_text) for n in grp.split(",")}
    missing = set(range(1, len(REFS) + len(OUTSIDE) + 1)) - cited
    assert not missing, f"references listed but not cited: {sorted(missing)}"

    prs.save(OUT)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
