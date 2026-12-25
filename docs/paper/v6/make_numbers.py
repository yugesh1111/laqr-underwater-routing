#!/usr/bin/env python3
"""Every number of the v6 paper, from the result files: sections/numbers.tex (macros), sections/tab_*.tex and figures/fig_paper_tests.pdf.

Sources: docs/reviews/review1/deck_facts.json (written by the slide builder from the same files), ns3_port/results/ns3_summary_v6.md and
ns3_port/results/paper_tests/v6_loud/*.csv. Nothing in the text is typed in by hand; a macro that a source lacks stops the script.
Usage: python3 docs/paper/v6/make_numbers.py [--draft]     (--draft: values of the base paper's settings may be stand-ins, printed in red)
"""
import json
import re
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "ns3_port"), str(ROOT / "qlfr_repro")]
import report_v6 as rv  # noqa: E402
from paper_digitized import FIG8_PDR  # noqa: E402

DRAFT = "--draft" in sys.argv
F = json.loads((ROOT / "docs/reviews/review1/deck_facts.json").read_text())
LOUD = ROOT / "ns3_port/results/paper_tests/v6_loud"
M = {}


def s(x, f=1):  # signed, with a real minus
    return f"{x:+.{f}f}".replace("-", "$-$").replace("+", "$+$")


def r(lo, hi, f=2):
    a, b = f"{lo:.{f}f}", f"{hi:.{f}f}"
    return a if a == b else f"{a}--{b}"


def mac(name, value, waits=False):
    assert re.fullmatch(r"[A-Za-z]+", name) and name not in M, name
    M[name] = f"\\pend{{{value}}}" if waits and DRAFT else str(value)
    if re.fullmatch(r"\$[-+]\$[\d.]+", str(value)):  # the same number without its sign, for "loses ... points"
        mac(name + "Abs", str(value)[3:], waits)


NAMES = {"main": "Main", "cw": "Cw", "sea": "Sea", "scale": "Scale", "buoys": "Buoys", "short": "Short", "harsh": "Harsh", "heavy": "Heavy"}
mac("allCases", F["n_cases"]); mac("casesUp", F["n_up"]); mac("casesDown", F["n_down"])  # noqa: E702
mac("gainMin", f"{F['gains'][0]:.1f}"); mac("gainMax", f"{F['gains'][1]:.1f}")  # noqa: E702
for k, n in NAMES.items():
    for src, tag in ((F["tests"], "Q"), (F["parts_vs"], "P")):
        x = src[k]
        mac(f"{tag}{n}Gain", s(x["gain"])); mac(f"{tag}{n}Delay", s(x["delay"], 2)); mac(f"{tag}{n}Energy", f"{x['e_mean']:.2f}")  # noqa: E702
        mac(f"{tag}{n}Cases", x["cases"]); mac(f"{tag}{n}Up", x["up"]); mac(f"{tag}{n}Down", x["down"])  # noqa: E702
mac("partsQlfr", f"{F['parts_qlfr']:.1f}"); mac("partsLqt", f"{F['parts_lqt']:.1f}")  # noqa: E702
L = F["vs_lqt_parts"]
mac("lqtGain", s(L["gain"])); mac("lqtDelay", s(L["delay"], 2)); mac("lqtEnergy", f"{L['e_mean']:.2f}")  # noqa: E702
for k, n in (("main", "Main"), ("buoys", "Buoys"), ("heavy", "Heavy")):
    x = F["no_q"][k]
    mac(f"learn{n}", s(x["gain"])); mac(f"learn{n}Delay", s(x["delay"], 2)); mac(f"learn{n}Energy", f"{x['e_mean']:.2f}")  # noqa: E702
