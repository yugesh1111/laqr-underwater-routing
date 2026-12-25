"""The base paper's own tests, rerun in ns-3 with its own settings.

Base paper: Zhou, Cao, Xiang, "Anypath Routing Protocol Design via Q-Learning for Underwater Sensor Networks" (QLFR),
IEEE Internet of Things Journal 8(10), 2021, Sec. VIII and Table II. Its tests:
  Figs. 6-8    delay, lifetime and delivery against the number of nodes (100 to 500), k = 0.05 s, v = 3 m/s
  Figs. 10-12  delay, delivery and energy for k = 0.01, 0.05 and 0.1 s, v = 3 m/s
  Figs. 13-15  delivery, delay and energy for v = 1, 3 and 5 m/s, k = 0.05 s
  Fig. 9       QLFR against QELAR at v = 1 m/s, 200-300 nodes (QELAR is not in our ns-3 program, so this figure is not rerun;
               its node counts and speed are inside Figs. 13-15)
Protocols: QLFR as published, LAQR-E v4 (ours) and DBR, the one baseline of Figs. 6-8 that our ns-3 program has.

Every setting of a run is a column of the output, with the wall-clock time of the run and the throughput.
Usage: python3 ns3_port/paper_tests.py --ns3 NS3_DIR --out ns3_port/results/ns3_paper_tests.csv [--jobs 6] [--bin BINARY]
       [--pdrTh 0.95] [--only "QLFR (base paper)"] [--seeds 380-389] [--extra "--rateBps=2000000 --bwHz=2000000 --txPowerDb=143"] [--kv 0.05,3]
--extra is added to every run (the last value of an option wins). The example makes each packet 100 times shorter on air with the
same signal-to-noise ratio (a 100 times wider band and 20 dB more power), so collisions become rare, as in the paper's model.
QLFR's PDR threshold P_th: the paper sets 0.95 (Sec. IV-D, "we set it as 0.95"). ns3_paper_tests.csv was run with 0.90,
taken by mistake from our earlier reproduction, which had marked it as not given; --pdrTh 0.95 reruns QLFR with the paper's value.
A run already in the output file is not run again, so a stopped run can be resumed.
"""

import argparse
import csv
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import batch  # noqa: E402  (protocol options and the battery check are shared with the other tests)

SEEDS = range(370, 380)  # never used before (21 Dec 2026)
NODES = range(100, 501, 50)  # the paper's x-axis: 100, 150, ..., 500

# The setting of every run. "paper" = given in the base paper (Table II or Sec. VIII-A); "ours" = not given there.
FIXED = {
    "area_m": (500, "paper"),  # 500 m x 500 m x 500 m
    "sources": (5, "paper"),  # at the bottom
    "sinks": (5, "paper"),  # on the surface, stationary
    "range_m": (150, "paper"),  # maximal range R
    "sound_mps": (1500, "paper"),  # ns-3's UAN channel uses 1500 m/s
    "fading": ("Rayleigh", "paper"),  # small-scale fading of the paper's channel model
    "psi_t_W": (2, "paper"),
    "psi_r_W": (0.5, "paper"),
    "gamma": (0.8, "paper"),
    "mobility": ("random walk", "paper"),
    "alpha": (0.5, "ours"),
    "e_ini_J": (1000, "ours"),
    "pdr_threshold": (0.90, "ours"),  # QLFR's P_th in ns3_paper_tests.csv; the paper's value is 0.95 (see --pdrTh)
    "list_start": (3, "ours"),
    "list_max": (8, "ours"),
    "packet_bytes": (63, "ours"),
    "hello_bytes": (30, "ours"),
    "rate_bps": (20000, "ours"),
    "carrier_Hz": (40000, "ours"),
    "bandwidth_Hz": (20000, "ours"),
    "source_level_dB": (123, "ours"),  # with Rayleigh fading: 98.5% of packets arrive at 50 m, 96% at 100 m, 90% at 150 m
    "mac": ("ALOHA", "ours"),
    "rounds": (50, "ours"),  # one packet per source per round
    "round_s": (20, "ours"),
    "send_spread_s": (3.5, "ours"),  # sources send at a random time within 3.5 s of the round's data phase
}
# gamma, alpha, list_start, packet_bytes and hello_bytes are the program's built-in values (laqr-sim.cc, struct Params)
ARGS = ("--area=500 --sources=5 --nSinks=5 --rangeCut=150 --fadingK=0 --psiT=2 --psiR=0.5 --eIni=1000 "
        "--listMax=8 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=123 --rounds=50 --roundS=20 "
        "--dataJitter=3.5 --cutHolds=0 --retxJitter=1 --sharedWorld=1 --strictRetx=1 --SchedulerType=ns3::PriorityQueueScheduler")
