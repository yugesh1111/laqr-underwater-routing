# Second simulator (journal plan, step 10)

`uwsim2.cc` is a second, independent simulator for the paper's key comparison. It shares no code with the ns-3 port (`ns3_port/scratch/laqr-sim`). It re-implements QLFR, QLFR with one retransmission (QLFR+R), LAQR-E, LAQR-E with delivery notices (LAQR-E+N) and, since 19 Dec 2026, LAQR-E full and QLFR with our add-ons, from the protocol rules, on its own event queue, channel, PHY, MAC and energy accounting. One C++17 file, no dependencies.

## What is the same as in ns-3

The scenario and the protocol rules: 300 sensors and 5 surface sinks in a 500 m cube, sources on the sea floor, 3 m/s random moves once per 20 s round, 50 rounds, one packet per source per round. 114 dB re 1 µPa source level at 40 kHz, 20 kHz band, BPSK at 20 kbit/s, 10 dB lock threshold. 63-byte data packets and 30-byte beacons and notices. 2 W to transmit, 0.5 W to receive. Q-learning reward and update, holding time 0.15 s per rank, QLFR's global list length, LAQR-E's per-hop lists from rank-attributed estimates with the survival model, sparse beacons, one retransmission after 0.5 + U(0, 1) s, and the notice at 126 dB from the receiving sink.

## What is different on purpose

| | ns-3 (UAN module) | uwsim2 |
|---|---|---|
| Interference | worst SINR during the packet, applied to every bit | packet cut into segments at every interferer arrival and departure; each segment's bit error rate applied to its own bits (`--per=min` gives the ns-3 rule) |
| ALOHA MAC | refuses a packet while transmitting; the sender retries one packet time later | queues the packet and sends it when the current transmission ends |
| Noise, loss, fading | ns-3 models | written out here: Wenz noise (shipping 0, wind 1 m/s) integrated over the band, Thorp absorption, spreading 1.5, Rician K per packet and link |
| Random draws | ns-3 | own generator: different topologies, moves, jitter and fading |

Without fading the SNR falls to the 10 dB threshold at about 155 m (noise 69 dB re 1 µPa² over the band), within the 150–175 m link range of the ns-3 runs.

## Run

```bash
cd second_sim
./run.sh                      # 240 runs: 4 protocols x 2/5/10 sources x K=9 / no fading x seeds 0-9
python3 report.py             # results/sim2_summary_eval.md, side by side with the ns-3 runs of the same cases
TAG=permin ./run.sh --per=min # the same with ns-3's worst-SINR rule
python3 report.py permin

./run_fair.sh                 # 540 runs: the fair comparison, 9 protocols (QLFR also with our notice, retries and memory)
python3 report_fair.py        # results/sim2_summary_fair.md
TAG=fair_permin ./run_fair.sh --per=min
python3 report_fair.py fair_permin
```

| Name in `--protocol` | Protocol |
|---|---|
| `qlfr`, `qlfr_r` | QLFR as published; QLFR + 1 retry |
| `qlfr_sr_n`, `qlfr_sr_n_max` | QLFR + 1 retry + sparse beacons + notice; the same without the 0.90 delivery cap on its list |
| `qlfr_all_max` | QLFR + 2 retries with suppression + progress memory + sparse beacons + notice, without the cap |
| `laqr_e`, `laqr_e_n` | LAQR-E; LAQR-E + notice |
| `laqr_full`, `laqr_full_long` | LAQR-E + notice + progress memory + 2 retries with suppression; the same with longer lists (rho 0.9999) |

Adding the new protocols did not change the four old ones: identical output before and after. `sim2_eval.csv` and `sim2_permin.csv` were made on Linux (12 Dec 2026); the same program on macOS draws other random numbers, so single runs differ (at most 2.6 points on a 10-seed mean, 0.1 on average) and only runs of one platform may be paired. `sim2_fair*.csv` are macOS runs.

One run takes 1–4 s on one core.

## Limits

It is our own code, not DESERT or Aqua-Sim, so it checks the result against a different implementation and a different interference model, not against a third party's simulator. It implements only the protocols in the table; LQ-T2OR, LQARP and QLAR run in ns-3 only.