mac("heavyFifty", f"{F['heavy50'][0]:.1f}"); mac("heavyFiftyQ", f"{F['heavy50'][1]:.1f}")  # noqa: E702
mac("harshMin", f"{F['harsh_min']:.1f}")
_h = F["stress"]
mac("hardN", _h["n"]); mac("hardAny", _h["any"]); mac("hardBelow", _h["below80"]); mac("hardDelay", _h["delay2"]); mac("hardEnergy", _h["energy15"])  # noqa: E702
mac("hardLateA", _h["late"][0]); mac("hardLateB", _h["late"][1])  # noqa: E702
for _m, _c in {"Fifty": "few nodes, 50 nodes", "Src": "20 sources, 100 nodes", "Buoy": "1 buoy, 100 nodes", "Fail": "40% of nodes and 2 buoys fail, 100 nodes", "Full": "50 sources, 300 nodes", "Slow": "5 kbit/s modem, 300 nodes"}.items():
    mac("hard" + _m, f"{_h['cells'][_c]['v6']:.0f}")
AB = F["ablation"]
for k, n in (("no retries", "Retries"), ("no delivery notices", "Notices"), ("no open retries, no thin-area rule", "Open"), ("no one-retry limit for nodes that step in", "Limit"),
             ("no Q-learning: depth and link quality", "Learning"), ("links learned from data added", "Rank")):
    mac(f"abl{n}", s(AB[k][0])); mac(f"abl{n}Worst", s(AB[k][1])); mac(f"abl{n}Energy", f"{AB[k][2]:.2f}"); mac(f"abl{n}Delay", s(AB[k][3]))  # noqa: E702
P, RA, D, R3 = F["paper"], F["rare"], F["dbr"], F["retries"]
for tag, x, w in (("pt", P, True), ("rare", RA, True)):
    mac(f"{tag}Up", x["up"], w); mac(f"{tag}Down", x["down"], w); mac(f"{tag}Gain", s(x["all"]["dp"][2]), w)  # noqa: E702
    mac(f"{tag}GainRange", f"{x['all']['dp'][0]:.1f}--{x['all']['dp'][1]:.1f}", w)
    mac(f"{tag}Ours", r(x["all"]["a"][0], x["all"]["a"][1], 1), w); mac(f"{tag}Qlfr", r(x["all"]["b"][0], x["all"]["b"][1], 1), w)  # noqa: E702
    mac(f"{tag}Delay", f"{x['all']['dr'][2]:.2f}", w); mac(f"{tag}DelayMax", f"{x['all']['dr'][1]:.2f}", w); pass  # noqa: E702
