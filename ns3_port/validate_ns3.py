"""Technical validation of the ns-3 set-up: every quantity ns-3 computes is checked against an independent,
first-principles calculation written here from the textbook formulas (not from ns-3's source).

Runs scratch/laqr-validate (or reads results/ns3_validation_raw.csv with --no-run) and writes
results/ns3_validation.md. Exit code 1 if any check fails.

Usage: python3 ns3_port/validate_ns3.py [--ns3 ~/ns-3] [--no-run]
"""

import argparse
import math
import os
import subprocess
import sys
from pathlib import Path

R = Path(__file__).resolve().parent / "results"
RAW = R / "ns3_validation_raw.csv"

# laqr-sim settings (ns3_port/scratch/laqr-sim/laqr-sim.cc, Params)
SL_DB = 114.0  # source level, dB re 1 uPa at 1 m
FC_KHZ = 40.0
BW_HZ = 20000.0
RATE_BPS = 20000.0
RX_THRESH_DB = 10.0
SPREAD_K = 1.5  # practical spreading
C_MS = 1500.0
WIND_MS, SHIPPING = 1.0, 0.0  # UanNoiseModelDefault defaults
PAYLOAD_B, MAC_HDR_B = 63, 3
TX_W, RX_W = 2.0, 0.5
K_HOLD, ACK_WAIT, R_RANGE = 0.15, 0.5, 150.0


def thorp_db_per_km(f):
    """Absorption, Thorp's formula in dB/km for f in kHz (Stojanovic 2007, Eq. 3)."""
    f2 = f * f
    return 0.11 * f2 / (1 + f2) + 44 * f2 / (4100 + f2) + 2.75e-4 * f2 + 0.003


def path_loss_db(d):
    return SPREAD_K * 10 * math.log10(d) + d / 1000 * thorp_db_per_km(FC_KHZ)


def noise_db_hz(f):
    """Ambient noise PSD (Coates 1989 / Stojanovic 2007): turbulence, shipping, wind, thermal."""
    turb = 17 - 30 * math.log10(f)
    ship = 40 + 20 * (SHIPPING - 0.5) + 26 * math.log10(f) - 60 * math.log10(f + 0.03)
    wind = 50 + 7.5 * math.sqrt(WIND_MS) + 20 * math.log10(f) - 40 * math.log10(f + 0.4)
    therm = -15 + 20 * math.log10(f)
    return 10 * math.log10(sum(10 ** (x / 10) for x in (turb, ship, wind, therm)))


def snr_db(d):
    return SL_DB - path_loss_db(d) - (noise_db_hz(FC_KHZ) + 10 * math.log10(BW_HZ))


def link_pdr(d):
    """No fading: the receiver locks on only above the threshold, then BPSK bit errors at Eb/N0 = SNR (B = R)."""
    s = snr_db(d)
    if s <= RX_THRESH_DB:
        return 0.0
    ber = 0.5 * math.erfc(math.sqrt(10 ** (s / 10) * BW_HZ / RATE_BPS))
    return (1 - ber) ** ((PAYLOAD_B + MAC_HDR_B) * 8)


def faded_link_pdr(d, k, n=200000, seed=1):
    """Expected delivery at distance d under per-packet Rician fading (K = k; 0 = Rayleigh), E[g] = 1:
    the receiver locks on only if the faded SNR exceeds the threshold, then BPSK bit errors at that SNR."""
    import numpy as np

    rng = np.random.default_rng(seed)
    los, sc = math.sqrt(k / (k + 1)), math.sqrt(1 / (2 * (k + 1)))
    g = (los + sc * rng.standard_normal(n)) ** 2 + (sc * rng.standard_normal(n)) ** 2
    snr = snr_db(d) + 10 * np.log10(np.maximum(g, 1e-12))
    lin = 10 ** (snr / 10) * BW_HZ / RATE_BPS
    ber = 0.5 * np.vectorize(math.erfc)(np.sqrt(lin))
    ok = (snr > RX_THRESH_DB) * (1 - ber) ** ((PAYLOAD_B + MAC_HDR_B) * 8)
    return float(ok.mean())


def run_fading(ns3):
    """laqr-sim's two-node calibration (400 packets per distance) with fading on."""
    env = dict(os.environ, LD_LIBRARY_PATH=f"{ns3}/build/lib")
    out = []
    for k in (0, 5):
        res = subprocess.run(
            [f"{ns3}/build/scratch/laqr-sim/ns3.44-laqr-sim", "--calib=1", f"--fadingK={k}"],
            capture_output=True,
            text=True,
            env=env,
            check=True,
        ).stdout
        out += [f"fading,{k},{line.split(',', 2)[2]}" for line in res.split("\n") if line.startswith("calib,")]
    return out


