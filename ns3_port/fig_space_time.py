"""Paper figure for the duplicate filters (Sec. VI, space-time anypath): figures/space_time_frontier.pdf.

(a, b) Delivery against network energy on held-out seeds 0-9 (mean over all runs of the 8 scenarios), at the
measured fading level (Rician K = 9) and without fading. Colour = protocol family (validated palette slots 1-2,
LAQR blue, QLFR orange); marker = mechanism (circle: one retry; square: three retries, no filter; triangle:
audibility gating; diamond: progress memory); filled = with a duplicate filter. Every point carries a short
direct label, and Table XIV gives the numbers. QLAR (delivery about 0.5) lies below the plotted range.
(c) Distinct forwarders per packet at K = 9 (recorded in the new runs only).
Usage: python3 fig_space_time.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402  (backend must be set first)

import report_st as s  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "docs" / "paper" / "overleaf" / "figures" / "space_time_frontier.pdf"
BLUE, ORANGE = "#257de0", "#f47230"  # categorical slots 1-2 (validated light-mode palette)
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
# variant -> (family colour, marker, filled, direct label)
STYLE = {
    "qlfr": (ORANGE, "o", False, "QLFR"),
    "qlfr_sr": (ORANGE, "o", False, "QLFR-SR"),
    "q97_sr": (ORANGE, "o", False, "QLFR-97-SR"),
    "q97_r3s": (ORANGE, "s", False, "Q97 3R"),
    "q97_st": (ORANGE, "^", True, "Q97 G3"),
    "q97_pm3": (ORANGE, "D", True, "Q97 M3"),
    "laqr_e": (BLUE, "o", False, "LAQR-E"),
    "laqr_r3s": (BLUE, "s", False, "3R"),
    "laqr_st2": (BLUE, "^", True, "G2"),
    "laqr_st": (BLUE, "^", True, "G3"),
    "laqr_pm2": (BLUE, "D", True, "M2"),
    "laqr_pm3": (BLUE, "D", True, "M3"),
}
SETS = [("kmeas9_eval", "(a) Measured fading, K = 9"), ("eval", "(b) No fading")]


def style_axes(ax):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(INK2)
        ax.spines[side].set_linewidth(0.6)
    ax.tick_params(colors=INK2, labelsize=7, width=0.6, length=3)
    ax.grid(color=GRID, linewidth=0.5)
    ax.set_axisbelow(True)


# label positions tried in order around a marker: (dx, dy) in points, horizontal and vertical alignment
SLOTS = [(5, 0, "left", "center"), (-5, 0, "right", "center"), (0, 5, "center", "bottom"), (0, -5, "center", "top"),
         (4, 4, "left", "bottom"), (-4, 4, "right", "bottom"), (4, -4, "left", "top"), (-4, -4, "right", "top")]
SLOTS += [(2 * dx, 2 * dy, ha, va) for dx, dy, ha, va in SLOTS]  # a second, wider ring
YLIM = (0.855, 0.98)  # QLFR as published (about 0.77) is drawn off-scale at the bottom edge


def frontier(ax, d, ss, title):
    """Plot the operating points; returns [(x, y, label)] for place_labels."""
    dd = d[d.seedset == ss]
    pts = []
    for v, (col, m, filled, lab) in STYLE.items():
        q = dd[dd.variant == v]
        if q.empty:
            continue
        e, p = q.energy_used.mean(), q.pdr.mean()
        if p < YLIM[0]:  # off-scale: a downward marker on the bottom edge, its value in the label
            ax.plot(e, YLIM[0], marker="v", ms=6, mec=col, mew=1.2, mfc="white", ls="", zorder=3, clip_on=False)
            pts.append((e, YLIM[0], f"{lab} ({p:.2f})"))
            continue
        # a white ring under each marker keeps coinciding points legible
        ax.plot(e, p, marker=m, ms=8.2, mec="white", mew=0, mfc="white", ls="", zorder=3)
        ax.plot(e, p, marker=m, ms=6, mec=col, mew=1.2, mfc=col if filled else "white", ls="", zorder=3)
        pts.append((e, p, lab))
    ax.set_title(title, fontsize=8, color=INK, loc="left")
    ax.set_xlabel("Network energy (J)", fontsize=7.5, color=INK2)
    style_axes(ax)
    return pts


def place_labels(ax, pts):
    """Greedy direct labelling: each label takes the first slot around its marker that overlaps no placed
    label, no other marker and stays inside the axes. Call after the layout is final."""
    r = ax.figure.canvas.get_renderer()
    frame = ax.get_window_extent(r)
    marks = [ax.transData.transform((x, y)) for x, y, _ in pts]
    taken = []
    for i, (x, y, lab) in enumerate(pts):
        best = None
        for dx, dy, ha, va in SLOTS:
            a = ax.annotate(lab, (x, y), xytext=(dx, dy), textcoords="offset points", ha=ha, va=va,
                            fontsize=6.5, color=INK, zorder=4)
            bb = a.get_window_extent(r).expanded(1.08, 1.15)
            clash = any(bb.overlaps(t) for t in taken) or any(
                bb.x0 - 4 < mx < bb.x1 + 4 and bb.y0 - 4 < my < bb.y1 + 4
                for j, (mx, my) in enumerate(marks) if j != i)
            inside = frame.x0 <= bb.x0 and bb.x1 <= frame.x1 and frame.y0 - 2 <= bb.y0 and bb.y1 <= frame.y1
            if not clash and inside:
                best = (a, bb)
                break
            a.remove()
        if best is None:  # no free slot: fall back to the first, and report it
            dx, dy, ha, va = SLOTS[0]
            a = ax.annotate(lab, (x, y), xytext=(dx, dy), textcoords="offset points", ha=ha, va=va,
                            fontsize=6.5, color=INK, zorder=4)
            best = (a, a.get_window_extent(r))
            print("label without a free slot:", lab)
        taken.append(best[1])


def forwarders(ax, d):
    dd = d[d.seedset == "kmeas9_eval"]
    rows = [v for v in ["q97_sr", "q97_r3s", "q97_st", "q97_pm3", "laqr_r3s", "laqr_st", "laqr_st2", "laqr_pm3", "laqr_pm2"]
            if dd[dd.variant == v].fwdpp.notna().any()]
    vals = [dd[dd.variant == v].fwdpp.mean() for v in rows]
    y = range(len(rows))[::-1]
    for yi, v, x in zip(y, rows, vals, strict=True):
        col, _, filled, lab = STYLE[v]
        ax.barh(yi, x, height=0.55, color=col if filled else "white", edgecolor=col, linewidth=1.0)
    ax.set_yticks(list(y))
    ax.set_yticklabels([STYLE[v][3] if v != "q97_sr" else "QLFR-97-SR" for v in rows], fontsize=6.5, color=INK)
    ax.set_xlabel("Distinct forwarders per packet", fontsize=7.5, color=INK2)
    ax.set_title("(c) Forwarders, K = 9", fontsize=8, color=INK, loc="left")
    style_axes(ax)
    ax.grid(axis="y", visible=False)


def main():
    d = s.load(with_pm=True)
    fig, ax = plt.subplots(1, 3, figsize=(7.16, 2.5), gridspec_kw={"width_ratios": [1.15, 1.15, 0.9]})
    pts = [frontier(a, d, ss, title) for a, (ss, title) in zip(ax[:2], SETS, strict=True)]
    ax[0].set_ylabel("Delivery ratio", fontsize=7.5, color=INK2)
    ax[1].sharey(ax[0])
    ax[0].set_ylim(*YLIM)
    forwarders(ax[2], d)
    handles = [
        plt.Line2D([], [], marker="o", ls="", mec=INK2, mfc="white", label="1 retry"),
        plt.Line2D([], [], marker="s", ls="", mec=INK2, mfc="white", label="3 retries (3R)"),
        plt.Line2D([], [], marker="^", ls="", mec=INK2, mfc=INK2, label="gating (G2, G3)"),
        plt.Line2D([], [], marker="D", ls="", mec=INK2, mfc=INK2, label="memory (M2, M3)"),
        plt.Line2D([], [], marker="o", ls="", mec=BLUE, mfc=BLUE, label="LAQR"),
        plt.Line2D([], [], marker="o", ls="", mec=ORANGE, mfc=ORANGE, label="QLFR (Q97: target 0.97)"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=6, fontsize=6.5, frameon=False, bbox_to_anchor=(0.5, -0.02),
               handletextpad=0.3, columnspacing=1.2)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    for a in ax[:2]:  # freeze the limits (headroom on the right for labels), then label against the final layout
        lo, hi = a.get_xlim()
        a.set_xlim(lo, hi + 0.08 * (hi - lo))
    fig.canvas.draw()
    for a, p in zip(ax[:2], pts, strict=True):
        place_labels(a, p)
    fig.savefig(OUT)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
