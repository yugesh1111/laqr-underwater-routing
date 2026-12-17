"""Build the First Review deck: the complete ns-3 implementation of LAQR-E and its results.

Input:  ../review0/Review0_LAQR-E.pptx            (VIT SENSE template look: title slide, framed content slide,
                                                   references slide; rebuilt by build_review0_deck.py)
        ../../literature_survey/paper_notes/mac_check.json   (MAC check of the 29 routing papers)
        ../../../ns3_port/results/*.md, *.csv      (every result number on the slides)
        ../../../ns3_port/gui/traces/demo_scale.csv (100-500 node runs of the demo video)
        figures/*.png                              (from the paper's figures and the demo video)
Output: Review1_LAQR-E.pptx (speaker notes on each slide)

Run:  python docs/reviews/review1/build_review1_deck.py   (needs python-pptx and Pillow)
"""
import csv
import json
import os
import statistics as st
import sys

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION
from pptx.oxml.ns import qn
from pptx.util import Emu, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "review0"))
import build_review0_deck as r0  # noqa: E402  (helpers, bibliography and title)

from build_review0_deck import (  # noqa: E402
    ALT, BLACK, GREY, NAVY, WHITE, add_table, c, new_slide, set_notes, set_text, shape, text_box)

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
RESULTS = os.path.join(REPO, "ns3_port", "results")
NOTES = os.path.join(REPO, "docs", "literature_survey", "paper_notes")
FIG = os.path.join(HERE, "figures")
SRC = os.path.join(HERE, "..", "review0", "Review0_LAQR-E.pptx")
OUT = os.path.join(HERE, "Review1_LAQR-E.pptx")

TEAL = RGBColor(0x0B, 0x72, 0x85)
SLATE = RGBColor(0x8A, 0x94, 0xA0)
GOLD = RGBColor(0xC9, 0x8A, 0x00)
GREEN = RGBColor(0xC6, 0xEF, 0xCE)
PALE = RGBColor(0xFF, 0xF2, 0xCC)

X0, Y0, W0 = 548640, 1150000, 11094720   # content area under the slide title
r0.BIB.update({
    "DBR-ref": 31,
})


# ------------------------------------------------------------------ data
def md_tables(path):
    """All pipe tables in a markdown file: {heading: [row cells, ...]} (header row first)."""
    out, head, rows = {}, None, []
    for ln in open(path, encoding="utf-8"):
        s = ln.strip()
        if s.startswith("#"):
            if rows:
                out[head] = rows
            head, rows = s.lstrip("# ").strip(), []
        elif s.startswith("|") and not set(s) <= set("|-: "):
            rows.append([x.strip().strip("*") for x in s.strip("|").split("|")])
    if rows:
        out[head] = rows
    return out


def pm(cell):
    """'+14.8 ± 0.6' -> (14.8, 0.6)."""
    a, b = cell.replace("**", "").split("±")
    return float(a), float(b)


def demo_scale():
    rows = list(csv.DictReader(open(os.path.join(REPO, "ns3_port", "gui", "traces", "demo_scale.csv"))))
    res = {}
    for n in (100, 200, 300, 400, 500):
        for v in ("qlfr", "laqr_e_n"):
            sel = [r for r in rows if int(r["nodes"]) == n and r["variant"] == v]
            res[(n, v)] = {k: st.mean(float(r[k]) for r in sel) for k in ("delivery", "sensorEnergy_J", "meanDelay_s")}
            res[(n, v)]["k"] = len(sel)
    wins = sum(1 for n in (100, 200, 300, 400, 500) for s in range(10)
               if float(next(r for r in rows if int(r["nodes"]) == n and r["variant"] == "laqr_e_n"
                             and int(r["seed"]) == s)["delivery"])
               > float(next(r for r in rows if int(r["nodes"]) == n and r["variant"] == "qlfr"
                            and int(r["seed"]) == s)["delivery"]))
    return res, wins


# ------------------------------------------------------------------ slide helpers
def delete_slide(prs, slide):
    lst = prs.slides._sldIdLst
    for sid in list(lst):
        if prs.part.related_part(sid.get(qn("r:id"))) is slide.part:
            prs.part.drop_rel(sid.get(qn("r:id")))
            lst.remove(sid)
            return
    raise KeyError("slide not found")


def chart(slide, kind, x, y, w, h, cats, series, colors, fmt='0.00', labels=True, legend=True, font=12,
          vmin=None, vmax=None, label_pos=None, title=None):
    cd = CategoryChartData()
    cd.categories = cats
    for name, vals in series:
        cd.add_series(name, vals)
    gf = slide.shapes.add_chart(kind, Emu(x), Emu(y), Emu(w), Emu(h), cd)
    ch = gf.chart
    ch.font.size = Pt(font)
    ch.font.name = "Calibri"
    ch.has_legend = legend and len(series) > 1
    if ch.has_legend:
        ch.legend.position = XL_LEGEND_POSITION.BOTTOM
        ch.legend.include_in_layout = False
    if title:
        ch.has_title = True
        ch.chart_title.text_frame.text = title
        ch.chart_title.text_frame.paragraphs[0].runs[0].font.size = Pt(font + 1)
        ch.chart_title.text_frame.paragraphs[0].runs[0].font.bold = True
    plot = ch.plots[0]
    plot.gap_width = 60
    if len(series) > 1:
        plot.overlap = -10
    for s, col in zip(plot.series, colors):
        s.format.fill.solid()
        s.format.fill.fore_color.rgb = col
    if labels:
        plot.has_data_labels = True
        dl = plot.data_labels
        dl.number_format = fmt
        dl.number_format_is_linked = False
        dl.font.size = Pt(font - 2)
        if label_pos:
            dl.position = label_pos
    va = ch.value_axis
    va.has_major_gridlines = True
    va.major_gridlines.format.line.color.rgb = RGBColor(0xDF, 0xE4, 0xEA)
    va.tick_labels.font.size = Pt(font - 1)
    va.number_format = fmt
    va.number_format_is_linked = False
    if vmin is not None:
        va.minimum_scale = vmin
    if vmax is not None:
        va.maximum_scale = vmax
    ch.category_axis.tick_labels.font.size = Pt(font - 1)
    return ch