mac("ptBigEnergy", f"{P['big']['e'][2]:.2f}", True); mac("ptBigLife", f"{P['big']['life'][2]:.2f}", True)  # noqa: E702
mac("ptSmallEnergy", f"{P['small']['e'][2]:.2f}", True); mac("ptSmallLife", f"{P['small']['life'][2]:.2f}", True)  # noqa: E702
mac("ptPartsUp", P["parts"][0], True); mac("ptPartsDown", P["parts"][1], True); mac("ptPartsGain", s(P["parts"][2], 1), True)  # noqa: E702
mac("reproGap", s(F["repro"]["gap"][2]), True); mac("reproLo", s(F["repro"]["gap5"][0]), True); mac("reproHi", s(F["repro"]["gap5"][1]), True)  # noqa: E702
mac("dbrRare", s(D["rare_dp"][2]), True); mac("dbrRareDelay", f"{D['rare_delay']:.2f}", True); mac("dbrGain", s(D["dp"][2]), True); mac("dbrEnergy", f"{D['e'][2]:.2f}", True)  # noqa: E702
mac("retryQ", f"{R3['gain_q']['gain']:.1f}", True); mac("retryQEnergy", f"{R3['gain_q']['e_mean']:.2f}", True)  # noqa: E702
mac("retryOurs", s(R3["main"]["gain"]), True); mac("retryOursEnergy", f"{R3['main']['e_mean']:.2f}", True)  # noqa: E702
mac("retryPaperRange", f"{R3['paper']['dp'][0]:.1f}--{R3['paper']['dp'][1]:.1f}"); mac("retryPaperEnergy", f"{R3['paper']['e'][2]:.2f}")  # noqa: E702
mac("retryPaperUp", R3["paper"]["up"]); mac("retryPaperDown", R3["paper"]["down"])  # noqa: E702
T9 = F["target99"]
_b = T9["best"]
assert _b["at100"][1] > 0.05 and _b["at100"][0] > -1 and _b["dp"][0] > 0, _b  # the text says "equals LAQR-E with 100 nodes", behind with more
mac("bestDelivery", r(*_b["delivery"][:2], 1)); mac("bestRange", f"{_b['dp'][0]:.1f}--{_b['dp'][1]:.1f}"); mac("bestEnergy", f"{1 / _b['e'][1]:.1f}--{1 / _b['e'][0]:.1f}")  # noqa: E702
mac("shareAvg", s(F["share"][0])); mac("shareWorst", s(F["share"][1]))  # noqa: E702
mac("retryPaperDelivery", r(*R3["paper"]["delivery"][:2], 1)); mac("retryPaperDelay", f"{R3['paper']['dr'][2]:.2f}")  # noqa: E702
_q, _r = pd.read_csv(LOUD / "loud.csv"), pd.read_csv(LOUD / "retries.csv")
_q = _q[(_q.k_s == 0.05) & (_q.speed_mps == 3) & (_q.protocol == "QLFR (base paper)")].groupby("nodes")[["energy_J", "delay_s"]].mean()
_r = _r.groupby("nodes")[["energy_J", "delay_s"]].mean() / _q
mac("retryPaperCost", f"{_r.energy_J.min():.1f}--{_r.energy_J.max():.1f}"); mac("retryPaperCostDelay", f"{_r.delay_s.min():.1f}--{_r.delay_s.max():.1f}")  # noqa: E702
mac("targetDelivery", r(*T9["paper"]["delivery"][:2], 1), True); mac("targetOurs", f"{s(T9['paper']['dp'][0])} to {s(T9['paper']['dp'][1])}", True)  # noqa: E702
mac("targetEnergy", f"{T9['paper']['e'][2]:.2f}", True); mac("targetMain", s(T9["main"]["gain"]), True); mac("targetMainEnergy", f"{T9['main']['e_mean']:.2f}", True)  # noqa: E702
mac("targetRareDelivery", r(*T9["rare"]["delivery"][:2], 1), True); mac("targetRareOurs", f"{s(T9['rare']['dp'][0])} to {s(T9['rare']['dp'][1])}", True)  # noqa: E702
mac("targetRareEnergy", f"{T9['rare']['e'][2]:.2f}", True)
mac("ptEnergy", f"{P['all']['e'][2]:.2f}", True); mac("rareEnergy", f"{RA['all']['e'][2]:.2f}", True)  # noqa: E702
mac("dbrAbs", f"{abs(D['dp'][2]):.0f}", True)
# DBR's energy with rare collisions, the second simulator and the rare-collision comparison without Q-learning come straight from the result files
_g = pd.read_csv(LOUD / "loud_rare.csv"); _g = _g[(_g.k_s == 0.05) & (_g.speed_mps == 3)].groupby(["protocol", "nodes"]).energy_J.mean()  # noqa: E702
mac("dbrRareEnergy", f"{(_g['LAQR-E v6 (ours)'] / _g['DBR']).mean():.2f}")
S2 = pd.read_csv(ROOT / "second_sim/results/sim2_v6_loud.csv").groupby(["case", "protocol"])[["pdr", "delay", "energy_used"]].mean().unstack()
_d = 100 * (S2["pdr"]["laqr_v6"] - S2["pdr"]["qlfr"])
mac("simTwoOurs", r(100 * S2["pdr"]["laqr_v6"].min(), 100 * S2["pdr"]["laqr_v6"].max(), 1)); mac("simTwoQlfr", r(100 * S2["pdr"]["qlfr"].min(), 100 * S2["pdr"]["qlfr"].max(), 1))  # noqa: E702
mac("simTwoGain", s(_d.mean())); mac("simTwoGainRange", f"{_d.min():.1f}--{_d.max():.1f}"); mac("simTwoDelay", f"{(S2['delay']['laqr_v6'] / S2['delay']['qlfr']).mean():.2f}")  # noqa: E702
mac("simTwoEnergy", f"{(S2['energy_used']['laqr_v6'] / S2['energy_used']['qlfr']).mean():.2f}")
mac("reproAbs", f"{abs(F['repro']['gap'][2]):.1f}", True); mac("partsGap", f"{abs(F['parts_vs']['main']['gain']):.1f}")  # noqa: E702
LV, LVN = F["level"], {"level_123_cut": "123, within 150 m", "level_123": "123", "level_129": "129", "loud": "135 (used)"}
(HERE / "sections/tab_level.tex").write_text("% written by make_numbers.py; do not edit\n" + "\n".join(
    lab + " & " + " & ".join((f"\\pend{{{x}}}" if DRAFT else x) for n in ("100", "300", "500") for x in (f"{LV[k][n][0]:.1f}", f"{LV[k][n][1]:.2f}", f"{LV[k][n][2]:.2f}")) + " \\\\"
    for k, lab in LVN.items()) + "\n")