PROTOCOLS = {
    "QLFR (base paper)": batch.VARIANTS["qlfr"],
    "LAQR-E v4 (ours)": batch.VARIANTS["laqr_v4"],
    "DBR": "--protocol=dbr",
}
MORE = {  # run only when named with --only
    "LAQR-E v5 (ours)": batch.VARIANTS["laqr_v5"],
    "QLFR + our recovery parts": batch.VARIANTS["qlfr_v5"],
    "LAQR-E v6 (ours)": batch.VARIANTS["laqr_v6"],
    "QLFR + recovery parts of v6": batch.VARIANTS["qlfr_v6"],
    "LAQR-E v6 without Q-learning": batch.VARIANTS["v6_fixed_rule"],  # depth and beacon links only
}


def cases(protocols=PROTOCOLS):
    """(figures, protocol, nodes, k, speed): every run of the paper's tests once; runs shared by two figures are run once."""
    out = {}
    for n in NODES:
        for p in protocols:
            out[(p, n, 0.05, 3)] = "6-8, 10-15"
        for p in (p for p in protocols if p != "DBR"):
            for k in (0.01, 0.1):
                out[(p, n, k, 3)] = "10-12"
            for v in (1, 5):
                out[(p, n, 0.05, v)] = "13-15"
    out = {key: ("6-8" if key[0] == "DBR" else f) for key, f in out.items()}
    return [(f, *key) for key, f in out.items()]


COLS = (["figures", "protocol", "nodes", "k_s", "speed_mps", "seed"] + list(FIXED)
        + ["pdr", "delivered", "generated", "throughput_bps", "throughput_pkt_per_min", "delay_s", "delay_p90_s", "energy_J",
           "lifetime_s", "tx_per_packet", "sim_time_s", "wall_s", "command"])


MODEM = {"rate_bps": "rateBps", "carrier_Hz": "fcHz", "bandwidth_Hz": "bwHz", "source_level_dB": "txPowerDb",
         "list_max": "listMax", "gamma": "qGamma"}


def modem(args):
    """These columns as the run really used them: the last value of each option in its command wins."""
    used = {col: re.findall(rf"--{opt}=([\d.]+)", args) for col, opt in MODEM.items()}
    return {col: type(FIXED[col][0])(float(v[-1])) for col, v in used.items() if v}


