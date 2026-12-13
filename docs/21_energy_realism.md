# Realistic modem energy and payload (23 Nov 2026; reviewer item 4)

> **Linux rerun (13 Dec 2026).** The numbers below are from the first run, on macOS; that data is now in `ns3_port/results/macos/`. The paper uses the Linux rerun of the same scripts (`ns3_port/results/`). On Linux: against QLFR the ranking holds in every profile (+11 to +19 points, 0.76–0.89× energy per delivered packet). Against QLFR-SR with 64-byte payloads, plain LAQR-E's lead is under one point (always-awake receiver: 1 scenario higher, 1 lower), and LAQR-E+S keeps +3.4 to +3.6 points at 0.86–0.96×. Idle listening is still about 96% of the energy with an always-on receiver.

Raw data: `ns3_port/results/ns3_energy_realism.csv` (2,400 runs, `run_energy_realism.sh`). Tables: `ns3_port/results/ns3_summary_energy_realism.md` (`report_energy_realism.py`). The paper-model reference rows are the ablation runs (`ns3_ablation_final.csv`), with the same seeds, scenarios and platform.

## Question

The paper uses QLFR's power model: transmit 2 W, receive 0.5 W, nothing while idle, and 63-byte packets including the header. A reviewer can ask whether LAQR-E's ranking, and its first-node lifetime weakness, survive a real modem and a real payload.

## Setup

- Rician K = 9 (the lowest fading measured at sea), evaluation seeds 0–9, the 8 final-evaluation scenarios, ALOHA, macOS.
- Five protocols: QLFR, QLFR+R, QLFR-SR, LAQR-E, LAQR-E + retry suppression.
- Power figures come from the EvoLogics S2CM-HS product information sheet (Dec 2016, p. 1):
  - transmit 3.5 W at 200 m range;
  - receive 0.8 W (RS-232);
  - stand-by 0.5 mW.
- Four profiles (new options, all off by default; the 13 regression configurations are unchanged):

| Profile | Transmit / receive / idle | Packet | Battery |
|---|---|---|---|
| Paper (reference) | 2 W / 0.5 W / 0 | 63 bytes in total | 1 kJ |
| Payload | 2 W / 0.5 W / 0 | 64-byte payload plus the routing header (about twice as long on air) | 1 kJ |
| S2CM-HS awake | 3.5 W / 0.8 W / 0.8 W (receiver always on) | 64-byte payload plus header | 10 kJ |
| S2CM-HS stand-by | 3.5 W / 0.8 W / 0.5 mW (sleeps between packets) | 64-byte payload plus header | 10 kJ |

The comparisons are paired by seed and averaged over the 8 scenarios. "Higher / lower" counts the scenarios with a significant difference (Holm-corrected for delivery; for the ratios, the 95% CI excludes 1).

## Results against the strongest baseline, QLFR-SR

| Profile | LAQR-E: Δ delivery | J / packet | First-node life | LAQR-E + suppression: Δ delivery | J / packet | First-node life |
|---|---|---|---|---|---|---|
| Paper | +2.9 (5 of 8) | 0.98× | 1.01× | +3.8 (6 of 8) | 0.89× (7 of 8) | 1.11× |
| Payload | +0.9 (2 of 8) | 0.95× (6 of 8) | 1.06× | +3.2 (5 of 8) | 0.86× (8 of 8) | 1.13× |
| Awake | +0.2 (1 of 8) | 1.00× | 1.00× | +3.6 (4 of 8) | 0.96× (7 of 8) | 1.00× |
| Stand-by | +0.6 (2 of 8) | 0.95× (6 of 8) | 1.05× | +3.8 (5 of 8) | 0.85× (8 of 8) | 1.12× |

Against QLFR, every profile gives +11 to +19 delivery points (7–8 of 8 scenarios) at 0.76–0.88× the energy per delivered packet. Over all 4 profiles × 6 pairings × 8 scenarios (192 tests), LAQR-E is significantly lower in delivery in 2 (plain LAQR-E vs QLFR+R, one scenario each in the awake and stand-by profiles) and uses significantly more energy per packet in 5 (4 of them in the awake profile).

## Reading

1. **The ranking holds, but the margin over QLFR-SR now rests on suppression.**
   - With longer, realistic packets, plain LAQR-E's delivery lead over QLFR-SR shrinks from 2.9 to 0.2–0.9 points (1–2 of 8 scenarios).
   - LAQR-E with suppression keeps a 3.2–3.8 point lead in every profile, at 0.85–0.96× the energy.
   - **Consequence for the paper:** with realistic packets, retry suppression should be part of the proposed protocol, not an optional add-on.
2. **Longer packets hurt everyone, and QLFR most.** Delivery falls from 0.79 to 0.57 for QLFR, and from 0.91 to 0.76 for LAQR-E, because a packet twice as long collides more often under ALOHA. The gap to QLFR therefore widens, from +11 to +16 points.
3. **An always-on receiver makes lifetime a non-issue.** At 0.8 W of idle listening, idling is about 96% of the energy used (241 kJ against 8–9.5 kJ with stand-by). Every protocol's nodes die at the same time (12,300 s on 10 kJ, ratios 1.00×). Routing choices then matter for delivery and energy per packet only.
4. **With stand-by between packets, the paper's picture returns.**
   - LAQR-E's first node dies earlier than QLFR's (0.81×). QLFR delivers 18 points less, so it carries less traffic.
   - Against the protocols that deliver as much as LAQR-E does (QLFR+R, QLFR-SR), LAQR-E lasts 1.05–1.18× longer by first node, and 1.12–1.25× with suppression.
   - So the "lifetime weakness" against QLFR is the cost of delivering more, not of the routing rule.
5. **Payload length, not the power figures, changes the conclusions.** The paper's power model and the stand-by profile give almost the same ratios. The paper's 2 W / 0.5 W figures are therefore a safe proxy for a duty-cycled S2CM-HS, as long as the packet length is realistic.

## What goes into the paper

- One table (paper vs payload vs awake vs stand-by, against QLFR-SR), plus the source of the power figures.
- In the limitations: under an always-on receiver, idle listening dominates, so lifetime does not distinguish the protocols; this is a MAC duty-cycling question.
- Run the final evaluation tables with suppression enabled in LAQR-E, or report both variants side by side (decide before freezing the paper).
