# Watching the ns-3 simulations

ns-3 itself has no graphical interface: it runs in a terminal and writes results. This folder gives four ways to see what it does. The panels compare:

| Panel | What it is |
|---|---|
| **QLFR** | The base paper (Zhou, Cao, Xiang, IEEE IoTJ 2021): the protocol we improve on |
| **LAQR-E** | Ours: each hop learns how often each neighbour really receives its data, and sizes its candidate list from that |
| **LAQR-E + delivery notices** | **Our protocol**: as LAQR-E, plus a short notice the sink sends at +12 dB after a delivery, so copies still waiting below are dropped |

The idea in two lines: every node forwards packets toward the surface through a ranked list of neighbours (Q-learning, from QLFR). LAQR-E decides how many neighbours each hop needs from what it overhears; the delivery notice stops the copies that are still on their way after the packet has already arrived.

## 1. Live (ns-3 running in real time)

```bash
bash ns3_port/build_ns3.sh /path/to/ns-3        # once: builds ns-3.44 and the simulator
python3 ns3_port/gui/live.py --ns3 /path/to/ns-3
```

1. `live.py` starts QLFR, LAQR-E and LAQR-E + notices in ns-3's real-time scheduler (`RealtimeSimulatorImpl`), so one simulated second takes one real second.
2. It opens <http://localhost:8765>, where the three runs are drawn **while ns-3 computes them**.
3. Defaults: 100 nodes, 5 sources, no fading, 6 rounds (2 minutes). Options: `--rounds 1` for a 20-second demo; `--nodes 300 --sources 10 --fadingK 9` for the setting of the paper's main figure; `--protocols laqr_e_n` to show only ours. The earlier versions (`laqr`, `laqr_ca`) can still be chosen with `--protocols`.

It needs only Python 3 (standard library) and a browser.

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

Open **`viewer.html`**. It replays the three recorded runs above on the same network.

- **What you see:**
  - Rings are acoustic transmissions expanding at 1,500 m/s. Coloured rings are data packets (one colour per source flow); grey rings are beacons; gold dashed rings are the sink's delivery notices.
  - Triangles are sources on the sea floor and squares are surface sinks. Dots are sensors; fainter dots have less residual energy.
  - A star marks a delivery.
- **Controls:** play/pause, speed, "skip quiet periods", show or hide beacons, side (depth) or top view, and a time scrubber.
- **Counters per panel:** delivered/generated, data transmissions, mean delay, sensor energy used (J) and notices sent. The energy counter equals the simulator's own energy total.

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
python3 ns3_port/gui/build_viewer.py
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
