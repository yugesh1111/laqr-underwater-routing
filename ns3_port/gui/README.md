# Watching the ns-3 simulations

ns-3 itself has no graphical interface: it runs in a terminal and writes results. This folder gives four ways to see what it does. The panels always compare:

| Panel | What it is |
|---|---|
| **QLFR** | The base paper (Zhou, Cao, Xiang, IEEE IoTJ 2021): the protocol we improve on |
| **LAQR v1** | Our first version: link quality from beacons. It fails under collisions |
| **LAQR-CA** | **Our protocol**: collision-aware candidate lists |

The idea in two lines: every node forwards packets toward the surface through a ranked list of neighbours (Q-learning, from QLFR). LAQR-CA decides how many neighbours each hop needs, by learning how often each one really receives data from which neighbour it hears re-forwarding first. That keeps lists just long enough even when packets collide.

## 1. Live (ns-3 running in real time), recommended for demos

```bash
bash ns3_port/build_ns3.sh /path/to/ns-3        # once: builds ns-3.44 and the simulator
python3 ns3_port/gui/live.py --ns3 /path/to/ns-3
```

1. `live.py` starts QLFR, LAQR v1 and LAQR-CA in ns-3's real-time scheduler (`RealtimeSimulatorImpl`), so one simulated second takes one real second.
2. It opens <http://localhost:8765>, where the three runs are drawn **while ns-3 computes them**. Each ring appears at the moment ns-3 simulates that transmission.
3. Six rounds take 2 minutes. Use `--rounds 1` for a 20-second demo, `--nodes 300` for a denser network, and `--protocols laqr_ca` to show only ours.

It needs only Python 3 (standard library) and a browser.

## 2. Video

**`ns3_simulation.mp4`** (68 s) is a recording of the replay viewer.
- Round 1's beacons are fast-forwarded.
- Round 1's data phase is shown in slow motion (0.12×), so you can follow packets climbing from the sea floor to the surface.
- Rounds 2–6 are fast-forwarded, while the delivery counters update.

To re-render it (Playwright with Chromium, and ffmpeg):

```bash
node ns3_port/gui/render_video.js /tmp/frames
ffmpeg -framerate 30 -i /tmp/frames/f%05d.png -c:v libx264 -pix_fmt yuv420p -crf 23 ns3_port/gui/ns3_simulation.mp4
```

## 3. Replay in the browser (no installation)

Open **`viewer.html`**. It replays three recorded runs on the same network (100 sensors, seed 0, 6 rounds of 20 s).

- **What you see:**
  - Rings are acoustic transmissions expanding at 1,500 m/s. Coloured rings are data packets (one colour per source flow); grey rings are beacons.
  - Triangles are sources on the sea floor and squares are surface sinks. Dots are sensors; fainter dots have less residual energy.
  - A star marks a delivery.
- **Controls:**
  - Play/pause, speed (0.05×–4×), and "skip quiet periods".
  - Show or hide beacons.
  - Side (depth) or top view, and a time scrubber.
- **Counters per panel:** delivered/generated, data transmissions, mean delay and the lowest residual energy.

![viewer](viewer_screenshot.png)

To rebuild it from new runs (writing the trace does not change the simulation):

```bash
B=/path/to/ns-3/build/scratch/laqr-sim/ns3.44-laqr-sim; export LD_LIBRARY_PATH=/path/to/ns-3/build/lib
$B --protocol=qlfr --nodes=100 --seed=0 --rounds=6 --trace=ns3_port/gui/traces/qlfr.csv
$B --protocol=laqr --nodes=100 --seed=0 --rounds=6 --trace=ns3_port/gui/traces/laqr.csv
$B --protocol=laqr --ackMode=3 --ackWait=0.5 --rho=0.9999 --nodes=100 --seed=0 --rounds=6 --trace=ns3_port/gui/traces/laqr_ca.csv
python3 ns3_port/gui/build_viewer.py
```

## 4. NetAnim (ns-3's official animator)

**`laqr_ca_netanim.xml`** is the LAQR-CA run recorded by ns-3's `AnimationInterface`. It contains:
- node positions;
- every UAN transmission and reception;
- residual-energy counters;
- colours: sources red, sinks blue, sensors green.

NetAnim draws the x–y plane, so it shows a top view.

1. Install NetAnim (Qt). On Ubuntu: `sudo apt install qtbase5-dev qt5-qmake`, then build `netanim` from <https://gitlab.com/nsnam/netanim>.
2. Open the XML with **File → Open**.

To record another run, add `--anim=out.xml` to any simulator command.
