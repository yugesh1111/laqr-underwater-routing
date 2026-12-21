# 37. The base paper's own tests, with its own settings, in ns-3 (21 Dec 2026)

**Status: all 990 runs are finished, none failed or missing.** Six random rows, re-run from the command stored in the CSV file, give
identical numbers. The 46 mechanism checks (`check_mechanisms.sh`) pass on the build used. Full tables:
[`ns3_summary_paper_tests.md`](../ns3_port/results/ns3_summary_paper_tests.md). Figures: [`results/paper_tests/`](../ns3_port/results/paper_tests/).

**In short**

- These are the tests of Sec. VIII of the base paper (QLFR, Zhou, Cao and Xiang, IEEE Internet of Things Journal 8(10), 2021), with the
  settings of its Table II: 500 m cube, 100 to 500 nodes, 5 sources on the floor, 5 fixed surface sinks, R = 150 m, Rayleigh fading,
  2 W / 0.5 W, gamma 0.8, k = 0.01 / 0.05 / 0.1 s, random walk at 1 / 3 / 5 m/s.
- Ours (LAQR-E v4, frozen on 20 Dec) delivers more than QLFR at every node count of every test: 45 of 45 settings, significant after
  Holm correction, 10 seeds each. On average +19.5 to +51.6 points of delivery and +24.5 to +65.1 bit/s of throughput.
