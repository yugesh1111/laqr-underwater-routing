"""Watch the ns-3 simulation live in a browser.

Starts QLFR, LAQR-E and LAQR-E with delivery notices side by side in ns-3's real-time scheduler (simulated time runs at wall-clock speed),
serves the viewer and streams every transmission, delivery and position update to it while ns-3 runs.

Usage:
    python3 ns3_port/gui/live.py --ns3 /path/to/ns-3 [--nodes 100] [--sources 5] [--fadingK -1] [--rounds 6] [--seed 0] [--port 8765]
Then open http://localhost:8765 (opened automatically when possible). Ctrl+C stops everything.
"""

import argparse
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build_viewer import LABELS, TEMPLATE  # noqa: E402  (same page as the replay viewer, in live mode)

LAQR_E = ["--protocol=laqr", "--ackMode=3", "--ackWait=0.5", "--ageModel=1", "--helloEvery=2", "--freshRounds=2",
          "--rho=0.95", "--retx=1", "--retxJitter=1"]
PROTOCOLS = {
    "qlfr": ["--protocol=qlfr", "--pdrTh=0.90"],
    "laqr_e": LAQR_E,
    "laqr_e_n": [*LAQR_E, "--notice=1", "--noticeDb=126", "--noticeCensor=1"],
    # earlier versions, still runnable
    "laqr": ["--protocol=laqr"],
    "laqr_ca": ["--protocol=laqr", "--ackMode=3", "--ackWait=0.5", "--rho=0.9999"],
}
DEFAULT = ["qlfr", "laqr_e", "laqr_e_n"]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ns3", default=os.environ.get("NS3_DIR", str(HERE.parents[2] / "ns-3")), help="ns-3 directory")
    ap.add_argument("--nodes", type=int, default=100)
    ap.add_argument("--rounds", type=int, default=6)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--protocols", nargs="+", default=DEFAULT, choices=list(PROTOCOLS))
    ap.add_argument("--sources", type=int, default=5)
    ap.add_argument("--fadingK", type=float, default=-1, help="Rician K of per-packet fading (-1 = none; 9 = sea-measured)")
    ap.add_argument("--no-browser", action="store_true")
    a = ap.parse_args()

    binary = Path(a.ns3) / "build" / "scratch" / "laqr-sim" / "ns3.44-laqr-sim"
    if not binary.exists():
        sys.exit(f"simulator not found: {binary}\nBuild it first: bash ns3_port/build_ns3.sh {a.ns3}")
    lib = str(Path(a.ns3) / "build" / "lib")
    env = dict(os.environ, LD_LIBRARY_PATH=lib, DYLD_LIBRARY_PATH=lib)  # Linux and macOS
    workdir = Path(tempfile.mkdtemp(prefix="laqr-live-"))
    traces = [workdir / f"{p}.csv" for p in a.protocols]
    for f in traces:
        f.touch()

    procs = []
    for p, f in zip(a.protocols, traces, strict=True):
        cmd = [
            str(binary),
            *PROTOCOLS[p],
            f"--nodes={a.nodes}",
            f"--rounds={a.rounds}",
            f"--seed={a.seed}",
            f"--sources={a.sources}",
            f"--fadingK={a.fadingK}",
            "--realtime=1",
            f"--trace={f}",
        ]
        procs.append(subprocess.Popen(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True))
    started = time.monotonic()

    runs = [
        {"name": LABELS.get(p, p), "meta": "", "nodes": [], "pos": [], "tx": [], "gen": [], "dlv": [], "energy": []}
        for p in a.protocols
    ]
    page = TEMPLATE.replace("__DATA__", json.dumps(runs)).replace("__LIVE__", "true").encode()

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def send(self, code, body, ctype):
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            u = urlparse(self.path)
            if u.path in ("/", "/index.html"):
                return self.send(200, page, "text/html; charset=utf-8")
            if u.path == "/events":
                q = parse_qs(u.query)
                i, offset = int(q["run"][0]), int(q.get("offset", ["0"])[0])
                with open(traces[i], "rb") as fh:
                    fh.seek(offset)
                    chunk = fh.read()
                end = chunk.rfind(b"\n") + 1  # hand over complete lines only
                lines = chunk[:end].decode().splitlines()
                body = {
                    "lines": lines,
                    "offset": offset + end,
                    "done": procs[i].poll() is not None,
                    "now": time.monotonic() - started,
                }
                return self.send(200, json.dumps(body).encode(), "application/json")
            self.send(404, b"not found", "text/plain")

    server = ThreadingHTTPServer(("127.0.0.1", a.port), Handler)
    url = f"http://localhost:{a.port}"
    print(f"ns-3 is running {', '.join(a.protocols)} in real time ({a.rounds} rounds x 20 s = {a.rounds * 20} s).")
    print(f"Open {url} to watch live. Press Ctrl+C to stop.")
    if not a.no_browser:
        threading.Timer(1.0, lambda: webbrowser.open(url)).start()

    def report():
        for p, proc in zip(a.protocols, procs, strict=True):
            out, _ = proc.communicate()
            print(
                f"[{p}] finished: protocol,nodes,seed,speed,pdr,delay,energy,lifetime,tx/pkt,helloTx,sendFails = {out.strip()}"
            )

    threading.Thread(target=report, daemon=True).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        for proc in procs:
            if proc.poll() is None:
                proc.terminate()
        server.server_close()


if __name__ == "__main__":
    main()
