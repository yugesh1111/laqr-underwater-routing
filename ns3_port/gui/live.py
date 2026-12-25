"""ns-3 underwater routing GUI: start ns-3 from the browser and watch it run.

Opens a page (live.html) where you choose the number of nodes, the protocols and the run length, press Start, and
watch ns-3 simulate them side by side: every transmission, reception by a listed candidate, delivery and delivery
notice, plus live delivery ratio, delay and energy, all computed from ns-3's own event log (laqr-sim --trace).
When a run ends, the page checks its numbers against what ns-3 prints.

Two ways to run ns-3:
  realtime  ns-3's RealtimeSimulatorImpl: one simulated second takes one second on the clock (watch it live)
  fast      ns-3 runs as fast as it can (a few seconds); the page then plays the run back at any speed

Usage:
    python3 ns3_port/gui/live.py [--ns3 /path/to/ns-3] [--port 8765] [--no-browser]
    python3 ns3_port/gui/live.py --start --nodes 300 --rounds 5 --protocols qlfr laqr_v6 --pacing realtime
Then use the page that opens (http://localhost:8765). Ctrl+C (or closing the terminal window) stops ns-3 too.
"""

import argparse
import atexit
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import parse_qs, urlparse

HERE = Path(__file__).resolve().parent
PAGE = HERE / "live.html"
RECORDED = HERE / "traces" / "sizes"  # 50-round runs from run_demo_sizes.sh (n<N>_qlfr.csv, n<N>_laqr_e_n.csv)

# exactly the settings of the evaluation (ns3_port/run_eval_st.sh, SET=notice; run_demo_sizes.sh)
COMMON = [
    "--rateBps=20000",
    "--fcHz=40000",
    "--bwHz=20000",
    "--txPowerDb=114",
    "--k=0.15",
    "--roundS=20",
    "--cutHolds=0",
    "--retxJitter=1",
    "--dataJitter=3.5",
    "--sharedWorld=1",  # every protocol gets the same node drift and packet times, so only the routing differs
]
LAQR_E = [
    "--protocol=laqr",
    "--ackMode=3",
    "--ackWait=0.5",
    "--ageModel=1",
    "--helloEvery=2",
    "--freshRounds=2",
    "--rho=0.95",
    "--retx=1",
]
PROTOCOLS = {
    "qlfr": ["--protocol=qlfr", "--pdrTh=0.95"],  # the paper's P_th (Sec. IV-D)
    "laqr_e": LAQR_E,
    "laqr_e_n": [*LAQR_E, "--notice=1", "--noticeDb=126", "--noticeCensor=1"],
    # strongest held-out configuration (docs/25, docs/34): + progress memory, a second retry, retry suppression
    "laqr_pm2_n": [*LAQR_E[:-1], "--retx=2", "--retxSuppress=1", "--progressMemory=1",
                   "--notice=1", "--noticeDb=126", "--noticeCensor=1"],
    # LAQR-E v6 (frozen 24 Dec 2026, the reported version), as ns3_port/batch.py (laqr_v6)
    "laqr_v6": ["--protocol=laqr", "--rho=1.01", "--qTime=1", "--qNow=1", "--qGamma=1", "--retxSuppress=1", "--progressMemory=1",
                "--helloEvery=2", "--freshRounds=2", "--notice=1", "--noticeDb=126", "--noticeCensor=1", "--retx=3",
                "--noticeLast=3", "--sinkRetry=1", "--openRetry=2", "--openEmpty=1", "--thin=10", "--goneIds=2", "--listMax=6",
                "--answer=1", "--sinkAgain=0.5", "--ackWait=0.5", "--stepRetx=1"],
    # LAQR-E v4 (frozen 20 Dec 2026, reported before v6), as ns3_port/batch.py (laqr_v4): up to 3 retries, notices repeating the last 3,
    # one Q-learning rule (time to a buoy), links learned from overheard forwards
    "laqr_v4": ["--protocol=laqr", "--ackMode=3", "--ageModel=1", "--ackWait=0.5", "--retxSuppress=1", "--progressMemory=1",
                "--helloEvery=2", "--freshRounds=2", "--notice=1", "--noticeDb=126", "--noticeCensor=1", "--rho=1.01",
                "--retx=3", "--noticeLast=3", "--sinkRetry=1", "--qTime=1", "--qNow=1", "--qGamma=0.8", "--qLink=1"],
    # the fair test (docs/34 section 6): QLFR with every add-on of LAQR-E full and no 0.90 delivery cap
    "qlfr_all_max": ["--protocol=qlfr", "--pdrTh=1.01", "--ackWait=0.5", "--helloEvery=2", "--freshRounds=2", "--retx=2",
                     "--retxSuppress=1", "--progressMemory=1", "--notice=1", "--noticeDb=126", "--noticeCensor=1"],
}
SWEEP_NODES = (100, 200, 300, 400, 500)
LIMITS = {"nodes": (10, 1000), "rounds": (1, 100), "sources": (1, 20), "speed": (0, 10), "seed": (0, 100000)}
CHUNK = 4 * 1024 * 1024  # bytes of trace handed to the page per request


