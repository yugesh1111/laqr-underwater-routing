#!/usr/bin/env python3
"""Rerun a sample of the reported results made on a Mac and require exactly the same numbers from the given program.

Usage: python3 scripts/check_reported_results.py NS3_DIR [PROGRAM]
regression_test.sh compares with results made on Linux; on a Mac its 13 cases always differ, because the C++ library draws random numbers
differently (docs/16). This script compares with result files that were made on a Mac instead. A few minutes with 2 runs at a time.
"""
import csv
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
R = ROOT / "ns3_port/results"
ns3 = sys.argv[1]
program = ["--bin", sys.argv[2]] if len(sys.argv) > 2 else []
BATCH = [("v4_main", "ns3_eval_v4.csv", "laqr_v4,laqr_v3,qlfr,lqt2or_r", "350", "100"), ("v4_buoys", "ns3_v4_buoys.csv", "laqr_v4,qlfr", "360", "300"),
         ("real", "ns3_v4_real.csv", "laqr_v4,qlfr", "340", "100"), ("v4_short", "ns3_v4_shortlist.csv", "laqr_v4", "350", "100")]
PAPER = [("ns3_paper_tests.csv", "370", "100,300", [])]
NOT_COMPARED = {"extra", "figures", "wall_s", "sim_s", "computer_s"}


def compare(old, new, keys):
    a = {tuple(r[k] for k in keys): r for r in csv.DictReader(old.open())}
    same, differ, absent = 0, [], 0
    for r in csv.DictReader(new.open()):
        w = a.get(tuple(r[k] for k in keys))
        if w is None:
            absent += 1
            continue
        d = [c for c in r if c in w and c not in NOT_COMPARED and r[c] != w[c]]
        same += not d
        if d:
            differ.append((tuple(r[k] for k in keys), d[:4], [w[c] for c in d[:4]], [r[c] for c in d[:4]]))
    print(f"{old.name}: {same} runs identical, {len(differ)} different, {absent} not in the file")
    for x in differ[:5]:
        print("  ", *x)
    return same, len(differ)


total = [0, 0]
with tempfile.TemporaryDirectory() as t:
    for s, f, v, seed, nodes in BATCH:
        out = Path(t) / f
        subprocess.run([sys.executable, ROOT / "ns3_port/batch.py", "--ns3", ns3, *program, "--set", s, "--variants", v, "--seeds", f"{seed}-{seed}", "--nodes", nodes,
                        "--out", out, "--jobs", "2"], check=True, stdout=subprocess.DEVNULL)
        x = compare(R / f, out, ["variant", "experiment", "scenario", "nodes", "sources", "speed", "jitter", "fadingK", "extra", "seed"])
        total = [total[0] + x[0], total[1] + x[1]]
    for f, seed, nodes, extra in PAPER:
        out = Path(t) / f
        subprocess.run([sys.executable, ROOT / "ns3_port/paper_tests.py", "--ns3", ns3, *program, "--seeds", f"{seed}-{seed}", "--nodes", nodes, "--kv", "0.05,3",
                        "--only", "QLFR (base paper)", "--only", "LAQR-E v4 (ours)", "--only", "DBR", "--out", out, "--jobs", "2", *extra], check=True, stdout=subprocess.DEVNULL)
        x = compare(R / f, out, ["protocol", "nodes", "k_s", "speed_mps", "seed"])
        total = [total[0] + x[0], total[1] + x[1]]
print(f"identical {total[0]}, different {total[1]}")
sys.exit(total[1] > 0 or total[0] == 0)