def run(binary, env, figures, protocol, nodes, k, speed, seed, pdr_th=None, extra=""):
    args = f"{ARGS} --nodes={nodes} --k={k} --speed={speed} --seed={seed} {(PROTOCOLS | MORE)[protocol]}"
    if extra:
        args += " " + extra
    if pdr_th is not None and protocol == "QLFR (base paper)":
        args += f" --pdrTh={pdr_th}"
    t0 = time.monotonic()
    row, err = batch.simulate(binary, env, args.split())
    wall = time.monotonic() - t0
    if row is None:
        return None, err
    gen = float(row["gen"])
    pdr = float(row["pdr"])
    sim = FIXED["rounds"][0] * FIXED["round_s"][0]
    out = {"figures": figures, "protocol": protocol, "nodes": nodes, "k_s": k, "speed_mps": speed, "seed": seed}
    out.update({key: v for key, (v, _) in FIXED.items()})
    if pdr_th is not None:
        out["pdr_threshold"] = pdr_th
    out.update(modem(args))
    out.update({
        "pdr": pdr, "delivered": round(pdr * gen), "generated": int(gen),
        "throughput_bps": round(pdr * gen * FIXED["packet_bytes"][0] * 8 / sim, 2),
        "throughput_pkt_per_min": round(pdr * gen / sim * 60, 3),
        "delay_s": row["delay"], "delay_p90_s": row["delayP90"], "energy_J": row["energy_used"], "lifetime_s": row["lifetime"],
        "tx_per_packet": row["tx_per_pkt"], "sim_time_s": sim, "wall_s": round(wall, 1),
        "command": "laqr-sim " + re.sub(r"\s+", " ", args),
    })
    return out, None


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--ns3", required=True)
    a.add_argument("--bin")
    a.add_argument("--out", required=True)
    a.add_argument("--jobs", type=int, default=6)
    a.add_argument("--pdrTh", type=float, help="QLFR's PDR threshold P_th (the paper: 0.95; default: the program's 0.90)")
    a.add_argument("--only", action="append", help="run only this protocol (repeatable)")
    a.add_argument("--extra", default="", help="options added to every run")
    a.add_argument("--kv", action="append", help="run only this k,v pair, e.g. 0.05,3 (repeatable)")
    a.add_argument("--seeds", help="first-last, instead of 370-379")
    a.add_argument("--nodes", help="only these node counts, e.g. 100,150")
    o = a.parse_args()
    seeds = range(int(o.seeds.split("-")[0]), int(o.seeds.split("-")[1]) + 1) if o.seeds else SEEDS
    protocols = [p for p in (PROTOCOLS | MORE) if p in (o.only or PROTOCOLS)]
    binary = o.bin or f"{o.ns3}/build/scratch/laqr-sim/ns3.44-laqr-sim"
    env = {**os.environ, "LD_LIBRARY_PATH": f"{o.ns3}/build/lib", "DYLD_LIBRARY_PATH": f"{o.ns3}/build/lib"}
    out = Path(o.out)
    have = set()
    if out.exists() and out.stat().st_size:
        with out.open() as f:
            have = {(r["protocol"], r["nodes"], r["k_s"], r["speed_mps"], r["seed"]) for r in csv.DictReader(f)}
    todo = [(c, s) for s in seeds for c in cases(protocols) if tuple(map(str, (c[1], c[2], c[3], c[4], s))) not in have
            and (not o.kv or any(float(c[3]) == float(x.split(",")[0]) and float(c[4]) == float(x.split(",")[1]) for x in o.kv))]
    todo = [t for t in todo if not o.nodes or str(t[0][2]) in o.nodes.split(",")]
    print(f"{out.name}: {len(have)} runs kept, {len(todo)} to do, {o.jobs} at a time", flush=True)
    new = not have
    done = failed = 0
    t0 = time.monotonic()
    with out.open("a", newline="") as f, ThreadPoolExecutor(o.jobs) as ex:
        w = csv.DictWriter(f, COLS)
        if new:
            w.writeheader()
        futs = {ex.submit(run, binary, env, *c, s, o.pdrTh, o.extra): (c, s) for c, s in todo}
        for fu in as_completed(futs):
            row, err = fu.result()
            c, s = futs[fu]
            if row is None:
                failed += 1
                print(f"FAILED {c} seed {s}: {err}", flush=True)
                continue
            w.writerow(row)
            f.flush()
            done += 1
            el = time.monotonic() - t0
            print(f"[{done}/{len(todo)}] {row['protocol']}, {row['nodes']} nodes, k = {row['k_s']} s, v = {row['speed_mps']} m/s, "
                  f"seed {s}: delivered {row['delivered']}/{row['generated']} ({100 * row['pdr']:.1f}%), delay {float(row['delay_s']):.2f} s, "
                  f"{row['throughput_bps']} bit/s; {row['wall_s']} s of computer time; "
                  f"elapsed {el / 60:.1f} min, about {el / done * (len(todo) - done) / 60:.0f} min left", flush=True)
    print(f"{out.name}: finished, {failed} failed", flush=True)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
