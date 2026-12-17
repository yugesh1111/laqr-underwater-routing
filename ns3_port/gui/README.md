# Watching the ns-3 simulations

ns-3 itself has no graphical interface: it runs in a terminal and writes results. This folder gives it one: **`live.py` + `live.html`**, a browser GUI that starts ns-3, draws every event while it runs, and shows delivery ratio, trends, delay and energy computed from ns-3's own event log (section 1). The panels compare:

| Panel | What it is |
|---|---|
| **QLFR** | The base paper (Zhou, Cao, Xiang, IEEE IoTJ 2021): the protocol we improve on |
| **LAQR-E** | Ours: each hop learns how often each neighbour really receives its data, and sizes its candidate list from that |
| **LAQR-E + delivery notices** | **Our protocol**: as LAQR-E, plus a short notice the sink sends at +12 dB after a delivery, so copies still waiting below are dropped |
| **LAQR-E full** | **Our strongest version**: LAQR-E + delivery notices, plus progress memory (a node ignores a copy once it has heard the packet from a node closer to the surface) and up to 2 retries (a retry is cancelled once a node closer to the surface is heard sending the packet) |

The idea in two lines: every node forwards packets toward the surface through a ranked list of neighbours (Q-learning, from QLFR). LAQR-E decides how many neighbours each hop needs from what it overhears; the delivery notice stops the copies that are still on their way after the packet has already arrived.

## 0. Demo for the review: 100 to 500 sensor nodes (16 Dec 2026)

QLFR (base paper) and our protocol on the same network, seed and traffic, at 100, 200, 300, 400 and 500 sensor nodes: 10 sources on the sea floor, 5 buoys, sea-measured fading K = 9, drift 3 m/s (each node moves 60 m per round in a random direction), ALOHA MAC with collisions, 50 rounds of 20 s. Ours comes in two versions:

- **LAQR-E + notices** (`laqr_e_n`): the journal draft's main protocol, with 1 retry;
- **LAQR-E full** (`laqr_pm2_n`): adds progress memory and a second retry with retry suppression ([docs/25](../../docs/25_space_time_anypath.md)). It is the strongest held-out configuration; [docs/34](../../docs/34_full_variant_and_delay.md) has its results and where the delay goes.

The GUI compares QLFR with LAQR-E full by default; the replays show all three; the video shows QLFR against LAQR-E full.

| What | Where |
|---|---|
| **Video**, 4 min 45 s, 1920×1080 | [`docs/demo/laqr_demo_100-500_nodes.mp4`](../../docs/demo/laqr_demo_100-500_nodes.mp4) |
| **Live GUI**: start ns-3 from the browser and watch it run (section 1) | double-click `run_live_demo.command` (macOS) or `python3 ns3_port/gui/live.py` |
| Replay in the browser, one page per size (same GUI, no installation) | `viewers/viewer_<N>_nodes.html` |
| NetAnim files | `netanim/n<N>_<protocol>.xml` (written by the script below; 6–80 MB each, not committed) |
| Delivery against size, seeds 0–9 | [`traces/demo_scale.csv`](traces/demo_scale.csv) |

