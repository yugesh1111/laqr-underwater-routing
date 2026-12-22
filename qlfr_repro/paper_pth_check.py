"""QLFR in our collision-free Python reproduction (no MAC) with P_th = 0.90 (used before 22 Dec 2026) and 0.95 (the paper's value,
Sec. IV-D), for the settings of the paper's Figs. 6-15. Run from qlfr_repro/: python3 paper_pth_check.py -> results/paper_pth_check.csv"""
import csv, sys, time
from multiprocessing import Pool
sys.path.insert(0, ".")
from uwsim.paper_sim import Sim, PaperConfig
from paper_digitized import FIG8_PDR, FIG6_DELAY, FIG11_PDR_K, FIG13_PDR_V

NODES = [100, 150, 200, 250, 300, 350, 400, 450, 500]
SEEDS = range(5)

def job(a):
    th, n, k, v, seed = a
    r = Sim(PaperConfig(n_sensors=n, k=k, speed=v, pdr_th=th), "qlfr", seed).run()
    return {"pdr_th": th, "nodes": n, "k": k, "speed": v, "seed": seed, **r}

if __name__ == "__main__":
    J = [(th, n, k, v, s) for th in (0.90, 0.95) for (k, v) in ((0.05, 3.0), (0.01, 3.0), (0.1, 3.0), (0.05, 1.0), (0.05, 5.0))
         for n in NODES for s in SEEDS]
    t0 = time.time()
    with Pool(8) as p:
        rows = p.map(job, J)
    out = sys.argv[1] if len(sys.argv) > 1 else "results/paper_pth_check.csv"
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader(); w.writerows(rows)
    print(f"{len(rows)} runs in {time.time() - t0:.0f} s -> {out}")