for tag, k in (("Quiet", "level_123_cut"), ("Same", "level_123"), ("Loud", "loud")):
    mac(f"level{tag}Energy", ", ".join(f"{LV[k][n][2]:.2f}" for n in ("100", "300")) + f" and {LV[k]['500'][2]:.2f}", True)
mac("levelDrop", f"{LV['loud']['100'][0] - LV['level_123_cut']['100'][0]:.1f}", True)
for tag, f in (("Paper", "loud"), ("Rare", "loud_rare")):  # v6 against v6 without Q-learning in the base paper's setting, paired by seed
    x = pd.read_csv(LOUD / f"{f}.csv")
    x = x[(x.k_s == 0.05) & (x.speed_mps == 3) & x.seed.between(510, 519)].pivot_table(index=["nodes", "seed"], columns="protocol", values="pdr")
    x = 100 * (x["LAQR-E v6 (ours)"] - x["LAQR-E v6 without Q-learning"]).dropna()
    x = x.groupby("nodes").agg(["mean", "std", "count"])
    assert len(x) == 9 and (x["count"] == 10).all()
    mac(f"learn{tag}", s(x["mean"].mean())); mac(f"learn{tag}Up", int((x["mean"] > rv.t95(10) * x["std"] / 10 ** .5).sum()))  # noqa: E702
mac("codeLines", f"{F['code_lines']:,}".replace(",", "{,}")); mac("paperRuns", f"{F['paper_runs']:,}".replace(",", "{,}"))  # noqa: E702
(HERE / "sections/numbers.tex").write_text("% written by make_numbers.py; do not edit\n" + "".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in M.items()))

# Table: v6 against QLFR and against QLFR + parts
LAB = [("main", "Main: 1--10 sources, 100--500 nodes, 1--5 m/s"), ("cw", "The same with carrier sensing"), ("sea", "Fading replayed from 7 sea recordings"),
       ("scale", "1000 nodes; 300 nodes with 1, 3, 10 buoys"), ("buoys", "1 to 3 buoys"), ("harsh", "Failures, empty regions, gauge and clock errors"),
       ("heavy", "10 to 50 sources"), ("short", "Lists of 2, 3, 4 and 6 candidates")]
rows = []
for k, lab in LAB:
    q, p = F["tests"][k], F["parts_vs"][k]
    rows.append(f"{lab} & {q['up']}/{q['down']} of {q['cases']} & {s(q['gain'])} & {s(q['delay'], 2)} & {q['e_mean']:.2f} & {p['up']}/{p['down']} & {s(p['gain'])} & {s(p['delay'], 2)} & {p['e_mean']:.2f} \\\\")