class Run:
    """One press of Start: an ns-3 process per protocol, each writing its trace to a temporary folder."""

    counter = 0

    def __init__(self, binary, env, params):
        Run.counter += 1
        self.rid = Run.counter
        self.params = params
        self.dir = Path(tempfile.mkdtemp(prefix="laqr-gui-"))
        self.started = time.monotonic()
        self.ended = None  # seconds from start until every ns-3 process had exited
        self.items = []
        for key in params["protocols"]:
            trace, out = self.dir / f"{key}.csv", self.dir / f"{key}.out"
            trace.touch()
            cmd = [
                str(binary),
                *sim_args(key, params, params["nodes"], params["seed"]),
                f"--trace={trace}",
            ]
            if params["pacing"] == "realtime":
                cmd.append("--realtime=1")
            fh = open(out, "w")
            proc = subprocess.Popen(cmd, env=env, stdout=fh, stderr=subprocess.STDOUT, start_new_session=True)
            self.items.append({"key": key, "trace": trace, "out": out, "fh": fh, "proc": proc, "cmd": cmd})

    def public(self):
        return {"rid": self.rid, "params": self.params, "commands": [shlex.join(i["cmd"]) for i in self.items]}

    def stop(self):
        for i in self.items:
            if i["proc"].poll() is None:
                i["proc"].terminate()
        for i in self.items:
            try:
                i["proc"].wait(timeout=3)
            except subprocess.TimeoutExpired:
                i["proc"].kill()

    def cleanup(self):
        self.stop()
        for i in self.items:
            i["fh"].close()
        shutil.rmtree(self.dir, ignore_errors=True)


def sim_args(key, p, nodes, seed):
    return [*PROTOCOLS[key], *COMMON, f"--nodes={nodes}", f"--rounds={p['rounds']}", f"--sources={p['sources']}",
            f"--speed={p['speed']}", f"--fadingK={p['fadingK']}", f"--mac={p['mac']}", f"--seed={seed}"]


