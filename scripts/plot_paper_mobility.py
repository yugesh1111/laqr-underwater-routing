"""Draws which nodes move, and how, in one laqr-sim run with the base paper's movement model (QLFR, Sec. VIII: every sensor
node in a random walk at speed v; sinks fixed on the surface), from ns-3's own position trace.

Usage: plot_paper_mobility.py TRACE OUT.png ["TITLE"]
TRACE is written by laqr-sim --trace=FILE. Its lines "N,id,role,x,y,z" give the start and "P,t,id,x,y,z" each new position.
Prints the numbers shown in the figure and writes them to OUT.json (read by the Review 1 deck builder).
"""
import collections
import json
import math
import random
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402


def read(path):
    role, steps, head = {}, collections.defaultdict(list), ""
    for line in open(path):
        if line.startswith("# laqr-sim"):
            head = line.strip()
        f = line.strip().split(",")
        if f[0] == "N":
            role[int(f[1])] = f[2]
            steps[int(f[1])].append((0.0, tuple(map(float, f[3:6]))))
        elif f[0] == "P":
            steps[int(f[2])].append((float(f[1]), tuple(map(float, f[3:6]))))
    return role, steps, head


def main():
    trace, out = sys.argv[1], sys.argv[2]
    title = sys.argv[3] if len(sys.argv) > 3 else ""
    role, steps, head = read(trace)
    kinds = {k: [i for i in role if role[i] == k] for k in ("sink", "source", "sensor")}
    speed, moved, far = {}, {}, {}
    for i, s in steps.items():
        v = [math.dist(a[1], b[1]) / (b[0] - a[0]) for a, b in zip(s, s[1:]) if b[0] > a[0]]
        speed[i] = max(v) if v else 0.0
        moved[i] = len(s) > 1 and any(math.dist(s[0][1], p) > 0.5 for _, p in s)
        far[i] = math.dist(s[0][1], s[-1][1])
    end = max(t for s in steps.values() for t, _ in s)
    info = {
        "sinks": len(kinds["sink"]), "sinks_moved": sum(moved[i] for i in kinds["sink"]),
        "sources": len(kinds["source"]), "sources_moved": sum(moved[i] for i in kinds["source"]),
        "relays": len(kinds["sensor"]), "relays_moved": sum(moved[i] for i in kinds["sensor"]),
        "source_depth_change_m": max(abs(p[2] - steps[i][0][1][2]) for i in kinds["source"] for _, p in steps[i]),
        "speed_max_mps": max(speed[i] for i in kinds["sensor"] + kinds["source"]),
        "speed_median_mps": sorted(speed[i] for i in kinds["sensor"])[len(kinds["sensor"]) // 2],
        "updates_per_node": sorted(len(steps[i]) - 1 for i in kinds["sensor"])[len(kinds["sensor"]) // 2],
        "end_s": end, "trace_header": head,
    }
    print(json.dumps(info, indent=1))
    json.dump(info, open(out.rsplit(".", 1)[0] + ".json", "w"), indent=1)

    random.seed(1)
    show = random.sample(kinds["sensor"], 8)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 4.4))
    for ax, (u, w, lab) in ((a1, (0, 2, "x (m)")), (a2, (0, 1, "x (m)"))):
        for i in kinds["sensor"]:
            p = steps[i][0][1]
            ax.plot(p[u], p[w], ".", color="#bbbbbb", ms=2.5, zorder=1)
        for i in show:
            xs = [p[u] for _, p in steps[i]]
            ys = [p[w] for _, p in steps[i]]
            ax.plot(xs, ys, "-", color="#2a9d8f", lw=0.9, zorder=2)
            ax.plot(xs[0], ys[0], "o", color="#2a9d8f", ms=4, zorder=3)
        for i in kinds["source"]:
            xs = [p[u] for _, p in steps[i]]
            ys = [p[w] for _, p in steps[i]]
            ax.plot(xs, ys, "-", color="#c0392b", lw=0.9, zorder=2)
            ax.plot(xs[0], ys[0], "^", color="#c0392b", ms=6, zorder=3)
        for i in kinds["sink"]:
            p = steps[i][0][1]
            ax.plot(p[u], p[w], "s", color="#1f4e9a", ms=8, zorder=4)
        ax.set_xlabel(lab)
        ax.set_xlim(-10, 510)
        ax.grid(alpha=0.3)
    a1.set_ylim(510, -25)
    a1.set_ylabel("depth (m)")
    a1.set_title("Side view", fontsize=11)
    a2.set_ylim(-10, 510)
    a2.set_ylabel("y (m)")
    a2.set_title("Top view", fontsize=11)
    h = [plt.Line2D([], [], marker="s", ls="", color="#1f4e9a", ms=8,
                    label=f"{info['sinks']} sinks: fixed on the surface"),
         plt.Line2D([], [], marker="^", ls="-", color="#c0392b", ms=6,
                    label=f"{info['sources']} sources: random walk at floor depth"),
         plt.Line2D([], [], marker="o", ls="-", color="#2a9d8f", ms=4,
                    label=f"8 of the {info['relays']} relays: random walk in 3-D"),
         plt.Line2D([], [], marker=".", ls="", color="#bbbbbb", ms=6, label="all relays at the start")]
    fig.legend(handles=h, loc="lower center", ncol=2, fontsize=9, frameon=False)
    if title:
        fig.suptitle(title, fontsize=11)
    fig.tight_layout(rect=(0, 0.12, 1, 0.95 if title else 1))
    fig.savefig(out, dpi=170)
    print("wrote", out)


if __name__ == "__main__":
    main()