def picture(slide, name, x, y, w=None, h=None):
    from PIL import Image
    path = os.path.join(FIG, name)
    pw, ph = Image.open(path).size
    if w and not h:
        h = int(w * ph / pw)
    elif h and not w:
        w = int(h * pw / ph)
    elif w and h:   # fit inside the box
        s = min(w / pw, h / ph)
        w, h = int(pw * s), int(ph * s)
    pic = slide.shapes.add_picture(path, Emu(x), Emu(y), Emu(w), Emu(h))
    pic.line.color.rgb = RGBColor(0xBF, 0xBF, 0xBF)
    pic.line.width = Pt(0.75)
    pic.name = "Figure: " + name[:-4]
    return pic


def note_box(slide, x, y, w, h, text, size=12, fill=PALE):
    from pptx.enum.shapes import MSO_SHAPE
    b = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Emu(x), Emu(y), Emu(w), Emu(h))
    b.adjustments[0] = 0.08
    b.fill.solid()
    b.fill.fore_color.rgb = fill
    b.line.color.rgb = RGBColor(0xD9, 0xC2, 0x7A) if fill == PALE else RGBColor(0xBF, 0xBF, 0xBF)
    tf = b.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Emu(110000)
    items = text if isinstance(text, list) else [("", text)]
    for k, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        p.space_after = Pt(3)
        for txt, bold, col in ((lead, True, NAVY), (body, False, BLACK)):
            if txt:
                r = p.add_run()
                r.text = txt + (" " if bold else "")
                r.font.size = Pt(size)
                r.font.bold = bold
                r.font.name = "Calibri"
                r.font.color.rgb = col
    return b


