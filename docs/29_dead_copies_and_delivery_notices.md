# Dead copies and delivery notices (Dec 2026)

**Short version.** We traced every transmission in ns-3 and asked a plain question: *when a whole candidate list misses a packet, what destroyed it?* The answer was not what we expected:
- **Most of the network's data transmissions carry packets that have already arrived.** In LAQR-E, 52–69% of all data transmissions start after the packet has reached a sink (2–10 sources).
- **These dead copies cause most of the collisions.** They are 45–72% of the transmissions that interfered with a hop where every candidate missed.
- **They are slow.** A dead copy is sent a median 1.5–2.6 s after the delivery, because every hop adds a holding time, an ACK wait or a retry back-off.

That makes a fix possible which only an underwater network with surface sinks has. The sink that receives a packet is a powered buoy, so it can broadcast a short **delivery notice** with the packet's id. Sound covers 500 m in a third of a second, so the notice reaches the copies that are still waiting long before they are due. A node that hears the notice never sends that packet again.

**Status (draft, tests running).** This is a development-seed result (seeds 101–103), not yet a held-out one. Section 4 has the numbers, Section 6 the risks, and Section 7 the plan.

## 1. The measurement

**Tools.**
- `scripts/anatomy_common_mode.py` classifies, for every hop where all listed candidates missed, the cause at each candidate under UanPhyGen's reception rules: deaf (transmitting), locked (already receiving), start or late interference, or out of range. It also records what the interfering transmissions were.
- `scripts/dead_copies.py` measures:
  - the dead copies;
  - how late they are;
  - where they come from;
  - how many of them a notice could have reached in time (a counterfactual).
- Both read the `L` (candidate list) and `R` (decoded copy) trace events added to `laqr-sim` for this purpose.

*Pending: the table of dead-copy shares per load is being repeated on development seeds 101–103 (`scripts/dead_copies.py`); the figures in the short version come from seeds 0–2.*

**What a dead copy is made of** (2, 5 and 10 sources, seed 0):

| Origin of the dead transmission | 2 sources | 5 sources | 10 sources |
|---|---|---|---|
| A retry by a node that had already sent the packet | 15% | 24% | 32% |
| The first send of a copy the node already held when the packet arrived | 39% | 30% | 24% |
| The first send of a copy the node received only after the delivery (from another dead copy) | 47% | 46% | 45% |

So nearly half of the dead copies breed further dead copies. A median of 23–40 distinct nodes send each packet. The "about 33 forwarders per packet" we had already reported as an observation ([doc 26](26_novelty_verification.md)) is mostly this tail.

## 2. Why it happens, and why it matters for N2

**Why the flood outlives the delivery.** Holding-time anypath suppresses a candidate only when it overhears a better-ranked forward. Candidates that cannot hear the forwarder (hidden, 85–88% of interferers are hidden from the sender) forward too, and each of their copies starts a new list. The fastest branch reaches a sink first. That arrival is the delivery, and every other branch keeps going. Each further hop costs:
- the propagation delay;
- a holding time of 0.15 s per rank;
- with a retry, a 0.5 s ACK wait plus up to 1 s of jitter.

That is why the dead copies come seconds late.

**Link to N2.** N2 measured that a hop fails up to 2.4 times more often than independent losses predict, and Theorem 2 models that common-mode floor. The anatomy shows where much of the floor comes from: 97% of whole-list misses at 10 sources involve interference, and roughly half of the interferers are dead copies. Part of the floor is therefore **self-inflicted** by the protocol's own redundancy. Section 4 tests this directly. With notices, the observed-to-independent failure ratio should fall.

## 3. Delivery notices

**Mechanism** (`--notice`, `--noticeDb`, `--noticeCensor` in `laqr-sim`).
- When a sink first receives a packet, it broadcasts a header-only notice (30 bytes, type 3) with the packet's id.
  - `--notice=1`: only the receiving sink sends it.
  - `--notice=2`: every sink sends it, using the buoys' radio link.
- A node that decodes the notice marks the packet as delivered. Then:
  - it cancels any held copy;
  - it drops later copies on arrival;
  - it does not retry the packet;
  - a copy still queued for the MAC is not sent.
- `--noticeDb` is the notice's source level. The sensors transmit at 114 dB (a 150 m range in this channel), and the sinks are powered, so we tried +6 and +12 dB. At 126 dB one notice reaches about 500 m, which is the full depth of the network.
- `--noticeCensor=1` handles a hop with no forward heard whose packet a notice reported as delivered before the ACK deadline. Such a hop gives the link estimator **no samples**: a candidate may have decoded the copy and then dropped it because of the notice, so silence says nothing about the link. This is the same censoring logic as N1. Without it, notices bias N1's estimates downwards.

