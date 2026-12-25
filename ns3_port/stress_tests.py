#!/usr/bin/env python3
"""Hard cases in the base paper's setting (docs/42): where does LAQR-E v6 fail?

Usage: python3 ns3_port/stress_tests.py --ns3 NS3_DIR --bin BINARY --out CSV [--seeds 540-549] [--jobs 9] [--only-case NAME]
A run already in the output file is not run again.
"""
import argparse
import csv
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import batch  # noqa: E402
import paper_tests  # noqa: E402
import qlfr_retries  # noqa: E402

LOUD = "--noticeDb=135 --noticeFar=1"  # as in docs/41
PROTOCOLS = {
    "QLFR (base paper)": batch.VARIANTS["qlfr95"],
    "QLFR + 3 retries": qlfr_retries.ARGS,
    "DBR": "--protocol=dbr",
    "LAQR-E v6 (ours)": f"{batch.VARIANTS['laqr_v6']} {LOUD}",
}
CASES = {  # name: (node counts, options); the last value of an option wins
    "reference": ((100, 300, 500), ""),
    "20 sources": ((100, 300, 500), "--sources=20"),
    "50 sources": ((300,), "--sources=50"),
    "thin network": ((50, 75), ""),
    "10 m/s": ((100, 300), "--speed=10"),
    "1 buoy": ((100, 300), "--nSinks=1"),
    "failures": ((100, 300), "--killRound=25 --killFrac=0.4 --killSink=2"),
    "6 dB weaker": ((100, 300), "--txPowerDb=117"),
    "5 kbit/s": ((100, 300), "--rateBps=5000 --bwHz=5000 --txPowerDb=117"),
    "same moment": ((300,), "--dataJitter=0"),
    "empty centre": ((300,), "--holeR=150"),
    "k = 0.01 s, 5 m/s": ((100,), "--k=0.01 --speed=5"),
    "all at once": ((100,), "--sources=20 --nSinks=1 --speed=5"),
}
DEADLINES = (1, 2, 5)
COLS = ["case", "nodes", "protocol", "seed", "gen", "pdr", *(f"pdr_{d}s" for d in DEADLINES), "delay", "energy_used", "lifetime", "tx_per_pkt", "command"]


def run(o, env, case, nodes, name, seed):
    batch.wait_for_power()
    args = f"{paper_tests.ARGS} --k=0.05 --speed=3 --nodes={nodes} --seed={seed} {PROTOCOLS[name]} {CASES[case][1]}"
    if "--txPowerDb=117" in CASES[case][1] and "--noticeDb" in args:
        args += " --noticeDb=129"  # the buoys stay 12 dB louder than the sensors
    p = subprocess.run([o.bin, *args.split(), "--perPacket=1"], capture_output=True, text=True, env=env)
    first = p.stdout.split("\n", 1)[0].split(",")
    if p.returncode != 0 or len(first) != len(batch.OUTCOLS):
        return None, f"exit {p.returncode}: {p.stderr[-200:]}"
    row = dict(zip(batch.OUTCOLS, first))
    gen = int(re.search(r"(?:^|\s)gen=(\d+)", p.stderr).group(1))
    late = [float(x.split(":")[-1]) for x in re.search(r"pkts=(\S*)", p.stderr).group(1).split(";") if x]
    if len(late) != round(float(row["pdr"]) * gen):
        return None, f"{len(late)} packet delays for {float(row['pdr']) * gen:.1f} delivered packets"
    out = {"case": case, "nodes": nodes, "protocol": name, "seed": seed, "gen": gen, "command": "laqr-sim " + re.sub(r"\s+", " ", args)}
    out.update({k: row[k] for k in ("pdr", "delay", "energy_used", "lifetime", "tx_per_pkt")})
    out.update({f"pdr_{d}s": round(sum(x <= d for x in late) / gen, 6) for d in DEADLINES})
    return out, None


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--ns3", required=True)
    a.add_argument("--bin", required=True)
    a.add_argument("--out", required=True)
    a.add_argument("--seeds", default="540-549")
    a.add_argument("--jobs", type=int, default=6)
    a.add_argument("--only-case", action="append")
    o = a.parse_args()
    env = {**os.environ, "DYLD_LIBRARY_PATH": f"{o.ns3}/build/lib", "LD_LIBRARY_PATH": f"{o.ns3}/build/lib"}
    lo, hi = map(int, o.seeds.split("-"))
    out = Path(o.out)
    have = set()
    if out.exists() and out.stat().st_size:
        with out.open() as f:
            have = {(r["case"], r["nodes"], r["protocol"], r["seed"]) for r in csv.DictReader(f)}
    todo = [(c, n, p, s) for s in range(lo, hi + 1) for c in CASES for n in CASES[c][0] for p in PROTOCOLS
            if (c, str(n), p, str(s)) not in have and c in (o.only_case or CASES)]
    print(f"{out.name}: {len(have)} runs kept, {len(todo)} to do, {o.jobs} at a time", flush=True)
    failed = 0
    with out.open("a", newline="") as f, ThreadPoolExecutor(o.jobs) as ex:
        w = csv.DictWriter(f, COLS)
        if not have:
            w.writeheader()
        futs = {ex.submit(run, o, env, *t): t for t in todo}
        for i, fu in enumerate(as_completed(futs), 1):
            row, err = fu.result()
            if row is None:
                failed += 1
                print(f"FAILED {futs[fu]}: {err}", flush=True)
                continue
            w.writerow(row)
            f.flush()
            if i % 40 == 0:
                print(f"[{i}/{len(todo)}]", flush=True)
    print(f"{out.name}: finished, {failed} failed", flush=True)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
