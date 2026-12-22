"""Draws how each type of node moved in one laqr-sim run with --deploy=1 (docs/36), from ns-3's own position trace.

Usage: plot_node_types.py TRACE OUT.png ["TITLE"]
TRACE is written by laqr-sim --trace=FILE. Its lines "N,id,role,x,y,z" give the start and "P,t,id,x,y,z" each new position
(a node is logged again only after it has moved 0.5 m). Speeds are measured between logged positions.
Prints the numbers shown in the figure and writes them to OUT.json (read by the Review 1 deck builder).
"""
import collections
import json
import math
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402


def read(path):
    role, steps = {}, collections.defaultdict(list)
    for line in open(path):
        f = line.strip().split(",")
        if f[0] == "N":
            role[int(f[1])] = f[2]
            steps[int(f[1])].append((0.0, tuple(map(float, f[3:6]))))
        elif f[0] == "P":
            steps[int(f[2])].append((float(f[1]), tuple(map(float, f[3:6]))))
    return role, steps


def main():
    path, out = sys.argv[1:3]
    title = sys.argv[3] if len(sys.argv) > 3 else ""
    role, steps = read(path)
    speed = {i: max([math.dist(b, a) / (t2 - t1) for (t1, a), (t2, b) in zip(s, s[1:])] or [0.0]) for i, s in steps.items()}
    length = {i: sum(math.dist(b, a) for (_, a), (_, b) in zip(s, s[1:])) for i, s in steps.items()}
    vehicles = [i for i in sorted(role) if role[i] == "source" and len(steps[i]) > 1]
    floor = [i for i in sorted(role) if role[i] == "source" and len(steps[i]) == 1]
    buoys = [i for i in sorted(role) if role[i] == "sink"]
    relays = [i for i in sorted(role) if role[i] == "sensor"]
    assert all(len(steps[i]) == 1 for i in buoys), "a buoy moved"
    moved = [i for i in relays if len(steps[i]) > 1]
    far = sorted(max(math.dist(q, steps[i][0][1]) for _, q in steps[i]) for i in relays)
    end = max(t for s in steps.values() for t, _ in s)

    print(f"buoys {len(buoys)}, all fixed; floor sensors {len(floor)}, all fixed")
    print(f"relays {len(relays)}: {len(moved)} moved more than 0.5 m; distance from start median {far[len(far) // 2]:.1f} m, "
          f"largest {far[-1]:.1f} m; fastest {max(speed[i] for i in relays):.3f} m/s")
    for k, i in enumerate(vehicles, 1):
        print(f"vehicle {k} (node {i}): fastest {speed[i]:.2f} m/s, path {length[i]:.0f} m in {end:.0f} s")
    json.dump({"buoys": len(buoys), "floor": len(floor), "relays": len(relays), "relays_moved": len(moved),
               "relay_far_median_m": far[len(far) // 2], "relay_far_max_m": far[-1],
               "relay_speed_max_mps": max(speed[i] for i in relays), "vehicles": len(vehicles),
               "vehicle_speed_mps": [speed[i] for i in vehicles], "vehicle_path_m": [length[i] for i in vehicles],
               "end_s": end}, open(out[:-4] + ".json", "w"), indent=1)

    plt.rcParams.update({"font.size": 13})
    fig, (a, b) = plt.subplots(1, 2, figsize=(13, 5.9), gridspec_kw={"width_ratios": [1, 1.15]})
    cols = ["#d62728", "#2ca02c", "#9467bd"]
    for ax, (u, v) in ((a, (0, 1)), (b, (0, 2))):
        for i in relays:
            xs, ys = [p[u] for _, p in steps[i]], [p[v] for _, p in steps[i]]
            ax.plot(xs, ys, color="#9aa3ad", lw=0.8, zorder=1)
            ax.plot(xs[:1], ys[:1], "o", color="#9aa3ad", ms=2.5, zorder=1)
        for k, i in enumerate(vehicles):
            xs, ys = [p[u] for _, p in steps[i]], [p[v] for _, p in steps[i]]
            ax.plot(xs, ys, color=cols[k], lw=1.6, zorder=3,
                    label=f"AUV {k + 1}: {speed[i]:.2f} m/s, {length[i] / 1000:.2f} km" if ax is a else None)
            ax.plot(xs[0], ys[0], "o", color=cols[k], ms=8, mec="black", zorder=4)
            ax.plot(xs[-1], ys[-1], "X", color=cols[k], ms=10, mec="black", zorder=4)
        ax.plot([steps[i][0][1][u] for i in floor], [steps[i][0][1][v] for i in floor], "^", color="#b8860b", ms=11,
                mec="black", zorder=5, label="floor sensor (source): fixed" if ax is a else None)
        ax.plot([steps[i][0][1][u] for i in buoys], [steps[i][0][1][v] for i in buoys], "s", color="#1f77b4", ms=10,
                mec="black", zorder=5, label="buoy (sink): fixed" if ax is a else None)
    a.plot([], [], color="#9aa3ad", lw=1, marker="o", ms=3,
           label=f"relay on a cable: swings, median {far[len(far) // 2]:.0f} m, at most {far[-1]:.0f} m")
    a.plot([], [], "o", color="white", mec="black", ms=8, label="AUV at the start")
    a.plot([], [], "X", color="white", mec="black", ms=10, label="AUV at the end")
    a.set(xlim=(0, 500), ylim=(0, 500), xlabel="x (m)", ylabel="y (m)", title="Seen from above")
    a.set_aspect("equal")
    b.set(xlim=(0, 500), ylim=(505, -5), xlabel="x (m)", ylabel="depth (m)", title="Seen from the side")
    fig.legend(loc="lower center", ncol=3, frameon=False, fontsize=11.5)
    if title:
        fig.suptitle(title, fontsize=14)
    fig.tight_layout(rect=(0, 0.17, 1, 0.95 if title else 1))
    fig.savefig(out, dpi=170)


if __name__ == "__main__":
    main()
