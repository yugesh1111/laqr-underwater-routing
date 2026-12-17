"""Build a self-contained replay page from laqr-sim traces (--trace=...): the same GUI as live.py, in playback mode.

The page opens by double-click (no server, no ns-3 needed) and plays the recorded run with the legend, live delivery
ratio, per-round trend, charts, event log and, when ns-3's printout (<trace>.out) sits next to the trace, the check of
every number against it.

Usage:
    python3 ns3_port/gui/build_viewer.py TRACE.csv [TRACE.csv ...] -o OUT.html [--title "..."]
    python3 ns3_port/gui/build_viewer.py            # the 100-500 node demo runs in traces/sizes -> viewers/
File names like n300_qlfr.csv or qlfr.csv give the protocol (qlfr, laqr_e, laqr_e_n).
"""

import argparse
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE / "live.html"
MATCH_WIN = 0.3  # s: a reception belongs to a transmission when it comes this soon after it (live.html uses the same)


def key_of(path):
    stem = Path(path).stem
    return stem.split("_", 1)[1] if re.match(r"n\d+_", stem) else stem


def compact(text):
    """Keep every record the page uses. Receptions (R) are kept only for listed candidates, the only ones it draws or
    counts; everything else is passed through unchanged, so all numbers stay exactly those of the full trace."""
    out, last_tx = [], {}
    for line in text.splitlines():
        if not line:
            continue
        if line[0] == "#":
            if line.startswith("# laqr-sim trace:"):
                out.append(line)
            continue
        f = line.split(",")
        k = f[0]
        if k == "L":
            last_tx[f"{f[2]}|{f[3]}|{f[4]}"] = (float(f[1]), set(f[5].split(";")) if f[5] else set())
        elif k == "R":
            e = last_tx.get(f"{f[3]}|{f[4]}|{f[5]}")
            if not e or float(f[1]) - e[0] > MATCH_WIN or f[2] not in e[1]:
                continue
        elif k in ("N", "P"):
            f[-3:] = [f"{float(v):.2f}" for v in f[-3:]]  # positions to the centimetre (drawing only)
            line = ",".join(f)
        out.append(line)
    return "\n".join(out) + "\n"


def rounds_of(text, out):
    m = re.search(r"pdr=([^\s]+)", out or "")
    if m:
        return len(m.group(1).split(";"))
    ends = [float(ln.split(",")[1]) for ln in text.splitlines() if ln.startswith("E,")]
    rs = re.search(r"roundS=([\d.]+)", text[:600])
    return round(max(ends) / float(rs.group(1) if rs else 20)) if ends else 1


def build(traces, out_path, title, info="", params=None):
    runs, rounds = [], None
    for t in traces:
        t = Path(t)
        text = t.read_text()
        o = t.with_suffix(".out")
        out = o.read_text() if o.exists() else ""
        rounds = rounds or rounds_of(text, out)
        runs.append({"key": key_of(t), "csv": compact(text), "out": out})
    boot = {"mode": "replay", "title": title, "info": info, "rounds": rounds, "runs": runs, "params": params or {}}
    page = TEMPLATE.read_text()
    a, b = page.index("/*__BOOT__*/"), page.index("/*__END__*/")
    page = page[:a] + "/*__BOOT__*/" + json.dumps(boot, separators=(",", ":")).replace("</", "<\\/") + page[b:]
    Path(out_path).write_text(page)
    print("wrote", out_path, f"({Path(out_path).stat().st_size / 1e6:.1f} MB)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("traces", nargs="*")
    ap.add_argument("-o", "--out")
    ap.add_argument("--title", default="")
    a = ap.parse_args()
    if a.traces:
        build(a.traces, a.out or str(HERE / "viewer.html"), a.title or ", ".join(Path(t).stem for t in a.traces))
        return
    sizes = HERE / "traces" / "sizes"
    info = ("Recorded with ns3_port/gui/run_demo_sizes.sh: ns-3.44 UAN module, ALOHA MAC, 10 sources, Rician K = 9 "
            "fading, nodes drifting at 3 m/s, seed 0, 50 rounds of 20 s.")
    (HERE / "viewers").mkdir(exist_ok=True)
    for n in (100, 200, 300, 400, 500):
        tr = [sizes / f"n{n}_{k}.csv" for k in ("qlfr", "laqr_e_n", "laqr_pm2_n")]
        tr = [p for p in tr if p.exists()]
        if len(tr) >= 2 and tr[0].name.endswith("_qlfr.csv"):
            build(tr, HERE / "viewers" / f"viewer_{n}_nodes.html",
                  f"{n} sensor nodes, 50 rounds: QLFR (base paper) vs LAQR-E + delivery notices and LAQR-E full (ours)", info,
                  {"speed": 3, "mac": "aloha"})   # the settings of run_demo_sizes.sh


if __name__ == "__main__":
    main()