**Accounting.**
- Sensor energy includes every notice the sensors receive.
- Sink energy is excluded, as in every other table: the sinks are powered surface buoys.
- Notices occupy the channel and can collide with data. The simulation includes both effects.

**Why this is specific to underwater networks with surface sinks.**
1. **The sinks are not energy-limited**, so a loud broadcast costs the sensors nothing to send.
2. **The sinks share a radio link**, so any sink can announce a delivery made at another.
3. **The copy flood is slow relative to sound**: seconds of holding and back-off per branch against a third of a second for the notice to cross the network. In a terrestrial network with millisecond hops and no powered sink above every node, the race would not be won this way.

## 4. Results on development seeds

**Screen** (192 runs, [summary](../ns3_port/results/ns3_notice_dev_summary.md)): with a +12 dB notice from the receiving sink, LAQR-E uses 0.74–0.95× the sensor energy in all 24 seed, load and channel cases. Lifetime is 1.2–1.5×, and delivery rises 7–10 points at 10 sources on every seed. At the sensors' own level (114 dB) notices change nothing.

**Equal energy against QLFR's best fixed list length:** *pending (`run_notice_frontier_dev.sh`, in progress).*

**Common-mode floor with and without notices:** *pending (`run_notice_corr_dev.sh`).*

## 5. Prior art: what is known and what is not

**Known, and cited as such:**
- **Stopping forwarders once the destination has the data**, in terrestrial opportunistic routing. ExOR's batch map and MORE's batch acknowledgement (Chachulski et al., SIGCOMM 2007, [10.1145/1282380.1282400](https://doi.org/10.1145/1282380.1282400)) end a batch once the destination has it.
- **Anti-packets / immunity in delay-tolerant networks.** "Epidemic routing with immunity" (Mundur, Seligman, Lee, IEEE MILCOM 2008, [10.1109/MILCOM.2008.4753334](https://doi.org/10.1109/MILCOM.2008.4753334)) and similar schemes spread a "delivered" record to purge buffered copies.
- **Surface buoys as a radio-linked, multi-sink receive tier.** SurOpp (Liu, Ji, Guan, Yu, Chen, ACM WUWNet 2016, [10.1145/2999504.3001102](https://doi.org/10.1145/2999504.3001102)) makes all buoys forwarding candidates and moves forwarding coordination onto the buoys' radio interface.
- **Duplicate suppression by overhearing:**
  - in holding-time and pressure routing: DBR, HydroCast, VAPR;
  - from a forwarder's acknowledgement: OVAR and LQ-T2OR's FIB.
- **Sinks sending at high power for set-up beacons**, for example APCDBRP (JMSE 2023).

**Not found** (web search, OpenAlex; the COMST 2021 survey *Reliable Data Collection Techniques in UWSNs* is the remaining check):
1. A measurement showing that in underwater anypath routing most data transmissions, and most of the collisions behind whole-list misses, are copies of already-delivered packets.
2. A per-packet acoustic delivery notice sent down from the surface sinks to cancel those copies.
3. The interaction with link learning: a notice silences candidates, so an implicit-ACK estimator must treat a notice-censored hop as unobserved.
4. The link between the copies and the common-mode loss floor (Section 4, if it holds on held-out seeds).

**So the honest claim** is not "cancelling redundant copies is new". It is:
- **(a)** the measurement and diagnosis;
- **(b)** a surface-sink notice that exploits two underwater facts, powered sinks and a copy flood slower than sound;
- **(c)** the estimator censoring that keeps N1 unbiased under it;
- **(d)** the evidence on whether this beats what list sizing alone can reach (Section 4).

## 6. Risks and open checks

- **Development seeds only so far** (3 seeds). Every number here must be repeated on held-out seeds 0–9 before it goes into the paper or a slide.
- **Source level.** The +12 dB notice is what makes it work; at the sensors' own level (+0 dB) it does nothing. A real buoy modem can usually transmit well above a battery sensor's level, but we should state the assumed margin and show the curve against it.
- **Notice loss.** Notices can collide and be missed. They are a best-effort optimisation: a missed notice leaves a node exactly as it is without notices.
- **MAC.** The implementation raises the PHY level only for ALOHA, where the packet goes to the PHY at once. A CSMA-style MAC needs a per-packet power field.
- **Packet size.** We used the 30-byte protocol header; a real notice needs only the source and packet id (about 6 bytes). Our energy cost is therefore an over-estimate.
- **Literature.** Read the SurOpp full text and the COMST 2021 survey before claiming (b).

## 7. Plan

1. Finish the development tests above.
2. If they hold, freeze the configuration (receiving sink, +12 dB, with or without notice censoring) and run the held-out evaluation on seeds 0–9: all 8 scenarios, both channel settings.
3. Only then add it to the paper and slides.