- Ours is worse in every setting on delay (+0.98 to +1.86 s on average), energy (1.37 to 2.08 times QLFR's) and network lifetime
  (0.47 to 0.70 times QLFR's), because it sends more copies of each packet.
- With a real MAC, QLFR delivers far less than the paper printed (42-77% at k = 0.05 s, against 88-98%), and it collapses at
  k = 0.01 s (24-52%).

## 1. What was run

| Test (figures of the paper) | Nodes | k (s) | v (m/s) | Protocols | Runs |
|---|---|---|---|---|---|
| Figs. 6-8: delay, lifetime, delivery | 100, 150, ..., 500 | 0.05 | 3 | QLFR, LAQR-E v4, DBR | 270 |
| Figs. 10-12: delay, delivery, energy against k | same | 0.01, 0.1 (0.05 above) | 3 | QLFR, LAQR-E v4 | 360 |
| Figs. 13-15: delivery, delay, energy against speed | same | 0.05 | 1, 5 (3 above) | QLFR, LAQR-E v4 | 360 |

10 seeds per point (370-379, not used before). Each run is 50 rounds of 20 s (1000 s of sea time); each source sends one 63-byte
packet per round, so 250 packets per run. Throughput = delivered packets x 63 bytes x 8 / 1000 s; the most possible is 126 bit/s.
Computer time of all 990 runs: 3.9 hours, 6 runs at a time.

Not rerun: EEDBR and DVOR (Figs. 6-8) and QELAR (Fig. 9), because they are not in our ns-3 program.

## 2. Settings: from the paper, and ours

From the paper (Table II, Sec. VIII-A): volume, node counts, sources, sinks, R = 150 m, sound speed 1500 m/s, Rayleigh fading, transmit
and receive power 2 W / 0.5 W, gamma 0.8, k, speeds, random walk.

Ours, because the paper does not give them: battery 1000 J, packet 63 bytes, hello 30 bytes, modem 20 kbit/s at 40 kHz with a 20 kHz band,
ALOHA MAC with real collisions (the paper's MATLAB model had no MAC), learning rate 0.5, QLFR list from 3 up to 8 candidates with a
PDR threshold of 0.90, rounds of 20 s with sends spread over 3.5 s. The full list, with the source of each value, is in the summary
file; the exact command of every run is in the column `command` of [`ns3_paper_tests.csv`](../ns3_port/results/ns3_paper_tests.csv).

**New option `--rangeCut`.** The paper uses a maximal range R: nodes farther than R do not hear a packet. ns-3's channel has no hard
edge, so `--rangeCut=150` drops every reception from farther than 150 m (the signal still interferes). It is off by default; with it
off, the output is byte-identical to the build before it (checked for QLFR and v4, 200 nodes, 10 rounds).

**Transmit level.** With Rayleigh fading and R = 150 m, 123 dB re uPa gives the link quality of our earlier Python reproduction of the
paper (0.98 / 0.94 / 0.89 at 50 / 100 / 150 m):

| Source level | 50 m | 100 m | 125 m | 150 m | beyond 150 m |
|---|---|---|---|---|---|
| 114 dB | 0.87 | 0.66 | 0.53 | 0.39 | 0 |
| 120 dB | 0.97 | 0.90 | 0.85 | 0.81 | 0 |
| **123 dB (used)** | 0.985 | 0.958 | 0.925 | 0.898 | 0 |
| 124 dB | 0.985 | 0.965 | 0.94 | 0.91 | 0 |

The command of ours contains `--retx=2` and later `--retx=3`; the last value wins, so ours uses 3 resends, as in all v4 results. QLFR
and DBR use none.

## 3. Results

| Test | Delivery higher / lower | Delivery change | Throughput change | Delay change | Energy ratio | Lifetime ratio |
|---|---|---|---|---|---|---|
| Figs. 6-8 (k = 0.05 s, v = 3 m/s) | **9 / 0** | +29.0 points | +36.5 bit/s | +1.23 s | 1.51-1.74x | 0.56-0.63x |
| Figs. 10-12, k = 0.01 s | **9 / 0** | +51.6 points | +65.1 bit/s | +1.86 s | 1.72-2.08x | 0.47-0.56x |
| Figs. 10-12, k = 0.1 s | **9 / 0** | +19.5 points | +24.5 bit/s | +0.98 s | 1.37-1.61x | 0.60-0.70x |
| Figs. 13-15, v = 1 m/s | **9 / 0** | +29.1 points | +36.7 bit/s | +1.06 s | 1.52-1.95x | 0.50-0.62x |
| Figs. 13-15, v = 5 m/s | **9 / 0** | +26.4 points | +33.3 bit/s | +1.44 s | 1.48-1.61x | 0.61-0.65x |

Changes are ours minus QLFR, averaged over the 9 node counts; ratios are ours / QLFR, lowest to highest node count.

At k = 0.05 s and v = 3 m/s: delivery is 76.6-99.6% for ours, 41.8-75.0% for QLFR and 49.4-69.9% for DBR; delay is 2.34-2.82 s,
1.00-1.44 s and 1.37-1.65 s; lifetime 2.2-4.0 h, 3.4-7.1 h and 8.3-11.2 h (DBR sends no hellos).

## 4. Differences from the paper

- **MAC.** ns-3 models the modem, ALOHA and collisions; the paper's model had none. So QLFR delivers less here (42-77% at k = 0.05 s,
  against 88-98% printed in the paper) and is slower (1.00-1.44 s, against 0.44-0.51 s). The paper's values are read by eye from its
  figures (`qlfr_repro/paper_digitized.py`) and drawn in grey in our figures for delivery and delay.
- **k = 0.01 s.** QLFR falls to 23.8-51.6%, where the paper shows its best delivery. A likely cause, not tested on its own: a 63-byte
  packet takes 25 ms on air at 20 kbit/s, longer than the 10 ms step between candidates, so the next candidate starts sending before
  it can hear the first. Ours stays at 75.1-98.8% at k = 0.01 s, because it resends when no forward is heard.

## 5. The recorded demo

A captioned screen recording (4 min 44 s) shows one run (300 nodes, k = 0.05 s, v = 3 m/s, seed 370) live in a terminal with every
setting, the computer time and the results, then both runs side by side in NetAnim, then the figures. It is not in the repository
(75 MB). Only the windows of the demo were recorded. To run the same demo:

```
bash ns3_port/gui/paper_demo.sh NS3_DIR OUT_DIR [BINARY]      # live run: settings, clock, results
python3 ns3_port/gui/netanim_prepare.py OUT_DIR/qlfr.xml OUT_DIR/qlfr.csv OUT_DIR/qlfr_side.xml --view side --seconds 100
python3 ns3_port/gui/netanim_prepare.py OUT_DIR/ours.xml OUT_DIR/ours.csv OUT_DIR/ours_side.xml --view side --seconds 100
```

The demo run is the same as the row of `ns3_paper_tests.csv` with the same settings (QLFR 188 of 250 delivered, ours 247 of 250).
NetAnim's clock moves only when something is sent: QLFR's last send of a round comes 9-12 s into it, so its clock waits there until
the next round, while ours keeps sending almost to the end of each round.

## 6. Reproduce

```
python3 ns3_port/paper_tests.py --jobs 6 --bin BINARY --out ns3_port/results/ns3_paper_tests.csv   # 990 runs, resumable
python3 ns3_port/report_paper_tests.py                                                             # tables and figures
```
