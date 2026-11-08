# Week 6: Moving to ns-3, and an audit that changed the conclusion

## Goal

Check whether the Python results hold in ns-3, the standard network simulator, where transmissions use a real MAC and can collide.

## What we built

**`ns3_port/scratch/laqr-sim/laqr-sim.cc`** is one ns-3.44 program that runs QLFR and LAQR over the UAN stack.

| Layer | ns-3 component |
|---|---|
| Propagation | `UanPropModelThorp` (Thorp absorption, spreading 1.5) |
| PHY | `UanPhyGen`: BPSK, 20 kbit/s, 40 kHz, SINR with interference |
| MAC | `UanMacAloha`, or `UanMacCw` (carrier sense) |
| Energy | `AcousticModemEnergyModel` + `BasicEnergySource` (Table II values) |

- **Build:** `bash ns3_port/build_ns3.sh` clones and builds ns-3.44.
- **Range calibration** (`--calib=1`): links work up to 150 m and fail from 175 m, matching the paper's R = 150 m.
- **Settings fixed on development seeds before evaluation:** holding-time step k = 0.15 s (the paper's 0.05 s is shorter than airtime plus propagation spread) and one beacon per round.

## The audit, and the error it found

The first ns-3 runs showed LAQR **beating** QLFR on delivery. A full recheck of everything showed that this was an artefact:
- With 10-second rounds, packets still in flight at the round boundary ran into the next round's 300-beacon burst and a 30 m mobility jump.
- Pending forwards were cancelled.
- QLFR's packet copies live longer (delay about 2 s), so this hit QLFR far harder: 541 cancelled forwards against LAQR's 18.

**Fix:** 20-second rounds with no cancellation. No forward is left at a round boundary any more. Both MAC evaluations were re-run (600 runs). The superseded files are kept in `ns3_port/results/superseded_10s_rounds/`.

## Corrected results ([`docs/06_ns3_port.md`](../docs/06_ns3_port.md))

| MAC | Traffic | LAQR v1 vs QLFR: ΔPDR | Lifetime |
|---|---|---|---|
| ALOHA | spread out | **−0.228** | 1.85× |
| ALOHA | simultaneous | **−0.454** | 1.96× |
| UanMacCw | spread out | −0.232 | 2.00× |
| UanMacCw | simultaneous | −0.437 | 2.11× |

**With a real MAC, LAQR v1 delivers 23–45 points less than QLFR.** The Python advantage does not survive collisions.

## Also established

- **`UanMacRc` (ns-3's reservation MAC) cannot carry multi-hop broadcast routing.** It is single-gateway and unicast-only; ns-3 aborts with "only support single GW network".
- The audit also found:
  - an over-stated claim in doc 01;
  - 20 stale survey cells;
  - our own base paper missing from the related-work draft.

  All are fixed and logged in [`docs/07_audit_and_novelty.md`](../docs/07_audit_and_novelty.md).

## Next week

Find out *why* LAQR v1 fails under collisions, and fix it.