# ------------------------------------------------------------------ build
def main():
    prs = Presentation(SRC)
    S = list(prs.slides)
    s_title, s_like, s_ref = S[0], S[12], S[-1]
    assert shape(s_like, "Text 1").text_frame.text == "Objectives"
    assert shape(s_ref, "Text 1").text_frame.text.startswith("References")
    old = [s for s in S if s not in (s_title, s_ref)]

    # ---------------- data
    h20 = md_tables(os.path.join(RESULTS, "ns3_summary_headline20.md"))
    summ = {r[0]: r for r in h20["Summary"][1:]}
    vsq = h20["LAQR-E+N vs QLFR"][1:]
    cw = md_tables(os.path.join(RESULTS, "ns3_summary_cw.md"))["Delivery (PDR) and sensor energy by scenario"]
    cwh = cw[0]
    cwr = {r[0]: r for r in cw[1:]}
    scale = md_tables(os.path.join(RESULTS, "ns3_summary_scale.md"))
    sc9 = {r[0]: r for r in scale["K = 9"][1:]}
    plat = md_tables(os.path.join(RESULTS, "ns3_platform_check.md"))
    plat_rows = plat["1. Mean delivery (PDR) and energy, both platforms"][1:]
    dmax = max(abs(float(r[5])) for r in plat_rows)
    dmean = st.mean(abs(float(r[5])) for r in plat_rows)
    mac = json.load(open(os.path.join(NOTES, "mac_check.json")))
    mcount = {cl: sum(1 for v in mac["papers"].values() if v["class"] == cl) for cl in mac["classes"]}
    nmac = len(mac["papers"])
    demo, demo_wins = demo_scale()

    def up_down(name):
        r = summ[name]
        u, d = (int(x) for x in r[4].split(" / "))
        return u, d, r[5], r[6]

    # ---------------- slide 1: title
    set_text(shape(s_title, "Text 14"), "First Review  ·  ___.___.2027")

    slides = []

    def add(title):
        s = new_slide(prs, s_like, title, len(prs.slides._sldIdLst) - 1)
        slides.append(s)
        return s

    # ---------------- 2. where we are
    s = add("Where the Project Stands")
    text_box(s, X0, Y0, 6300000, 4900000, [
        ("Problem.", "Sensors on the sea floor send readings to buoys at the surface by sound, relayed sensor to "
                     "sensor (5–6 hops). At every hop the sender must choose which neighbours forward the packet, "
                     "and how many. Sound is slow and packets collide, so wrong choices lose packets and battery."),
        ("Base paper.", f"QLFR {c('QLFR')} ranks neighbours by Q-learning and lists the same number N of them at every "
                        "hop. It never measures whether a neighbour really receives, and it was tested in MATLAB "
                        "without a MAC layer, so packets never collide."),
        ("Ours: LAQR-E.", "Each sender learns which neighbours really receive from the order of the forwards it "
                          "overhears (N1), lists just enough of them for 95%, retries once because losses come "
                          "together (N2), and the buoy's delivery notice stops copies that are no longer needed (N4)."),
        ("Status.", "Fully implemented in ns-3.44, with 7 baselines, tested on unseen seeds, checked in a second "
                    "simulator, written up as a 28-page journal draft. Review 1 is brought forward from March 2027."),
    ], size=15, space=10)
    u, d, rng_q, e_q = up_down("LAQR-E+N vs QLFR")
    note_box(s, 7100000, Y0 + 100000, 4500000, 2350000, [
        ("Headline (20 unseen seeds, 16 cases, Holm-corrected)", ""),
        ("vs QLFR:", f"higher delivery in {u} cases, lower in {d}; {rng_q} points; {e_q}× the sensor energy."),
        ("vs QLFR + same retry:", "higher in {}, lower in {}.".format(*up_down("LAQR-E+N vs QLFR+R")[:2])),
        ("vs LQ-T2OR + retry (2026):", "higher in {}, lower in {} (1–2 sources).".format(
            *up_down("LAQR-E+N vs LQ-T2OR+R")[:2])),
    ], size=13)
    note_box(s, 7100000, Y0 + 2650000, 4500000, 1500000, [
        ("Demo:", f"100 to 500 sensor nodes, same network for both protocols; ours delivers more in all "
                  f"{demo_wins} paired runs (slide 21)."),
    ], size=13, fill=RGBColor(0xE8, 0xEC, 0xF7))
    set_notes(s, "Quick recap for the panel. The problem: every hop must pick which neighbours forward a packet. "
                 "The base paper QLFR ranks neighbours with Q-learning but never checks who really receives, and was "
                 "tested without collisions. We learn real reception from overheard forwards, retry once, and let the "
                 "buoy cancel extra copies. Everything is implemented in ns-3 and tested on seeds we never tuned on.")

    # ---------------- 3. objectives -> status
    s = add("Objectives Set in Review 0, and Where Each Stands")
    q_ok = "matches QLFR's published delay within 0.005–0.022 s"
    rows = [["#", "Objective (Review 0)", "Result", "Status"],
            ["O1", "Re-implement QLFR from its paper", q_ok + "; Python and ns-3 versions", "Done"],
            ["O2", "Link estimate within 0.1 of the truth, no extra packet",
             "bias from about −0.2 to within +0.1 on 7.3 million ns-3 ground-truth samples (Theorem 1)", "Done"],
            ["O3", "≥ 95% delivery at 300–500 nodes, never below QLFR",
             "0.95 at 300 and 500 nodes (ALOHA, no fading); never below QLFR in any case on 20 seeds", "Done"],
            ["O4", "Delivery notice saves energy everywhere, no delivery loss",
             "0.70–0.93× sensor energy in all 16 cases; delivery higher in 12, lower in none", "Done"],
            ["O5", "Free sonar: ranges < 5 m median error",
             "about 1,700 ranges per run, median error 1.6 m with timing errors measured at sea", "Done"],
            ["O6", "Fair comparison: 7 baselines, unseen seeds, real sea channels",
             "7 baselines; seeds 0–19 never used for tuning; 7 measured sea channels replayed", "Done"],
            ["+", "Second MAC, larger networks, second simulator",
             "carrier-sense MAC, 1,000 nodes, independent simulator: same verdicts", "Done"]]
    add_table(s, X0, Y0 + 50000, W0, rows, [0.5, 4.2, 6.6, 0.9], size=12.5, row_h=560000,
              fills=[GREEN if r[3] == "Done" else None for r in rows[1:]])
    set_notes(s, "These are the six objectives we promised in Review 0. Each has a measured result now. "
                 "O3 is met without fading; with sea-measured fading LAQR-E alone reaches about 0.90, and with the "
                 "delivery notice and progress memory it reaches 0.94 to 0.98.")

    # ---------------- 4. survey MAC check
    s = add("Survey Check: Do Routing Papers Simulate the MAC Layer?")
    cats = ["Collisions simulated\nunder a named MAC", "MAC named, collisions\nnot modelled / described",
            "No MAC, collision-free\nor not reported"]
    vals = [mcount[cl] for cl in mac["classes"]]
    ch = chart(s, XL_CHART_TYPE.BAR_CLUSTERED, X0, Y0, 5300000, 3300000, cats, [("Papers", vals)], [TEAL],
               fmt="0", legend=False, font=12, title=f"The {nmac} routing papers of the survey, checked one by one")
    pts = ch.plots[0].series[0].points
    for k, col in enumerate((TEAL, SLATE, RGBColor(0xC0, 0x39, 0x2B))):
        pts[k].format.fill.solid()
        pts[k].format.fill.fore_color.rgb = col
    ch.category_axis.reverse_order = True
    text_box(s, X0, Y0 + 3400000, 5300000, 1700000, [
        ("", f"{vals[1] + vals[2]} of {nmac} ({100 * (vals[1] + vals[2]) / nmac:.0f}%) do not simulate collisions, "
             f"including our base paper QLFR and LQ-T2OR (2026). The evidence for every paper is quoted from its "
             f"evaluation section in the Excel sheet, tab “MAC check (routing papers)”."),
    ], size=12.5)
    text_box(s, 6100000, Y0, 5500000, 5000000, [
        ("Why it matters, from our own runs:", ""),
        ("1.", "Our first design (LAQR v1, beacon-based link estimates) beat QLFR in a simulator without a MAC. "
               "In ns-3 with ALOHA, the same design delivered 23–45 points less than QLFR: beacons do not collide "
               "the way data does."),
        ("2.", "QLFR reports about 0.97 delivery in MATLAB without a MAC. In our ns-3 with collisions it delivers "
               "0.62–0.95; PCQR (2026), re-implementing it in Aqua-Sim-FG with CSMA, measured about 0.53 at 50 nodes " + c("PCQR") + "."),
        ("3.", "So results without a MAC are not comparable: we re-implemented every baseline in the same ns-3 "
               "program, with the same MAC, channel and packet size."),
        ("Wording fixed:", "Review 0 said “most papers test without a MAC layer”. Precisely: 20 of the 29 routing "
                           "papers do not simulate collisions; 9 do."),
    ], size=13, space=7)
    set_notes(s, "Sir asked whether 'most papers have no MAC layer' was a real finding. We re-checked all 29 routing "
                 "papers one by one from their evaluation sections. 9 simulate collisions with a named MAC, 6 name a "
                 "MAC but do not model collisions, and 14 have no MAC or do not say. So 20 of 29 do not simulate "
                 "collisions. It matters: our own first design looked good without a MAC and lost by 23 to 45 points "
                 "with one. Every paper's evidence is quoted in the Excel sheet.")

    # ---------------- 5. architecture
    s = add("Implementation: What Was Built")
    picture(s, "architecture.png", X0, Y0, w=6700000)
    text_box(s, 7400000, Y0, 4250000, 5000000, [
        ("Simulator:", "ns-3.44 with its underwater acoustic (UAN) module; one C++ program "
                       "(ns3_port/scratch/laqr-sim/laqr-sim.cc, 3,783 lines) runs every protocol."),
        ("Protocols in it:", "LAQR-E with notice, memory and retry options; QLFR, QLFR + retry, QLFR-SR, QLAR, "
                             "LQ-T2OR, LQARP and DBR, each re-implemented from its paper."),
        ("Channel:", "Thorp absorption, ambient noise, per-packet Rician fading or replayed sea recordings, "
                     "3-D random-walk or Gauss–Markov mobility."),
        ("Checks:", "a second simulator written independently (second_sim/uwsim2.cc, 905 lines), a validation "
                    "program (54 of 54 checks), a regression test, trace and NetAnim output."),
        ("Shaded boxes", "in the figure are new in this work; the rest follows QLFR or earlier work."),
    ], size=13, space=8)
    set_notes(s, "This is the system as built. On the sensor: the Q-learning ranking from QLFR, plus our link "
                 "estimator, per-hop list length, one retry and the notice handler. On the buoy: the delivery notice. "
                 "Underneath is ns-3's real MAC and acoustic modem. Everything runs in one C++ program on ns-3.44.")

    # ---------------- 6. ns-3 stack
    s = add("The ns-3 Stack, Layer by Layer")
    rows = [["Layer", "ns-3 class (our setting)", "What it does in the simulation"],
            ["Routing (ours)", "laqr-sim.cc: PriorityList, Fire, CheckList, RetryDecide, SendNotice",
             "Q-learning ranking, per-hop list, holding-time forwarding, link learning, retry, notice"],
            ["MAC", "UanMacAloha (default) or UanMacCw (CW = 10 slots of 20 ms)",
             "ALOHA sends at once; CW listens first and backs off if the channel is busy"],
            ["PHY", "UanPhyGen, UanPhyPerCommonModes; BPSK 20 kbit/s, 40 kHz, 114 dB re µPa",
             "decides each reception from SINR: signal vs noise plus every overlapping packet"],
            ["Channel", "UanChannel + UanPropModelThorp (spreading 1.5) + UanNoiseModelDefault",
             "path loss, 1,500 m/s propagation delay, ambient noise"],
            ["Fading (ours)", "UanPropModelThorpFading: Rician K, or replay of measured gains",
             "per packet and receiver, applied to signal and interference alike"],
            ["Energy", "AcousticModemEnergyModel + BasicEnergySource (2 W TX, 0.5 W RX, 1000 J)",
             "battery drain per transmission and reception; node dies at 0 J"],
            ["Mobility", "3-D random walk 1–5 m/s (sources on the floor, buoys at the surface)",
             "neighbours change every round"]]
    add_table(s, X0, Y0 + 50000, W0, rows, [1.5, 4.6, 4.9], size=12.5, row_h=600000)
    set_notes(s, "This is how ns-3 is used, from the top. Our routing code sits on ns-3's MAC. The PHY decides "
                 "each packet from its signal-to-interference-plus-noise ratio, so two packets that overlap at a "
                 "receiver can both be lost: that is a collision. Fading is our addition to the propagation model.")

    # ---------------- 7. how we use the MAC
    s = add("How We Use the MAC Layer")
    rows = [["ns-3 MAC", "How it works", "How we use it", "Result"],
            ["UanMacAloha (default)", "transmits as soon as routing hands it a packet; no sensing, no MAC ACK",
             "all main results; QLFR's own holding times already space the candidates",
             "collisions real; LAQR-E + notice above QLFR in 15 of 16 cases"],
            ["UanMacCw", "senses the carrier, waits a random number of 20 ms slots (CW = 10) if busy",
             "full evaluation repeated with configurations frozen, no re-tuning (2,240 runs)",
             "same verdicts: 15, 15 and 16 of 16 cases vs QLFR, QLFR + R, QLFR-SR"],
            ["UanMacRc (tested, rejected)", "RTS/CTS reservation to one gateway; unicast only",
             "tried with 1 and 5 buoys", "cannot carry broadcast anypath: ns-3 aborts with 5 gateways, 0% "
                                         "delivery with 1"]]
    add_table(s, X0, Y0 + 30000, W0, rows, [2.0, 3.2, 3.2, 3.2], size=12, row_h=640000)
    text_box(s, X0, Y0 + 2750000, W0, 2300000, [
        ("Timing chosen around the MAC:", "the holding-time step k = 0.15 s exceeds airtime (26.4 ms) plus the "
                                          "largest propagation difference between candidates (0.126 s), so a "
                                          "better-ranked forward always starts first and the others hear it."),
        ("Implicit ACK:", "the forward itself is the acknowledgement; the 0.5 s window covers the 0.253 s worst "
                          "case, and a retry waits a random 0–1 s more so it does not hit the same collision."),
        ("Why it feeds our novelty:", "the link estimate is learned from real data packets, so it includes the "
                                      "collisions the MAC lets through; beacon-based estimates do not."),
        ("Notice:", "sent 12 dB louder by the powered buoy (126 dB re µPa); same MAC, no reservation."),
    ], size=13, space=6)
    set_notes(s, "Sir asked how we use the MAC. Default is ns-3's ALOHA: it sends immediately, and the PHY decides "
                 "collisions. We re-ran the whole evaluation with ns-3's carrier-sense MAC, with no re-tuning, and "
                 "the verdicts did not change. ns-3's reservation MAC only supports one gateway and unicast, so it "
                 "cannot carry broadcast anypath routing; we tried it and show why. Our timings are chosen so that "
                 "candidates hear each other before they would collide.")

    # ---------------- 8. algorithm -> code
    s = add("LAQR-E Step by Step, and Where Each Step Is in the Code")
    rows = [["Step", "What happens", "Function in laqr-sim.cc", "New?"],
            ["1", "Beacons (every 2nd round) and data headers carry depth, energy and V", "SendHello, Receive", "from QLFR"],
            ["2", "Q-values updated each round from energy and depth", "UpdateQ", "from QLFR"],
            ["3", "Before sending: drop the copy if a buoy already announced it", "Gone, SendNotice", "N4"],
            ["4", "Rank shallower neighbours by Q; add them until P(at least one receives) ≥ ρ = 0.95",
             "PriorityList, Peff, Survival", "per hop"],
            ["5", "Candidates wait k × rank; cancel if a better one is heard", "Fire, HeardAhead", "from QLFR"],
            ["6", "Sender hears the first forward: it received, better ranks missed, lower ranks censored",
             "CheckList, LearnLink", "N1"],
            ["7", "No forward heard within 0.5 s + U(0, 1) s: one retry", "RetryDecide", "N2"],
            ["8", "Forward's delay minus known wait = travel time → range", "scripts/free_sonar.py (from the trace)", "N5"]]
    add_table(s, X0, Y0 + 30000, 7300000, rows, [0.5, 5.0, 2.4, 1.0], size=12, row_h=530000,
              fills=[None, None, PALE, PALE, None, PALE, PALE, PALE])
    picture(s, "rank_attribution.png", 8050000, Y0 + 200000, w=3550000)
    text_box(s, 8050000, Y0 + 1700000, 3550000, 3000000, [
        ("Step 6 in one picture:", "c₂ is heard forwarding first, so c₂ received (y = 1); c₀ and c₁ would have gone "
                                   "first, so they missed (y = 0); c₃ was suppressed by c₂, so its outcome is unknown "
                                   "and not counted. Theorem 1 proves this estimate is never optimistic."),
    ], size=12.5)
    set_notes(s, "This maps the algorithm to the code. Steps 1, 2 and 5 come from QLFR. The shaded steps are ours: "
                 "the notice check, per-hop list length, learning from the first overheard forward, the single "
                 "retry, and free ranging from the same forward.")

    # ---------------- 9. parameters
    s = add("Simulation Parameters")
    rows = [["Parameter", "Value", "Parameter", "Value"],
            ["Volume", "500 × 500 × 500 m", "Sensors", "100–500 (1,000 in a 750 m cube)"],
            ["Sources / buoys", "1, 2, 5 (default) or 10 / 5 buoys", "Packet", "63 bytes on air, 1 per source per round"],
            ["PHY", "BPSK, 20 kbit/s, 40 kHz, 114 dB re µPa", "Range", "150–175 m (calibrated; QLFR: 150 m)"],
            ["MAC", "ALOHA (default), UanMacCw", "Propagation", "Thorp, spreading 1.5, ns-3 noise"],
            ["Fading", "none; Rician K = 5; measured K = 9; Rayleigh; sea replay", "Mobility", "3-D random walk, 3 m/s (1–5)"],
            ["Energy", "2 W TX, 0.5 W RX, 1000 J", "Rounds", "50 × 20 s"],
            ["Q-learning", "α = 0.5, γ = 0.8, L_max = 8", "Holding step", "k = 0.15 s"],
            ["Target ρ", "0.95 (energy) or 0.995 (reliability)", "Retry", "1, timeout 0.5 s + U(0, 1) s"],
            ["Seeds", "tuning 101–103; evaluation 0–19; fresh 200–209", "Notice", "+12 dB (126 dB re µPa)"]]
    add_table(s, X0, Y0 + 30000, W0, rows, [1.5, 3.9, 1.4, 3.6], size=12.5, row_h=500000)
    set_notes(s, "These are QLFR's own settings where QLFR gives them. Two changes and why: the holding step is "
                 "0.15 s because QLFR's 0.05 s is shorter than one packet's airtime plus the propagation spread, and "
                 "the range was calibrated in ns-3 to 150 to 175 m.")

    # ---------------- 10. baselines and validation
    s = add("Baselines and Validation of the Set-up")
    rows = [["Baseline", "Source", "What it is"],
            ["QLFR", "IEEE IoT-J 2021 " + c("QLFR"), "base paper: Q-learning anypath, one global list length"],
            ["QLFR + R", "QLFR + our retry", "QLFR given the same single retry as ours"],
            ["QLFR-SR", "QLFR + our beacon saving and retry", "the strongest fair version of QLFR"],
            ["QLAR", "J. Mar. Sci. Eng. 2025 " + c("QLAR"), "single-path Q-learning, link-aware"],
            ["LQ-T2OR", "IEEE TGCN 2026 " + c("LQ-T2OR"), "two-time-scale learning opportunistic routing"],
            ["LQARP", "IEEE IoT-J 2026 " + c("LQARP"), "link-quality-aware single-path RL routing"],
            ["DBR", "classic depth-based routing " + c("DBR"), "beaconless flooding toward the surface"]]
    add_table(s, X0, Y0 + 30000, 6900000, rows, [1.3, 2.9, 3.6], size=12, row_h=540000)
    text_box(s, 7650000, Y0, 4000000, 5000000, [
        ("ns-3 set-up validated:", "54 of 54 checks against textbook formulas: Thorp loss within 0.002 dB, noise "
                                   "within 0.001 dB, airtime, propagation delay, modem energy, two-node delivery at "
                                   "11 distances, fading against Monte Carlo."),
        ("QLFR reproduced:", "our version matches its published delay within 0.005–0.022 s."),
        ("Same conditions:", "every protocol runs in the same program with the same MAC, channel, mobility and "
                             "63-byte packet; header sizes are counted inside the 63 bytes."),
        ("Fair retries:", "QLFR, LQ-T2OR and LQARP are also given our retry."),
    ], size=13, space=8)
    set_notes(s, "We compare against seven baselines, including two from 2026. We also give QLFR our retry and our "
                 "beacon saving, so the comparison is not just against a weak version. The set-up itself was checked "
                 "against textbook formulas, 54 checks, all passing.")

    # ---------------- 11. evaluation method
    s = add("How the Results Were Produced (No Tuning on Test Data)")
    text_box(s, X0, Y0, 6300000, 5000000, [
        ("1. Tune on development seeds only:", "every setting (ρ, timeouts, notice power, memory) was fixed on "
                                               "seeds 101–103, then frozen."),
        ("2. Test on unseen seeds:", "evaluation seeds 0–9, then 10–19 added later and run once; a fresh set "
                                     "200–209 re-confirms."),
        ("3. Paired comparisons:", "both protocols see the same placement and traffic for each seed; we report "
                                   "the mean difference with a 95% confidence interval."),
        ("4. Holm correction:", "16 scenario × channel cases are tested at once, so p-values are Holm-adjusted; "
                                "a 'win' must survive it."),
        ("5. Everything recorded:", "over 30,000 ns-3 runs are stored as CSV rows; every number on these slides "
                                    "is read from ns3_port/results by a script."),
    ], size=14, space=10)
    note_box(s, 7100000, Y0 + 100000, 4500000, 2800000, [
        ("Scenarios (8):", "density sweep with spread-out and with simultaneous traffic; 1, 2, 5, 10 sources; "
                           "1 and 5 m/s."),
        ("Channels:", "no fading and sea-measured fading (K = 9); also K = 5, Rayleigh and 7 replayed sea "
                      "recordings."),
        ("Metrics:", "delivery ratio, sensor energy, first-node lifetime, delay, transmissions per packet."),
    ], size=13, fill=RGBColor(0xE8, 0xEC, 0xF7))
    set_notes(s, "To answer 'did you just tune until it won': no. Settings were fixed on development seeds and "
                 "never changed. The test seeds were run once. Comparisons are paired by seed and corrected for "
                 "testing 16 cases at once.")

    # ---------------- 12. main result table
    s = add("Main Result: LAQR-E + Notice Against Every Baseline")
    comps = [("LAQR-E+N vs QLFR", "QLFR (base paper)"), ("LAQR-E+N vs QLFR+R", "QLFR + same retry"),
             ("LAQR-E+N vs QLFR-SR", "QLFR-SR (strongest QLFR)"), ("LAQR-E+N vs LQ-T2OR+R", "LQ-T2OR + retry (2026)"),
             ("LAQR-E+N vs LQARP+R", "LQARP + retry (2026)"), ("LAQR-E+N vs QLAR", "QLAR (2025)"),
             ("LAQR-E vs QLFR", "without the notice: LAQR-E vs QLFR")]
    rows = [["Against", "Cases higher / lower (Holm)", "Delivery difference (points)", "Sensor energy (ours ÷ theirs)",
             "First-node lifetime"]]
    for key, label in comps:
        r = summ[key]
        rows.append([label, r[4], r[5], r[6] + "×", r[7] + "×"])
    add_table(s, X0, Y0 + 30000, W0, rows, [3.0, 2.2, 2.4, 2.4, 2.0], size=13, row_h=500000,
              fills=[None] * 6 + [ALT])
    text_box(s, X0, Y0 + 4150000, W0, 900000, [
        ("", "20 unseen seeds (0–19), 8 scenarios × {sea-measured fading K = 9, no fading} = 16 cases, ALOHA MAC. "
             "The 3 losses to LQ-T2OR + retry are at 1–2 sources (3.7–5.2 points), where it uses about 4.3× our energy. "
             "Source: ns3_port/results/ns3_summary_headline20.md."),
    ], size=12)
    set_notes(s, "This is the main table. Against the base paper: 15 cases better, none worse, using 0.61 to 1.08 "
                 "times its energy. Against QLFR given the same retry: 15 better, none worse, at about two thirds of "
                 "its energy. The only losses are 3 light-load cases against LQ-T2OR with our retry, which spends "
                 "two to four times our energy there.")

    # ---------------- 13. vs QLFR per case chart
    s = add("Against the Base Paper, Case by Case")
    k9 = [r for r in vsq if r[0].endswith("K = 9")]
    nf = [r for r in vsq if r[0].endswith("no fading")]
    labels = [r[0].replace(", K = 9", "").replace("density, desync", "density, spread").replace(
        "density, sync", "density, simult.").replace(" sources", " src") for r in k9]
    chart(s, XL_CHART_TYPE.COLUMN_CLUSTERED, X0, Y0, 7000000, 4500000, labels,
          [("sea-measured fading (K = 9)", [pm(r[3])[0] for r in k9]),
           ("no fading", [pm(r[3])[0] for r in nf])], [TEAL, SLATE], fmt="0.0", font=11,
          title="Delivery gain over QLFR (points), 20 seeds per bar")
    rows = [["Case (K = 9)", "Our delivery", "Energy ratio"]] + [
        [lab, r[2], r[5].split("±")[0].strip() + "×"] for lab, r in zip(labels, k9)]
    add_table(s, 7750000, Y0 + 30000, 3900000, rows, [2.0, 1.2, 1.2], size=11.5, row_h=430000)
    set_notes(s, "Each bar is the delivery gain over QLFR in one scenario, averaged over 20 unseen seeds. The gain "
                 "is largest under heavy traffic (10 sources: about 26 points), where collisions are most common, "
                 "which is exactly the case QLFR's no-MAC tests never covered.")

    # ---------------- 14. both MACs
    s = add("Same Verdict Under Both MACs (ALOHA and Carrier Sensing)")
    keys = [k for k in cwr if k.endswith("K = 9")]
    lab = [k.replace(", K = 9", "").replace("density, desync", "density, spread").replace(
        "density, sync", "density, simult.").replace(" sources", " src") for k in keys]
    ci = {h: i for i, h in enumerate(cwh)}
    get = lambda k, v: float(cwr[k][ci[v]].split()[0])  # noqa: E731
    chart(s, XL_CHART_TYPE.COLUMN_CLUSTERED, X0, Y0, 7400000, 4400000, lab,
          [("QLFR", [get(k, "QLFR") for k in keys]), ("QLFR + R", [get(k, "QLFR+R") for k in keys]),
           ("LAQR-E + notice (ours)", [get(k, "LAQR-E+N") for k in keys])],
          [SLATE, RGBColor(0x59, 0x59, 0x59), TEAL], fmt="0.00", font=10, vmin=0.5, vmax=1.0, labels=False,
          title="Delivery with ns-3's carrier-sense MAC (UanMacCw), K = 9, seeds 0–9")
    text_box(s, 8150000, Y0, 3500000, 4800000, [
        ("Carrier sensing, frozen settings:", "LAQR-E + notice delivers more than QLFR, QLFR + R and QLFR-SR in "
                                              "15, 15 and 16 of 16 cases after Holm, and less in none."),
        ("Energy:", "0.60–1.02×, 0.57–0.73× and 0.71–0.93× theirs."),
        ("ALOHA (main runs):", "15, 15 and 16 of 16 cases on 20 seeds."),
        ("Meaning:", "the gain does not depend on one MAC; it comes from learning which links survive "
                     "collisions, whichever MAC produces them."),
    ], size=13, space=8)
    set_notes(s, "We repeated the whole comparison with ns-3's carrier-sense MAC without changing any setting. "
                 "The verdicts are the same as with ALOHA. So the result is not an artefact of one MAC.")

    # ---------------- 15. network size
    s = add("Network Size: 100 to 1,000 Sensor Nodes")
    sizes = (100, 200, 300, 400, 500)
    chart(s, XL_CHART_TYPE.COLUMN_CLUSTERED, X0, Y0, 6600000, 4300000, [f"{n} nodes" for n in sizes],
          [("QLFR (base paper)", [demo[(n, "qlfr")]["delivery"] for n in sizes]),
           ("LAQR-E + notice (ours)", [demo[(n, "laqr_e_n")]["delivery"] for n in sizes])],
          [SLATE, TEAL], fmt="0%", font=12, vmin=0, vmax=1,
          title="Delivery, 10 sources, K = 9, mean of seeds 0–9 (demo setting)")
    t = sc9["1,000 nodes, 750 m, 11 sinks"]
    rows = [["Nodes", "QLFR", "Ours", "Energy"]] + [
        [str(n), f"{demo[(n, 'qlfr')]['delivery']:.0%}", f"{demo[(n, 'laqr_e_n')]['delivery']:.0%}",
         f"{demo[(n, 'laqr_e_n')]['sensorEnergy_J'] / demo[(n, 'qlfr')]['sensorEnergy_J']:.2f}×"] for n in sizes]
    rows.append(["1,000*", f"{float(t[1].split()[0]):.0%}", f"{float(t[5].split()[0]):.0%}", t[5].split()[1].strip("()")])
    add_table(s, 7350000, Y0 + 30000, 4300000, rows, [1.1, 1.0, 1.0, 1.0], size=12, row_h=430000,
              fills=[None] * 5 + [ALT])
    text_box(s, 7350000, Y0 + 3150000, 4300000, 1900000, [
        ("", f"Ours delivers more in all {demo_wins} paired runs. Total energy is higher at 100–200 nodes, "
             "but ours delivers far more packets: energy per delivered packet is about 0.7× QLFR's at every size."),
        ("*", "1,000 nodes in a 750 m cube with 11 buoys, 5 sources, K = 9, held-out seeds 0–9 "
              "(ns3_summary_scale.md). Bars: runs of the demo video (Mac build)."),
    ], size=11.5, space=4)
    set_notes(s, "Sir wanted more than 100 nodes. We run 100 to 500, the same sizes as the demo video, and a 1,000 "
                 "node network as a check. Ours is above QLFR at every size.")

    # ---------------- 16. real sea channels
    s = add("Real Sea Channels: Seven Measured Sites Replayed in ns-3")
    rows = [["Site", "Range", "Fade depth (1%)", "Fade lasts"],
            ["Singapore", "0.1–0.4 km", "−2.3 dB", "4.3 s"], ["Norway", "0.27 km", "−0.5 dB", "2.7 s"],
            ["N. Atlantic", "1 km", "−1.8 dB", "0.65 s"], ["N. Atlantic", "3–7 km", "−2.3 dB", "1.6 s"],
            ["Hawaii", "7 km", "−1.9 dB", "10.7 s"], ["Mariana Trench", "8.7 km", "−0.2 dB", "6.6 s"],
            ["Japan", "14 km", "−0.4 dB", "11.6 s"]]
    add_table(s, X0, Y0 + 30000, 5600000, rows, [2.0, 1.4, 1.6, 1.3], size=12.5, row_h=470000)
    text_box(s, 6450000, Y0, 5200000, 5000000, [
        ("Data:", "Underwater Acoustic Channel Library, measured impulse responses from sea trials "
                  + c("UWA") + "."),
        ("How:", "each ns-3 link replays a recorded gain series from its own hydrophone and time offset, so fades "
                 "last as long as they did at sea (--fadeTrace)."),
        ("Result (1,050 runs, 7 sites × 2/5/10 sources):", "our protocols deliver more in 82 of 84 site × load × "
                                                           "comparison cells and less in none."),
        ("Against QLFR + 1 retry:", "LAQR-E + notice is higher at every site and load, +4.1 to +11.0 points, at "
                                    "0.56–0.72× the sensor energy."),
        ("Harsher than the sea:", "K = 9 fades lasting 1 s and 5 s move delivery by at most 2 points; the "
                                  "ranking does not change."),
    ], size=13, space=8)
    set_notes(s, "To answer 'is this only a model', we replayed channels measured at sea at seven sites. Nothing "
                 "was tuned on these runs. Ours is better at every site.")

    # ---------------- 17. evidence per novelty
    s = add("Evidence for Each Novelty Point")
    rows = [["Point", "Claim", "Evidence (held out)"],
            ["N1", "Link quality learned from the order of overheard forwards; Theorem 1: never optimistic",
             "7.3 million ns-3 ground-truth samples: bias from about −0.2 to within +0.1; closes the 23–45 point "
             "gap of beacon estimates"],
            ["N2", "Losses at a hop come together; Theorem 2: one retry beats more candidates",
             "a hop fails up to 2.4× more often than independence predicts; persistence 0.43–0.50; predicts "
             "retry failure 2× better"],
            ["N4", "Buoy delivery notice cancels copies already delivered",
             "59–71% of transmissions were such copies; energy 0.70–0.93× in all 16 cases, delivery never lower"],
            ["N5", "Free sonar: the forward the sender waits for is a range",
             "about 1,700 ranges per run, median error 1.6 m; 178 of 300 moored sensors placed, median 6.2 m"]]
    add_table(s, X0, Y0 + 30000, 7900000, rows, [0.6, 3.4, 3.9], size=13, row_h=1050000)
    picture(s, "loss_correlation.png", 8650000, Y0 + 100000, w=3000000)
    text_box(s, 8650000, Y0 + 2500000, 3000000, 2400000, [
        ("N2 measured:", "observed ÷ independent hop failure rises from 0.8 at 1 source to 2.4 at 10 sources. "
                         "Every sizing formula in the survey assumes 1.0."),
        ("Not claimed:", "per-hop list sizing, duplicate suppression and overhearing as such (prior art)."),
    ], size=12, space=6)
    set_notes(s, "Each novelty point has its own held-out evidence. N1 and N2 have theorems and measurements; N4 "
                 "and N5 are new uses of the same overheard forward. We state clearly what is prior art.")

    # ---------------- 18. costs and limitations
    s = add("Costs and Limitations (Stated in the Paper)")
    text_box(s, X0, Y0, W0, 5000000, [
        ("Delay:", "+0.1 to +2 s per packet, from the retry and from waiting to hear the forward."),
        ("Energy at light load or small networks:", "at 100–200 nodes we use 1.09–1.39× QLFR's total energy "
                                                    "(Mac demo runs); per delivered packet we use about 0.7× "
                                                    "of its energy."),
        ("LQ-T2OR + retry at 1–2 sources:", "it delivers 3.7–5.2 points more, at about 4.3× our energy."),
        ("Single buoy:", "with one sink, LAQR-E + notice is not better than QLFR + retry (0.80 vs 0.82)."),
        ("Simulation only:", "no hardware or sea trial; the sea enters through measured channels replayed in ns-3."),
        ("Platform:", "Linux and macOS builds draw different random numbers; mean delivery agrees within "
                      f"{dmean:.1f} points on average (at most {dmax:.1f}), and 41 of 48 verdicts agree."),
    ], size=17, space=16)
    set_notes(s, "We list the costs ourselves before the reviewers do. The main ones are about one second more delay "
                 "and more total energy in small networks. Everything is simulation, made realistic with measured "
                 "sea channels.")

    # ---------------- 19. reproducibility
    s = add("Reproducibility: Anyone Can Re-run It")
    rows = [["Check", "What it shows"],
            ["Public repository", "github.com/yugesh1111/laqr-underwater-routing: code, scripts, every result CSV"],
            ["One script per experiment", "ns3_port/run_eval_*.sh rebuild each table; build_ns3.sh builds ns-3.44"],
            ["Regression test", "regression_test.sh re-runs 13 reference configurations; exact match on the Linux build"],
            ["Cross-platform", f"macOS vs Linux: mean delivery within {dmean:.1f} points on average, at most "
                               f"{dmax:.1f}; 41 of 48 verdicts identical"],
            ["Second simulator", "second_sim/uwsim2.cc, no shared code: LAQR-E + notice beats QLFR and QLFR + R in "
                                 "6 of 6 cases each (+5.0 to +23.9 points)"],
            ["Validation program", "54 of 54 checks of ns-3's channel, PHY and energy against textbook formulas"],
            ["Demo", "run_demo_sizes.sh + render scripts rebuild the 100–500 node video from scratch in about 10 min"]]
    add_table(s, X0, Y0 + 30000, W0, rows, [2.6, 8.4], size=13, row_h=560000)
    set_notes(s, "Everything is public and scripted. The strongest check is the second simulator: written "
                 "separately, sharing no code, and it gives the same verdicts.")

    # ---------------- 20. journal
    s = add("Journal Readiness")
    text_box(s, X0, Y0, 6400000, 5000000, [
        ("Draft:", "28-page manuscript (docs/paper): model, two theorems, method, set-up, results, robustness, "
                   "limitations; a 3-page letter on free sonar."),
        ("Why journal level, not conference:", "two theorems with proofs; 7 baselines including two 2026 "
                                               "protocols; held-out seeds with Holm correction; two MACs; 1,000 "
                                               "nodes; seven real sea channels; an independent second simulator; "
                                               "open code."),
        ("Targets:", "Computer Networks (Elsevier), Ad Hoc Networks (Elsevier), IEEE Sensors Journal."),
        ("Before submission:", "guide's review of the draft; rebuild the PDF with the new title; read TSOR "
                               "(IEEE TWC 2021) and SurOpp in full to confirm the novelty claims; final proofreading."),
    ], size=14, space=10)
    note_box(s, 7150000, Y0 + 100000, 4500000, 2900000, [
        ("What a reviewer can check:", ""),
        ("•", "every number traces to a CSV in the repository"),
        ("•", "settings frozen before the test seeds were run"),
        ("•", "costs and losses reported, not hidden"),
        ("•", "the MAC is real and its effect is measured"),
    ], size=13, fill=RGBColor(0xE8, 0xEC, 0xF7))
    set_notes(s, "The paper is drafted. What makes it journal material is the depth of evaluation: theorems, "
                 "held-out testing, two MACs, real sea channels and a second simulator. Remaining work is the "
                 "guide's review and two papers to read in full before we finalise the novelty claim.")

    # ---------------- 21. demo
    s = add("Demo: ns-3 Simulation at 100 to 500 Nodes")
    picture(s, "demo_frame_300_nodes.png", X0, Y0, w=7300000)
    text_box(s, 8050000, Y0, 3600000, 5000000, [
        ("Live GUI:", "run_live_demo.command opens it in the browser: choose 100 to 500 nodes, press Start, "
                      "and ns-3 runs while every transmission is drawn. Delivery ratio, its trend, delay and "
                      "energy come from ns-3's event log and are checked against ns-3's own printout."),
        ("Video:", "4 min 45 s recorded from the same GUI, 100 to 500 nodes, QLFR against LAQR-E full "
                   "(ours: notices, progress memory, up to 2 retries; docs/demo/laqr_demo_100-500_nodes.mp4)."),
        ("In the picture:", "grey dots sensors, red triangles sources, blue squares buoys; rings are packets "
                            "spreading at 1,500 m/s; lines to listed candidates: green decoded, red dashed missed; "
                            "gold rings are our delivery notices."),
        ("Frame shown:", "300 nodes, round 41. After 40 rounds: QLFR 62.5% delivered, LAQR-E full 94.5%, at 0.67× the energy per delivered packet."),
    ], size=12.5, space=7)
    set_notes(s, "Here we run the GUI live: pick 300 nodes, press Start, and ns-3 runs in real time. The lines "
                 "show the anypath idea: green means the listed neighbour got the copy, red dashed means it was "
                 "lost, for example to a collision. Point out the gold rings: when a buoy receives a packet, it "
                 "tells the sensors below, so the copies still climbing stop. When the run ends, the table at the "
                 "bottom shows the GUI's numbers equal ns-3's printout. The video is the fallback.")

    # ---------------- 22. timeline
    s = add("Updated Timeline")
    rows = [["Milestone", "Planned in Review 0", "Now"],
            ["Literature survey, base paper, novelty check", "Review 0, Dec 2026", "Done (16 Dec 2026)"],
            ["Full implementation in ns-3, 7 baselines", "Review 2", "Done"],
            ["Held-out evaluation, both MACs, sea channels, 1,000 nodes", "Review 3", "Done"],
            ["Demo video (100–500 nodes), live demo", "not planned", "Done"],
            ["Review 1 (planned: fix the design)", "March 2027", "Brought forward: design and implementation done"],
            ["Guide's review of the paper; submission to a journal", "Final review", "Next"],
            ["Reviewer responses, final report", "Final review", "After submission"]]
    add_table(s, X0, Y0 + 30000, W0, rows, [5.2, 2.6, 2.6], size=13.5, row_h=560000,
              fills=[GREEN, GREEN, GREEN, GREEN, PALE, None, None])
    set_notes(s, "The implementation and evaluation planned for Reviews 2 and 3 are already complete. What remains "
                 "is the guide's review of the paper and submission.")

    # ---------------- references (reuse the template slide, renumber citations)
    lst = prs.slides._sldIdLst
    ref_el = [sid for sid in lst if prs.part.related_part(sid.get(qn("r:id"))) is s_ref.part][0]
    lst.remove(ref_el)
    lst.append(ref_el)
    for sl in old:
        delete_slide(prs, sl)
    order = r0.number_citations(prs)
    recs, _, _ = r0.load()
    refs = [f"[{k}] " + (r0.ieee(recs[r0.BIB[n]]) if isinstance(r0.BIB[n], int) else r0.BIB[n])
            for k, n in enumerate(order, 1)]
    rb = shape(s_ref, "Text 2")
    r0.set_bullets(rb, refs, size=10.5, space=3)
    for p in rb.text_frame.paragraphs:
        ppr = p._p.get_or_add_pPr()
        bu = ppr.find(qn("a:buChar"))
        if bu is not None:
            ppr.remove(bu)
            ppr.insert(0, ppr.makeelement(qn("a:buNone"), {}))
        ppr.set("marL", "0")
        ppr.set("indent", "0")
    set_text(shape(s_ref, "Text 3"), "Full survey (64 papers) and the MAC check: literature_survey_v3.xlsx. "
                                     "All results: ns3_port/results/.")
    set_notes(s_ref, "These are the works cited on the slides. Thank you; we are happy to take questions.")
    set_notes(s_title, "Good morning. This is our first review: the complete ns-3 implementation of our routing "
                       "protocol and its results.")

    for n, sl in enumerate(prs.slides, 1):
        set_text(shape(sl, "Text 0"), str(n))
    prs.save(OUT)
    print("wrote", OUT, len(prs.slides), "slides; references:", len(order))


if __name__ == "__main__":
    main()