def run(ns3):
    env = dict(os.environ, LD_LIBRARY_PATH=f"{ns3}/build/lib")
    out = subprocess.run(
        [f"{ns3}/build/scratch/laqr-validate/ns3.44-laqr-validate"], capture_output=True, text=True, env=env, check=True
    ).stdout
    RAW.write_text(out + "\n".join(run_fading(ns3)) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ns3", default=os.path.expanduser("~/ns-3"))
    ap.add_argument("--no-run", action="store_true")
    a = ap.parse_args()
    if not a.no_run:
        run(a.ns3)
    rows = [line.split(",") for line in RAW.read_text().split("\n") if line and "," in line]
    checks = []

    def check(name, got, want, tol, unit=""):
        ok = abs(got - want) <= tol
        checks.append((name, f"{got:.6g}{unit}", f"{want:.6g}{unit}", f"±{tol:g}", "PASS" if ok else "FAIL"))

    for r in rows:
        kind = r[0]
        if kind == "model":
            d, pl, dl = map(float, r[1:4])
            check(f"Path loss at {d:g} m", pl, path_loss_db(d), 2e-3, " dB")
            check(f"Propagation delay at {d:g} m", dl, d / C_MS, 1e-5 * d / C_MS, " s")
        elif kind == "noise":
            f, n = map(float, r[1:3])
            check(f"Noise PSD at {f:g} kHz", n, noise_db_hz(f), 1e-3, " dB/Hz")
        elif kind == "timing":
            d, tx, rx, size = float(r[1]), float(r[2]), float(r[3]), int(r[4])
            check("Bytes on the air (63 payload + 3 MAC header)", size, PAYLOAD_B + MAC_HDR_B, 0)
            air = size * 8 / RATE_BPS
            check(f"Reception time at {d:g} m (propagation + airtime)", rx - tx, d / C_MS + air, 1e-6, " s")
        elif kind == "energy":
            node, used, n = int(r[1]), float(r[2]), int(r[3])
            air = (PAYLOAD_B + MAC_HDR_B) * 8 / RATE_BPS
            want = n * air * (TX_W if node == 0 else RX_W)
            check(f"Energy, {'sender' if node == 0 else 'receiver'}, {n} packets", used, want, 1e-6, " J")
        elif kind == "fading":
            k, d, pdr = float(r[1]), float(r[2]), float(r[3])
            want = faded_link_pdr(d, k)
            tol = 3 * math.sqrt(max(want * (1 - want), 0.01) / 400)  # 3 binomial s.d. for 400 packets
            check(f"Faded link delivery at {d:g} m ({'Rayleigh' if k == 0 else f'Rician K = {k:g}'})", pdr, want, tol)
        elif kind == "link":
            d, pdr = float(r[1]), float(r[2])
            check(f"Link delivery at {d:g} m (SNR {snr_db(d):.2f} dB)", pdr, link_pdr(d), 0.02)

    # cutoff and timing budget of the protocol
    lo, hi = 1.0, 1000.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if snr_db(mid) > RX_THRESH_DB else (lo, mid)
    air = (PAYLOAD_B + MAC_HDR_B) * 8 / RATE_BPS
    derived = [
        f"- Predicted link cutoff (SNR = {RX_THRESH_DB:g} dB): **{lo:.1f} m**, against QLFR's nominal range R = 150 m.",
        f"- Data packet on the air: {PAYLOAD_B + MAC_HDR_B} bytes, airtime {air * 1000:.1f} ms. The LAQR header "
        "(30 + 4L bytes, L ≤ 8) fits in the 63-byte payload, so every data packet has the same length.",
        f"- Holding-time step k = {K_HOLD} s must exceed airtime + the largest propagation-delay difference "
        f"between candidates (R/c = {R_RANGE / C_MS:.3f} s): {air + R_RANGE / C_MS:.4f} s. "
        f"Margin {K_HOLD - air - R_RANGE / C_MS:+.4f} s, so a better-ranked forward is always heard before a "
        "worse-ranked candidate starts.",
        f"- Implicit-ACK window after the last holding time: {ACK_WAIT} s, against the worst case 2(R/c + airtime) = "
        f"{2 * (R_RANGE / C_MS + air):.4f} s.",
    ]
    budget_ok = K_HOLD > air + R_RANGE / C_MS and ACK_WAIT > 2 * (R_RANGE / C_MS + air) and 140 < lo < 175
    checks.append(("Protocol timing budget and cutoff", "", "", "", "PASS" if budget_ok else "FAIL"))

    nfail = sum(c[4] == "FAIL" for c in checks)
    out = [
        "# ns-3 technical validation",
        "",
        "Each value ns-3 computes (`scratch/laqr-validate`, the same models and settings as `laqr-sim`) is compared "
        "with an independent calculation written from the textbook formulas in `validate_ns3.py`:",
        "",
        "- Thorp absorption in dB/km (Stojanovic 2007);",
        "- practical spreading, k = 1.5;",
        "- the Coates ambient-noise spectrum (wind 1 m/s, shipping 0);",
        "- BPSK bit error 0.5 erfc(√(Eb/N0));",
        "- the energy model's P·t;",
        "- per-packet Rician / Rayleigh fading (`--fadingK`), against the exact delivery probability computed by "
        "Monte Carlo over the fading distribution (tolerance: 3 binomial standard deviations for 400 packets).",
        "",
        f"**{len(checks) - nfail} of {len(checks)} checks pass.**",
        "",
        "| Check | ns-3 | Expected | Tolerance | Result |",
        "|---|---|---|---|---|",
    ]
    out += [f"| {' | '.join(c)} |" for c in checks]
    out += ["", "## Derived protocol constraints", "", *derived, ""]
    out += [
        "## Fading",
        "",
        "ns-3's UAN channel has no small-scale fading of its own: a link is either above the receive threshold and "
        "nearly error-free, or absent. `laqr-sim` therefore adds an optional per-packet, per-receiver block fade "
        "(Rician factor K, `--fadingK`; Rayleigh at K = 0) and per-link log-normal shadowing (`--shadowDb`) on top of "
        "Thorp. The PHY uses the same faded power for the packet's own SINR and as interference, so fading and "
        "collisions act together. With both options off, results are unchanged (regression test).",
        "",
    ]
    (R / "ns3_validation.md").write_text("\n".join(out))
    print("\n".join(out[:12]))
    print(f"{len(checks) - nfail}/{len(checks)} checks pass; wrote {R / 'ns3_validation.md'}")
    sys.exit(1 if nfail else 0)


if __name__ == "__main__":
    main()
