# Visualising the ns-3 runs

Two ways to watch the simulations.

## 1. Browser replay (no installation)

Open **`viewer.html`** in any browser. It replays three ns-3 runs side by side on the same network (100 sensors, seed 0, 6 rounds of 20 s): QLFR, LAQR with the beacon estimator, and LAQR-CA.

- **Rings** are acoustic transmissions expanding at 1,500 m/s. Coloured rings are data packets (one colour per source flow); grey rings are routing beacons.
- **Shapes:** triangles are sources on the sea floor, squares are surface sinks, and dots are sensors (fainter dots have less residual energy). A star marks a delivery at a sink.
- **Controls:**
  - Play/pause, restart and speed (0.05×–4×).
  - "Skip quiet periods", which fast-forwards through beacon-only time.
  - Show or hide beacons.
  - Side view (depth) or top view, and a time scrubber.
- **Live counters:** delivered/generated packets, data transmissions, mean delay and the lowest residual energy.

![viewer](viewer_screenshot.png)

To regenerate the viewer from new runs:

```bash
export LD_LIBRARY_PATH=/path/to/ns-3/build/lib
B=/path/to/ns-3/build/scratch/laqr-sim/ns3.44-laqr-sim
$B --protocol=qlfr --nodes=100 --seed=0 --rounds=6 --trace=ns3_port/gui/traces/qlfr.csv
$B --protocol=laqr --nodes=100 --seed=0 --rounds=6 --trace=ns3_port/gui/traces/laqr.csv
$B --protocol=laqr --ackMode=3 --ackWait=0.5 --rho=0.9999 --nodes=100 --seed=0 --rounds=6 --trace=ns3_port/gui/traces/laqr_ca.csv
python3 ns3_port/gui/build_viewer.py
```

Writing the trace does not change the simulation: the summary line printed with and without `--trace` is identical.

## 2. NetAnim (ns-3's official animator)

**`laqr_ca_netanim.xml`** is the LAQR-CA run recorded by ns-3's `AnimationInterface`. It contains:
- node positions per round;
- every UAN transmission and reception;
- per-node residual-energy counters;
- colours: sources red, sinks blue, sensors green.

NetAnim draws the x–y plane, so it shows a top view.

1. Install NetAnim (Qt). On Ubuntu: `sudo apt install qtbase5-dev qt5-qmake`, then build `netanim` from https://gitlab.com/nsnam/netanim.
2. Open the XML with **File → Open** and press Play.

To record another run, add `--anim=out.xml` to any simulator command. ns-3 must be configured with the `netanim` module; `build_ns3.sh` does this.