(HERE / "sections/tab_main.tex").write_text("% written by make_numbers.py; do not edit\n" + "\n".join(rows) + "\n")
ABL = [("no retries", "Retries"), ("no delivery notices", "Delivery notices"), ("no open retries, no thin-area rule", "Open copies and thin-area rule"), ("no one-retry limit for nodes that step in", "One-retry limit after stepping in"),
       ("shorter waits before a retry", "Long waits (0.5 s + up to 1 s)"), ("no Q-learning: depth and link quality", "Q-learning of the remaining time"), ("delivered packets not named in data", "Deliveries named in data packets"),
       ("buoys do not repeat a notice for late copies", "Notice repeated for late copies"), ("no delivered answers", "Answers by nodes that know")]
(HERE / "sections/tab_ablation.tex").write_text("% written by make_numbers.py; do not edit\n" + "\n".join(
    f"{lab} & {s(AB[k][0])} & {s(AB[k][1])} & {s(AB[k][3])} & {AB[k][2]:.2f} \\\\" for k, lab in ABL) + "\n")

# Figure: the base paper's test, k = 0.05 s, 3 m/s
load = lambda n: pd.read_csv(LOUD / f"{n}.csv") if (LOUD / f"{n}.csv").exists() else pd.DataFrame()  # noqa: E731
A, B = pd.concat([load("loud"), load("retries")]), pd.concat([load("loud_rare"), load("retries_rare")])
ST = [("LAQR-E v6 (ours)", "LAQR-E (ours)", "k", "-", "o"), ("QLFR + recovery parts of v6", "QLFR + our recovery scheme", "0.35", "--", "s"),
      ("QLFR + 3 retries", "QLFR + 3 retries", "0.35", ":", "^"), ("QLFR (base paper)", "QLFR", "k", "-.", "x"), ("DBR", "DBR", "0.6", "-", "d")]
plt.rcParams.update({"font.family": "Times New Roman", "font.size": 8, "axes.linewidth": 0.6, "pdf.fonttype": 42})
fig, ax = plt.subplots(1, 4, figsize=(7.16, 1.95))
for a, d, col, f, lab in ((ax[0], A, "pdr", 100, "Delivery (%)"), (ax[1], A, "delay_s", 1, "Mean delay (s)"), (ax[2], A, "energy_J", 1e-3, "Sensor energy (kJ)"), (ax[3], B, "pdr", 100, "Delivery, collisions rare (%)")):
    for name, leg, c, ls, mk in ST:
        x = d[(d.protocol == name) & (d.k_s == 0.05) & (d.speed_mps == 3)] if len(d) else d
        if len(x) == 0:
            assert DRAFT, name
            continue
        g = x.groupby("nodes")[col].agg(["mean", "std", "count"])
        assert DRAFT or (len(g) == 9 and (g["count"] >= 10).all()), (name, col)
        ci = g["count"].map(rv.t95) * g["std"] / g["count"] ** .5
        a.errorbar(g.index, f * g["mean"], f * ci, color=c, ls=ls, marker=mk, ms=3, lw=0.9, elinewidth=0.6, mfc="none" if mk != "x" else None, label=leg)
    a.set_xlabel("Number of nodes"); a.set_title(lab, fontsize=8); a.grid(lw=0.3, color="0.85"); a.set_xticks(range(100, 501, 100))  # noqa: E702
ax[3].plot(range(100, 501, 50), [100 * v for v in FIG8_PDR["qlfr"]], color="0.6", ls="none", marker="+", ms=5, label="QLFR, as printed in its paper")
h = {k: v for x in ax for v, k in zip(*x.get_legend_handles_labels())}
fig.legend(h.values(), h.keys(), loc="upper center", ncol=6, frameon=False, fontsize=7.5, handlelength=2.6, columnspacing=1.2)
fig.tight_layout(rect=(0, 0, 1, 0.92), w_pad=0.6)
fig.savefig(HERE / "figures/fig_paper_tests.pdf")
print(len(M), "macros written", "(draft)" if DRAFT else "")