class Sweep:
    """Every chosen protocol at 100-500 nodes, same settings and seeds, as fast as the computer allows."""

    counter = 0

    def __init__(self, binary, env, params, seeds):
        Sweep.counter += 1
        self.sid, self.params, self.env, self.binary = Sweep.counter, params, env, binary
        self.jobs = [(n, s, k) for s in range(params["seed"], params["seed"] + seeds) for n in SWEEP_NODES
                     for k in params["protocols"]]
        self.rows, self.failed, self.cancelled, self.procs = [], 0, False, set()
        self.lock, self.started, self.took = threading.Lock(), time.monotonic(), None
        threading.Thread(target=self.work, daemon=True).start()

    def work(self):
        with ThreadPoolExecutor(max(2, (os.cpu_count() or 4) - 2)) as ex:
            list(ex.map(self.one, self.jobs))
        self.took = time.monotonic() - self.started

    def one(self, job):
        nodes, seed, key = job
        if self.cancelled:
            return
        proc = subprocess.Popen([str(self.binary), *sim_args(key, self.params, nodes, seed)], env=self.env,
                                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, start_new_session=True)
        with self.lock:
            self.procs.add(proc)
        f = proc.communicate()[0].split("\n")[0].split(",")
        with self.lock:
            self.procs.discard(proc)
            if proc.returncode == 0 and len(f) == 11:  # ns-3's own one-line result
                self.rows.append({"nodes": nodes, "seed": seed, "key": key, "ns3": f[0], "pdr": float(f[4]),
                                  "delay": float(f[5]), "energy": float(f[6])})
            elif not self.cancelled:
                self.failed += 1

    def cancel(self):
        self.cancelled = True
        with self.lock:
            for p in self.procs:
                p.terminate()

    def public(self):
        with self.lock:
            return {"sid": self.sid, "params": self.params, "total": len(self.jobs), "rows": list(self.rows),
                    "failed": self.failed, "cancelled": self.cancelled, "took": self.took}


REC_KEYS = ("qlfr", "laqr_e_n", "laqr_pm2_n")
NAMES = {"qlfr": "QLFR", "laqr_e": "LAQR-E", "laqr_e_n": "LAQR-E + notices", "laqr_pm2_n": "LAQR-E full", "laqr_v4": "LAQR-E v4",
         "laqr_v6": "LAQR-E v6",
         "qlfr_all_max": "QLFR + our add-ons"}


def recorded_runs():
    out = []
    if RECORDED.is_dir():
        for p in sorted(RECORDED.glob("n*_qlfr.csv"), key=lambda p: int(re.sub(r"\D", "", p.stem) or 0)):
            n = p.stem.split("_")[0]
            ours = [k for k in REC_KEYS[1:] if (RECORDED / f"{n}_{k}.csv").exists()]
            if ours:
                out.append({"id": n, "label": f"{n[1:]} nodes · 50 rounds · QLFR vs " + " and ".join(NAMES[k] for k in ours)})
    return out