Delivery over seeds 0–9 (Mac build of 16 Dec 2026; mean of 10 runs; energy = sensor energy per delivered packet ÷ QLFR's):

| Nodes | QLFR | LAQR-E + notices | **LAQR-E full** | Full − QLFR (points) | Energy per delivered packet, full | Mean delay (s), QLFR / +notices / full |
|---|---|---|---|---|---|---|
| 100 | 35.4% | 69.0% | **78.5%** | +43.1 | 0.73× | 1.9 / 3.9 / 4.4 |
| 200 | 57.6% | 85.4% | **92.5%** | +34.8 | 0.73× | 2.7 / 4.0 / 4.3 |
| 300 | 61.0% | 86.2% | **94.0%** | +33.0 | 0.67× | 3.0 / 4.0 / 4.3 |
| 400 | 64.0% | 86.2% | **95.2%** | +31.2 | 0.67× | 3.2 / 3.9 / 4.3 |
| 500 | 63.2% | 85.3% | **94.3%** | +31.0 | 0.67× | 3.4 / 4.0 / 4.3 |

Both versions deliver more than QLFR in all 50 paired runs, and LAQR-E full more than LAQR-E + notices in all 50. Total sensor energy of LAQR-E full is 1.61×, 1.18×, 1.04×, 1.00× and 0.99× QLFR's at 100–500 nodes (it carries far more packets all the way); LAQR-E + notices uses 1.39×, 1.09×, 0.96×, 0.95× and 0.94×. These are runs on macOS; the committed result tables come from the Linux build, and single runs differ between the two builds by up to 2 points (`regression_test.sh` reports the differences).

To rebuild everything (about 10 minutes on a laptop; Playwright with Chromium and ffmpeg):

```bash
bash ns3_port/gui/run_demo_sizes.sh /path/to/ns-3
bash ns3_port/gui/run_demo_scale.sh /path/to/ns-3
python3 ns3_port/gui/build_viewer.py      # all five viewers/viewer_<N>_nodes.html from traces/sizes
for n in 100 200 300 400 500; do node ns3_port/gui/render_sizes.js $n /tmp/frames/n$n && ffmpeg -framerate 30 -i /tmp/frames/n$n/f%05d.png -c:v libx264 -pix_fmt yuv420p -crf 22 /tmp/n$n.mp4; done
node ns3_port/gui/render_cards.js /tmp/cards
```

Then turn the cards into clips (`ffmpeg -loop 1 -t 5 -framerate 30 -i /tmp/cards/intro.png ...`) and join intro, how, n100–n500, chart and end with ffmpeg's concat demuxer.

On macOS with a recent Python, ns-3's `./ns3` script fails (argparse change in Python 3.15); build with `ninja scratch_laqr-sim_laqr-sim` inside `ns-3/cmake-cache` instead.

## 1. The ns-3 GUI: start ns-3 and watch it run

```bash
bash ns3_port/build_ns3.sh /path/to/ns-3        # once: builds ns-3.44 and the simulator
python3 ns3_port/gui/live.py --ns3 /path/to/ns-3 # or double-click run_live_demo.command on macOS
```

The page opens at <http://localhost:8765> (the next free port if that one is busy). Keep the terminal window open; closing it stops ns-3.

1. **Read** the panel "What this simulates" at the top: the network, why underwater routing is hard, the routing decision, the two protocols and what to look at. It states the settings of the run on screen ("Hide" folds it).
2. **Choose** the number of sensor nodes (slider from 50 to 1,000, or the 100–500 buttons), the protocols (QLFR, LAQR-E, LAQR-E + notices, LAQR-E full; QLFR and LAQR-E full are ticked by default), the length (3–50 rounds of 20 s) and how to run:
   - **Live, real time**: ns-3's `RealtimeSimulatorImpl`, one simulated second per second; you watch ns-3 as it runs. You can pause, rewind and press "Go live" to return.
   - **Fast, then play back**: ns-3 finishes in seconds (500 nodes, 10 rounds: about 2 s); you play it at 0.1× to 20×, pause and drag the time slider.

   "More settings" has the number of sources, drift speed, fading (Rician K = 9 or none), MAC (ALOHA or carrier sense, `UanMacCw`) and seed. The exact ns-3 command lines are shown on the page.
3. **Press ▶ Start ns-3.** Each protocol runs as its own ns-3 process on the same network, seed and traffic, with the evaluation's settings (`run_eval_st.sh`, `SET=notice`).
4. **What is drawn** (the legend is on the page): sources (red triangles), sensors (grey dots), surface sinks (blue squares); data transmissions as rings spreading at 1,500 m/s; for every data transmission, a line to each ranked candidate: green when it decoded the copy, red dashed when it did not; deliveries; delivery notices (gold rings); and the listed nodes that held a copy of a delivered packet and heard its notice (gold circles). Hover a node for its depth, energy left and packets sent; click to pin it.
5. **Numbers**: per protocol, the delivery ratio (finished rounds), its change from the previous round (▲/▼), delivered/generated, mean delay, copies transmitted per packet, sensor energy and energy per delivered packet; a banner comparing each of ours with QLFR; charts of delivery per round, overall delivery and energy; an event log in words.
6. **Check**: when ns-3 finishes, the table "ns-3's own numbers vs this GUI" compares the GUI's values with ns-3's printout (delivery ratio, mean delay, energy, per-round delivery, transmissions). On every run tested they match. The one possible difference is explained on the page: ns-3 counts a *send decision*, the event log a copy handed to the modem, and very rarely a copy waits for a busy modem and is then cancelled (by a notice) or the run ends first (1 of 12,500 in the 400-node recorded run).

"Or open a recorded run" loads the 50-round runs of section 0 instantly. Command-line start without the page: `python3 ns3_port/gui/live.py --start --nodes 300 --rounds 5 --pacing realtime`. It needs only Python 3 (standard library) and a browser.

## 2. Video

**`docs/demo/laqr_simulation.mp4`** is a recording of the replay viewer for the three runs below (300 nodes, 10 sources, sea-measured fading K = 9, seed 0, 50 rounds of 20 s):
- round 1's beacons, then its first data packets slowed down (0.4×);
- rounds 1–40 fast-forwarded while the counters update;
- round 41 in slow motion, with the sink's notices (gold dashed rings) cancelling the copies still waiting below;
- rounds 42–50 fast-forwarded, then the final counters.

The three runs give the same numbers as the stored evaluation rows for this setting:

| Run | Delivered | Sensor energy (J) | Transmissions per packet |
|---|---|---|---|
| QLFR | 0.618 | 5,043 | 23.9 |
| LAQR-E | 0.806 | 5,702 | 35.6 |
| LAQR-E + notices | 0.870 | 4,910 | 21.9 |

To re-render it (Playwright with Chromium, and ffmpeg):

```bash
node ns3_port/gui/render_video.js /tmp/frames
```

```bash
ffmpeg -framerate 30 -i /tmp/frames/f%05d.png -c:v libx264 -pix_fmt yuv420p -crf 22 docs/demo/laqr_simulation.mp4
```

`ns3_simulation.mp4` in this folder is the older 68 s recording (100 nodes, 6 rounds, QLFR / LAQR v1 / LAQR-CA), kept for reference.

## 3. Replay in the browser (no installation)

**`viewers/viewer_<N>_nodes.html`** (section 0) are the GUI of section 1 in playback mode, with the recorded run inside: double-click to open, then Play. The size slider and buttons on the left open the page of another size in the same folder. Build one from any traces with `python3 ns3_port/gui/build_viewer.py a.csv b.csv -o page.html` (a `a.out` file next to a trace, holding ns-3's printout, turns on the check table).

`viewer.html` is the older replay page (three 300-node runs, previous layout), kept because `render_video.js` uses it.

To rebuild it from new runs (writing the trace does not change the simulation; the traces are about 25 MB, so they are not committed):

```bash
B=/path/to/ns-3/build/scratch/laqr-sim/ns3.44-laqr-sim; export LD_LIBRARY_PATH=/path/to/ns-3/build/lib
C="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 --retxJitter=1 --fadingK=9 --nodes=300 --sources=10 --speed=3 --seed=0 --dataJitter=3.5"
E="--protocol=laqr --ackMode=3 --ackWait=0.5 --ageModel=1 --helloEvery=2 --freshRounds=2 --rho=0.95 --retx=1"
mkdir -p ns3_port/gui/traces/full
```

```bash
$B $C --protocol=qlfr --pdrTh=0.90 --trace=ns3_port/gui/traces/full/qlfr.csv > /dev/null
$B $C $E --trace=ns3_port/gui/traces/full/laqr_e.csv > /dev/null
$B $C $E --notice=1 --noticeDb=126 --noticeCensor=1 --trace=ns3_port/gui/traces/full/laqr_e_n.csv > /dev/null
python3 ns3_port/gui/build_viewer.py ns3_port/gui/traces/full/qlfr.csv ns3_port/gui/traces/full/laqr_e.csv ns3_port/gui/traces/full/laqr_e_n.csv -o ns3_port/gui/viewer3.html
```

Redirect the simulator's output to a file or `/dev/null`, not into `head`: closing the pipe early stops the run before the trace is complete.

## 4. NetAnim (ns-3's official animator)

**`laqr_ca_netanim.xml`** is an LAQR-CA run (an earlier version of ours) recorded by ns-3's `AnimationInterface`. It contains:
- node positions;
- every UAN transmission and reception;
- residual-energy counters;
- colours: sources red, sinks blue, sensors green.

NetAnim draws the x–y plane, so it shows a top view.

1. Install NetAnim (Qt). On Ubuntu: `sudo apt install qtbase5-dev qt5-qmake`, then build `netanim` from <https://gitlab.com/nsnam/netanim>.
2. Open the XML with **File → Open**.

To record another run, add `--anim=out.xml` to any simulator command.