def parse_params(body):
    try:
        p = {
            "nodes": int(body["nodes"]),
            "rounds": int(body["rounds"]),
            "sources": int(body.get("sources", 10)),
            "speed": float(body.get("speed", 3)),
            "fadingK": float(body.get("fadingK", 9)),
            "seed": int(body.get("seed", 0)),
            "mac": str(body.get("mac", "aloha")),
            "pacing": str(body.get("pacing", "realtime")),
            "protocols": [str(x) for x in body["protocols"]],
        }
    except (KeyError, TypeError, ValueError) as e:
        raise ValueError(f"bad request: {e}") from e
    for k, (lo, hi) in LIMITS.items():
        if not lo <= p[k] <= hi:
            raise ValueError(f"{k} must be between {lo} and {hi}")
    if p["mac"] not in ("aloha", "cw"):
        raise ValueError("mac must be aloha or cw")
    if p["pacing"] not in ("realtime", "fast"):
        raise ValueError("pacing must be realtime or fast")
    protos = p["protocols"]
    if not protos or any(x not in PROTOCOLS for x in protos) or len(set(protos)) != len(protos):
        raise ValueError(f"protocols must be some of {', '.join(PROTOCOLS)}")
    if p["fadingK"] != -1 and not 0 <= p["fadingK"] <= 50:
        raise ValueError("fadingK must be -1 (off) or 0..50")
    for k in ("speed", "fadingK"):
        if p[k] == int(p[k]):
            p[k] = int(p[k])
    return p


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ns3", default=os.environ.get("NS3_DIR", str(HERE.parents[2] / "ns-3")), help="ns-3 directory")
    ap.add_argument("--port", type=int, default=8765, help="first port to try (the next 20 are tried if busy)")
    ap.add_argument("--no-browser", action="store_true")
    ap.add_argument("--start", action="store_true", help="start a run at once with the settings below")
    ap.add_argument("--nodes", type=int, default=300)
    ap.add_argument("--rounds", type=int, default=10)
    ap.add_argument("--sources", type=int, default=10)
    ap.add_argument("--speed", type=float, default=3)
    ap.add_argument("--fadingK", type=float, default=9, help="Rician K of per-packet fading (-1 = none; 9 = sea-measured)")
    ap.add_argument("--mac", default="aloha", choices=["aloha", "cw"])
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--pacing", default="realtime", choices=["realtime", "fast"])
    ap.add_argument("--protocols", nargs="+", default=["qlfr", "laqr_v6"], choices=list(PROTOCOLS))
    a = ap.parse_args()

    binary = Path(a.ns3) / "build" / "scratch" / "laqr-sim" / "ns3.44-laqr-sim"
    if not binary.exists():
        sys.exit(f"ns-3 simulator not found: {binary}\nBuild it first: bash ns3_port/build_ns3.sh {a.ns3}")
    lib = str(Path(a.ns3) / "build" / "lib")
    env = dict(os.environ, LD_LIBRARY_PATH=lib, DYLD_LIBRARY_PATH=lib)  # Linux and macOS
    state = {"run": None, "sweep": None}
    lock = threading.Lock()

    def report(r):
        for i in r.items:
            i["proc"].wait()
        r.ended = time.monotonic() - r.started
        for i in r.items:
            i["fh"].flush()
            first = i["out"].read_text(errors="replace").splitlines()[:1] if i["out"].exists() else []
            print(f"[run {r.rid}] {i['key']} finished (exit {i['proc'].returncode}): "
                  f"protocol,nodes,seed,speed,pdr,delay,energy,lifetime,tx/pkt,helloTx,sendFails = "
                  f"{first[0] if first else '-'}", flush=True)

    def start(params):
        with lock:
            if state["run"]:
                state["run"].cleanup()
            state["run"] = r = Run(binary, env, params)
        print(f"[run {r.rid}] ns-3 started: {', '.join(params['protocols'])}, {params['nodes']} nodes, "
              f"{params['rounds']} rounds, {params['pacing']}", flush=True)
        threading.Thread(target=report, args=(r,), daemon=True).start()
        return r

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def send(self, code, body, ctype="application/json"):
            if not isinstance(body, bytes):
                body = json.dumps(body).encode()
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            u = urlparse(self.path)
            q = parse_qs(u.query)
            if u.path in ("/", "/index.html"):
                return self.send(200, PAGE.read_bytes(), "text/html; charset=utf-8")
            if u.path == "/api/state":
                r = state["run"]
                return self.send(200, {"recorded": recorded_runs(), "run": r.public() if r else None})
            if u.path == "/api/sweep":
                w = state["sweep"]
                return self.send(200, w.public() if w else {"sid": None})
            if u.path == "/api/events":
                r = state["run"]
                try:
                    rid, i, offset = int(q["rid"][0]), int(q["i"][0]), int(q["offset"][0])
                except (KeyError, ValueError):
                    return self.send(400, {"error": "rid, i and offset are required"})
                if not r or r.rid != rid or not 0 <= i < len(r.items):
                    return self.send(409, {"error": "that run is no longer active (another one was started)"})
                it = r.items[i]
                finished = it["proc"].poll() is not None  # checked BEFORE reading, so nothing written later is missed
                size = it["trace"].stat().st_size
                with open(it["trace"], "rb") as fh:
                    fh.seek(offset)
                    chunk = fh.read(CHUNK)
                if offset + len(chunk) < size or not finished:
                    chunk = chunk[: chunk.rfind(b"\n") + 1]  # complete lines only while more is coming
                new = offset + len(chunk)
                done = finished and new >= size
                body = {"text": chunk.decode(errors="replace"), "offset": new, "done": done,
                        "now": time.monotonic() - r.started}
                if done:
                    it["fh"].flush()
                    body["out"] = it["out"].read_text(errors="replace")
                    body["rc"] = it["proc"].returncode
                    body["elapsed"] = r.ended
                return self.send(200, body)
            if u.path == "/api/recorded":
                n = q.get("id", [""])[0]
                if not re.fullmatch(r"n\d+", n) or not (RECORDED / f"{n}_qlfr.csv").exists():
                    return self.send(404, {"error": "no such recorded run"})
                runs = []
                for key in [k for k in REC_KEYS if (RECORDED / f"{n}_{k}.csv").exists()]:
                    out = RECORDED / f"{n}_{key}.out"
                    runs.append({"key": key, "csv": (RECORDED / f"{n}_{key}.csv").read_text(),
                                 "out": out.read_text() if out.exists() else ""})
                meta = re.search(r"rounds=(\d+)", runs[0]["csv"][:600])
                curve = next((ln for ln in runs[0]["out"].splitlines() if ln.startswith("curve ")), "")
                rounds = int(meta.group(1)) if meta else len(curve.split("pdr=")[1].split(";")) if curve else 50
                return self.send(200, {"runs": runs, "rounds": rounds, "label": f"recorded run, {n[1:]} nodes",
                                       "params": {"speed": 3, "mac": "aloha"},   # as in run_demo_sizes.sh
                                       "commands": "Recorded with ns3_port/gui/run_demo_sizes.sh (seed 0, 10 sources, "
                                                   "Rician K = 9, 3 m/s, ALOHA, 50 rounds)."})
            self.send(404, {"error": "not found"})

        def do_POST(self):
            u = urlparse(self.path)
            n = int(self.headers.get("Content-Length") or 0)
            try:
                body = json.loads(self.rfile.read(n) or b"{}")
            except json.JSONDecodeError:
                return self.send(400, {"error": "bad JSON"})
            if u.path == "/api/start":
                try:
                    params = parse_params(body)
                except ValueError as e:
                    return self.send(400, {"error": str(e)})
                return self.send(200, start(params).public())
            if u.path == "/api/sweep":
                try:
                    params = parse_params(dict(body, nodes=100))
                    seeds = int(body.get("seeds", 1))
                    if not 1 <= seeds <= 10:
                        raise ValueError("seeds must be between 1 and 10")
                except (ValueError, TypeError) as e:
                    return self.send(400, {"error": str(e)})
                with lock:
                    if state["sweep"]:
                        state["sweep"].cancel()
                    state["sweep"] = Sweep(binary, env, params, seeds)
                return self.send(200, state["sweep"].public())
            if u.path == "/api/stop":
                r = state["run"]
                if r:
                    r.stop()
                return self.send(200, {"stopped": bool(r)})
            self.send(404, {"error": "not found"})

    server = None
    for port in range(a.port, a.port + 21):
        try:
            server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
            break
        except OSError:
            continue
    if server is None:
        sys.exit(f"no free port between {a.port} and {a.port + 20}")
    url = f"http://localhost:{server.server_address[1]}"

    def cleanup():
        if state["run"]:
            state["run"].cleanup()
        if state["sweep"]:
            state["sweep"].cancel()

    def on_signal(*_):
        cleanup()
        os._exit(0)

    atexit.register(cleanup)
    for sig in (signal.SIGTERM, signal.SIGHUP):
        signal.signal(sig, on_signal)

    if a.start:
        start(parse_params(vars(a)))
    print(f"ns-3 GUI ready at {url}  (simulator: {binary})")
    print("Choose the nodes and protocols on the page and press Start. Keep this window open; Ctrl+C quits.", flush=True)
    if not a.no_browser:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        cleanup()


if __name__ == "__main__":
    main()
