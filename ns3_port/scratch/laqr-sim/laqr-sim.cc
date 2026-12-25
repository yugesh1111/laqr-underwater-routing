/*
 * laqr-sim: QLFR, LAQR, LAQR-CA and DBR over the ns-3 UAN stack.
 *
 * Protocols (--protocol, --ackMode):
 *   qlfr          Q-learning anypath routing (Zhou, Cao, Xiang, IEEE IoTJ 2021): reward Eq.
 * (5)-(7), update Eq. (8), holding time tau(n) = k (n - 1), overhearing suppression (Alg. 1),
 * global list length adapted from the end-to-end PDR against P_th (Sec. IV-D). laqr          QLFR +
 * link quality p_hat learned from beacon sequence-number gaps (EWMA beta), a reward term -w_lq (1 -
 * p_hat), and per-hop lists: the smallest L with 1 - prod(1 - p_eff) >= rho. laqr --ackMode=3
 * LAQR-CA: p_eff learned from rank-attributed implicit ACKs (see CheckList). dbr Depth-based
 * routing (Yan, Shi, Cui 2008), beaconless baseline.
 *   qlar          QLAR (Li, Wu, Zhu, Ren, JMSE 2025), single-path Q-learning baseline.
 *   lqarp         LQARP (Liu et al., IEEE IoTJ 2026), single-path, model link quality.
 *   lqt2or        LQ-T2OR (Xie et al., IEEE TGCN 2026), FIB holding-time OR with LNB-2 void risk.
 *   --retx=N      implicit-ACK retransmission, available to every protocol.
 *
 * Stack: UanPhyGen (BPSK, UanPhyPerCommonModes, SINR with interference), UanPropModelThorp,
 *        UanNoiseModelDefault, UanMacAloha or UanMacCw (--mac), AcousticModemEnergyModel +
 * BasicEnergySource. Rounds (--roundS): nodes move (3-D random walk; sources stay on the floor,
 * sinks at the surface), beacon in [0, helloWindow), run one Q-update, then every source sends one
 * packet within dataJitter seconds.
 *
 * Output: one CSV line of metrics on stdout and one "key=value" diagnostics line on stderr.
 * Optional: --trace (event log for ns3_port/gui), --anim (NetAnim XML), --realtime (wall-clock
 * pacing),
 *           --calib (two-node link-range calibration).
 */
#include "ns3/core-module.h"
#include "ns3/energy-module.h"
#include "ns3/mobility-module.h"
#include "ns3/netanim-module.h"
#include "ns3/network-module.h"
#include "ns3/uan-module.h"

#include <algorithm>
#include <array>
#include <cmath>
#include <cstring>
#include <deque>
#include <fstream>
#include <iostream>
#include <map>
#include <memory>
#include <random>
#include <set>
#include <sstream>
#include <string>
#include <tuple>
#include <unordered_map>
#include <vector>

using namespace ns3;

/**
 * Thorp path loss plus random fading (off unless --fadingK >= 0 or --shadowDb > 0).
 *
 * UanChannel asks the propagation model for the path loss once per transmission and receiver, and
 * the PHY uses that value both for the packet's own SINR and as interference at that receiver, so a
 * draw here is a per-packet, per-receiver block fade that collisions see consistently.
 *  - small-scale fading: power gain g with E[g] = 1, Rician with factor K (K = 0: Rayleigh), drawn
 *    independently for every packet and receiver; or, with --fadeCorrS = Tc > 0, time-correlated: each
 *    (unordered) link keeps its scattered component, which evolves as a Gauss-Markov process with
 *    correlation exp(-dt / Tc) between successive packets, so a fade lasts about Tc seconds and a retry
 *    can meet the same fade. The marginal distribution is the same Rician K either way;
 *  - shadowing: log-normal, sigma dB, one value per (unordered) link and round, so it is shared by
 *    both directions and redrawn as the nodes move.
 * The draws come from a dedicated generator seeded by the run seed, so runs stay reproducible and
 * the other random streams of the simulation are untouched.
 */
class UanPropModelThorpFading : public UanPropModelThorp
{
  public:
    UanPropModelThorpFading(double k,
                            double shadowDb,
                            double roundS,
                            uint32_t seed,
                            const std::vector<std::vector<float>>* trace = nullptr,
                            double traceFs = 0,
                            double corrS = 0)
        : m_k(k),
          m_shadowDb(shadowDb),
          m_roundS(roundS),
          m_seed(seed),
          m_rng(seed * 2654435761u + 97u),
          m_trace(trace),
          m_traceFs(traceFs),
          m_corrS(corrS)
    {
    }

    double GetPathLossDb(Ptr<MobilityModel> a, Ptr<MobilityModel> b, UanTxMode mode) override
    {
        double loss = UanPropModelThorp::GetPathLossDb(a, b, mode);
        if (m_trace)
        {
            // measured fading replayed in time (--fadeTrace): each link (both directions) gets its own
            // hydrophone and time offset in the recording, then follows the recorded gain as the
            // simulation clock runs, wrapping at the end of the recording
            uint32_t i = a->GetObject<Node>()->GetId(), j = b->GetObject<Node>()->GetId();
            uint64_t key = (uint64_t(std::min(i, j)) << 32) | std::max(i, j);
            auto it = m_link.find(key);
            if (it == m_link.end())
            {
                std::mt19937_64 h(key * 0x9E3779B97F4A7C15ull + m_seed * 7919ull + 13ull);
                uint64_t c = h() % m_trace->size();
                it = m_link.emplace(key, std::make_pair(c, h() % (*m_trace)[c].size())).first;
            }
            const auto& col = (*m_trace)[it->second.first];
            uint64_t off = it->second.second;
            auto at = uint64_t(Simulator::Now().GetSeconds() * m_traceFs);
            double g = std::max(double(col[(off + at) % col.size()]), 1e-6);
            loss -= 10.0 * std::log10(g);
        }
        else if (m_k >= 0)
        {
            // Rician: h = sqrt(K/(K+1)) + sqrt(1/(K+1)) * CN(0,1); g = |h|^2, E[g] = 1
            std::normal_distribution<double> n01(0.0, 1.0);
            double los = std::sqrt(m_k / (m_k + 1.0));
            double sc = std::sqrt(1.0 / (2.0 * (m_k + 1.0)));
            double re, im;
            if (m_corrS > 0)
            {
                // time-correlated (--fadeCorrS): the link's scattered component follows a Gauss-Markov
                // process; both directions share it, and a link starts from the stationary distribution
                uint32_t i = a->GetObject<Node>()->GetId(), j = b->GetObject<Node>()->GetId();
                uint64_t key = (uint64_t(std::min(i, j)) << 32) | std::max(i, j);
                double now = Simulator::Now().GetSeconds();
                auto it = m_fade.find(key);
                if (it == m_fade.end())
                {
                    it = m_fade.emplace(key, LinkFade{sc * n01(m_rng), sc * n01(m_rng), now}).first;
                }
                else if (now > it->second.t)
                {
                    double r = std::exp(-(now - it->second.t) / m_corrS);
                    double w = std::sqrt(1.0 - r * r) * sc;
                    it->second.re = r * it->second.re + w * n01(m_rng);
                    it->second.im = r * it->second.im + w * n01(m_rng);
                    it->second.t = now;
                }
                re = los + it->second.re;
                im = it->second.im;
            }
            else
            {
                re = los + sc * n01(m_rng);
                im = sc * n01(m_rng);
            }
            double g = std::max(re * re + im * im, 1e-12);
            loss -= 10.0 * std::log10(g);
        }
        if (m_shadowDb > 0)
        {
            uint32_t i = a->GetObject<Node>()->GetId(), j = b->GetObject<Node>()->GetId();
            auto r = static_cast<uint64_t>(Simulator::Now().GetSeconds() / m_roundS);
            uint64_t key = (uint64_t(std::min(i, j)) << 40) ^ (uint64_t(std::max(i, j)) << 20) ^ r;
            std::mt19937_64 h(key * 0x9E3779B97F4A7C15ull + m_seed);
            std::normal_distribution<double> sh(0.0, m_shadowDb);
            loss += sh(h);
        }
        return loss;
    }

  private:
    double m_k, m_shadowDb, m_roundS;
    uint32_t m_seed;
    std::mt19937 m_rng;
    const std::vector<std::vector<float>>* m_trace;
    double m_traceFs;
    double m_corrS; // coherence time of the time-correlated Rician fading (0: independent per packet)

    struct LinkFade
    {
        double re, im, t; // scattered component and the time it was last updated
    };

    std::unordered_map<uint64_t, LinkFade> m_fade;
    std::unordered_map<uint64_t, std::pair<uint64_t, uint64_t>> m_link; // link -> (hydrophone, offset)
};

/** Measured gain over time, one column per hydrophone (data/uwa_channels_sample/<site>_wideband_gain.csv:
 * time_s, hydrophone_1, ...; each column divided by its mean). Returns the sampling rate. */
static double
LoadFadeTrace(const std::string& path, std::vector<std::vector<float>>& cols)
{
    std::ifstream f(path);
    NS_ABORT_MSG_IF(!f, "cannot open --fadeTrace " << path);
    std::string line;
    std::getline(f, line); // header
    std::vector<double> t;
    while (std::getline(f, line))
    {
        std::stringstream ss(line);
        std::string cell;
        std::getline(ss, cell, ',');
        t.push_back(std::stod(cell));
        size_t c = 0;
        while (std::getline(ss, cell, ','))
        {
            if (cols.size() <= c)
            {
                cols.emplace_back();
            }
            cols[c++].push_back(std::stof(cell));
        }
    }
    NS_ABORT_MSG_IF(t.size() < 2 || cols.empty(), "empty --fadeTrace " << path);
    return double(t.size() - 1) / (t.back() - t.front());
}

// ------------------------------------------------------------------------------------------ header
class LaqrHeader : public Header
{
  public:
    uint8_t type{0};    // 0 = hello, 1 = data, 2 = forwarding intent beacon (LQ-T2OR)
    uint8_t attempt{0}; // the sender's attempt for this packet (0 = first): high nibble of type
    uint32_t src{0}, pktId{0}, sender{0}, txseq{0};
    float v{0}, depth{0}, energy{0};
    // Optional 4-byte field (flag bit 0x08 of the type byte), used only by the LQARP and LQ-T2OR
    // baselines, so every other protocol's packets keep their size: LQARP carries the sender's
    // number of feasible forwarding neighbours, LQ-T2OR data carries the sender's distance to the
    // nearest sink.
    bool hasAux{false};
    float aux{0};
    std::vector<uint32_t> plist;
    // --goneIds: packets the sender knows were delivered (4 bytes each: source and sequence number). Their number shares the
    // count byte of the candidate list, so a header without them keeps its size and content.
    std::vector<uint32_t> goneList;

    static TypeId GetTypeId()
    {
        static TypeId tid = TypeId("LaqrHeader").SetParent<Header>().AddConstructor<LaqrHeader>();
        return tid;
    }

    TypeId GetInstanceTypeId() const override
    {
        return GetTypeId();
    }

    uint32_t GetSerializedSize() const override
    {
        return 1 + 4 * 4 + 3 * 4 + (hasAux ? 4 : 0) + 1 + 4 * plist.size() + 4 * goneList.size();
    }

    static uint32_t F2U(float f)
    {
        uint32_t u;
        std::memcpy(&u, &f, 4);
        return u;
    }

    static float U2F(uint32_t u)
    {
        float f;
        std::memcpy(&f, &u, 4);
        return f;
    }

    void Serialize(Buffer::Iterator i) const override
    {
        i.WriteU8(uint8_t((type & 0x07) | (hasAux ? 0x08 : 0x00) |
                          (std::min<uint8_t>(attempt, 15) << 4)));
        i.WriteHtonU32(src);
        i.WriteHtonU32(pktId);
        i.WriteHtonU32(sender);
        i.WriteHtonU32(txseq);
        i.WriteHtonU32(F2U(v));
        i.WriteHtonU32(F2U(depth));
        i.WriteHtonU32(F2U(energy));
        if (hasAux)
        {
            i.WriteHtonU32(F2U(aux));
        }
        NS_ABORT_MSG_IF(!goneList.empty() && (plist.size() > 15 || goneList.size() > 15), "--goneIds: at most 15 ids and candidates");
        i.WriteU8(static_cast<uint8_t>(plist.size() | (goneList.size() << 4)));
        for (const auto* l : {&plist, &goneList})
        {
            for (auto id : *l)
            {
                i.WriteHtonU32(id);
            }
        }
    }

    uint32_t Deserialize(Buffer::Iterator i) override
    {
        uint8_t b = i.ReadU8();
        type = b & 0x07;
        hasAux = (b & 0x08) != 0;
        attempt = b >> 4;
        src = i.ReadNtohU32();
        pktId = i.ReadNtohU32();
        sender = i.ReadNtohU32();
        txseq = i.ReadNtohU32();
        v = U2F(i.ReadNtohU32());
        depth = U2F(i.ReadNtohU32());
        energy = U2F(i.ReadNtohU32());
        if (hasAux)
        {
            aux = U2F(i.ReadNtohU32());
        }
        uint8_t n = i.ReadU8();
        plist.resize(n & 0x0f);
        goneList.resize(n >> 4);
        for (auto* l : {&plist, &goneList})
        {
            for (auto& id : *l)
            {
                id = i.ReadNtohU32();
            }
        }
        return GetSerializedSize();
    }

    void Print(std::ostream& os) const override
    {
        os << "type=" << int(type) << " src=" << src << " pkt=" << pktId << " sender=" << sender;
    }
};

// ------------------------------------------------------------------------------------------ params
struct Params
{
    std::string protocol{"qlfr"}; // qlfr | laqr | dbr
    std::string trace{
        ""}; // event trace for the HTML viewer (positions, transmissions, deliveries, energy)
    std::string anim{""}; // NetAnim XML output
    bool realtime{
        false}; // run in wall-clock time (ns-3 RealtimeSimulatorImpl), for the live viewer
    uint32_t nSensors{100}, nSources{5}, nSinks{5}, rounds{50}, seed{1};
    double area{500}, R{150}, speed{3}, roundS{20}, helloWindow{6.0}, dataJitter{3.5}, k{0.15};
    uint32_t freshRounds{1}, helloEvery{1};
    double gamma{0.8}, alpha{0.5}, eIni{1000}, psiT{2}, psiR{0.5};
    // Realistic-modem sensitivity (off by default): power drawn while idle/listening (W), and a
    // fixed data payload with the routing header added on top (bytes; 0 = the 63-byte total of the
    // paper's runs)
    double psiIdle{0.0};
    uint32_t payloadBytes{0};
    double pdrTh{0.90};
    uint32_t listLen0{3}, listLenMax{8};
    uint32_t fixedL{
        0}; // QLFR: > 0 fixes the global list length (no adaptation), for trade-off curves
    double beta{0.05}, rho{0.99}, wLq{0.25}, prior{0.9};
    // Drain-aware ranking (LAQR-E+L): > 0 lowers candidate j's score by drainW * (u_j / mean u -
    // 1), where u = energy already used (from the residual energy carried in every header and
    // beacon) and the mean is over the sender's fresh down-depth neighbours. Spreads forwarding off
    // the most-drained relays.
    double drainW{0};
    // Fading channel (off by default): Rician factor K (< 0: no small-scale fading; 0: Rayleigh)
    // and log-normal shadowing sigma in dB (0: none). See UanPropModelThorpFading.
    double fadingK{-1}, shadowDb{0};
    double rangeCut{0}; // --rangeCut: packets from farther than this (m) are not received; 0 = off
    double fadeCorrS{0}; // coherence time of the Rician fading, s (0: independent per packet)
    std::string fadeTrace{""}; // measured gain series replayed per link (overrides fadingK)
    // Data-driven beacon suppression (LAQR-E+S): > 0 makes a node skip a scheduled beacon if it has
    // sent a data packet within the last suppressHello rounds (1 = this round only), because that
    // packet already refreshed its neighbours' entries. Busy relays stop beaconing; quiet nodes
    // beacon as before.
    uint32_t suppressHello{0};
    bool resetP{true};
    int ackMode{
        0}; // 0: beacon estimator; 3: LAQR-CA implicit ACKs; 4: LAQR-CB (3 + bias correction)
    double qForget{0.9}; // ackMode 4: per-round forgetting factor of the overhearing counts
    double qMin{0.2};    // ackMode 4: floor on the overhearing rate used for the correction
    // ackMode 5 (LAQR-CC): correlation-calibrated list rule. Each sender learns an exponent theta
    // with P(hop fails) = prod(1 - p_eff)^theta from its own implicit ACKs (theta < 1: candidates
    // fail together), and sizes lists so that prod(1 - p_eff)^theta <= 1 - rho.
    double betaC{0.05};                   // ackMode 5: EWMA rate of the hop-level statistics
    double thetaMin{0.25}, thetaMax{1.5}; // ackMode 5: clamp on the learned exponent
    uint32_t minHopSamples{20};           // ackMode 5: hops observed before theta is used
    // Marginal-utility list rule (LAQR-MU): > 0 replaces the rho target. Candidate j (in Q order)
    // is added only while the hop failure it removes, miss * p_eff(j), is worth at least lambda.
    // Every hop then buys reliability at the same price, which is the Lagrangian optimum of
    // "maximise delivery for a given number of listed candidates" under independent losses.
    double lambda{0.0};
    // Coordinated candidate sets (LAQR-CO): > 0 skips a candidate j when, among packets whose first
    // overheard forward came from an already-listed candidate a, j was also overheard forwarding
    // (a duplicate: j did not hear a) more often than this rate. Learned per pair from the same
    // overheard forwards as the implicit ACKs; no extra packets.
    double coord{0.0};
    double betaDup{0.1}; // EWMA rate of the pairwise duplicate estimate
    // LAQR-A: learned link-survival model. Each sender learns g(a), the reception rate of
    // candidates last heard a rounds ago relative to those heard this round, from the same
    // rank-attributed implicit ACKs, and uses p_eff * g(age) in the list rule. Lets the protocol
    // beacon rarely (--helloEvery, --freshRounds) without listing neighbours that have moved away.
    bool ageModel{false};
    uint32_t ageOnly{0}; // 1: from data packets a node learns only g(age); the link itself comes from beacons (no per-link estimate)
    // LAQR-E adaptive beaconing: > 0 makes a node beacon every round (instead of every helloEvery
    // rounds) while its learned survival of one-round-old entries, g(1), is below this threshold.
    // Mobility is roughly symmetric, so stale neighbours for i mean i is stale for them.
    double adaptBeacon{0.0};
    // While in that fast mode a node also trusts only neighbours heard this round, and (adaptRetx)
    // re-broadcasts once when no forward is overheard: its implicit ACKs tell it the hop failed.
    bool adaptRetx{false};
    // LAQR-TS: Bayesian censored bandit. Each link keeps a Beta(a, b) posterior of its data-plane
    // reception, updated from the rank-attributed samples with forgetting tsForget (so it tracks
    // mobility). Lists are built from Thompson samples: candidates are ranked by Q + tsW * p~ and
    // sized with p~, so uncertain (rarely sampled, censored) candidates are tried in proportion to
    // the chance that they are good.
    bool thompson{false};
    double tsForget{0.95}; // per-sample forgetting of the Beta counts
    double tsW{0.5};       // weight of the sampled link quality in the ranking
    double ackWait{1.0};   // listen time after the last candidate's holding time (s)
    // QLAR baseline (Li, Wu, Zhu, Ren, J. Mar. Sci. Eng. 13(12) 2374, 2025): single-path Q-learning
    // with an entropy-weighted reward of residual energy, distance advance and link expiration time
    // (LET), LET-adaptive hello interval T_H = tau * min LET, implicit-ACK retransmission. Values
    // the paper gives: alpha 0.9, gamma 0.3, tau 0.3. Values it leaves open are parameters here.
    double qlarAlpha{0.9}, qlarGamma{0.3}, qlarTau{0.3};
    double qlarRmax{2.0},
        qlarRmin{-1.0}; // rewards for "next hop is a sink" / "next hop has no neighbours"
    double qlarHmin{10.0}, qlarHmax{80.0}; // bounds on the adaptive hello interval (s)
    uint32_t qlarPosBytes{24};             // hello carries 3-D position and velocity (6 floats)
    double qlarHoleWait{2.0}; // routing hole: cache the packet and retry after this (s)
    uint32_t qlarHoleTries{5};
    double qlarRange{150}; // communication range R in LET (Eq. 6) and the initial Q-values (Eq. 13)
    // 1: the action set is the neighbours that advance toward the sink (all neighbours if none
    // does). The paper does not restrict it; without the restriction packets loop in 100-500 node
    // networks (0.4% delivery on a development run), so the restricted reading is the default.
    bool qlarAdvance{true};
    // 1: after a missed implicit ACK the retransmission goes to the next-best neighbour (a reading
    // in QLAR's favour; the paper does not say whether the same next hop is retried)
    bool qlarReselect{false};
    bool qlarSinkRetx{
        true}; // literal reading: a sink hop, never implicitly ACKed, is resent up to the limit
    // LQARP baseline (Liu, Zhou, Ji, Qu, Qiao, IEEE IoTJ 13(17) 39561, 2026): single-path
    // Q-learning. Candidates: shallower, in range, model SNR above the detection threshold (Eqs.
    // 29-33). Reward R = c_ene c_del c_nei / c_lin (Eqs. 34-41), update Eq. (16). The paper's
    // link table comes from Bellhop; here it is the mean SNR of this simulator's own channel
    // (Thorp + noise), i.e. the true mean link quality. alpha = 0.9 is the paper's; gamma is not
    // given. Details and every reading we had to choose: docs/baselines/lqarp_lqt2or_notes.md.
    double lqarpAlpha{0.9}, lqarpGamma{0.9};
    double lqarpPsuccMax{1.0 - 1e-12}; // c_lin = log(1/P_succ) -> 0 as P_succ -> 1: floor
    // LQ-T2OR baseline (Xie, Shen, Wang, Sun, Yan, Wang, IEEE TGCN 10, 3527, 2026): holding-time
    // opportunistic routing with a forwarding intent beacon (FIB), a fast naive-Bayes void-risk
    // estimator (LNB-2, Eqs. 13-22) and slow Q-learning with a cost reward and risk barrier (Eqs.
    // 23-30); exponential holding time (Eqs. 31-37). Defaults are the paper's Table I.
    double t2Alpha{0.1}, t2Gamma{0.9}, t2G{1.0};
    double t2PhiMax{6.0}, t2Eta{0.5}, t2Kappa{1e-6};
    double t2A1{0.33}, t2A2{0.33}, t2A3{0.33}, t2B1{0.5}, t2B2{0.5};
    double t2Pi0{0.5}, t2GammaW{1.13}, t2AlphaRvr{0.5};
    double t2Delta{0.1}, t2Theta{1.0}, t2Mu0{1.0}, t2Mu1{4.0};
    // not given in the paper (our choices, see the notes)
    double t2Rho{0.5};       // effective downstream link threshold for K3
    double t2Beta{0.5};      // LNB-2 tracking step beta_t
    double t2EminFrac{0.05}; // E_min as a fraction of the initial energy
    double t2VbarRate{0.1};  // EWMA rate of the local V benchmark
    uint32_t t2Bins{4}, t2BinSamples{50}; // equal-frequency bins from the first samples per node
    // Gauss-Markov mobility (velocity memory gmAlpha per round; 0 = the default random walk). RMS
    // speed stays --speed. QLAR's own evaluation uses Gauss-Markov with tuning parameter 0.85.
    double gmAlpha{0.0};
    double betaD{0.2}; // ackMode 3: EWMA rate of data-plane samples
    uint32_t minDataSamples{
        3}; // ackMode 3: per-link samples before pd replaces the calibrated beacon estimate
    uint32_t retx{0}; // implicit-ACK retransmissions allowed per hop (any protocol)
    // Self-tuning reliability target (LAQR-E2): > 0 is the target rate of failed hops (no forward
    // overheard, lists without a sink). Each node moves log10(1 - rho_i) by -rhoEta * (observed -
    // target) per hop, within [rhoMin, rhoMax]: lists lengthen where hops fail more often than
    // targeted (e.g. under fading) and shorten where they do not. Uses only the implicit ACKs the
    // estimator already collects.
    double adaptRho{0}, rhoMin{0.95}, rhoMax{0.995}, rhoEta{0.05};
    double retxJitter{
        0}; // > 0: add U(0, retxJitter) s to the implicit-ACK timeout (desynchronises retries)
    // Spurious-retry suppression (off by default). A pending retransmission is cancelled when the
    // sender has overheard a SHALLOWER node transmit the same packet (header depth < own depth),
    // which proves the packet already progressed. 1: check at the usual retry time; 2: also defer
    // the decision by suppressWait seconds to give such a transmission time to be overheard.
    uint32_t retxSuppress{0};
    // Loss-cause-aware retry backoff (off by default). The random part of the retry timer only helps if the copy was
    // lost in a collision; after a fade there is nothing to wait out. With retryBusy = N > 0 the sender decides at the
    // end of the listening window and then backs off U(0, retxJitter) * min(1, b / N) s, where b is the number of
    // other packets it decoded in the last retryBusyS seconds. Uses only what the node overhears anyway.
    double retryBusy{0}, retryBusyS{1.0};
    // Overload protection (off by default). Open copies (--openRetry) and quick retries help while the channel is mostly idle; with
    // many packets in the air they only add collisions, which cause more retries. A node counts the other packets it decoded in the
    // last retryBusyS seconds (b). --calm=N: with b >= N its copies are closed (only an empty list is still sent open).
    // --loadBack=N: the random part of the retry timer is U(0, retxJitter) * max(1, b / N).
    // --calmWait=w: with b >= N of --calm, the sender also listens w seconds longer before it retries.
    // --calmAll=1: b counts every data copy decoded, not only different packets. --expBack=1: the random part of the retry timer
    // doubles with every retry of a copy. --stepRetx=n (-1 = off): a node that took a packet by stepping in on an open copy sends
    // at most n retries of it, so that an open copy cannot start several full-strength branches.
    double calm{0}, loadBack{0}, calmWait{0};
    uint32_t calmAll{0}, expBack{0};
    int32_t stepRetx{-1};
    // Audible-slot holding time (1 = QLFR's k (n - 1)): a better-ranked sensor that candidate j cannot hear counts
    // holdHidden slots instead of 1, because waiting for it can never suppress j's copy. Sinks keep a full slot.
    double holdHidden{1.0};
    // 1 = node drift and packet start times have their own random streams, so two protocols run with the same seed see the
    // same movement and traffic (0 = one stream for everything: the same seed shares only the initial placement)
    uint32_t sharedWorld{0};
    // rankLink > 0: LAQR ranks candidates by Q - rankLink * (1 - p_eff), with p_eff the learned data-plane link estimate that
    // already sizes the list, so a candidate that really receives gets an earlier holding slot (0 = rank by Q only, as QLFR).
    double rankLink{0.0};
    // Progress-aware suppression (0 = QLFR's Alg. 1: any overheard copy cancels a pending forward). 1 = a pending
    // forward is cancelled only by a copy from a node shallower than the sender of the copy being held, i.e. only if
    // the packet has moved on; a copy from the same sender or from further back leaves the hold running.
    uint32_t holdProgress{0};
    // Floor-aware list stop (Theorem 2): stop adding candidates once Q <= floorEta * pi / (1 - pi),
    // with pi the sender's online common-mode floor estimate (0 = off); estimates below floorPiMin
    // are ignored.
    double floorEta{0};
    double floorPiMin{0.0};
    // Audibility gating: 1 = a candidate stays silent if it cannot hear a better-ranked sensor.
    uint32_t gate{0};
    // With --gate: 1 = the sender's retry of a declined copy releases the candidate.
    uint32_t gateRelease{0};
    // Progress memory: 1 = a candidate ignores a copy if it has already heard the packet sent from
    // a node shallower than this copy's sender (the packet is ahead; the copy is a stale retry).
    uint32_t progressMemory{0};
    // --strictRetx=1: the retry count of a packet is kept when a round ends while the packet is still on its way. With 0 (all
    // results up to December 2026) it is reset, so such a packet can get up to --retx more retries from the same node.
    uint32_t strictRetx{0};
    // --earlyRetry=theta (0 = off): the sender need not wait for the last candidate's slot. With a_s the learned
    // probability that rank s is heard forwarding (the rank-attributed estimate) and pi = --earlyPi the share of hops
    // that fail for all candidates at once (Theorem 2's floor), silence up to rank r leaves
    //   P(no forward will follow) = [pi + (1 - pi) Q_L] / [pi + (1 - pi) Q_r],  Q_r = prod_{s <= r} (1 - a_s).
    // It decides at the first rank where this reaches theta. Ranks whose slot has not come give no link samples.
    double earlyRetry{0}, earlyPi{0.05};
    // --rankInv=x (0 = off): candidate score Q - x k / a_j. If the sender tries j before l, the expected delay is lower
    // exactly when D_j + k / a_j < D_l + k / a_l (D = remaining delay, k = slot), by exchanging two neighbours in the
    // list. Q stands for the remaining delay; --rankTime=v (m/s) uses depth / v instead of Q.
    double rankInv{0}, rankTime{0};
    // --sinkRetry=1: with delivery notices, a sender that listed a sink and heard neither a forward nor a notice
    // retries (0: a hop with a sink in its list is never retried). Any protocol.
    uint32_t sinkRetry{0};
    // --voidLast=1: a beacon carries one flag (in the attempt bits, unused in beacons) that says "every shallower neighbour I
    // hear is itself a dead end, or I hear none"; flagged candidates go to the end of the list. --rankTime needs this: depth
    // alone does not show a dead end, the Q-value does.
    uint32_t voidLast{0};
    // --answer (0 = off, holding-time anypath only): a listed candidate that will not forward says so, instead of leaving the
    // sender to retry. 1: it knows from a notice that the packet has been delivered, and passes the notice on (type 3).
    // 2: also, when the sender repeats a packet the candidate has already forwarded or heard from further up, it answers
    // "ahead" (type 4). Both are 30-byte headers at sensor power, sent in the candidate's answer slot (--answerSlot times the
    // number of better-ranked candidates) unless another answer is heard first. The sender takes an answer as a forward.
    uint32_t answer{0};
    double answerSlot{0.05};
    // --noticeLast=N: each notice also names the last N packets delivered to any sink (4 bytes each: source and sequence
    // number), so a missed notice is repaired by the next one. The sinks share deliveries over their radio link.
    uint32_t noticeLast{0};
    // --sinkShare=0: no radio link between the sinks; each names only the last N packets that it decoded itself
    uint32_t sinkShare{1};
    // --shadowRounds=n: a link keeps its shadowing value for n rounds (1 = new value every round)
    uint32_t shadowRounds{1};
    // Delivery notices (off by default): when a sink first receives a packet it broadcasts a short notice with the
    // packet's id; a node that hears one never sends that packet again. 1 = the receiving sink sends it, 2 = every
    // sink sends it (sinks share deliveries over their radio link), staggered by noticeGap. noticeDb: source level
    // of the notice (0 = txPowerDb); surface sinks are powered, so their transmissions cost no sensor energy.
    uint32_t notice{0};
    double noticeDb{0}, noticeGap{0.02};
    // --noticeFar=1: --rangeCut, the base paper's maximal range R, holds for the sensors' modems only. How far a buoy's notice carries
    // then follows from --noticeDb alone.
    uint32_t noticeFar{0};
    uint32_t noticeCensor{0}; // 1 = a hop whose packet was reported delivered before its deadline gives no samples
    uint32_t noticeRepeat{0}; // each sink's notice is sent this many more times, noticeRepeatGap apart
    double noticeRepeatGap{0.25};
    // --noticeRelay=W (0 = off): delivery notices travel back down. A notice reaches one hop below the buoys, but the copies that
    // are still being retried are further down. A node that has sent the packet itself and hears for the first time that it was
    // delivered, from a node above it, repeats the notice once (30-byte header, sensor power) after W * (1 - g / R) + U(0, W/4) s,
    // g = its depth below the announcer: the deepest listener comes first. It stays silent if it hears relayCount relays from its
    // own depth or deeper first, or if its last send is so long ago that no retry of that hop can still be waiting.
    double noticeRelay{0};
    uint32_t relayCount{1};
    // LAQR-E v5, time-to-buoy field (--route=1, off by default; docs/38). Shallower is not the same as closer to a buoy: with v4,
    // half of the useless copies come from nodes near the surface but out of reach of every buoy. Here a node learns the time D_i
    // a packet still needs from it to a buoy, by Q-learning on every packet it overhears from a neighbour j,
    //     Q_i(j) <- (1 - alpha) Q_i(j) + alpha (-(qHop + c / p_ij) - D_j),   D_i = -max_j Q_i(j)   (c = routeC, 0: k),
    // and sends it in the V field. The energy field of the header (not used by LAQR) carries the round in which a buoy started the
    // value; values older than routeAge rounds are not used, so wrong values die out instead of circulating. Candidates are the
    // neighbours with a smaller remaining time than the sender (not: the shallower ones), best first, up to listGap s behind the best.
    // Without any valid neighbour the depth rule is used (routeFallback = 1). Buoys beacon every round.
    uint32_t route{0}, routeAge{2}, routeFallback{1}, routeLink{0};
    double routeAlpha{1}, routeC{0}, listGap{0};
    // --helloWave=w (0 = off): beacons go from the surface down, at (w depth / area + (1 - w) U) of the hello window, so that a
    // value started by a buoy can reach the sea floor within one round.
    double helloWave{0};
    // Open retries (--openRetry=a, 0 = off; docs/38). The list holds the neighbours known when a copy is sent, but with moving nodes
    // and sparse beacons many of them are out of range by then, while other nodes further along decode the copy and stay silent
    // because they are not listed. From the a-th retry of a copy on, every node that is ahead of the sender (by the V field of the
    // header with --route, else by depth) and has not sent the packet may take it. It waits until the slots of the listed nodes have
    // passed, then openSpan (1 - depth gain / R) + U(0, openSpan / 4) s, and stands down as soon as it hears the packet again.
    // The attempt number and depth are in the header already, so nothing is added to a packet. openEmpty = 1: a node with an empty list
    // sends an open copy at once instead of dropping the packet.
    // openHeard = c > 0: only for a rare packet, that is, a node steps in only if it has heard at most c different nodes send it.
    // openFirst = 1: the first copy is open as well.
    // openSparse = N > 0: a sender that has heard N or more neighbours lately opens one copy later. Whether a copy is open is
    // one bit of the header (the top bit of the attempt number, which never exceeds 7 here).
    uint32_t openRetry{0}, openEmpty{0}, openHeard{0}, openFirst{0}, openSparse{0};
    double openSpan{0.4};
    // --retryHeard=c (0 = off): no retry of a packet that this node has heard c or more different nodes send. Many copies are on
    // the way then, and most of such retries are for packets that have already arrived.
    uint32_t retryHeard{0};
    // --sinkAgain=g (s, 0 = off): a buoy that decodes another copy of a packet already delivered repeats its notice, at most once every
    // g s for a packet. Without this, a branch that reaches a buoy late hears nothing and spends all its retries.
    double sinkAgain{0};
    // --answerAlive=1: with --answer=2, a node says "already further up" only if that is likely true: it heard the packet from further
    // up after sending it, or it still has retries left itself. Without this a node whose own branch has died also stops the sender.
    // --answerOpen=1: an open retry (--openRetry) may also be answered "delivered" by nodes that are not on its list, after the slots
    // of the listed ones and a random time up to openSpan.
    uint32_t answerAlive{0}, answerOpen{0};
    // --helloTarget=M (0 = off, then --helloEvery holds): each round a node beacons with probability min(1, M / D), where D is the
    // number of different nodes it has heard in the last 4 rounds, so that everyone hears about M beacons a round at any density.
    // Buoys beacon every round.
    double helloTarget{0};
    // --t2Recover=1: gives LQ-T2OR the recovery parts of LAQR-E v5 that fit a protocol without a candidate list. A node does not take
    // or resend a packet that it knows was delivered (--notice, --goneIds) or that it has heard from further up (--progressMemory,
    // --retxSuppress), waits up to --retxJitter s before a retry, and names delivered packets in its data (--goneIds). Open copies
    // and answers need a list; in LQ-T2OR every receiver closer to a buoy may already take the packet.
    bool t2Recover{false};
    // Errors of cheap sensor nodes, the same for every protocol on a seed. --depthErr=X: the depth gauge of every sensor is off by a
    // constant drawn from N(0, X m). --clockErr=X: there is no common clock: every node's beacon time is off by a constant of up
    // to +-X s (10 with rounds of 20 s: beacons anywhere in the round, also among the data packets).
    double depthErr{0}, clockErr{0};
    // --thin=N (0 = off): a node that has heard fewer than N different neighbours lately is in a thin area and is generous: its
    // copies are open from the thinOpen-th copy on (0 = the first) and it never declines a copy by --gate. All other nodes follow
    // --openRetry and --gate. With --helloDense=N such a node also beacons every round.
    uint32_t thin{0}, thinOpen{0};
    // --goneIds=N (0 = off): every data packet names up to N packets its sender knows were delivered (learned in the last
    // goneAge seconds, newest first), so the news spreads with the traffic itself. It fills spare room in the fixed-size packet
    // first; ids that do not fit make the packet longer.
    uint32_t goneIds{0};
    double goneAge{15};
    // --helloDense=N (0 = off): with sparse beacons (--helloEvery > 1), a node that heard fewer than N neighbours in the last
    // freshRounds rounds beacons every round: in a thin, moving network old entries cost more than the beacons.
    uint32_t helloDense{0};
    // --perPacket=1: print the delay of every delivered packet, so two protocols can be compared on the same packets
    uint32_t perPacket{0};
    // With --gate: gate only the sender's first N attempts (0 = all). N = retx leaves the last
    // attempt open, so a copy is never declined when no retry is left to release it.
    uint32_t gateAttempts{0};
    double suppressWait{0.5};
    // Reaction to change (off by default). At the start of round killRound, a fraction killFrac of
    // the non-source sensors (chosen with a separate random stream, so nothing before the event
    // changes) and, if killSink = 1, one sink stop transmitting and receiving for the rest of the
    // run.
    uint32_t killRound{0};
    double killFrac{0.0};
    uint32_t killSink{0}; // number of surface sinks that fail at killRound
    // Meandering-current mobility (off by default; Caruso, Paparella, Vieira, Erol, Gerla, INFOCOM
    // 2008). Horizontal drift follows the stream function psi = -tanh[(y - B(t) sin(k(x - ct))) /
    // sqrt(1 + k^2 B(t)^2 cos^2(k(x - ct)))], B(t) = A + eps cos(w t), with the paper's A = 1.2, c
    // = 0.12, k = 2 pi / 7.5, w = 0.4, eps = 0.3. One meander wavelength spans the area (periodic
    // in x, jet along the middle in y); --speed is the jet's peak speed. Depth follows a random
    // walk at mcmVz m/s.
    uint32_t mcm{0};
    double mcmVz{0.1};
    // Node types (--deploy=1, off by default; docs/36). Sinks are moored buoys and do not move. Sources are anchored to the sea
    // floor and do not move. Every other sensor hangs on a cable above its own anchor: the meandering current (peak speed
    // --current) tilts the cable by moorTilt * (local speed / peak speed)^2, so the sensor swings around its place and dips. A
    // share floatShare of them has no cable and drifts with the current at a constant depth. nMobile sensors are vehicles with
    // their own propulsion: they run at mobileSpeed towards random points of the volume; with mobileSrc = 1 they are the first
    // sources instead of relays. Positions change every moveStep seconds, not once per round.
    uint32_t deploy{0}, nMobile{0}, mobileSrc{1};
    // LAQR-E, Q-learning of the remaining time (--qTime, off by default; docs/36). The value V_i is minus the time in seconds
    // a packet at node i still needs to reach a buoy, and the action value of candidate j is
    //     Q_i(j) <- (1 - alpha) Q_i(j) + alpha (-(qHop + k / p_ij) + V_j),
    // with the learned link quality p_ij. Lists are ordered by Q. 1: V_i = max_j Q_i(j). 2: V_i is the expected time over the
    // whole list, retries included. V starts at -depth / 250, a node without a candidate has V = -qDead, and buoys have V = 0.
    // Forwarding only goes upwards, so the values are free of cycles and need no discount. V travels in QLFR's own V field.
    // qGamma < 1 discounts only what was learned on top of the depth: V_j is replaced by F_j + qGamma (V_j - F_j) with
    // F_j = -depth_j / 250. qGamma = 0 is the fixed rule --rankTime=250 (plus a constant).
    // qLink = 1: p_ij in the Q-values comes from beacons; the links learned from data only choose which candidates enter the
    // list when there are more than --listMax of them. 0: the learned links do both.
    // qNow = 1: the list is ordered with the newest link estimates and values at the moment of sending, and the learning rate
    // smooths V_i instead of every Q_i(j) (the link estimates are averages already).
    uint32_t qTime{0}, qLink{0}, qNow{0};
    double qHop{0.1}, qDead{30}, qAlpha{0.5}, qGamma{1};
    double current{0.3}, moorTilt{15}, floatShare{0}, mobileSpeed{2}, moveStep{5};
    // Routing hole (off by default): no sensor is placed in, or can move into, a sphere of radius
    // holeR (m) at the centre of the volume.
    double holeR{0};
    bool cutHolds{
        false}; // cancel pending forwards at round end (true reproduces the flawed first runs)
    std::string mac{"aloha"}; // aloha | cw
    uint32_t cw{10}, maxAttempts{20};
    double cwSlot{0.02};
    uint32_t dataBytes{63},
        helloBytes{30}; // data ~ 500 bits as in the Python model; hello = header only
    double txPowerDb{114},
        rxThreshDb{10}; // 114 dB re uPa at 40 kHz: link cutoff 150-175 m (calibrated)
    double fcHz{40000}, bwHz{20000}, rateBps{20000};
};

/** Thorp, or Thorp plus fading when --fadingK >= 0 or --shadowDb > 0. */
static std::vector<std::vector<float>> g_fadeTrace;
static double g_fadeFs = 0;

static Ptr<UanPropModel>
MakePropModel(const Params& P)
{
    if (!P.fadeTrace.empty())
    {
        if (g_fadeTrace.empty())
        {
            g_fadeFs = LoadFadeTrace(P.fadeTrace, g_fadeTrace);
        }
        return CreateObject<UanPropModelThorpFading>(-1.0, P.shadowDb, P.roundS * std::max(1u, P.shadowRounds), P.seed, &g_fadeTrace,
                                                     g_fadeFs);
    }
    if (P.fadingK < 0 && P.shadowDb <= 0)
    {
        return CreateObject<UanPropModelThorp>();
    }
    return CreateObject<UanPropModelThorpFading>(P.fadingK,
                                                 P.shadowDb,
                                                 P.roundS * std::max(1u, P.shadowRounds),
                                                 P.seed,
                                                 nullptr,
                                                 0.0,
                                                 P.fadeCorrS);
}

constexpr uint8_t OPEN_BIT = 8; // --openRetry: top bit of the attempt number in a data packet's header

struct Nbr
{
    double V{0}, depth{0}, energy{0};
    uint32_t lastRound{0};
    double p{0.9};
    int64_t lastSeq{-1};
    double pd{0.0}; // ackMode 3: data-plane delivery estimate from rank-attributed implicit ACKs
    uint32_t nd{0}; // number of data-plane samples behind pd
    // ackMode 4: how often this node overhears the neighbour's data transmissions. The neighbour's
    // beacons carry its transmission counter, so the counter jump between two consecutive beacons
    // is the number of data packets it sent in between; dataHeard counts how many of those we
    // decoded.
    int64_t beaconSeq{-1};
    uint32_t beaconRound{0};
    uint32_t dataHeard{0};
    double qHeard{0}, qSent{0}; // exponentially forgotten counts
    double ba{1}, bb{1};        // LAQR-TS: Beta posterior of data-plane reception (uniform prior)
    double gtR{0}, gtS{0}; // diagnostic only: true receptions / data packets listed on this link
    // diagnostic only: true receptions / listings on this link counted only when every
    // better-ranked candidate truly failed (the quantity the rank-attributed records target at q =
    // 1)
    double gtCR{0}, gtCS{0};
    // QLAR: position and velocity carried by the neighbour's last hello, and when it was heard
    bool hasPos{false};
    Vector pos{0, 0, 0}, vel{0, 0, 0};
    double tPos{0};
    bool deadEnd{false}; // --voidLast: flag of the neighbour's last beacon
    double epoch{-1000}; // --route: round in which a buoy started the neighbour's value
    double nFeasible{0}; // LQARP: the neighbour's advertised number of feasible forwarders
};

/// LQ-T2OR: one node's LNB-2 statistics (three evidence features K1, K2, K3).
struct Lnb2
{
    bool ready{false};                               // bin edges fixed
    std::array<std::vector<double>, 3> edges;        // inner bin edges per feature
    std::array<std::vector<double>, 3> n1, n0, th;   // success/failure counts, tracked theta
    std::vector<std::pair<std::array<double, 3>, int>> buf; // labelled samples before edges exist
};

struct NodeState
{
    bool sink{false};
    Ptr<UanNetDevice> dev;
    Ptr<ConstantPositionMobilityModel> mob;
    Ptr<energy::BasicEnergySource> src;
    uint32_t txseq{0};
    double V{0};
    std::map<uint32_t, Nbr> nbr;
    std::map<uint32_t, double> Q;
    std::set<uint64_t> forwarded;
    std::map<uint64_t, EventId> answers; // --answer: answers waiting for their slot
    double depthOff{0}, clockOff{0};                    // --depthErr, --clockErr
    std::deque<std::pair<double, uint64_t>> goneRecent; // --goneIds: (time, packet) learned as delivered, newest first
    std::map<uint64_t, std::pair<EventId, uint32_t>> relays; // --noticeRelay: waiting relay, relays heard from its depth or deeper
    std::set<uint64_t> gone; // packets a delivery notice has reported as delivered: never sent again
    std::map<uint64_t, EventId> held;
    std::map<uint64_t, float> heldFrom; // --holdProgress: depth of the sender of the copy being held
    double obsRate{1.0},
        predRate{1.0}; // ackMode 3: node-level observed vs beacon-predicted delivery
    // ackMode 5: EWMAs over this node's hops (lists without a sink) of: no forward heard, the
    // overhearing rate of the expected first forwarder, and the independent failure prediction
    double ccNoHeard{0}, ccQ{1}, ccFind{0}, theta{1};
    // coordination: (first forwarder a, later candidate b) -> rate at which b also forwarded
    std::map<std::pair<uint32_t, uint32_t>, double> dupRate;
    // LAQR-A: EWMA of the implicit-ACK sample y by neighbour age in rounds (-1 = no sample yet)
    std::vector<double> ageY = std::vector<double>(16, -1.0);
    int64_t lastDataRound{-1000}; // last round in which this node transmitted a data packet
    double rhoX{-1.30103};        // self-tuning target: log10(1 - rho_i), starts at rho = 0.95
    Vector vel{0, 0, 0};          // own velocity (navigation system); Gauss-Markov state
    std::map<uint64_t, uint32_t> holeTries; // QLAR: retries of a packet cached at a routing hole
    std::map<uint64_t, std::set<uint32_t>>
        qlarFailed; // QLAR reselect: next hops that missed this packet
    bool fast{
        false}; // adaptive beaconing: this node's information goes stale (g(1) below threshold)
    uint32_t ccN{0};
    // diagnostic only (mixture test): the same observables as ackMode 5, used to learn a
    // common-mode floor pi so that P(hop fails) = pi + (1 - pi) prod(1 - p_eff)
    double mxNoHeard{0}, mxQ{1}, mxFind{0}, mxPi{0};
    uint32_t mxN{0};
    std::map<uint64_t, uint32_t> retxDone; // retransmissions already used per packet (--retx)
    std::set<std::pair<uint64_t, uint32_t>> heardFwd; // (packet, forwarder) overheard by this node
    std::set<uint64_t> heardShallower; // --retxSuppress: packets overheard from a shallower node
    std::deque<std::pair<double, uint64_t>> recent; // --retryBusy: (time, packet) of data decoded lately
    // packet -> (shallowest depth it was heard transmitted from, by which node)
    std::map<uint64_t, std::pair<float, uint32_t>> ahead;
    // --gate: packets this node declined as a candidate, with the sender whose copy it declined
    std::map<uint64_t, uint32_t> gatedFrom;
    bool dead{false}; // --killRound: this node failed
    double epoch{-1000}; // --route: round in which a buoy started this node's value
    // LQ-T2OR
    Lnb2 lnb;
    std::set<std::pair<uint64_t, uint32_t>> fibHeard; // (packet, hop sender) FIBs overheard
    std::map<uint64_t, std::pair<uint32_t, double>> t2Win; // own hop: FIB winner and its V
    std::set<uint64_t> fibSent;                             // sinks: packets already answered
    double vbar{0};
    bool vbarInit{false};
    // --mac=cw with louder notices: the notice may wait in the MAC's one-packet buffer, so the PHY stays at
    // the notice level until that transmission starts (no other packet can enter the buffer meanwhile)
    bool noticeHigh{false};
    double normalDb{0};
    uint64_t txStarts{0};
};

// ------------------------------------------------------------------------------------------
// simulation
class LaqrSim
{
  public:
    explicit LaqrSim(const Params& p)
        : P(p),
          rng(p.seed * 7919u + 13u),
          tsRng(p.seed * 104729u + 7u)
    {
    }

    void Build();
    void Run();
    void Report() const;

  private:
    Params P;
    std::mt19937 rng;
    std::mt19937 moveRng{P.seed * 16807u + 29u};    // --sharedWorld: node drift
    std::mt19937 trafficRng{P.seed * 69621u + 31u}; // --sharedWorld: packet start times
    std::mt19937
        tsRng; // LAQR-TS: separate stream, so sampling does not perturb mobility or traffic
    std::map<uint32_t, double> tsDraw; // LAQR-TS: this list's Thompson sample per candidate

    double BetaSample(double a, double b)
    {
        double x = std::gamma_distribution<double>(a, 1.0)(tsRng);
        double y = std::gamma_distribution<double>(b, 1.0)(tsRng);
        return x + y > 0 ? x / (x + y) : 0.5;
    }

    NodeContainer nodes;
    std::vector<NodeState> S;
    std::map<Ptr<NetDevice>, uint32_t> devIndex;
    uint32_t round{0}, listLen{3}; // listLen: QLFR's global candidate-list length
    std::map<uint64_t, double> t0, delivered;

    // metrics and diagnostics
    uint32_t gen{0}, dataTx{0}, helloTx{0}, helloSkipped{0}, sendFails{0}, helloRx{0}, dataRx{0},
        candRx{0}, voidDrops{0};
    uint32_t retxTx{0}, ackOk{0}, ackFail{0}, holdsCut{0};
    double listSum{0};

    // estimator validation (--ackMode=3): ground truth of which candidates decoded each copy
    std::set<std::tuple<uint32_t, uint64_t, uint32_t>> gtRecv; // (sender, packet, receiver)
    double gtN{0}, gtY{0}, gtYc{0}, gtT{0}, allN{0}, allT{0}, fnNotFwd{0}, fnMissed{0}, fpOther{0};
    // diagnostic only: hop-level failure (no listed candidate decoded) observed vs predicted from
    // independent marginals, using the list rule's estimates and the true per-link rates
    double hopN{0}, hopMiss{0}, hopPredRule{0}, hopPredTrue{0};
    // diagnostic only (conditional-estimator test): at ranks >= 1 of lists without a sink,
    // positions where every better-ranked candidate truly failed: true reception there, and the
    // same link's true marginal rate; raw (and q-corrected) records at ranks >= 1; hop failure
    // predicted from per-link conditional truth, from the raw records and from the q-corrected
    // records
    double cN{0}, cT{0}, cMarg{0}, recN1{0}, recY1{0}, recYc1{0}, recT1{0};
    double hopPredCond{0}, hopPredRaw{0}, hopPredCB{0};
    // mixture test, by list length L (index 1..8, lists without a sink): hops, observed misses,
    // prediction from true marginals, from the rule's estimates, and the online mixture prediction
    std::array<double, 9> bN{}, bMiss{}, bMarg{}, bRule{}, bMix{};
    double hopPredMix{0}, piSum{0};
    // retry test (--retx > 0), by list length: first attempts on lists without a sink (hops, true
    // failures), and retries of truly failed first attempts (hops, true failures, counting only
    // receivers that had not decoded the packet before the retry); spurious retries are sent
    // although a listed candidate decoded the first attempt (its forward was missed)
    std::array<double, 9> a0N{}, a0F{}, a1N{}, a1F{};
    double spurious{0};
    uint32_t killed{0}; // --killRound: nodes failed at the event
    std::map<std::pair<uint32_t, uint64_t>, std::set<uint32_t>> rtPrior;
    double thetaSum{0}, thetaN{0}; // ackMode 5: mean learned exponent over hops
    double dupHeard{0}, dupN{0};
    double fastRounds{0}, g1Sum{0}, g1N{0}; // adaptive beaconing diagnostics   // later-ranked
                                            // candidates heard forwarding after the first

    // visual output
    std::ofstream tr;                         // --trace
    std::unique_ptr<AnimationInterface> anim; // --anim
    uint32_t energyCounter{0};

    double Now() const
    {
        return Simulator::Now().GetSeconds();
    }

    bool InHole(const Vector& v) const
    {
        double h = P.area / 2;
        return P.holeR > 0 &&
               (v.x - h) * (v.x - h) + (v.y - h) * (v.y - h) + (v.z - h) * (v.z - h) <
                   P.holeR * P.holeR;
    }

    // Meandering current: dimensionless velocity at (X, Y), time tau (central differences of psi)
    static void McmVel(double X, double Y, double tau, double& u, double& v)
    {
        const double A = 1.2, c = 0.12, k = 2 * M_PI / 7.5, w = 0.4, eps = 0.3, d = 1e-4;
        double B = A + eps * std::cos(w * tau);
        auto psi = [&](double x, double y) {
            double ph = k * (x - c * tau);
            return -std::tanh((y - B * std::sin(ph)) /
                              std::sqrt(1 + k * k * B * B * std::cos(ph) * std::cos(ph)));
        };
        u = -(psi(X, Y + d) - psi(X, Y - d)) / (2 * d);
        v = (psi(X + d, Y) - psi(X - d, Y)) / (2 * d);
    }

    double Depth(uint32_t i) const
    {
        double z = S[i].mob->GetPosition().z;
        return P.depthErr > 0 && !S[i].sink ? std::max(0.1, z + S[i].depthOff) : z;
    }

    double Energy(uint32_t i) const
    {
        return S[i].sink ? P.eIni : S[i].src->GetRemainingEnergy();
    }

    double Ce(double e) const
    {
        return 1.0 - e / P.eIni;
    }

    bool Fresh(uint32_t i, const Nbr& n) const
    {
        // a node in fast mode (adaptive beaconing) trusts only neighbours heard this round
        return (P.adaptBeacon > 0 && S[i].fast) ? n.lastRound == round : Fresh(n);
    }

    bool Fresh(const Nbr& n) const
    {
        return n.lastRound + P.freshRounds > round; // heard within the last freshRounds rounds
    }

    double U()
    {
        return std::uniform_real_distribution<double>(0, 1)(rng);
    }

    void StartRound();
    void Move();
    void InitDeploy();
    void MoveDeploy(double dt);
    void UpdateQTime();
    double QTimeTarget(uint32_t i, uint32_t j);
    enum Kind : uint8_t
    {
        FIXED,
        MOORED,
        FLOATING,
        MOBILE
    };
    std::vector<Kind> kind;                         // --deploy: type of each node
    std::vector<Vector> rest;                       // --deploy: moored: place with a vertical cable; mobile: next waypoint
    std::mt19937 deployRng{P.seed * 48271u + 37u}; // --deploy: own stream, the same for every protocol
    std::vector<Vector> traced;                     // --deploy: position last written to the trace
    double maxSwing{0};
    void SendHello(uint32_t i);
    void UpdateQ();
    bool DeadEnd(uint32_t i) const; // --voidLast
    void GenerateData();
    void EndRound();
    std::vector<uint32_t> PriorityList(uint32_t i);
    void SendData(uint32_t i, uint32_t src, uint32_t pktId);
    void Transmit(uint32_t i, Ptr<Packet> pkt, uint32_t attempt, bool isData);
    void Fire(uint32_t j, uint64_t key);
    void RetryDecide(uint32_t i, uint64_t key, bool firstRx);
    uint32_t RecentOthers(uint32_t i, uint64_t key);

    /// Holding-time anypath protocols, which the candidate-side duplicate filters apply to.
    bool HoldingTimeAnypath() const
    {
        return P.protocol == "laqr" || P.protocol == "qlfr";
    }

    /// Records that node j heard packet `key` sent from depth `depth` by node s, and returns true
    /// if j had already heard it from another node shallower than s (the packet is ahead of s).
    bool HeardAhead(uint32_t j, uint32_t s, uint64_t key, float depth);

    /// Candidate-side duplicate filters (progress memory, audibility gating with retry release).
    /// Returns true if candidate j must not hold and forward this copy from sender s.
    bool DropAsDuplicate(uint32_t j,
                         uint32_t s,
                         uint64_t key,
                         const LaqrHeader& h,
                         std::vector<uint32_t>::const_iterator pos,
                         bool behind);
    double floorStops{0}, gatedOut{0}, gateReleased{0}, gateCleared{0};

    /// Audibility gating at candidate j (zero overhead: j's own neighbour table only). A
    /// better-ranked sensor is "hidden" from j if it is not a fresh entry in that table, so j could
    /// not overhear its forward and holding-time suppression cannot prevent a duplicate.
    /// Returns true if j may hold and forward:
    ///   gate 1: no better-ranked sensor is hidden;
    ///   gate 2: the top-ranked sensor is not hidden;
    ///   gate 3: at most one better-ranked sensor is hidden.
    /// Sinks never forward and are skipped.
    bool MayForward(uint32_t j,
                    const std::vector<uint32_t>& list,
                    std::vector<uint32_t>::const_iterator pos) const
    {
        uint32_t hidden = 0;
        bool first = true;
        for (auto it = list.begin(); it != pos; ++it)
        {
            if (S[*it].sink)
            {
                continue;
            }
            auto nb = S[j].nbr.find(*it);
            bool h = nb == S[j].nbr.end() || !Fresh(j, nb->second);
            if (h && (P.gate == 1 || (P.gate == 2 && first)))
            {
                return false;
            }
            hidden += h ? 1 : 0;
            first = false;
        }
        return P.gate < 3 || hidden <= P.gate - 2;
    }

    double holdsKept{0};                   // --holdProgress: holds a copy from behind did not cancel
    double retryBackSum{0}, retryBackN{0}; // --retryBusy: mean backoff
    double retrySuppressed{0}, retrySent{0}, retrySentSpurious{0}, suppressedSpurious{0};
    bool Receive(Ptr<NetDevice> dev, Ptr<const Packet> pkt, uint16_t proto, const Address& from);
    void LearnLink(Nbr& n, double ok);
    void LearnOverhearing(Nbr& n, uint32_t beaconTxseq);
    double Overhearing(const Nbr& n) const;
    void CheckList(uint32_t i,
                   uint64_t key,
                   std::vector<uint32_t> list,
                   std::vector<uint32_t> ages,
                   uint32_t slots);
    double Survival(uint32_t i, uint32_t age) const;

    uint32_t Age(const Nbr& n) const
    {
        return round - n.lastRound;
    }

    double Peff(uint32_t i, uint32_t j);
    double PeffLink(uint32_t i, uint32_t j);

    // QLAR
    bool Qlar() const
    {
        return P.protocol == "qlar";
    }

    double SinkDist(const Vector& p) const;
    double Let(uint32_t i, const Nbr& n) const;
    int64_t QlarNextHop(uint32_t i, uint64_t key);
    void QlarHello(uint32_t i);
    std::array<uint32_t, 6> qlarDist{};
    double rhoSum{0}, rhoN{0}; // mean self-tuned rho over hops
    uint32_t qlarHoleCached{0}, loopDrops{0}, retxExhausted{0}, exhaustedNoRx{0};
    uint32_t rangeCutDrops{0}; // --rangeCut
    // packet fate (diagnostic): packets whose holder gave up (retries exhausted), and those whose
    // holder gave up, or cancelled a retry, while a gated candidate still held its declined copy
    std::set<uint64_t> fateExhausted, fateGateHeld, fateSuppHeld;
    uint32_t gatedOnLast{0}; // copies declined on the sender's last attempt (never releasable)
    uint32_t gateOpened{0};  // candidates that would have been gated on an open attempt
    uint32_t candBehind{0};  // candidate copies of packets already heard ahead of their sender
    // (candidate, better-ranked sensor) pairs seen at reception, and those hidden from the
    // candidate (not fresh in its neighbour table): how often holding-time suppression cannot work
    double pairsN{0}, pairsHidden{0};

    bool GateHeld(uint32_t i, uint64_t key) const
    {
        for (const auto& n : S)
        {
            auto g = n.gatedFrom.find(key);
            if (g != n.gatedFrom.end() && g->second == i)
            {
                return true;
            }
        }
        return false;
    }

    static constexpr double kNoNbr = -1000.0; // advertised V of a node without neighbours

    // ---- model link quality (LQARP's link table, LQ-T2OR's p_ij): the mean of this simulator's
    // own channel, without interference. Cached per round (positions change only at round start).
    Ptr<UanPropModelThorp> thorp;
    Ptr<UanNoiseModelDefault> noise;
    UanTxMode txMode;
    std::vector<double> fadeDb{0.0}; // fixed sample of the fading/shadowing gain (dB)
    std::map<uint64_t, double> snrCache, pCache;
    double MeanSnrDb(uint32_t a, uint32_t b);
    double LinkP(uint32_t a, uint32_t b);

    bool Lqarp() const
    {
        return P.protocol == "lqarp";
    }

    bool Lqt2or() const
    {
        return P.protocol == "lqt2or";
    }

    // LQARP
    uint32_t LqarpFeasible(uint32_t i);
    int64_t LqarpNextHop(uint32_t i);
    double lqarpZeroReward{0}, lqarpDecisions{0};

    // LQ-T2OR
    double SinkDistOf(uint32_t i) const
    {
        return S[i].sink ? 0.0 : SinkDist(S[i].mob->GetPosition());
    }

    bool T2Fresh(uint32_t i, uint32_t j) const
    {
        auto it = S[i].nbr.find(j);
        return it != S[i].nbr.end() && Fresh(i, it->second) && !S[j].dead;
    }

    bool T2Void(uint32_t j) const;                    // Eq. (3)
    std::vector<uint32_t> T2Candidates(uint32_t i);   // Eq. (12)
    double T2MaxQ(uint32_t i, const std::vector<uint32_t>& c) const;
    std::array<double, 3> T2Evidence(uint32_t i, uint32_t j); // Eq. (17)
    double T2PNoVoid(uint32_t i, const std::array<double, 3>& x) const; // Eqs. (19)-(21)
    void T2Learn(uint32_t i, const std::array<double, 3>& x, int y);    // Eq. (22)
    double T2Phi(double p) const;                                       // Eq. (29)
    double T2Reward(uint32_t i, uint32_t j, double pNoVoid, bool ok);    // Eqs. (23)-(28)
    double T2FibAir() const;
    double T2Guard() const;
    double T2Tobs() const;
    void T2Receive(uint32_t j, uint32_t s, uint64_t key, const LaqrHeader& h);
    void T2Fire(uint32_t j, uint64_t key, uint32_t s);
    void T2SendFib(uint32_t j, uint64_t key, uint32_t hopSender);
    void SendNotice(uint32_t k, uint64_t key, uint32_t via);
    void TxStarted(uint32_t k);
    bool Gone(uint32_t i, uint64_t key);
    uint32_t noticeTx{0}, noticeRx{0}, goneDrops{0}, noticeCensored{0};
    uint32_t deadEndLast{0}; // --voidLast: dead-end candidates moved to the end
    uint32_t earlyRetries{0}, sinkRetries{0}; // --earlyRetry, --sinkRetry: retries they caused
    // why a candidate that decoded the copy was not heard, for every retry that was sent although one did (diagnostic
    // only): it had forwarded after this copy, had forwarded before it, held it still, dropped it on a notice, or stood down
    // because it heard another copy; and retries sent after the packet had reached a sink
    void ScheduleAnswer(uint32_t j, uint64_t key, uint8_t type, const std::vector<uint32_t>& list, bool open);
    void SendAnswer(uint32_t j, uint64_t key, uint8_t type);
    void LearnGone(uint32_t j, uint64_t key);
    void NoticeHeard(uint32_t j, uint32_t s, uint64_t key, float depth, bool fresh); // --noticeRelay
    void SendRelay(uint32_t j, uint64_t key);
    bool RouteValid(uint32_t i, uint32_t j, const Nbr& n) const; // --route
    double RouteCost(uint32_t i, uint32_t j);
    void LearnRoute(uint32_t i, uint32_t j, bool restart);
    void UpdateRoute(uint32_t i);
    std::vector<uint32_t> RouteList(uint32_t i);
    /// How far a packet has come, seen in the header of a copy (smaller = further): remaining time, or depth without --route.
    float Ahead(const LaqrHeader& h) const
    {
        return P.route ? -h.v : h.depth;
    }
    double AheadOwn(uint32_t i) const
    {
        return P.route ? -S[i].V : Depth(i);
    }
    uint32_t routeLists{0}, routeFallbacks{0};
    uint32_t FreshCount(uint32_t i) const;
    void AddGoneIds(uint32_t i, LaqrHeader& h);
    bool Thin(uint32_t i) const
    {
        return P.thin > 0 && FreshCount(i) < P.thin;
    }
    bool OpenCopy(uint32_t i, const std::vector<uint32_t>& list, uint32_t attempt) const;
    bool MayStepIn(uint32_t j, const LaqrHeader& h) const;
    uint32_t SendersHeard(uint32_t i, uint64_t key) const;
    uint32_t retryCrowded{0}, calmClosed{0};
    std::map<std::pair<uint32_t, uint64_t>, double> noticeAt; // --sinkAgain: (buoy, packet) -> time of its last notice
    uint32_t noticesAgain{0};
    uint32_t openHeld{0}, openSent{0}, openEmptySent{0};
    std::set<std::pair<uint32_t, uint64_t>> steppedIn; // diagnostic
    uint32_t relaysSent{0}, relaysCancelled{0}, relaysFailed{0}, denseHellos{0}, goneIdsSent{0}, goneIdsNew{0};
    uint32_t answersGone{0}, answersAhead{0}, answersFailed{0};
    std::deque<uint64_t> recentDelivered; // --noticeLast: newest first
    std::map<uint32_t, std::deque<uint64_t>> recentAt; // --sinkShare=0: the same for each sink alone
    uint32_t whyMissed{0}, whyBefore{0}, whyHeld{0}, whyGone{0}, whyStood{0}, retryDead{0}, dataDead{0};
    std::map<std::pair<uint32_t, uint64_t>, double> lastSend, fwdTime; // (node, packet): last send; first forward
    /// Number of candidate slots the sender waits for before it decides on a retry (--earlyRetry; else the whole list).
    uint32_t EarlySlots(uint32_t i, const std::vector<uint32_t>& list);
    void T2Check(uint32_t i, uint64_t key);
    void T2Retry(uint32_t i, uint64_t key);
    uint32_t fibTx{0}, t2Wins{0}, t2NoWin{0}, t2Y1{0}, t2Y0{0};
    double t2PSum{0}, t2PN{0};
};

void
LaqrSim::Build()
{
    listLen = P.fixedL > 0 ? P.fixedL : P.listLen0;
    uint32_t N = P.nSensors + P.nSinks;
    nodes.Create(N);
    S.resize(N);

    MobilityHelper mh;
    mh.SetMobilityModel("ns3::ConstantPositionMobilityModel");
    mh.Install(nodes);
    std::uniform_real_distribution<double> ux(0, P.area);
    for (uint32_t i = 0; i < N; ++i)
    {
        S[i].sink = i >= P.nSensors;
        S[i].mob = nodes.Get(i)->GetObject<ConstantPositionMobilityModel>();
        double z = S[i].sink ? 0.0 : (i < P.nSources ? P.area : ux(rng));
        Vector v(ux(rng), ux(rng), z);
        while (!S[i].sink && InHole(v)) // only with --holeR > 0, so the default draws are unchanged
        {
            v = Vector(ux(rng), ux(rng), i < P.nSources ? P.area : ux(rng));
        }
        S[i].mob->SetPosition(v);
    }
    if (P.deploy)
    {
        InitDeploy();
    }
    if (P.depthErr > 0 || P.clockErr > 0)
    {
        std::mt19937 er(P.seed * 69621u + 17u); // separate stream: everything else stays the same
        for (uint32_t i = 0; i < N; ++i)
        {
            S[i].depthOff = std::normal_distribution<double>(0, 1)(er) * P.depthErr;
            S[i].clockOff = std::uniform_real_distribution<double>(-1, 1)(er) * P.clockErr;
        }
    }
    for (uint32_t i = 0; P.qTime > 0 && i < P.nSensors; ++i)
    {
        S[i].V = -Depth(i) / 250.0; // same start as --rankTime=250
    }

    UanTxMode mode = UanTxModeFactory::CreateMode(UanTxMode::PSK,
                                                  P.rateBps,
                                                  P.rateBps,
                                                  P.fcHz,
                                                  P.bwHz,
                                                  2,
                                                  "BPSK");
    UanModesList modes;
    modes.AppendMode(mode);
    txMode = mode;
    if (Lqarp() || Lqt2or())
    {
        // model link quality for the two 2026 baselines: same Thorp loss and noise as the channel
        thorp = CreateObject<UanPropModelThorp>();
        noise = CreateObject<UanNoiseModelDefault>();
        if (P.fadingK >= 0 || P.shadowDb > 0 || !P.fadeTrace.empty())
        {
            // a fixed sample of the channel's gain distribution (separate stream: nothing else
            // changes), so LinkP is the true mean reception rate under fading and shadowing
            std::mt19937 fr(P.seed * 48271u + 5u);
            std::normal_distribution<double> n01(0.0, 1.0);
            fadeDb.assign(256, 0.0);
            if (!P.fadeTrace.empty() && g_fadeTrace.empty())
            {
                g_fadeFs = LoadFadeTrace(P.fadeTrace, g_fadeTrace);
            }
            for (double& f : fadeDb)
            {
                if (!P.fadeTrace.empty())
                {
                    const auto& col = g_fadeTrace[fr() % g_fadeTrace.size()];
                    f += 10.0 * std::log10(std::max(double(col[fr() % col.size()]), 1e-6));
                }
                else if (P.fadingK >= 0)
                {
                    double los = std::sqrt(P.fadingK / (P.fadingK + 1.0));
                    double sc = std::sqrt(1.0 / (2.0 * (P.fadingK + 1.0)));
                    double re = los + sc * n01(fr), im = sc * n01(fr);
                    f += 10.0 * std::log10(std::max(re * re + im * im, 1e-12));
                }
                if (P.shadowDb > 0)
                {
                    f -= P.shadowDb * n01(fr);
                }
            }
        }
    }
    UanHelper uan;
    uan.SetPhy("ns3::UanPhyGen",
               "PerModel",
               StringValue("ns3::UanPhyPerCommonModes"),
               "SupportedModes",
               UanModesListValue(modes),
               "TxPower",
               DoubleValue(P.txPowerDb),
               "RxThreshold",
               DoubleValue(P.rxThreshDb));
    if (P.mac == "cw")
    {
        // carrier sense + contention-window backoff (ns-3 UanMacCw); single-packet MAC buffer
        uan.SetMac("ns3::UanMacCw",
                   "CW",
                   UintegerValue(P.cw),
                   "SlotTime",
                   TimeValue(Seconds(P.cwSlot)));
    }
    else if (P.mac == "rc")
    {
        // Reservation-channel MAC (RTS/CTS to a gateway). Included only to demonstrate that it
        // cannot carry broadcast anypath routing: UanMacRc unicasts all data to its associated
        // gateway and passes up only packets addressed to itself. Sinks run the gateway MAC
        // (UanMacRcGw). UanMacRc requires the dual-channel PHY (data on Phy1, reservation control
        // on Phy2), configured as in ns-3's src/uan/examples/uan-rc-example.cc UanMacRc starts at
        // rate index 10 (m_currentRate(10)), so each PHY gets 11 copies of its mode.
        UanModesList data, ctrl;
        UanTxMode cmode = UanTxModeFactory::CreateMode(UanTxMode::PSK,
                                                       P.rateBps,
                                                       P.rateBps,
                                                       P.fcHz / 2,
                                                       P.bwHz / 4,
                                                       2,
                                                       "BPSK-ctrl");
        for (int r = 0; r < 11; ++r)
        {
            data.AppendMode(mode);
            ctrl.AppendMode(cmode);
        }
        uan.SetPhy("ns3::UanPhyDual",
                   "SupportedModesPhy1",
                   UanModesListValue(data),
                   "SupportedModesPhy2",
                   UanModesListValue(ctrl),
                   "TxPowerPhy1",
                   DoubleValue(P.txPowerDb),
                   "TxPowerPhy2",
                   DoubleValue(P.txPowerDb),
                   "PerModelPhy1",
                   StringValue("ns3::UanPhyPerCommonModes"),
                   "PerModelPhy2",
                   StringValue("ns3::UanPhyPerCommonModes"));
        uan.SetMac("ns3::UanMacRc",
                   "NumberOfRates",
                   UintegerValue(11),
                   "MaxPropDelay",
                   TimeValue(Seconds(0.12)));
    }
    else
    {
        uan.SetMac("ns3::UanMacAloha");
    }
    Ptr<UanChannel> ch = CreateObject<UanChannel>();
    ch->SetPropagationModel(MakePropModel(P));
    ch->SetNoiseModel(CreateObject<UanNoiseModelDefault>());
    NetDeviceContainer devs;
    if (P.mac == "rc")
    {
        NodeContainer sensors, sinks;
        for (uint32_t i = 0; i < N; ++i)
        {
            (i < P.nSensors ? sensors : sinks).Add(nodes.Get(i));
        }
        devs.Add(uan.Install(sensors, ch));
        UanHelper gw = uan;
        gw.SetMac("ns3::UanMacRcGw",
                  "NumberOfRates",
                  UintegerValue(11),
                  "NumberOfNodes",
                  UintegerValue(P.nSensors),
                  "MaxPropDelay",
                  TimeValue(Seconds(0.12)));
        devs.Add(gw.Install(sinks, ch));
    }
    else
    {
        devs = uan.Install(nodes, ch);
    }

    BasicEnergySourceHelper esh;
    esh.Set("BasicEnergySourceInitialEnergyJ", DoubleValue(P.eIni));
    energy::EnergySourceContainer sources = esh.Install(nodes);
    AcousticModemEnergyModelHelper emh;
    emh.Set("TxPowerW", DoubleValue(P.psiT));
    emh.Set("RxPowerW", DoubleValue(P.psiR));
    emh.Set("IdlePowerW", DoubleValue(P.psiIdle));
    emh.Set("SleepPowerW", DoubleValue(0.0));
    emh.Install(devs, sources);

    for (uint32_t i = 0; i < N; ++i)
    {
        S[i].dev = DynamicCast<UanNetDevice>(devs.Get(i));
        S[i].src = DynamicCast<energy::BasicEnergySource>(sources.Get(i));
        devIndex[devs.Get(i)] = i;
        devs.Get(i)->SetReceiveCallback(MakeCallback(&LaqrSim::Receive, this));
    }
    if (P.mac == "cw" && P.notice && P.noticeDb > 0)
    {
        for (uint32_t i = 0; i < N; ++i)
        {
            S[i].normalDb = S[i].dev->GetPhy()->GetTxPowerDb();
            Callback<void, Ptr<const Packet>, double, UanTxMode> started(
                [this, i](Ptr<const Packet>, double, UanTxMode) { TxStarted(i); });
            S[i].dev->GetPhy()->TraceConnectWithoutContext("Tx", started);
        }
    }

    if (!P.trace.empty())
    {
        tr.open(P.trace);
        tr.precision(12); // event times to the microsecond and better (ranging from the trace)
        if (P.realtime)
        {
            tr << std::unitbuf; // flush every event so the live viewer sees it immediately
        }
        tr << "# laqr-sim trace: protocol=" << P.protocol << " nodes=" << P.nSensors
           << " seed=" << P.seed << " area=" << P.area << " R=" << P.R << " roundS=" << P.roundS
           << " ackMode=" << P.ackMode << " rho=" << P.rho << " retx=" << P.retx << " sources=" << P.nSources
           << " fadingK=" << P.fadingK << " notice=" << P.notice << " noticeDb=" << P.noticeDb << "\n";
        tr << "# N,id,role,x,y,z | P,t,id,x,y,z | T,t,id,isData,src,pktId,listLen | G,t,src,pktId "
              "| D,t,sink,src,pktId,delay | L,t,id,src,pktId,cand1;cand2;... | R,t,rx,tx,src,pktId,attempt"
              " | E,t,id,joulesLeft | K,t,sink,src,pktId | Q,t,rx,sink,src,pktId,via\n";
        for (uint32_t i = 0; i < N; ++i)
        {
            Vector v = S[i].mob->GetPosition();
            tr << "N," << i << "," << (S[i].sink ? "sink" : (i < P.nSources ? "source" : "sensor"))
               << "," << v.x << "," << v.y << "," << v.z << "\n";
        }
    }
    if (!P.anim.empty())
    {
        // NetAnim draws the x-y plane (a top view of the 3-D volume); depth is shown in each node's
        // description
        anim = std::make_unique<AnimationInterface>(P.anim);
        anim->SetMobilityPollInterval(Seconds(1.0));
        anim->SetMaxPktsPerTraceFile(5000000);
        energyCounter =
            anim->AddNodeCounter("Residual energy (J)", AnimationInterface::DOUBLE_COUNTER);
        for (uint32_t i = 0; i < N; ++i)
        {
            if (S[i].sink)
            {
                anim->UpdateNodeColor(nodes.Get(i), 0, 90, 255);
                anim->UpdateNodeDescription(nodes.Get(i), "sink " + std::to_string(i));
                anim->UpdateNodeSize(i, 14, 14);
            }
            else if (i < P.nSources)
            {
                anim->UpdateNodeColor(nodes.Get(i), 230, 30, 30);
                anim->UpdateNodeDescription(nodes.Get(i), "source " + std::to_string(i));
                anim->UpdateNodeSize(i, 12, 12);
            }
            else
            {
                anim->UpdateNodeColor(nodes.Get(i), 40, 170, 80);
                anim->UpdateNodeDescription(nodes.Get(i), std::to_string(i));
                anim->UpdateNodeSize(i, 7, 7);
            }
        }
    }
}

void
LaqrSim::Run()
{
    if (P.deploy)
    {
        for (double t = P.moveStep; t < P.rounds * P.roundS; t += P.moveStep)
        {
            Simulator::Schedule(Seconds(t), &LaqrSim::MoveDeploy, this, P.moveStep);
        }
    }
    for (uint32_t r = 0; r < P.rounds; ++r)
    {
        Simulator::Schedule(Seconds(r * P.roundS), &LaqrSim::StartRound, this);
        Simulator::Schedule(Seconds(r * P.roundS + P.helloWindow), &LaqrSim::UpdateQ, this);
        Simulator::Schedule(Seconds(r * P.roundS + P.helloWindow + 0.1),
                            &LaqrSim::GenerateData,
                            this);
        Simulator::Schedule(Seconds((r + 1) * P.roundS - 1e-3), &LaqrSim::EndRound, this);
    }
    Simulator::Stop(Seconds(P.rounds * P.roundS));
    Simulator::Run();
}

void
LaqrSim::StartRound()
{
    round = static_cast<uint32_t>(std::lround(Simulator::Now().GetSeconds() / P.roundS));
    if (round > 0 && !P.deploy)
    {
        Move();
    }
    snrCache.clear(); // positions changed
    pCache.clear();
    if (P.killRound > 0 && round == P.killRound)
    {
        // separate stream: the main generator's sequence is untouched, so runs with and without the
        // event are identical up to this round
        std::mt19937 kr(P.seed * 31337u + 11u);
        std::vector<uint32_t> cand;
        for (uint32_t i = 0; i < S.size(); ++i)
        {
            if (!S[i].sink && i >= P.nSources)
            {
                cand.push_back(i);
            }
        }
        uint32_t nk = static_cast<uint32_t>(std::lround(P.killFrac * cand.size()));
        for (uint32_t k = 0; k < nk && k < cand.size(); ++k) // partial Fisher-Yates on raw draws
        {
            uint32_t r = k + kr() % (cand.size() - k);
            std::swap(cand[k], cand[r]);
            S[cand[k]].dead = true;
        }
        uint32_t ks = 0;
        for (uint32_t i = 0; i < S.size() && ks < P.killSink; ++i)
        {
            if (S[i].sink)
            {
                S[i].dead = true;
                ks++;
            }
        }
        killed = nk + ks;
    }
    for (uint32_t i = 0; i < S.size(); ++i)
    {
        bool fast = P.adaptBeacon > 0 && !S[i].sink && Survival(i, 1) < P.adaptBeacon;
        fastRounds += fast ? 1.0 : 0.0;
        S[i].fast = fast;
        if (P.ageModel && !S[i].sink && S[i].ageY[0] > 0 && S[i].ageY[1] >= 0)
        {
            g1Sum += Survival(i, 1);
            g1N += 1.0;
        }
        if (Qlar())
        {
            if (round == 0) // first hello; afterwards each node's LET-adaptive timer takes over
            {
                Simulator::Schedule(Seconds(U() * (P.helloWindow - 0.2)),
                                    &LaqrSim::QlarHello,
                                    this,
                                    i);
            }
            continue;
        }
        bool thin = false;
        if (P.helloTarget > 0)
        {
            uint32_t d = 0;
            for (const auto& [j, n] : S[i].nbr)
            {
                d += n.lastRound + 4 >= round ? 1 : 0;
            }
            bool beacon = S[i].sink || std::uniform_real_distribution<double>(0, 1)(tsRng) * d < P.helloTarget;
            if (beacon)
            {
                Simulator::Schedule(Seconds(U() * (P.helloWindow - 0.2)), &LaqrSim::SendHello, this, i);
            }
            continue;
        }
        if (P.helloDense > 0)
        {
            thin = FreshCount(i) < P.helloDense && (round + i) % P.helloEvery != 0;
            denseHellos += thin ? 1 : 0;
        }
        if (fast || thin || (round + i) % P.helloEvery == 0 || (P.route && S[i].sink)) // beacon once every helloEvery rounds
        {
            double at = U();
            if (P.helloWave > 0)
            {
                at = P.helloWave * std::clamp(Depth(i) / P.area, 0.0, 1.0) + (1 - P.helloWave) * at;
            }
            double when = at * (P.helloWindow - 0.2);
            if (P.clockErr > 0)
            {
                when = std::fmod(when + S[i].clockOff + P.roundS, P.roundS - 0.1);
            }
            Simulator::Schedule(Seconds(when), &LaqrSim::SendHello, this, i);
        }
    }
}

void
LaqrSim::InitDeploy()
{
    std::uniform_real_distribution<double> ux(0, P.area), u01(0, 1);
    uint32_t first = P.mobileSrc ? 0 : P.nSources;
    NS_ABORT_MSG_IF(P.mobileSrc ? P.nMobile > P.nSources : P.nSources + P.nMobile > P.nSensors, "--nMobile is too large");
    NS_ABORT_MSG_IF(P.moveStep <= 0, "--moveStep must be positive");
    kind.assign(S.size(), FIXED);
    rest.resize(S.size());
    for (uint32_t i = 0; i < P.nSensors; ++i)
    {
        rest[i] = S[i].mob->GetPosition();
        if (i >= first && i < first + P.nMobile)
        {
            kind[i] = MOBILE;
            double x = ux(deployRng), y = ux(deployRng), z = ux(deployRng);
            S[i].mob->SetPosition(Vector(x, y, z));
            x = ux(deployRng);
            y = ux(deployRng);
            z = ux(deployRng);
            rest[i] = Vector(x, y, z);
        }
        else if (i >= P.nSources)
        {
            kind[i] = u01(deployRng) < P.floatShare ? FLOATING : MOORED;
        }
    }
    MoveDeploy(0);
    for (uint32_t i = 0; i < S.size(); ++i)
    {
        traced.push_back(S[i].mob->GetPosition());
    }
}

void
LaqrSim::MoveDeploy(double dt)
{
    const double L = P.area / 7.5, peak = std::max(P.current, 1e-9), sc = peak / L; // as in Move(): one meander over the area
    const double now = Now();
    auto inside = [this](double v) { return std::clamp(v, 0.0, P.area); };
    for (uint32_t i = 0; i < P.nSensors; ++i)
    {
        if (kind[i] == FIXED)
        {
            continue;
        }
        const Vector p = S[i].mob->GetPosition();
        Vector q = p;
        if (kind[i] == MOORED)
        {
            double u, v;
            McmVel(rest[i].x / L, rest[i].y / L - 3.75, now * sc, u, v); // in units of the peak speed
            double a = std::hypot(u, v), h = P.area - rest[i].z;
            double tilt = P.current > 0 ? P.moorTilt * M_PI / 180.0 * std::min(1.0, a * a) : 0.0;
            double swing = a > 1e-12 ? h * std::sin(tilt) / a : 0.0;
            q = Vector(inside(rest[i].x + swing * u), inside(rest[i].y + swing * v), inside(rest[i].z + h * (1 - std::cos(tilt))));
            maxSwing = std::max(maxSwing, swing * a);
        }
        else if (kind[i] == FLOATING && P.current > 0)
        {
            int n = std::max(1, static_cast<int>(std::lround(dt)));
            double X = p.x / L, Y = p.y / L - 3.75, hs = dt / n * sc;
            for (int s = 0; s < n && dt > 0; ++s)
            {
                double u1, v1, u2, v2, t = (now - dt) * sc + s * hs;
                McmVel(X, Y, t, u1, v1);
                McmVel(X + 0.5 * hs * u1, Y + 0.5 * hs * v1, t + 0.5 * hs, u2, v2);
                X += hs * u2;
                Y += hs * v2;
            }
            // a node that leaves downstream is replaced by one that enters upstream; its depth is held by the pressure sensor
            q = Vector(std::fmod(std::fmod(X * L, P.area) + P.area, P.area), inside((Y + 3.75) * L), p.z);
        }
        else if (kind[i] == MOBILE)
        {
            std::uniform_real_distribution<double> ux(0, P.area);
            double left = P.mobileSpeed * dt;
            while (left > 0)
            {
                Vector d(rest[i].x - q.x, rest[i].y - q.y, rest[i].z - q.z);
                double len = std::sqrt(d.x * d.x + d.y * d.y + d.z * d.z);
                if (len > left)
                {
                    q = Vector(q.x + d.x * left / len, q.y + d.y * left / len, q.z + d.z * left / len);
                    break;
                }
                q = rest[i];
                left -= len;
                double x = ux(deployRng), y = ux(deployRng), z = ux(deployRng);
                rest[i] = Vector(x, y, z);
            }
        }
        if (dt > 0)
        {
            S[i].vel = Vector((q.x - p.x) / dt, (q.y - p.y) / dt, (q.z - p.z) / dt);
        }
        S[i].mob->SetPosition(q);
        if (tr.is_open() && dt > 0 && CalculateDistance(q, traced[i]) > 0.5) // the trace needs no finer steps
        {
            traced[i] = q;
            tr << "P," << now << "," << i << "," << q.x << "," << q.y << "," << q.z << "\n";
        }
    }
    snrCache.clear(); // positions changed
    pCache.clear();
}

void
LaqrSim::Move()
{
    std::normal_distribution<double> g(0, 1);
    auto& gen_ = P.sharedWorld ? moveRng : rng; // sharedWorld: the drift does not depend on the protocol
    double step = P.speed * P.roundS;
    for (uint32_t i = 0; i < S.size(); ++i)
    {
        if (S[i].sink)
        {
            continue;
        }
        Vector p = S[i].mob->GetPosition();
        double c[3];
        if (P.mcm)
        {
            // RK2 (midpoint) in 1-s steps; x is periodic, y and z reflect at the walls
            double Ls = P.area / 7.5, sc = P.speed / Ls;
            double X = p.x / Ls, Y = p.y / Ls - 3.75, t0 = Now() * sc;
            int n = std::max(1, static_cast<int>(std::lround(P.roundS)));
            double h = P.roundS / n * sc;
            for (int s = 0; s < n; ++s)
            {
                double u1, v1, u2, v2, t = t0 + s * h;
                McmVel(X, Y, t, u1, v1);
                McmVel(X + 0.5 * h * u1, Y + 0.5 * h * v1, t + 0.5 * h, u2, v2);
                X += h * u2;
                Y += h * v2;
            }
            double dx = X * Ls - p.x, dy = (Y + 3.75) * Ls - p.y, dz = g(gen_) * P.mcmVz * P.roundS;
            S[i].vel = Vector(dx / P.roundS, dy / P.roundS, i < P.nSources ? 0.0 : dz / P.roundS);
            c[0] = std::fmod(std::fmod(p.x + dx, P.area) + P.area, P.area);
            c[1] = p.y + dy;
            c[2] = p.z + dz;
        }
        else if (P.gmAlpha > 0)
        {
            // Gauss-Markov: v_k = a v_(k-1) + sqrt(1 - a^2) sigma w, zero-mean, RMS speed = speed
            double a = P.gmAlpha, sd = std::sqrt(1.0 - a * a) * P.speed / std::sqrt(3.0);
            Vector& v = S[i].vel;
            if (round == 1)
            {
                v = Vector(g(gen_) * P.speed / std::sqrt(3.0),
                           g(gen_) * P.speed / std::sqrt(3.0),
                           g(gen_) * P.speed / std::sqrt(3.0));
            }
            else
            {
                v = Vector(a * v.x + sd * g(gen_), a * v.y + sd * g(gen_), a * v.z + sd * g(gen_));
            }
            c[0] = p.x + v.x * P.roundS;
            c[1] = p.y + v.y * P.roundS;
            c[2] = p.z + v.z * P.roundS;
        }
        else
        {
            double dx = g(gen_), dy = g(gen_), dz = g(gen_);
            double n = std::sqrt(dx * dx + dy * dy + dz * dz);
            c[0] = p.x + step * dx / n;
            c[1] = p.y + step * dy / n;
            c[2] = p.z + step * dz / n;
        }
        for (int k = 0; k < 3; ++k)
        {
            double& v = c[k];
            if (v < 0 || v > P.area)
            {
                double* vk = k == 0 ? &S[i].vel.x : (k == 1 ? &S[i].vel.y : &S[i].vel.z);
                *vk = -*vk; // reflect the Gauss-Markov velocity as well
            }
            v = std::fabs(v);
            v = P.area - std::fabs(P.area - v); // reflect at the walls
        }
        if (i < P.nSources)
        {
            c[2] = P.area; // sources stay at the bottom layer
        }
        if (P.holeR > 0 && InHole(Vector(c[0], c[1], c[2])))
        {
            c[0] = p.x; // a node cannot drift into the hole: it stays where it was
            c[1] = p.y;
            c[2] = p.z;
        }
        if (P.mcm)
        {
            // velocity already set from the current's displacement
        }
        else if (P.gmAlpha <= 0)
        {
            // own velocity as the navigation system reports it: last displacement per second
            S[i].vel =
                Vector((c[0] - p.x) / P.roundS, (c[1] - p.y) / P.roundS, (c[2] - p.z) / P.roundS);
        }
        else if (i < P.nSources)
        {
            S[i].vel.z = 0;
        }
        S[i].mob->SetPosition(Vector(c[0], c[1], c[2]));
        if (tr.is_open())
        {
            tr << "P," << Now() << "," << i << "," << c[0] << "," << c[1] << "," << c[2] << "\n";
        }
    }
}

void
LaqrSim::SendHello(uint32_t i)
{
    if (P.protocol == "dbr")
    {
        return; // DBR is beaconless
    }
    if (P.suppressHello > 0 && int64_t(round) - S[i].lastDataRound < int64_t(P.suppressHello))
    {
        helloSkipped++;
        return; // a recent data packet already refreshed this node's neighbours
    }
    helloTx++;
    Transmit(i,
             Create<Packet>(P.helloBytes - LaqrHeader().GetSerializedSize()),
             0,
             false); // header added in Transmit
}

void
LaqrSim::Transmit(uint32_t i, Ptr<Packet> pkt, uint32_t attempt, bool isData)
{
    // Hellos arrive without a LaqrHeader; data packets carry one. Either way the header is
    // (re)written here so that it holds the current tx sequence number, V, depth and residual
    // energy.
    if (S[i].dead)
    {
        return; // --killRound: a failed node sends nothing
    }
    LaqrHeader h;
    Ptr<Packet> body = pkt->Copy();
    if (isData)
    {
        body->RemoveHeader(h);
        if (Gone(i, (uint64_t(h.src) << 32) | h.pktId))
        {
            return; // a delivery notice arrived while this copy waited for the MAC
        }
    }
    else
    {
        h.type = 0;
        h.sender = i;
        h.attempt = P.voidLast > 0 && DeadEnd(i) ? 1 : 0;
    }
    if (P.route)
    {
        UpdateRoute(i);
    }
    h.v = S[i].V;
    h.depth = Depth(i);
    h.energy = P.route ? S[i].epoch : Energy(i);
    h.txseq = S[i].txseq + 1;
    if (Lqarp())
    {
        // every LQARP packet carries the sender's number of feasible forwarding neighbours
        h.hasAux = true;
        h.aux = float(LqarpFeasible(i));
    }
    Ptr<Packet> out = body->Copy();
    out->AddHeader(h);
    if (S[i].dev->Send(out, S[i].dev->GetBroadcast(), 0))
    {
        S[i].txseq++;
        if (isData)
        {
            S[i].lastDataRound = round;
        }
        if (tr.is_open())
        {
            tr << "T," << Now() << "," << i << "," << (isData ? 1 : 0) << ","
               << (isData ? h.src : 0) << "," << (isData ? h.pktId : 0) << ","
               << (isData ? h.plist.size() : 0) << "\n";
            if (isData)
            {
                // candidate list in rank order, for offline loss analysis (scripts/anatomy_common_mode.py)
                tr << "L," << Now() << "," << i << "," << h.src << "," << h.pktId << ",";
                for (size_t r = 0; r < h.plist.size(); ++r)
                {
                    tr << (r ? ";" : "") << h.plist[r];
                }
                tr << "\n";
            }
        }
        return;
    }
    sendFails++; // MAC/PHY cannot take the packet now (ALOHA: own TX; CW: backoff pending): retry
                 // later
    if (attempt < P.maxAttempts)
    {
        Simulator::Schedule(Seconds(P.dataBytes * 8.0 / P.rateBps + 1e-3),
                            &LaqrSim::Transmit,
                            this,
                            i,
                            pkt,
                            attempt + 1,
                            isData);
    }
}

void
LaqrSim::LearnLink(Nbr& n, double ok)
{
    n.p += P.beta * (ok - n.p);
}

void
LaqrSim::LearnOverhearing(Nbr& n, uint32_t beaconTxseq)
{
    // Only consecutive-round beacons bound a window that contains nothing but the neighbour's data
    // packets.
    if (n.beaconSeq >= 0 && n.beaconRound + 1 == round && beaconTxseq > n.beaconSeq)
    {
        double sent = double(beaconTxseq - n.beaconSeq - 1);
        n.qHeard = P.qForget * n.qHeard + std::min<double>(n.dataHeard, sent);
        n.qSent = P.qForget * n.qSent + sent;
    }
    n.beaconSeq = beaconTxseq;
    n.beaconRound = round;
    n.dataHeard = 0;
}

double
LaqrSim::Overhearing(const Nbr& n) const
{
    // Beta(1, 1)-smoothed rate, floored so that a few samples cannot inflate p without bound
    return std::max(P.qMin, (n.qHeard + 1.0) / (n.qSent + 2.0));
}

void
LaqrSim::UpdateQ()
{
    if (P.route)
    {
        for (uint32_t i = 0; i < S.size(); ++i)
        {
            UpdateRoute(i);
        }
        return;
    }
    if (P.qTime > 0)
    {
        UpdateQTime();
        return;
    }
    bool laqr = P.protocol == "laqr";
    std::vector<double> newV(S.size());
    for (uint32_t i = 0; i < S.size(); ++i)
    {
        newV[i] = S[i].V;
        if (S[i].sink)
        {
            newV[i] = 0;
            continue;
        }
        if (Qlar() || Lqarp() || Lqt2or())
        {
            continue; // these update their Q-values at forwarding time
        }
        double ei = Energy(i), di = Depth(i);
        double best = -1e18;
        bool any = false;
        for (auto& [j, n] : S[i].nbr)
        {
            if (!Fresh(i, n))
            {
                continue;
            }
            double cd = 0.5 * (1.0 - (di - n.depth) / P.R);             // Eq. (7)
            double r = -Ce(ei) - (S[j].sink ? 0.0 : Ce(n.energy)) - cd; // Eq. (5)-(6)
            if (laqr)
            {
                r -= P.wLq * (1.0 - n.p);
            }
            double& q = S[i].Q[j];
            q = P.alpha * (r + P.gamma * n.V) + (1 - P.alpha) * q; // Eq. (8)
            best = std::max(best, q);
            any = true;
        }
        if (any)
        {
            newV[i] = best;
        }
    }
    for (uint32_t i = 0; i < S.size(); ++i)
    {
        S[i].V = newV[i];
    }
}

void
LaqrSim::UpdateQTime()
{
    std::vector<double> newV(S.size(), 0.0); // every node uses only what it heard from its neighbours
    for (uint32_t i = 0; i < S.size(); ++i)
    {
        if (S[i].sink)
        {
            continue;
        }
        const double di = Depth(i);
        std::vector<std::pair<double, uint32_t>> c;
        for (auto& [j, n] : S[i].nbr)
        {
            if (!Fresh(i, n) || n.depth >= di)
            {
                S[i].Q.erase(j); // not a candidate now: start from its advertised value when it returns
                continue;
            }
            double target = QTimeTarget(i, j);
            auto it = S[i].Q.find(j);
            double q = it == S[i].Q.end() || P.qNow ? target : (1 - P.qAlpha) * it->second + P.qAlpha * target;
            S[i].Q[j] = q;
            c.emplace_back(q, j);
        }
        if (c.empty())
        {
            newV[i] = -P.qDead;
            continue;
        }
        std::sort(c.begin(), c.end(), [](auto& a, auto& b) { return a.first > b.first; });
        if (P.qTime == 1)
        {
            newV[i] = c[0].first;
        }
        else
        {
            // expected time of one hop with holding times and retries: rank r forwards after r * k if every better rank missed
            double w = 1, t = 0;
            size_t m = std::min<size_t>(c.size(), P.listLenMax);
            for (size_t r = 0; r < m; ++r)
            {
                uint32_t j = c[r].second;
                double pe = std::clamp(Peff(i, j), 0.02, 1.0);
                t += w * pe * (P.qHop + r * P.k - S[i].nbr[j].V);
                w *= 1 - pe;
            }
            t += w * (P.k * (m - 1) + P.ackWait + 0.5 * P.retxJitter);
            newV[i] = -t / (1 - w);
        }
        newV[i] = std::max(newV[i], -P.qDead);
        if (P.qNow)
        {
            newV[i] = (1 - P.qAlpha) * S[i].V + P.qAlpha * newV[i];
        }
    }
    for (uint32_t i = 0; i < S.size(); ++i)
    {
        S[i].V = newV[i];
    }
}

double
LaqrSim::QTimeTarget(uint32_t i, uint32_t j)
{
    const Nbr& n = S[i].nbr[j];
    double pe = P.qLink ? std::clamp(n.p, 0.0, 1.0) : Peff(i, j), prior = -n.depth / 250.0;
    double v = S[j].sink ? 0.0 : (P.qGamma == 1 ? double(n.V) : prior + P.qGamma * (n.V - prior));
    return -(P.qHop + P.k / std::max(0.02, pe)) + v;
}

bool
LaqrSim::DeadEnd(uint32_t i) const
{
    if (S[i].sink)
    {
        return false;
    }
    double di = Depth(i);
    for (const auto& [j, n] : S[i].nbr)
    {
        if (Fresh(i, n) && n.depth < di && !n.deadEnd)
        {
            return false;
        }
    }
    return true;
}

uint32_t
LaqrSim::FreshCount(uint32_t i) const
{
    uint32_t heard = 0;
    for (const auto& [j, n] : S[i].nbr)
    {
        heard += Fresh(i, n) ? 1 : 0;
    }
    return heard;
}

bool
LaqrSim::OpenCopy(uint32_t i, const std::vector<uint32_t>& list, uint32_t attempt) const
{
    if (P.openRetry == 0)
    {
        return false;
    }
    if (list.empty())
    {
        return P.openEmpty > 0;
    }
    uint32_t from = P.openFirst ? 0 : P.openRetry;
    if (P.openSparse > 0 && FreshCount(i) >= P.openSparse)
    {
        from++; // many neighbours: one more closed copy first
    }
    from = Thin(i) ? P.thinOpen : from;
    return attempt >= from;
}

uint32_t
LaqrSim::SendersHeard(uint32_t i, uint64_t key) const
{
    uint32_t n = 0;
    for (auto it = S[i].heardFwd.lower_bound({key, 0u}); it != S[i].heardFwd.end() && it->first == key; ++it)
    {
        n++;
    }
    return n;
}

bool
LaqrSim::MayStepIn(uint32_t j, const LaqrHeader& h) const
{
    if (P.openHeard > 0 && SendersHeard(j, (uint64_t(h.src) << 32) | h.pktId) > P.openHeard)
    {
        return false;
    }
    if (P.route && h.v > -P.qDead && S[j].V > -P.qDead && S[j].epoch + P.routeAge >= round)
    {
        return S[j].V > h.v;
    }
    return Depth(j) < h.depth;
}

bool
LaqrSim::RouteValid(uint32_t i, uint32_t j, const Nbr& n) const
{
    return Fresh(i, n) && n.epoch + P.routeAge >= round;
}

double
LaqrSim::RouteCost(uint32_t i, uint32_t j)
{
    double pe = P.routeLink && !S[j].sink ? Peff(i, j) : S[i].nbr[j].p;
    return P.qHop + (P.routeC > 0 ? P.routeC : P.k) / std::clamp(pe, 0.05, 1.0);
}

void
LaqrSim::LearnRoute(uint32_t i, uint32_t j, bool restart)
{
    if (S[i].sink)
    {
        return;
    }
    double target = -RouteCost(i, j) + S[i].nbr[j].V;
    auto it = S[i].Q.find(j);
    S[i].Q[j] = restart || it == S[i].Q.end() ? target : (1 - P.routeAlpha) * it->second + P.routeAlpha * target;
}

void
LaqrSim::UpdateRoute(uint32_t i)
{
    if (S[i].sink)
    {
        S[i].V = 0;
        S[i].epoch = round;
        return;
    }
    S[i].V = -P.qDead;
    S[i].epoch = -1000;
    for (const auto& [j, n] : S[i].nbr)
    {
        auto q = S[i].Q.find(j);
        if (RouteValid(i, j, n) && q != S[i].Q.end() && q->second > S[i].V)
        {
            S[i].V = q->second;
            S[i].epoch = n.epoch;
        }
    }
}

std::vector<uint32_t>
LaqrSim::RouteList(uint32_t i)
{
    UpdateRoute(i);
    std::vector<std::pair<double, uint32_t>> c;
    for (const auto& [j, n] : S[i].nbr)
    {
        if (RouteValid(i, j, n) && n.V > S[i].V && S[i].Q.count(j))
        {
            c.emplace_back(S[i].Q[j], j);
        }
    }
    routeLists++;
    bool byDepth = c.empty() && P.routeFallback;
    if (byDepth)
    {
        routeFallbacks++;
        for (const auto& [j, n] : S[i].nbr)
        {
            if (Fresh(i, n) && n.depth < Depth(i))
            {
                c.emplace_back(-n.depth, j);
            }
        }
    }
    std::sort(c.begin(), c.end(), [](auto& a, auto& b) { return a.first > b.first; });
    std::vector<uint32_t> out;
    double miss = 1.0;
    for (const auto& [q, j] : c)
    {
        if (out.size() >= P.listLenMax || 1.0 - miss >= P.rho || (P.listGap > 0 && !byDepth && q < c[0].first - P.listGap))
        {
            break;
        }
        out.push_back(j);
        miss *= 1.0 - Peff(i, j);
    }
    return out;
}

std::vector<uint32_t>
LaqrSim::PriorityList(uint32_t i)
{
    if (P.route)
    {
        return RouteList(i);
    }
    double di = Depth(i);
    std::vector<std::pair<double, uint32_t>> c;
    double meanUsed = 0;
    if (P.drainW > 0)
    {
        uint32_t m = 0;
        for (auto& [j, n] : S[i].nbr)
        {
            if (Fresh(i, n) && n.depth < di && !S[j].sink)
            {
                meanUsed += P.eIni - n.energy;
                ++m;
            }
        }
        meanUsed = m ? meanUsed / m : 0;
    }
    for (auto& [j, n] : S[i].nbr)
    {
        if (Fresh(i, n) && n.depth < di)
        {
            double score = S[i].Q.count(j) ? S[i].Q[j] : 0.0;
            if (P.drainW > 0 && meanUsed > 1e-9 && !S[j].sink)
            {
                score -= P.drainW * ((P.eIni - n.energy) / meanUsed - 1.0);
            }
            if (P.rankLink > 0 && P.protocol == "laqr" && !S[j].sink)
            {
                score -= P.rankLink * (1.0 - Peff(i, j));
            }
            if (P.protocol == "laqr" && (P.rankInv > 0 || P.rankTime > 0))
            {
                double slot = P.k / std::max(0.02, Peff(i, j));
                score = P.rankTime > 0 ? -(n.depth / P.rankTime + slot) : score - P.rankInv * slot;
            }
            if (P.qTime > 0 && (P.qNow || !S[i].Q.count(j)))
            {
                score = QTimeTarget(i, j); // qNow = 0: heard for the first time since the last update
            }
            if (P.thompson && P.protocol == "laqr" && !S[j].sink)
            {
                // Thompson sample of this candidate's reception: explores uncertain candidates
                double draw = BetaSample(n.ba, n.bb);
                tsDraw[j] = draw;
                score += P.tsW * draw;
            }
            else if (P.thompson && P.protocol == "laqr")
            {
                score += P.tsW; // sinks receive whatever reaches them
            }
            c.emplace_back(score, j);
        }
    }
    if (P.voidLast > 0)
    {
        for (auto& [score, j] : c)
        {
            if (S[i].nbr.at(j).deadEnd)
            {
                score -= 1e6;
                deadEndLast++;
            }
        }
    }
    if (P.qTime > 0 && P.qLink && c.size() > P.listLenMax)
    {
        // more candidates than places: keep those with the smallest expected time by the links learned from data
        auto learned = [&](const std::pair<double, uint32_t>& a) {
            double pb = std::clamp(S[i].nbr[a.second].p, 0.0, 1.0);
            return a.first + P.k / std::max(0.02, pb) - P.k / std::max(0.02, Peff(i, a.second));
        };
        std::sort(c.begin(), c.end(), [&](auto& a, auto& b) { return learned(a) > learned(b); });
        c.resize(P.listLenMax);
    }
    std::sort(c.begin(), c.end(), [](auto& a, auto& b) { return a.first > b.first; });
    std::vector<uint32_t> out;
    if (P.protocol == "laqr")
    {
        double miss = 1.0;
        // LAQR-CC: correlated losses make each candidate worth less, so require
        // miss^theta <= 1 - rho, i.e. miss <= (1 - rho)^(1 / theta)
        double target = P.ackMode == 5 ? std::pow(1.0 - P.rho, 1.0 / S[i].theta) : 0.0;
        for (auto& [q, j] : c)
        {
            if (P.coord > 0 && !S[j].sink)
            {
                bool hidden = false;
                for (uint32_t a : out)
                {
                    auto it = S[i].dupRate.find({a, j});
                    hidden = hidden || (it != S[i].dupRate.end() && it->second > P.coord);
                }
                if (hidden)
                {
                    continue; // j would likely duplicate a listed candidate's forward
                }
            }
            if (P.lambda > 0)
            {
                double pe = Peff(i, j);
                if (!out.empty() && miss * pe < P.lambda)
                {
                    break; // the next candidate would not pay for itself
                }
                out.push_back(j);
                miss *= 1.0 - pe;
                if (out.size() >= P.listLenMax)
                {
                    break;
                }
                continue;
            }
            out.push_back(j);
            miss *= 1.0 - Peff(i, j);
            double rho = P.adaptRho > 0 ? 1.0 - std::pow(10.0, S[i].rhoX) : P.rho;
            bool enough = P.ackMode == 5 ? miss <= target : 1.0 - miss >= rho;
            if (P.floorEta > 0 && !enough)
            {
                // Theorem 2: candidates only remove the share (1 - pi) Q of hop failure F1 = pi +
                // (1 - pi) Q. Once that share is small next to the common-mode floor pi, leave the
                // rest to the retry.
                double pi = S[i].mxPi;
                if (pi > P.floorPiMin && miss <= P.floorEta * pi / (1.0 - pi))
                {
                    enough = true;
                    floorStops++;
                }
            }
            if (enough || out.size() >= P.listLenMax)
            {
                break;
            }
        }
    }
    else
    {
        for (uint32_t n = 0; n < c.size() && n < listLen; ++n)
        {
            out.push_back(c[n].second);
        }
    }
    tsDraw.clear(); // draws are per list
    return out;
}

void
LaqrSim::GenerateData()
{
    for (uint32_t s = 0; s < P.nSources; ++s)
    {
        uint32_t id = gen++;
        uint64_t key = (uint64_t(s) << 32) | id;
        // de-synchronise the sources (ALOHA MAC); sharedWorld: the send times do not depend on the protocol
        double jitter = (P.sharedWorld ? std::uniform_real_distribution<double>(0, 1)(trafficRng) : U()) * P.dataJitter;
        t0[key] = Simulator::Now().GetSeconds() + jitter;
        if (tr.is_open())
        {
            tr << "G," << t0[key] << "," << s << "," << id << "\n";
        }
        S[s].forwarded.insert(key);
        Simulator::Schedule(Seconds(jitter), &LaqrSim::SendData, this, s, s, id);
    }
}

void
LaqrSim::AddGoneIds(uint32_t i, LaqrHeader& h)
{
    for (const auto& [t, id] : S[i].goneRecent) // --goneIds
    {
        if (Simulator::Now().GetSeconds() - t < P.goneAge)
        {
            h.goneList.push_back(uint32_t((id >> 32) << 24) | uint32_t(id & 0xffffffu));
            goneIdsSent++;
        }
    }
}

void
LaqrSim::SendData(uint32_t i, uint32_t src, uint32_t pktId)
{
    LaqrHeader h;
    h.type = 1;
    h.src = src;
    h.pktId = pktId;
    h.sender = i;
    h.v = S[i].V;
    h.depth = Depth(i);
    h.energy = Energy(i);
    {
        auto rd = S[i].retxDone.find((uint64_t(src) << 32) | pktId);
        h.attempt = rd == S[i].retxDone.end() ? 0 : uint8_t(std::min<uint32_t>(rd->second, 15));
    }
    bool dbr = P.protocol == "dbr";
    if (Qlar())
    {
        uint64_t key = (uint64_t(src) << 32) | pktId;
        int64_t nh = QlarNextHop(i, key);
        h.v = S[i].V;
        if (nh < 0)
        {
            // routing hole (Alg. 2, lines 14-15): cache and retry when the neighbour table changes
            if (S[i].holeTries[key] < P.qlarHoleTries)
            {
                S[i].holeTries[key]++;
                qlarHoleCached++;
                Simulator::Schedule(Seconds(P.qlarHoleWait),
                                    &LaqrSim::SendData,
                                    this,
                                    i,
                                    src,
                                    pktId);
                return;
            }
        }
        else
        {
            h.plist = {uint32_t(nh)};
            double dtrue = CalculateDistance(S[i].mob->GetPosition(), S[nh].mob->GetPosition());
            qlarDist[std::min(5, int(dtrue / 50.0))]++; // diagnostic: true distance to the next hop
        }
    }
    else if (Lqarp())
    {
        int64_t nh = LqarpNextHop(i);
        h.v = S[i].V;
        if (nh >= 0)
        {
            h.plist = {uint32_t(nh)};
        }
    }
    else if (Lqt2or())
    {
        // no list: every receiver decides itself whether it is a candidate (closer to a sink than
        // the sender, energy above E_min, not a void node), from the sender's sink distance
        std::vector<uint32_t> c = T2Candidates(i);
        if (c.empty())
        {
            voidDrops++;
            return; // routing failure due to RVR (Alg. 1, lines 9-10)
        }
        S[i].V = T2MaxQ(i, c);
        h.v = S[i].V;
        h.hasAux = true;
        h.aux = float(SinkDistOf(i));
        uint64_t key = (uint64_t(src) << 32) | pktId;
        S[i].t2Win.erase(key); // this attempt's winner, if any, comes from its FIB
        if (P.t2Recover)
        {
            AddGoneIds(i, h);
        }
        uint32_t pay = P.payloadBytes > 0 ? P.payloadBytes
                                          : (P.dataBytes > h.GetSerializedSize()
                                                 ? P.dataBytes - h.GetSerializedSize()
                                                 : 0);
        Ptr<Packet> pkt = Create<Packet>(pay);
        pkt->AddHeader(h);
        dataTx++;
        Transmit(i, pkt, 0, true);
        Simulator::Schedule(Seconds(T2Tobs()), &LaqrSim::T2Check, this, i, key);
        return;
    }
    else if (!dbr)
    {
        h.plist = PriorityList(i);
    }
    uint32_t others = P.calm > 0 || P.loadBack > 0 ? RecentOthers(i, (uint64_t(src) << 32) | pktId) : 0;
    bool busy = P.calm > 0 && others >= P.calm;
    bool open = !dbr && OpenCopy(i, h.plist, h.attempt);
    if (open && busy && !h.plist.empty())
    {
        open = false; // --calm
        calmClosed++;
    }
    if (open)
    {
        h.attempt = uint8_t(std::min<uint32_t>(h.attempt, 7) | OPEN_BIT);
    }
    if (h.plist.empty() && !dbr && !open)
    {
        voidDrops++;
        return; // void: no shallower neighbour
    }
    openEmptySent += open && h.plist.empty() ? 1 : 0;
    listSum += h.plist.size();
    AddGoneIds(i, h);
    uint32_t pay =
        P.payloadBytes > 0
            ? P.payloadBytes
            : (P.dataBytes > h.GetSerializedSize() ? P.dataBytes - h.GetSerializedSize() : 0);
    Ptr<Packet> pkt = Create<Packet>(pay);
    pkt->AddHeader(h);
    dataTx++;
    {
        uint64_t k = (uint64_t(src) << 32) | pktId;
        dataDead += delivered.count(k) ? 1 : 0;
        lastSend[{i, k}] = Simulator::Now().GetSeconds();
        fwdTime.try_emplace({i, k}, Simulator::Now().GetSeconds());
    }
    Transmit(i, pkt, 0, true);
    bool learn = P.ackMode >= 3 && P.protocol == "laqr";
    if ((learn || P.retx > 0) &&
        (!h.plist.empty() || open)) // retransmission is offered to every protocol (fair baseline)
    {
        // listen until the last-ranked candidate's holding time has passed, plus two propagation
        // delays and airtime
        uint64_t key = (uint64_t(src) << 32) | pktId;
        uint32_t slots = EarlySlots(i, h.plist);
        double wait = P.k * (double(slots) - 1) + P.ackWait + (open ? P.k + 1.25 * P.openSpan : 0.0);
        if (P.retxJitter > 0 && P.retryBusy <= 0) // with --retryBusy the backoff follows the decision
        {
            wait += std::uniform_real_distribution<double>(0, P.retxJitter)(tsRng) *
                    (P.loadBack > 0 ? std::max(1.0, others / P.loadBack) : 1.0) *
                    (P.expBack > 0 ? double(1u << (h.attempt & 3u)) : 1.0);
        }
        wait += busy ? P.calmWait : 0.0;
        std::vector<uint32_t> ages;
        for (uint32_t j : h.plist)
        {
            ages.push_back(S[j].sink ? 0 : Age(S[i].nbr[j]));
        }
        Simulator::Schedule(Seconds(wait), &LaqrSim::CheckList, this, i, key, h.plist, ages, slots);
    }
}

bool
LaqrSim::Receive(Ptr<NetDevice> dev, Ptr<const Packet> p, uint16_t, const Address&)
{
    uint32_t j = devIndex[dev];
    if (S[j].dead)
    {
        return true; // --killRound: a failed node hears nothing
    }
    Ptr<Packet> pkt = p->Copy();
    LaqrHeader h;
    pkt->RemoveHeader(h);
    uint32_t s = h.sender;
    bool open = P.openRetry > 0 && h.type == 1 && (h.attempt & OPEN_BIT); // --openRetry: open to nodes that are not listed
    if (open)
    {
        h.attempt &= OPEN_BIT - 1;
    }
    if (P.rangeCut > 0 && !(P.noticeFar > 0 && h.type == 3 && S[s].sink) &&
        CalculateDistance(S[s].mob->GetPosition(), S[j].mob->GetPosition()) > P.rangeCut)
    {
        rangeCutDrops++;
        return true; // --rangeCut: beyond the maximal range R of the base paper (it still interferes)
    }
    if (h.type == 3)
    {
        uint64_t gk = (uint64_t(h.src) << 32) | h.pktId;
        noticeRx++;
        if (tr.is_open())
        {
            tr << "Q," << Now() << "," << j << "," << s << "," << h.src << "," << h.pktId << "," << h.txseq
               << "\n"; // j heard sink s's notice for a copy it decoded from node txseq
        }
        if (!S[s].sink)
        {
            S[j].heardFwd.insert({gk, s}); // an answer: s decoded the copy, so it counts as a forward heard
        }
        bool fresh = !S[j].gone.count(gk);
        LearnGone(j, gk);
        NoticeHeard(j, s, gk, h.depth, fresh);
        for (uint32_t id : h.plist) // --noticeLast: earlier deliveries
        {
            uint64_t old = (uint64_t(id >> 24) << 32) | (id & 0xffffffu);
            fresh = !S[j].gone.count(old);
            LearnGone(j, old);
            NoticeHeard(j, s, old, h.depth, fresh);
        }
        return true;
    }
    if (h.type == 4)
    {
        // --answer=2: s has already forwarded this packet, or heard it from further up (depth h.depth)
        uint64_t ak = (uint64_t(h.src) << 32) | h.pktId;
        S[j].heardFwd.insert({ak, s});
        if (h.depth < Depth(j))
        {
            S[j].heardShallower.insert(ak);
        }
        for (auto* m : {&S[j].held, &S[j].answers})
        {
            auto hit = m->find(ak);
            if (hit != m->end())
            {
                hit->second.Cancel();
                m->erase(hit);
            }
        }
        return true;
    }
    // routing knowledge exchange (QLFR Sec. V-B) and link learning (LAQR)
    Nbr& n = S[j].nbr[s];
    bool restart = n.lastSeq < 0 || n.lastRound + P.freshRounds <= round;
    if (n.lastRound + P.freshRounds <= round)
    {
        n.lastSeq = -1; // neighbour timed out: do not count the absence as sequence gaps
        if (P.resetP)
        {
            n.p = P.prior;
        }
    }
    if (n.lastSeq >= 0)
    {
        int64_t gap = int64_t(h.txseq) - n.lastSeq - 1;
        for (int64_t g = 0; g < std::min<int64_t>(gap, 5); ++g)
        {
            LearnLink(n, 0.0);
        }
    }
    LearnLink(n, 1.0);
    n.lastSeq = h.txseq;
    n.V = h.v;
    n.deadEnd = P.voidLast > 0 && h.type == 0 && h.attempt > 0; // a node that sends data has a next hop
    n.depth = h.depth;
    n.energy = h.energy;
    n.lastRound = round;
    if (P.route)
    {
        restart = restart || !RouteValid(j, s, n);
        n.epoch = h.energy;
        LearnRoute(j, s, restart);
    }
    if (Lqarp() && h.hasAux)
    {
        n.nFeasible = h.aux;
    }
    if (Lqt2or() && h.type != 0)
    {
        // historical local benchmark V-bar of Eq. (34): EWMA of the V values heard in data and FIBs
        S[j].vbar = S[j].vbarInit ? S[j].vbar + P.t2VbarRate * (h.v - S[j].vbar) : h.v;
        S[j].vbarInit = true;
    }
    if (h.type == 2)
    {
        // LQ-T2OR forwarding intent beacon for packet (src, pktId) on the hop sent by plist[0]
        uint64_t fk = (uint64_t(h.src) << 32) | h.pktId;
        uint32_t hop = h.plist.empty() ? 0 : h.plist[0];
        S[j].fibHeard.insert({fk, hop});
        auto hit = S[j].held.find(fk);
        if (hit != S[j].held.end())
        {
            hit->second.Cancel(); // another candidate won this hop
            S[j].held.erase(hit);
        }
        if (hop == j && !S[j].t2Win.count(fk))
        {
            S[j].t2Win[fk] = {s, h.v}; // the winner of our own hop (first FIB heard)
        }
        return true;
    }
    if (Qlar() && h.type != 1)
    {
        // the hello carries the sender's position and velocity (its size includes qlarPosBytes)
        n.hasPos = true;
        n.pos = S[s].mob->GetPosition();
        n.vel = S[s].vel;
        n.tPos = Now();
        if (!S[j].Q.count(s)) // topology-based initial Q-value, Eq. (13)
        {
            S[j].Q[s] = -std::ceil(SinkDist(n.pos) / P.qlarRange);
        }
    }
    if (h.type != 1)
    {
        helloRx++;
        if (P.ackMode >= 4)
        {
            LearnOverhearing(n, h.txseq);
        }
        return true;
    }
    dataRx++;
    n.dataHeard++;
    for (uint32_t id : h.goneList) // --goneIds
    {
        uint64_t old = (uint64_t(id >> 24) << 32) | (id & 0xffffffu);
        bool fresh = !S[j].sink && !S[j].gone.count(old);
        if (fresh)
        {
            goneIdsNew++;
            LearnGone(j, old);
        }
        NoticeHeard(j, s, old, h.depth, fresh);
    }
    uint64_t key = (uint64_t(h.src) << 32) | h.pktId;
    if (tr.is_open())
    {
        tr << "R," << Now() << "," << j << "," << s << "," << h.src << "," << h.pktId << "," << int(h.attempt)
           << "\n"; // j decoded s's copy (attempt: 0 = first transmission of this copy)
    }
    if (P.retryBusy > 0 || P.calm > 0 || P.loadBack > 0)
    {
        S[j].recent.emplace_back(Simulator::Now().GetSeconds(), key);
    }
    bool behind = HeardAhead(j, s, key, Ahead(h));
    if (P.ackMode >= 3)
    {
        gtRecv.insert(
            {s, key, j}); // ground truth for the estimator check: j decoded s's copy of this packet
    }
    if (P.ackMode > 0 || P.retx > 0 || Lqt2or())
    {
        S[j].heardFwd.insert({key, s});
    }
    if (P.retxSuppress > 0 && Ahead(h) < AheadOwn(j))
    {
        S[j].heardShallower.insert(key);
    }
    auto it = S[j].held.find(key);
    // LQ-T2OR suppresses on the FIB, or on a copy already sent from closer to a sink than j (the
    // winner's forward when its FIB was missed); not on the sender's own retry
    bool ahead = !Lqt2or() || (h.hasAux && h.aux < SinkDistOf(j));
    if (it != S[j].held.end() && P.holdProgress > 0 && HoldingTimeAnypath())
    {
        auto from = S[j].heldFrom.find(key);
        if (from != S[j].heldFrom.end() && h.depth >= from->second)
        {
            holdsKept++;
            return true; // no progress past the sender we serve: our copy is still the one in front
        }
    }
    if (it != S[j].held.end() && ahead)
    {
        it->second.Cancel(); // overheard during holding time (Alg. 1, lines 12-13)
        S[j].held.erase(it);
    }
    if (P.gate > 0)
    {
        auto g = S[j].gatedFrom.find(key);
        if (g != S[j].gatedFrom.end() && g->second != s)
        {
            S[j].gatedFrom.erase(g); // another node forwarded the packet: it has moved on
            gateCleared++;
        }
    }
    if (S[j].sink)
    {
        if (P.sinkShare == 0 && P.noticeLast > 0)
        {
            auto& own = recentAt[j];
            if (std::find(own.begin(), own.end(), key) == own.end())
            {
                own.push_front(key);
                own.resize(std::min<size_t>(own.size(), P.noticeLast + 1));
            }
        }
        if (!delivered.count(key))
        {
            delivered[key] = Simulator::Now().GetSeconds() - t0[key];
            if (P.noticeLast > 0)
            {
                recentDelivered.push_front(key);
                recentDelivered.resize(std::min<size_t>(recentDelivered.size(), P.noticeLast + 1));
            }
            if (P.notice == 1)
            {
                for (uint32_t r = 0; r <= P.noticeRepeat; ++r)
                {
                    Simulator::Schedule(MilliSeconds(1) + Seconds(P.noticeRepeatGap * r),
                                        &LaqrSim::SendNotice,
                                        this,
                                        j,
                                        key,
                                        s);
                }
            }
            else if (P.notice == 2)
            {
                uint32_t r = 0;
                for (uint32_t k = 0; k < S.size(); ++k)
                {
                    if (S[k].sink)
                    {
                        // the receiving sink first, the others after the radio hop, one gap apart
                        double d = k == j ? 0.001 : 0.01 + P.noticeGap * double(++r);
                        for (uint32_t x = 0; x <= P.noticeRepeat; ++x)
                        {
                            Simulator::Schedule(Seconds(d) + Seconds(P.noticeRepeatGap * x),
                                                &LaqrSim::SendNotice,
                                                this,
                                                k,
                                                key,
                                                k == j ? s : UINT32_MAX);
                        }
                    }
                }
            }
            if (tr.is_open())
            {
                tr << "D," << Now() << "," << j << "," << h.src << "," << h.pktId << ","
                   << delivered[key] << "\n";
            }
        }
        else if (P.sinkAgain > 0 && P.notice > 0)
        {
            auto last = noticeAt.find({j, key});
            if (last == noticeAt.end() || Now() - last->second > P.sinkAgain)
            {
                noticeAt[{j, key}] = Now();
                noticesAgain++;
                Simulator::Schedule(MilliSeconds(1), &LaqrSim::SendNotice, this, j, key, s);
            }
        }
        if (Lqt2or() && S[j].fibSent.insert(key).second)
        {
            // a sink is the best possible relay: it claims the hop at once (after T_min) so the
            // other candidates stand down; it never forwards
            Simulator::Schedule(Seconds(P.t2Delta * P.R / 1500.0),
                                &LaqrSim::T2SendFib,
                                this,
                                j,
                                key,
                                s);
        }
        return true;
    }
    if (Gone(j, key))
    {
        ScheduleAnswer(j, key, 3, h.plist, open);
        return true; // already delivered: neither hold nor forward this copy
    }
    if (S[j].forwarded.count(key))
    {
        if (h.attempt > 0)
        {
            ScheduleAnswer(j, key, 4, h.plist, open);
        }
        if (std::find(h.plist.begin(), h.plist.end(), j) != h.plist.end())
        {
            loopDrops++; // listed for a packet it has already forwarded (a routing loop)
        }
        return true;
    }
    if (P.protocol == "dbr")
    {
        // DBR (Yan, Shi, Cui 2008): every shallower receiver holds for 2(R - depth gain)/v and
        // forwards unless it overhears the same packet first
        double gain = h.depth - Depth(j);
        if (gain <= 0)
        {
            return true;
        }
        candRx++;
        double tau = 2.0 * (P.R - std::min(gain, P.R)) / 1500.0;
        S[j].held[key] = Simulator::Schedule(Seconds(tau), &LaqrSim::Fire, this, j, key);
        return true;
    }
    if (Lqt2or())
    {
        if (!(P.t2Recover && P.progressMemory > 0 && behind))
        {
            T2Receive(j, s, key, h);
        }
        return true;
    }
    auto pos = std::find(h.plist.begin(), h.plist.end(), j);
    bool stepIn = pos == h.plist.end() && open && MayStepIn(j, h);
    if (pos == h.plist.end() && !stepIn)
    {
        return true; // not a candidate (Alg. 1, lines 4-5)
    }
    candRx++;
    if (HoldingTimeAnypath() && DropAsDuplicate(j, s, key, h, pos, behind))
    {
        if (behind && h.attempt > 0)
        {
            ScheduleAnswer(j, key, 4, h.plist, open);
        }
        return true;
    }
    double tau = P.k * double(pos - h.plist.begin()); // Eq. (15)
    if (P.holdHidden < 1.0)
    {
        double slots = 0;
        for (auto it = h.plist.begin(); it != pos; ++it)
        {
            auto nb = S[j].nbr.find(*it);
            bool hidden = !S[*it].sink && (nb == S[j].nbr.end() || !Fresh(j, nb->second));
            slots += hidden ? P.holdHidden : 1.0;
        }
        tau = P.k * slots;
    }
    if (stepIn)
    {
        double gain = std::clamp((h.depth - Depth(j)) / P.R, 0.0, 1.0);
        tau = P.k * double(h.plist.size()) + P.openSpan * (1.0 - gain) +
              std::uniform_real_distribution<double>(0, P.openSpan / 4 + 1e-6)(tsRng);
        openHeld++;
        steppedIn.insert({j, key});
    }
    else if (P.openRetry > 0)
    {
        steppedIn.erase({j, key});
    }
    if (P.holdProgress > 0)
    {
        S[j].heldFrom[key] = h.depth;
    }
    S[j].held[key] = Simulator::Schedule(Seconds(tau), &LaqrSim::Fire, this, j, key);
    return true;
}

bool
LaqrSim::HeardAhead(uint32_t j, uint32_t s, uint64_t key, float depth)
{
    auto [a, fresh] = S[j].ahead.try_emplace(key, depth, s);
    if (fresh)
    {
        return false;
    }
    bool behind = a->second.second != s && a->second.first < depth;
    if (depth < a->second.first)
    {
        a->second = {depth, s};
    }
    return behind;
}

bool
LaqrSim::DropAsDuplicate(uint32_t j,
                         uint32_t s,
                         uint64_t key,
                         const LaqrHeader& h,
                         std::vector<uint32_t>::const_iterator pos,
                         bool behind)
{
    // In holding-time anypath a candidate suppresses its forward only if it overhears a
    // better-ranked one first. Candidates lie anywhere in the sender's range and are often out of
    // each other's, so every packet is forwarded by about 30 distinct nodes for 5-6 hops.
    for (auto it = h.plist.begin(); it != pos; ++it)
    {
        if (!S[*it].sink) // diagnostic: better-ranked sensors hidden from j
        {
            auto nb = S[j].nbr.find(*it);
            pairsN += 1;
            pairsHidden += (nb == S[j].nbr.end() || !Fresh(j, nb->second)) ? 1 : 0;
        }
    }
    if (behind)
    {
        candBehind++;
        if (P.progressMemory > 0)
        {
            // Progress memory: the packet was already heard from a node shallower than s, so s's
            // copy is stale (typically a retry after s missed the forward that carried the packet
            // on), and forwarding it would only start a duplicate path.
            return true;
        }
    }
    if (P.gate == 0 || Thin(j))
    {
        return false;
    }
    // Audibility gating with retry release: j declines a copy if better-ranked sensors are hidden
    // from it (MayForward), and remembers whose copy it declined. A repeat from the same sender
    // means that sender heard no forward, so nobody it can hear has the packet: j is released.
    // Hearing another node send the packet means it has moved on (Receive clears the record).
    // Redundancy moves from uncoordinated copies (space) to the sender's retries (time). Zero
    // overhead: j uses only its own neighbour table, and the retry is sent anyway. With
    // --gateAttempts=N only the sender's first N attempts (header attempt number) are gated.
    auto g = S[j].gatedFrom.find(key);
    bool retried = g != S[j].gatedFrom.end() && g->second == s;
    bool gateOn = P.gateAttempts == 0 || h.attempt < P.gateAttempts;
    if (retried && (P.gateRelease > 0 || !gateOn))
    {
        S[j].gatedFrom.erase(g);
        gateReleased++;
        return false;
    }
    if (MayForward(j, h.plist, pos))
    {
        return false;
    }
    if (!gateOn)
    {
        gateOpened++; // diagnostic: would have been gated, but the attempt is open
        return false;
    }
    gatedOut++;
    S[j].gatedFrom[key] = s;
    if (h.attempt >= P.retx)
    {
        gatedOnLast++; // diagnostic: no retry is left to release this copy
    }
    return true;
}

double
LaqrSim::SinkDist(const Vector& p) const
{
    double d = 1e18;
    for (uint32_t k = P.nSensors; k < S.size(); ++k)
    {
        d = std::min(d, CalculateDistance(p, S[k].mob->GetPosition()));
    }
    return d;
}

double
LaqrSim::Let(uint32_t i, const Nbr& n) const
{
    // Eq. (6): time until the predicted distance between i and j exceeds R, both moving at
    // constant velocity; j's position is extrapolated from its last hello (EKF with exact position
    // and velocity observations reduces to this linear prediction).
    double t = Now() - n.tPos;
    Vector pi = S[i].mob->GetPosition();
    Vector d(n.pos.x + n.vel.x * t - pi.x,
             n.pos.y + n.vel.y * t - pi.y,
             n.pos.z + n.vel.z * t - pi.z);
    Vector w(n.vel.x - S[i].vel.x, n.vel.y - S[i].vel.y, n.vel.z - S[i].vel.z);
    double a = w.x * w.x + w.y * w.y + w.z * w.z;
    double b = d.x * w.x + d.y * w.y + d.z * w.z;
    double c = d.x * d.x + d.y * d.y + d.z * d.z - P.qlarRange * P.qlarRange;
    if (c > 0)
    {
        return 0.0; // predicted out of range already
    }
    if (a < 1e-12)
    {
        return 1e4; // no relative motion
    }
    return std::min(1e4, (-b + std::sqrt(b * b - a * c)) / a);
}

int64_t
LaqrSim::QlarNextHop(uint32_t i, uint64_t key)
{
    // Alg. 2: metrics (Eqs. 3-5), entropy weights (Eqs. 7-10), reward (Eqs. 11-12), Q update (Eq.
    // 2)
    struct C
    {
        uint32_t j;
        double f[3];
    };

    std::vector<C> c;
    double di = SinkDist(S[i].mob->GetPosition());
    for (auto it = S[i].nbr.begin(); it != S[i].nbr.end();)
    {
        Nbr& n = it->second;
        double let = n.hasPos ? Let(i, n) : 0.0;
        if (!n.hasPos || let <= 0)
        {
            S[i].Q.erase(it->first); // Alg. 1, lines 25-26: the link has expired
            it = S[i].nbr.erase(it);
            continue;
        }
        double t = Now() - n.tPos;
        Vector pj(n.pos.x + n.vel.x * t, n.pos.y + n.vel.y * t, n.pos.z + n.vel.z * t);
        double e = S[it->first].sink ? 1.0 : n.energy / P.eIni;
        c.push_back({it->first, {e, di - (S[it->first].sink ? 0.0 : SinkDist(pj)), let}});
        ++it;
    }
    if (c.empty())
    {
        S[i].V = kNoNbr;
        return -1;
    }
    if (P.qlarReselect && S[i].qlarFailed.count(key))
    {
        auto& bad = S[i].qlarFailed[key];
        if (std::any_of(c.begin(), c.end(), [&](const C& x) { return !bad.count(x.j); }))
        {
            c.erase(
                std::remove_if(c.begin(), c.end(), [&](const C& x) { return bad.count(x.j) > 0; }),
                c.end());
        }
    }
    if (P.qlarAdvance && std::any_of(c.begin(), c.end(), [](const C& x) { return x.f[1] > 0; }))
    {
        c.erase(std::remove_if(c.begin(), c.end(), [](const C& x) { return x.f[1] <= 0; }),
                c.end());
    }
    const double ak = 1.0 / 3.0, delta = 1e-6; // efficiency coefficients sum to 1 (Eq. 7)
    size_t M = c.size();
    std::vector<std::array<double, 3>> X(M);
    double w[3], wsum = 0;
    for (int k = 0; k < 3; ++k)
    {
        double lo = 1e18, hi = -1e18;
        for (auto& x : c)
        {
            lo = std::min(lo, x.f[k]);
            hi = std::max(hi, x.f[k]);
        }
        double sum = 0;
        for (size_t m = 0; m < M; ++m)
        {
            X[m][k] = (1 - ak) + ak * (hi > lo ? (c[m].f[k] - lo) / (hi - lo) : 1.0);
            sum += X[m][k];
        }
        double ent = 0;
        for (size_t m = 0; m < M; ++m)
        {
            double pm = X[m][k] / sum + delta;
            ent -= pm * std::log(pm);
        }
        ent = M > 1 ? ent / std::log(double(M)) : 1.0;
        w[k] = std::max(0.0, 1.0 - ent);
        wsum += w[k];
    }
    for (double& x : w)
    {
        x = wsum > 1e-12 ? x / wsum : 1.0 / 3.0;
    }
    int64_t best = -1;
    double bestQ = -1e18;
    for (size_t m = 0; m < M; ++m)
    {
        uint32_t j = c[m].j;
        const Nbr& n = S[i].nbr[j];
        double r = S[j].sink
                       ? P.qlarRmax
                       : (n.V <= kNoNbr + 1 ? P.qlarRmin
                                            : w[0] * X[m][0] + w[1] * X[m][1] + w[2] * X[m][2]);
        double vj = S[j].sink ? 0.0 : n.V;
        double& q = S[i].Q[j];
        q = (1 - P.qlarAlpha) * q + P.qlarAlpha * (r + P.qlarGamma * vj);
        if (q > bestQ)
        {
            bestQ = q;
            best = j;
        }
    }
    S[i].V = bestQ;
    return best;
}

void
LaqrSim::QlarHello(uint32_t i)
{
    // Alg. 1, lines 4-7: broadcast, then T_H = tau * min_j LET(i, j) (Eq. 14), bounded
    double minLet = 1e18;
    if (!S[i].sink)
    {
        double vmax = -1e18;
        for (auto it = S[i].nbr.begin(); it != S[i].nbr.end();)
        {
            double let = it->second.hasPos ? Let(i, it->second) : 0.0;
            if (let <= 0)
            {
                S[i].Q.erase(it->first);
                it = S[i].nbr.erase(it);
                continue;
            }
            minLet = std::min(minLet, let);
            vmax = std::max(vmax, S[i].Q.count(it->first) ? S[i].Q[it->first] : 0.0);
            ++it;
        }
        S[i].V = S[i].nbr.empty() ? kNoNbr : vmax; // advertised V-value
    }
    else
    {
        for (auto& [j, n] : S[i].nbr)
        {
            minLet = std::min(minLet, n.hasPos ? Let(i, n) : 1e18);
        }
    }
    helloTx++;
    Transmit(i,
             Create<Packet>(P.helloBytes + P.qlarPosBytes - LaqrHeader().GetSerializedSize()),
             0,
             false);
    double th = minLet > 1e17 ? P.qlarHmin : std::clamp(P.qlarTau * minLet, P.qlarHmin, P.qlarHmax);
    Simulator::Schedule(Seconds(th), &LaqrSim::QlarHello, this, i);
}

// ------------------------------------------------------------------------------------------
// model link quality (LQARP, LQ-T2OR)
double
LaqrSim::MeanSnrDb(uint32_t a, uint32_t b)
{
    uint64_t k = (uint64_t(std::min(a, b)) << 32) | std::max(a, b);
    auto it = snrCache.find(k);
    if (it != snrCache.end())
    {
        return it->second;
    }
    // as UanPhyGen: received power = TxPower - path loss; noise = N(f_c) dB/Hz + 10 log10(B)
    double loss = thorp->GetPathLossDb(S[a].mob, S[b].mob, txMode);
    double noiseDb = noise->GetNoiseDbHz(P.fcHz / 1000.0) + 10.0 * std::log10(P.bwHz);
    double snr = P.txPowerDb - loss - noiseDb;
    snrCache[k] = snr;
    return snr;
}

double
LaqrSim::LinkP(uint32_t a, uint32_t b)
{
    // mean one-hop reception rate without interference: detection threshold, then BPSK
    // PER = 1 - (1 - BER)^bits with BER = erfc(sqrt(SNR)) / 2 (UanPhyPerCommonModes), averaged
    // over the fixed sample of fading/shadowing gains
    uint64_t k = (uint64_t(std::min(a, b)) << 32) | std::max(a, b);
    auto it = pCache.find(k);
    if (it != pCache.end())
    {
        return it->second;
    }
    double snr = MeanSnrDb(a, b);
    double bits = 8.0 * (P.payloadBytes > 0 ? P.payloadBytes + 35.0 : double(P.dataBytes));
    double p = 0;
    for (double f : fadeDb)
    {
        double s = snr + f;
        if (s >= P.rxThreshDb)
        {
            double ber = 0.5 * std::erfc(std::sqrt(std::pow(10.0, s / 10.0)));
            p += std::pow(1.0 - ber, bits);
        }
    }
    p /= double(fadeDb.size());
    pCache[k] = p;
    return p;
}

// ------------------------------------------------------------------------------------------
// LQARP
uint32_t
LaqrSim::LqarpFeasible(uint32_t i)
{
    // feasible forwarding neighbours: fresh, shallower, alive (energy > 0), decodable (SNR above
    // the detection threshold)
    uint32_t c = 0;
    double di = Depth(i);
    for (auto& [k, n] : S[i].nbr)
    {
        if (Fresh(i, n) && n.depth < di && n.energy > 0 && MeanSnrDb(i, k) > P.rxThreshDb)
        {
            c++;
        }
    }
    return c;
}

int64_t
LaqrSim::LqarpNextHop(uint32_t i)
{
    // candidate set, Eqs. (29)-(33): in range, SNR above threshold, shallower
    double di = Depth(i);
    Vector pi = S[i].mob->GetPosition();
    std::vector<uint32_t> c;
    double eSum = 0;
    for (auto& [j, n] : S[i].nbr)
    {
        if (Fresh(i, n) && n.depth < di &&
            CalculateDistance(pi, S[j].mob->GetPosition()) < P.R &&
            MeanSnrDb(i, j) > P.rxThreshDb)
        {
            c.push_back(j);
            eSum += S[j].sink ? P.eIni : n.energy;
        }
    }
    if (c.empty())
    {
        S[i].V = kNoNbr;
        return -1;
    }
    double eAvg = eSum / double(c.size());
    int64_t best = -1, bestSink = -1;
    double bestQ = -1e300, bestSec = -1e300, bestSinkSnr = -1e300;
    lqarpDecisions++;
    for (uint32_t j : c)
    {
        const Nbr& n = S[i].nbr[j];
        double ej = S[j].sink ? P.eIni : n.energy;
        double snr = MeanSnrDb(i, j);
        // Eq. (36) with M = 2 (BPSK), Eq. (38): P_succ = (1 - p_e)^l
        const double M = 2.0, sm = std::sqrt(M), l2 = std::log2(M);
        double t = std::sqrt(3.0 * std::pow(10.0, snr / 10.0) * l2 / (2.0 * (M - 1.0)));
        double pe = (sm - 1.0) / (sm * l2) * std::erfc(t) + (sm - 2.0) / (sm * l2) * std::erfc(3 * t);
        pe = std::clamp(pe, 0.0, 0.5);
        double bits = 8.0 * (P.payloadBytes > 0 ? P.payloadBytes + 35.0 : double(P.dataBytes));
        double ps = std::clamp(std::pow(1.0 - pe, bits), 1e-300, P.lqarpPsuccMax);
        double clin = std::log(1.0 / ps);                                   // Eq. (35)
        double cene = 2.0 / M_PI * std::atan((ej - eAvg) / P.eIni);         // Eq. (39)
        double cdel = ej / P.eIni * (di - n.depth);                         // Eq. (40)
        double cnei = std::exp(std::min(S[j].sink ? 0.0 : n.nFeasible, 700.0)); // Eq. (41)
        double r = cene * cdel * cnei / clin;                               // Eq. (34)
        lqarpZeroReward += r == 0.0 ? 1.0 : 0.0;
        double vj = S[j].sink ? 0.0 : n.V;
        double& q = S[i].Q[j];
        q = (1.0 - P.lqarpAlpha) * q + P.lqarpAlpha * (r + P.lqarpGamma * vj); // Eq. (16)
        // ties (all rewards are 0 while every candidate has the same energy) are broken by the
        // reward's energy-free part, our choice: the paper does not say
        double sec = cdel * cnei / clin;
        if (q > bestQ || (q == bestQ && sec > bestSec))
        {
            bestQ = q;
            bestSec = sec;
            best = j;
        }
        if (S[j].sink && snr > bestSinkSnr)
        {
            bestSinkSnr = snr;
            bestSink = j;
        }
    }
    S[i].V = bestQ;
    // a sink in the candidate set is the destination: deliver to it (our reading, in LQARP's
    // favour; the literal reward would rank a sink low because it has no forwarding neighbours)
    return bestSink >= 0 ? bestSink : best;
}

// ------------------------------------------------------------------------------------------
// LQ-T2OR
bool
LaqrSim::T2Void(uint32_t j) const
{
    if (S[j].sink)
    {
        return false;
    }
    uint32_t deg = 0;
    bool forward = false;
    double dj = SinkDistOf(j);
    for (auto& [k, n] : S[j].nbr)
    {
        if (T2Fresh(j, k))
        {
            deg++;
            forward = forward || SinkDistOf(k) < dj;
        }
    }
    return deg <= 1 || !forward; // Eq. (3)
}

std::vector<uint32_t>
LaqrSim::T2Candidates(uint32_t i)
{
    std::vector<uint32_t> c;
    double di = SinkDistOf(i), emin = P.t2EminFrac * P.eIni;
    for (auto& [j, n] : S[i].nbr)
    {
        if (T2Fresh(i, j) && SinkDistOf(j) < di && (S[j].sink || n.energy >= emin) && !T2Void(j))
        {
            c.push_back(j); // Eq. (12)
        }
    }
    return c;
}

double
LaqrSim::T2MaxQ(uint32_t i, const std::vector<uint32_t>& c) const
{
    if (c.empty())
    {
        return kNoNbr;
    }
    double m = -1e300;
    for (uint32_t j : c)
    {
        auto it = S[i].Q.find(j);
        m = std::max(m, it == S[i].Q.end() ? 0.0 : it->second);
    }
    return m;
}

std::array<double, 3>
LaqrSim::T2Evidence(uint32_t i, uint32_t j)
{
    // two-hop evidence (Eqs. 14-17). Node j's neighbour table is read directly: the paper's
    // MATLAB model has this two-hop view; carrying it in 24-bit beacons is not possible, so this
    // is information LQ-T2OR gets for free here.
    std::array<double, 3> x{0, 0, 0};
    if (S[j].sink)
    {
        return x;
    }
    double dj = SinkDistOf(j);
    for (auto& [u, nu] : S[i].nbr)
    {
        if (u == j || !T2Fresh(i, u) || !T2Fresh(j, u))
        {
            continue;
        }
        uint32_t deg = 0;
        for (auto& [v, nv] : S[u].nbr)
        {
            deg += T2Fresh(u, v) ? 1 : 0;
        }
        double w = std::min(LinkP(i, u), LinkP(u, j)) /
                   std::pow(double(std::max<uint32_t>(deg, 1)), P.t2GammaW); // Eq. (16)
        (SinkDistOf(u) < dj ? x[0] : x[1]) += w;
    }
    for (auto& [k, nk] : S[j].nbr)
    {
        if (T2Fresh(j, k) && SinkDistOf(k) < dj && LinkP(j, k) > P.t2Rho)
        {
            x[2] += 1.0;
        }
    }
    return x;
}

double
LaqrSim::T2PNoVoid(uint32_t i, const std::array<double, 3>& x) const
{
    auto logit = [](double p) {
        p = std::clamp(p, 1e-3, 1.0 - 1e-3);
        return std::log(p / (1.0 - p));
    };
    double lam = logit(P.t2Pi0);
    const Lnb2& L = S[i].lnb;
    if (L.ready)
    {
        for (int f = 0; f < 3; ++f)
        {
            size_t b = std::upper_bound(L.edges[f].begin(), L.edges[f].end(), x[f]) -
                       L.edges[f].begin();
            lam += (f == 1 ? -1.0 : 1.0) * logit(L.th[f][b]); // Eq. (20), K2 enters negatively
        }
    }
    return 1.0 / (1.0 + std::exp(-lam)); // Eq. (21)
}

void
LaqrSim::T2Learn(uint32_t i, const std::array<double, 3>& x, int y)
{
    Lnb2& L = S[i].lnb;
    auto apply = [this, &L](const std::array<double, 3>& v, int yy) {
        for (int f = 0; f < 3; ++f)
        {
            size_t b = std::upper_bound(L.edges[f].begin(), L.edges[f].end(), v[f]) -
                       L.edges[f].begin();
            (yy ? L.n1 : L.n0)[f][b] += 1.0;
            double a = P.t2AlphaRvr;
            double hat = (L.n1[f][b] + a) / (L.n1[f][b] + L.n0[f][b] + 2.0 * a); // Eq. (19)
            L.th[f][b] += P.t2Beta * (hat - L.th[f][b]);                          // Eq. (22)
        }
    };
    if (L.ready)
    {
        apply(x, y);
        return;
    }
    L.buf.push_back({x, y});
    if (L.buf.size() < P.t2BinSamples)
    {
        return;
    }
    // equal-frequency bins from this node's first samples (the paper gives no bin edges)
    uint32_t B = std::max<uint32_t>(P.t2Bins, 1);
    for (int f = 0; f < 3; ++f)
    {
        std::vector<double> v;
        for (auto& s : L.buf)
        {
            v.push_back(s.first[f]);
        }
        std::sort(v.begin(), v.end());
        L.edges[f].clear();
        for (uint32_t q = 1; q < B; ++q)
        {
            L.edges[f].push_back(v[std::min(v.size() - 1, size_t(double(q) / B * v.size()))]);
        }
        L.n1[f].assign(B, 0.0);
        L.n0[f].assign(B, 0.0);
        L.th[f].assign(B, 0.5);
    }
    L.ready = true;
    for (auto& s : L.buf)
    {
        apply(s.first, s.second);
    }
    L.buf.clear();
}

double
LaqrSim::T2Phi(double p) const
{
    return std::min(P.t2PhiMax, 1.0 + P.t2Eta * (-std::log(p + P.t2Kappa))); // Eq. (29)
}

double
LaqrSim::T2Reward(uint32_t i, uint32_t j, double pNoVoid, bool ok)
{
    const double c = 1500.0, E0 = P.eIni;
    double ei = Energy(i);
    double ej = S[j].sink ? P.eIni : S[i].nbr[j].energy;
    double cei = 1.0 - ei / E0, cej = 1.0 - ej / E0;
    double ce = 0.5 * cei + 0.5 * cej;                               // Eq. (25)
    double cb = (ei - ej) / E0;                                      // Eq. (26)
    double cd = 1.0 - (SinkDistOf(i) - SinkDistOf(j)) / P.R;         // Eq. (27)
    double ttx = 8.0 * P.dataBytes / P.rateBps;
    double tprop = CalculateDistance(S[i].mob->GetPosition(), S[j].mob->GetPosition()) / c;
    double ct = (tprop + ttx) / (P.R / c + ttx);                     // Eqs. (27)-(28)
    double phi = T2Phi(pNoVoid);
    t2PSum += pNoVoid;
    t2PN += 1.0;
    if (ok)
    {
        return -P.t2G - phi * (P.t2A1 * (ce + cb) + P.t2A2 * cd + P.t2A3 * ct); // Eq. (23)
    }
    return -P.t2G - phi * (P.t2B1 * cei + P.t2B2 * ct); // Eq. (24)
}

double
LaqrSim::T2FibAir() const
{
    LaqrHeader f;
    f.plist = {0};
    return 8.0 * f.GetSerializedSize() / P.rateBps;
}

double
LaqrSim::T2Guard() const
{
    return P.R / 1500.0 + T2FibAir(); // Eq. (32)
}

double
LaqrSim::T2Tobs() const
{
    // observation window: the slowest likely holding time (3 / mu0), the FIB, and the winner's
    // own DATA forward reaching us
    return P.t2Delta * P.R / 1500.0 + 2.0 * T2Guard() + 3.0 / P.t2Mu0 + 2.0 * P.R / 1500.0 +
           8.0 * P.dataBytes / P.rateBps + 0.2;
}

void
LaqrSim::T2Receive(uint32_t j, uint32_t s, uint64_t key, const LaqrHeader& h)
{
    if (S[j].fibHeard.count({key, s}))
    {
        return; // this hop is already claimed
    }
    // self-check of the candidate conditions of Eq. (12)
    if (!h.hasAux || SinkDistOf(j) >= h.aux || Energy(j) < P.t2EminFrac * P.eIni || T2Void(j))
    {
        return;
    }
    std::vector<uint32_t> c = T2Candidates(j);
    if (c.empty())
    {
        return; // could not forward onward
    }
    candRx++;
    double vj = T2MaxQ(j, c);                                                    // Eq. (33)
    double pij = 1.0 / (1.0 + std::exp(-P.t2Theta * (vj - S[j].vbar)));         // Eq. (34)
    double mu = P.t2Mu0 + P.t2Mu1 * pij;                                         // Eq. (35)
    double tj = -std::log(std::max(1.0 - U(), 1e-12)) / mu;                      // Eq. (36)
    double hold = P.t2Delta * P.R / 1500.0 + T2Guard() + tj;                     // Eq. (37)
    auto it = S[j].held.find(key);
    if (it != S[j].held.end())
    {
        it->second.Cancel();
    }
    S[j].held[key] = Simulator::Schedule(Seconds(hold), &LaqrSim::T2Fire, this, j, key, s);
}

void
LaqrSim::T2Fire(uint32_t j, uint64_t key, uint32_t s)
{
    S[j].held.erase(key);
    if (S[j].forwarded.count(key) || S[j].fibHeard.count({key, s}) || (P.t2Recover && Gone(j, key)))
    {
        return;
    }
    S[j].forwarded.insert(key);
    T2SendFib(j, key, s);
    // the DATA follows the FIB once it is off the air (FIB airtime plus the MAC header and margin)
    Simulator::Schedule(Seconds(T2FibAir() + 5e-3),
                        &LaqrSim::SendData,
                        this,
                        j,
                        uint32_t(key >> 32),
                        uint32_t(key & 0xffffffffu));
}

void
LaqrSim::T2SendFib(uint32_t j, uint64_t key, uint32_t hopSender)
{
    LaqrHeader f;
    f.type = 2;
    f.src = uint32_t(key >> 32);
    f.pktId = uint32_t(key & 0xffffffffu);
    f.sender = j;
    f.plist = {hopSender};
    Ptr<Packet> pkt = Create<Packet>(0);
    pkt->AddHeader(f);
    fibTx++;
    Transmit(j, pkt, 0, true);
}

void
LaqrSim::T2Check(uint32_t i, uint64_t key)
{
    auto w = S[i].t2Win.find(key);
    if (w != S[i].t2Win.end())
    {
        // success: the winner's FIB was heard. Delayed weak label Y (Sec. IV-C): did the winner go
        // on to forward the DATA (or is it a sink)?
        uint32_t j = w->second.first;
        double vj = S[j].sink ? 0.0 : w->second.second;
        double p = 1.0;
        if (!S[j].sink)
        {
            std::array<double, 3> x = T2Evidence(i, j);
            p = T2PNoVoid(i, x);
            int y = S[i].heardFwd.count({key, j}) ? 1 : 0;
            (y ? t2Y1 : t2Y0)++;
            T2Learn(i, x, y);
        }
        double r = T2Reward(i, j, p, true);
        double& q = S[i].Q[j];
        q += P.t2Alpha * (r + P.t2Gamma * vj - q); // Eq. (30)
        t2Wins++;
        return;
    }
    // failure: no FIB heard. The cost goes to the candidate the sender ranked first (highest Q),
    // and the packet stays with the sender (Eq. 7), so the target uses the sender's own max Q.
    t2NoWin++;
    std::vector<uint32_t> c = T2Candidates(i);
    if (!c.empty())
    {
        uint32_t j0 = c[0];
        double qBest = -1e300;
        for (uint32_t j : c)
        {
            double qj = S[i].Q.count(j) ? S[i].Q[j] : 0.0;
            if (qj > qBest)
            {
                qBest = qj;
                j0 = j;
            }
        }
        double p = S[j0].sink ? 1.0 : T2PNoVoid(i, T2Evidence(i, j0));
        double r = T2Reward(i, j0, p, false);
        double vi = T2MaxQ(i, c);
        double& q = S[i].Q[j0];
        q += P.t2Alpha * (r + P.t2Gamma * vi - q);
    }
    // retransmission is offered to every protocol (--retx); the paper itself has none
    if (P.retx > 0 && S[i].retxDone[key] < P.retx)
    {
        S[i].retxDone[key]++;
        if (P.t2Recover)
        {
            Simulator::Schedule(Seconds(std::uniform_real_distribution<double>(0, P.retxJitter + 1e-6)(tsRng)),
                                &LaqrSim::T2Retry,
                                this,
                                i,
                                key);
            return;
        }
        retxTx++;
        SendData(i, uint32_t(key >> 32), uint32_t(key & 0xffffffffu));
    }
}

void
LaqrSim::T2Retry(uint32_t i, uint64_t key)
{
    if (Gone(i, key) || (P.retxSuppress > 0 && S[i].heardShallower.count(key)))
    {
        retrySuppressed++;
        return;
    }
    retxTx++;
    retrySent++;
    retryDead += delivered.count(key) ? 1 : 0;
    SendData(i, uint32_t(key >> 32), uint32_t(key & 0xffffffffu));
}

double
LaqrSim::Survival(uint32_t i, uint32_t age) const
{
    // g(age) = y(age) / y(0), non-increasing in age, from the sender's own implicit ACKs
    const std::vector<double>& y = S[i].ageY;
    if (age == 0 || y[0] <= 0)
    {
        return 1.0;
    }
    double g = 1.0;
    for (uint32_t a = 1; a <= std::min<uint32_t>(age, 15); ++a)
    {
        if (y[a] >= 0)
        {
            g = std::min(g, std::max(0.02, y[a] / y[0]));
        }
    }
    return g;
}

uint32_t
LaqrSim::EarlySlots(uint32_t i, const std::vector<uint32_t>& list)
{
    auto all = uint32_t(list.size());
    if (P.earlyRetry <= 0 || P.protocol != "laqr")
    {
        return all;
    }
    std::vector<double> q; // q[r] = prod_{s <= r} (1 - a_s); a sink never forwards (a = 0)
    double miss = 1.0;
    for (uint32_t j : list)
    {
        miss *= S[j].sink ? 1.0 : 1.0 - Peff(i, j);
        q.push_back(miss);
    }
    double end = P.earlyPi + (1.0 - P.earlyPi) * miss;
    for (uint32_t r = 0; r < all; ++r)
    {
        if (end / (P.earlyPi + (1.0 - P.earlyPi) * q[r]) >= P.earlyRetry)
        {
            return r + 1;
        }
    }
    return all;
}

double
LaqrSim::Peff(uint32_t i, uint32_t j)
{
    double pe = PeffLink(i, j);
    if (P.ageModel && !S[j].sink)
    {
        pe *= Survival(i, Age(S[i].nbr[j]));
    }
    return pe;
}

double
LaqrSim::PeffLink(uint32_t i, uint32_t j)
{
    const Nbr& n = S[i].nbr[j];
    double pb = std::clamp(n.p, 0.0, 1.0);
    if (P.ackMode < 3 || S[j].sink || P.ageOnly > 0)
    {
        return pb;
    }
    if (P.thompson)
    {
        // posterior draw for this list (taken once per candidate in PriorityList)
        auto it = tsDraw.find(j);
        return it != tsDraw.end() ? it->second : n.ba / (n.ba + n.bb);
    }
    if (n.nd >= P.minDataSamples)
    {
        // ackMode 4: a success is only recorded if we also overhear the forward, so E[y] = p * q;
        // divide out the measured overhearing rate q
        return std::clamp(P.ackMode >= 4 ? n.pd / Overhearing(n) : n.pd, 0.0, 1.0);
    }
    // too few samples on this link: scale the beacon estimate by this node's observed/predicted
    // ratio
    return pb * std::min(1.0, S[i].obsRate / std::max(1e-3, S[i].predRate));
}

void
LaqrSim::CheckList(uint32_t i, uint64_t key, std::vector<uint32_t> list, std::vector<uint32_t> ages, uint32_t slots)
{
    // Holding-time anypath: a candidate is suppressed only by overhearing a higher-ranked forward.
    // If the first forward heard is rank m, ranks < m did not receive (else they would have
    // forwarded first): failure samples. Rank m: success sample. Ranks > m: censored. Sinks never
    // forward and are unobservable. Missing a forward because of a collision at i biases estimates
    // downward only.
    int m = -1;
    bool hasSink = false;
    for (uint32_t r = 0; r < list.size(); ++r)
    {
        if (S[list[r]].sink)
        {
            hasSink = true;
            continue;
        }
        if (S[i].heardFwd.count({key, list[r]}))
        {
            m = int(r);
            break;
        }
    }
    for (uint32_t r = 0; r < list.size(); ++r)
    {
        if (!S[list[r]].sink)
        {
            allN++;
            allT += gtRecv.count({i, key, list[r]}) ? 1.0 : 0.0;
        }
    }
    if (m >= 0)
    {
        // duplicates heard: later-ranked candidates that forwarded although c_m forwarded first
        uint32_t a = list[m];
        for (uint32_t r = m + 1; r < list.size(); ++r)
        {
            uint32_t b = list[r];
            if (S[b].sink)
            {
                continue;
            }
            bool dup = S[i].heardFwd.count({key, b}) > 0;
            dupHeard += dup ? 1.0 : 0.0;
            dupN += 1.0;
            if (P.coord > 0)
            {
                auto [it, fresh] = S[i].dupRate.try_emplace({a, b}, dup ? 1.0 : 0.0);
                if (!fresh)
                {
                    it->second += P.betaDup * ((dup ? 1.0 : 0.0) - it->second);
                }
            }
        }
    }
    bool sinkListed = false;
    for (uint32_t j : list)
    {
        sinkListed = sinkListed || S[j].sink;
    }
    if (P.ackMode == 5 && !list.empty() && !sinkListed)
    {
        // Observable: was any forward heard? Under the estimates, the first receiver forwards and
        // is overheard with its rate q, so P(no forward heard) = F + (1 - F)(1 - qbar), with F the
        // true hop failure. Invert with the expected first forwarder's qbar, and compare F with the
        // independent prediction prod(1 - p_eff) to learn the exponent theta.
        double fInd = 1.0, wSum = 0.0, wq = 0.0;
        for (uint32_t j : list)
        {
            double pe = Peff(i, j);
            double w = fInd * pe;
            wSum += w;
            wq += w * Overhearing(S[i].nbr[j]);
            fInd *= 1.0 - pe;
        }
        double qbar = wSum > 0 ? wq / wSum : 1.0;
        NodeState& ns = S[i];
        double b = ns.ccN == 0 ? 1.0 : P.betaC;
        ns.ccNoHeard += b * ((m < 0 ? 1.0 : 0.0) - ns.ccNoHeard);
        ns.ccQ += b * (qbar - ns.ccQ);
        ns.ccFind += b * (fInd - ns.ccFind);
        ns.ccN++;
        if (ns.ccN >= P.minHopSamples && ns.ccFind > 1e-6 && ns.ccFind < 0.999)
        {
            double fObs = std::clamp((ns.ccNoHeard - (1.0 - ns.ccQ)) / ns.ccQ, 1e-4, 0.999);
            ns.theta = std::clamp(std::log(fObs) / std::log(ns.ccFind), P.thetaMin, P.thetaMax);
        }
        thetaSum += ns.theta;
        thetaN++;
    }
    if (!list.empty() && !sinkListed)
    {
        // conditional-estimator test (diagnostic only; reads state, draws no random numbers)
        double predCond = 1.0, predRaw = 1.0, predCB = 1.0;
        bool betterFailed = true;
        for (uint32_t r = 0; r < list.size(); ++r)
        {
            Nbr& n = S[i].nbr[list[r]];
            bool t = gtRecv.count({i, key, list[r]}) > 0;
            // as PeffLink: links with too few data samples fall back to the scaled beacon estimate
            double fb = std::clamp(n.p, 0.0, 1.0) *
                        std::min(1.0, S[i].obsRate / std::max(1e-3, S[i].predRate));
            bool sampled = n.nd >= P.minDataSamples;
            double raw = sampled ? std::clamp(n.pd, 0.0, 1.0) : fb;
            double cb = sampled && P.ackMode >= 4 ? std::min(1.0, raw / Overhearing(n)) : raw;
            predCond *= 1.0 - (n.gtCR + 0.5) / (n.gtCS + 1.0);
            predRaw *= 1.0 - raw;
            predCB *= 1.0 - cb;
            if (betterFailed)
            {
                if (r >= 1)
                {
                    cN += 1.0;
                    cT += t ? 1.0 : 0.0;
                    cMarg += (n.gtR + 0.5) / (n.gtS + 1.0);
                }
                n.gtCR += t ? 1.0 : 0.0;
                n.gtCS += 1.0;
            }
            betterFailed = betterFailed && !t;
        }
        hopPredCond += predCond;
        hopPredRaw += predRaw;
        hopPredCB += predCB;
        {
            // mixture test (diagnostic only). Prediction uses pi learned from earlier hops only.
            double fInd = 1.0, wSum = 0.0, wq = 0.0, marg = 1.0;
            bool anyT = false;
            for (uint32_t j : list)
            {
                double pe = Peff(i, j);
                double w = fInd * pe;
                wSum += w;
                wq += w * Overhearing(S[i].nbr[j]);
                fInd *= 1.0 - pe;
                const Nbr& n = S[i].nbr[j];
                marg *= 1.0 - (n.gtR + 0.5) / (n.gtS + 1.0);
                anyT = anyT || gtRecv.count({i, key, j}) > 0;
            }
            NodeState& ns = S[i];
            double mix = ns.mxPi + (1.0 - ns.mxPi) * fInd;
            size_t b = std::min<size_t>(list.size(), 8);
            bN[b] += 1.0;
            bMiss[b] += anyT ? 0.0 : 1.0;
            bMarg[b] += marg;
            bRule[b] += fInd;
            bMix[b] += mix;
            hopPredMix += mix;
            piSum += ns.mxPi;
            // learn from observables only: no forward heard = F + (1 - F)(1 - qbar)
            double qbar = wSum > 0 ? wq / wSum : 1.0;
            double bw = ns.mxN == 0 ? 1.0 : P.betaC;
            ns.mxNoHeard += bw * ((m < 0 ? 1.0 : 0.0) - ns.mxNoHeard);
            ns.mxQ += bw * (qbar - ns.mxQ);
            ns.mxFind += bw * (fInd - ns.mxFind);
            ns.mxN++;
            if (ns.mxN >= P.minHopSamples && ns.mxFind < 0.999)
            {
                double fObs = std::clamp((ns.mxNoHeard - (1.0 - ns.mxQ)) / ns.mxQ, 0.0, 1.0);
                ns.mxPi = std::clamp((fObs - ns.mxFind) / (1.0 - ns.mxFind), 0.0, 0.9);
            }
        }
        uint32_t lastRec = m >= 0 ? uint32_t(m) : uint32_t(list.size()) - 1;
        for (uint32_t r = 1; r <= lastRec && r < list.size(); ++r)
        {
            double y = (int(r) == m) ? 1.0 : 0.0;
            recN1 += 1.0;
            recY1 += y;
            recYc1 += P.ackMode >= 4 ? y / Overhearing(S[i].nbr[list[r]]) : y;
            recT1 += gtRecv.count({i, key, list[r]}) ? 1.0 : 0.0;
        }
        double predRule = 1.0, predTrue = 1.0;
        bool anyTrue = false;
        for (uint32_t j : list)
        {
            Nbr& n = S[i].nbr[j];
            bool t = gtRecv.count({i, key, j}) > 0;
            predRule *= 1.0 - Peff(i, j);
            predTrue *= 1.0 - (n.gtR + 0.5) / (n.gtS + 1.0);
            n.gtR += t ? 1.0 : 0.0;
            n.gtS += 1.0;
            anyTrue = anyTrue || t;
        }
        hopN++;
        hopMiss += anyTrue ? 0.0 : 1.0;
        hopPredRule += predRule;
        hopPredTrue += predTrue;
    }
    if (list.empty() && P.openRetry == 0)
    {
        return;
    }
    uint32_t last = m >= 0 ? uint32_t(m) : slots - 1; // ranks whose slot has not come yet are censored (--earlyRetry)
    // with --noticeCensor: no forward heard, but a delivery notice for this packet reached i before the deadline.
    // A candidate may have decoded the copy and then dropped it on the notice, so silence says nothing about the
    // links: the whole hop is censored (no samples), as ranks below the first forward are.
    bool censored = P.noticeCensor > 0 && m < 0 && S[i].gone.count(key) > 0;
    noticeCensored += censored ? 1 : 0;
    for (uint32_t r = 0; !censored && r <= last && r < list.size(); ++r)
    {
        uint32_t j = list[r];
        if (S[j].sink)
        {
            continue;
        }
        double y = (int(r) == m) ? 1.0 : 0.0;
        if (P.ageModel)
        {
            double& a = S[i].ageY[std::min<uint32_t>(ages[r], 15)];
            a = a < 0 ? y : a + P.betaD * (y - a);
        }
        gtN++;
        gtY += y;
        gtYc += P.ackMode >= 4 ? y / Overhearing(S[i].nbr[j]) : y;
        bool truth = gtRecv.count({i, key, j}) > 0;
        gtT += truth ? 1.0 : 0.0;
        if (y == 0.0 && truth)
        {
            // received but recorded as a failure: did it never forward, or did the sender miss the
            // forward?
            (S[j].forwarded.count(key) ? fnMissed : fnNotFwd) += 1;
        }
        if (y == 1.0 && !truth)
        {
            fpOther += 1; // forwarded a copy it got from another sender
        }
        Nbr& n = S[i].nbr[j];
        n.ba = P.tsForget * n.ba + y;
        n.bb = P.tsForget * n.bb + (1.0 - y);
        n.pd = n.nd == 0 ? y : n.pd + P.betaD * (y - n.pd);
        n.nd++;
        S[i].obsRate += P.betaD * (y - S[i].obsRate);
        S[i].predRate += P.betaD * (std::clamp(n.p, 0.0, 1.0) - S[i].predRate);
    }
    (m >= 0 ? ackOk : ackFail)++;
    if (P.adaptRho > 0 && !hasSink && !list.empty() && !censored)
    {
        double fail = m < 0 ? 1.0 : 0.0;
        double lo = std::log10(1.0 - P.rhoMax), hi = std::log10(1.0 - P.rhoMin);
        S[i].rhoX = std::clamp(S[i].rhoX - P.rhoEta * (fail - P.adaptRho), lo, hi);
        rhoSum += 1.0 - std::pow(10.0, S[i].rhoX);
        rhoN += 1.0;
    }
    if (P.retx > 0 && (!list.empty() || P.openRetry > 0))
    {
        // retry test (diagnostic only; reads state, draws no random numbers)
        auto rit = S[i].retxDone.find(key);
        uint32_t attempt = rit == S[i].retxDone.end() ? 0 : rit->second;
        size_t b = std::min<size_t>(list.size(), 8);
        if (attempt == 0 && !sinkListed)
        {
            bool fail = true;
            for (uint32_t j : list)
            {
                fail = fail && !gtRecv.count({i, key, j});
            }
            a0N[b] += 1.0;
            a0F[b] += fail ? 1.0 : 0.0;
            if (fail)
            {
                std::set<uint32_t>& prior = rtPrior[{i, key}];
                for (auto it = gtRecv.lower_bound({i, key, 0u});
                     it != gtRecv.end() && std::get<0>(*it) == i && std::get<1>(*it) == key;
                     ++it)
                {
                    prior.insert(std::get<2>(*it));
                }
            }
            else if (m < 0)
            {
                spurious += 1.0;
            }
        }
        else if (attempt == 1)
        {
            auto pit = rtPrior.find({i, key});
            if (pit != rtPrior.end())
            {
                bool ok = false;
                for (uint32_t j : list)
                {
                    ok = ok || (gtRecv.count({i, key, j}) && !pit->second.count(j));
                }
                a1N[b] += 1.0;
                a1F[b] += ok ? 0.0 : 1.0;
                rtPrior.erase(pit);
            }
        }
    }
    // optional time diversity: nobody was heard forwarding and no sink could have taken it
    uint32_t maxRetx = P.retx + ((P.adaptRetx && S[i].fast) ? 1u : 0u);
    if (P.stepRetx >= 0 && steppedIn.count({i, key}))
    {
        maxRetx = std::min<uint32_t>(maxRetx, P.stepRetx);
    }
    // QLAR: a sink never forwards, so no implicit ACK ever arrives and the paper's rule ("no
    // implicit ACK before the timeout -> retransmit") resends a sink hop up to the limit
    bool sinkRetx = Qlar() && hasSink && P.qlarSinkRetx;
    // --sinkRetry: the delivery notice is the sink's acknowledgement; without one the last hop may have failed
    sinkRetx = sinkRetx || (P.sinkRetry > 0 && P.notice > 0 && hasSink && !S[i].gone.count(key));
    if (m < 0 && !hasSink && S[i].retxDone[key] >= maxRetx)
    {
        retxExhausted++;
        fateExhausted.insert(key);
        if (P.gate > 0 && GateHeld(i, key))
        {
            fateGateHeld.insert(key);
        }
        if (list.empty() || !gtRecv.count({i, key, list[0]}))
        {
            exhaustedNoRx++; // the (first) candidate never decoded any copy we sent
        }
    }
    if (m < 0 && (!hasSink || sinkRetx) && maxRetx > 0 && S[i].retxDone[key] < maxRetx)
    {
        S[i].retxDone[key]++;
        earlyRetries += slots < list.size() ? 1 : 0;
        sinkRetries += hasSink ? 1 : 0;
        if (Qlar() && P.qlarReselect && !list.empty())
        {
            S[i].qlarFailed[key].insert(list[0]);
        }
        bool firstRx =
            false; // diagnostic: a listed candidate did decode the attempt (ackMode >= 3)
        for (uint32_t j : list)
        {
            firstRx = firstRx || gtRecv.count({i, key, j}) > 0;
        }
        if (P.retryBusy > 0)
        {
            double share = std::min(1.0, double(RecentOthers(i, key)) / P.retryBusy);
            double back = std::uniform_real_distribution<double>(0, P.retxJitter)(tsRng) * share;
            retryBackSum += back;
            retryBackN++;
            Simulator::Schedule(Seconds(back), &LaqrSim::RetryDecide, this, i, key, firstRx);
        }
        else if (P.retxSuppress >= 2)
        {
            Simulator::Schedule(Seconds(P.suppressWait),
                                &LaqrSim::RetryDecide,
                                this,
                                i,
                                key,
                                firstRx);
        }
        else
        {
            RetryDecide(i, key, firstRx);
        }
    }
}

uint32_t
LaqrSim::RecentOthers(uint32_t i, uint64_t key)
{
    auto& q = S[i].recent;
    double from = Simulator::Now().GetSeconds() - P.retryBusyS;
    while (!q.empty() && q.front().first < from)
    {
        q.pop_front();
    }
    if (P.calmAll > 0)
    {
        return uint32_t(q.size());
    }
    std::set<uint64_t> others;
    for (const auto& [t, k] : q)
    {
        if (k != key)
        {
            others.insert(k);
        }
    }
    return uint32_t(others.size());
}

void
LaqrSim::RetryDecide(uint32_t i, uint64_t key, bool firstRx)
{
    if (P.retxSuppress > 0 && S[i].heardShallower.count(key))
    {
        retrySuppressed++;
        suppressedSpurious += firstRx ? 1.0 : 0.0;
        if (P.gate > 0 && GateHeld(i, key))
        {
            fateSuppHeld.insert(key);
        }
        return;
    }
    if (Gone(i, key))
    {
        return; // the packet has been delivered: no retry
    }
    if (P.retryHeard > 0 && SendersHeard(i, key) >= P.retryHeard)
    {
        retryCrowded++;
        return;
    }
    retrySent++;
    retrySentSpurious += firstRx ? 1.0 : 0.0;
    retryDead += delivered.count(key) ? 1 : 0;
    if (firstRx)
    {
        double sentAt = lastSend[{i, key}];
        bool missed = false, before = false, heldStill = false, gone = false;
        for (auto it = gtRecv.lower_bound({i, key, 0u});
             it != gtRecv.end() && std::get<0>(*it) == i && std::get<1>(*it) == key;
             ++it)
        {
            uint32_t j = std::get<2>(*it);
            auto f = fwdTime.find({j, key});
            missed = missed || (f != fwdTime.end() && f->second >= sentAt);
            before = before || (f != fwdTime.end() && f->second < sentAt);
            heldStill = heldStill || S[j].held.count(key) > 0;
            gone = gone || S[j].gone.count(key) > 0;
        }
        (missed ? whyMissed : heldStill ? whyHeld : gone ? whyGone : before ? whyBefore : whyStood)++;
    }
    retxTx++;
    SendData(i, uint32_t(key >> 32), uint32_t(key & 0xffffffffu));
}

bool
LaqrSim::Gone(uint32_t i, uint64_t key)
{
    if (P.notice == 0 || !S[i].gone.count(key))
    {
        return false;
    }
    goneDrops++;
    return true;
}

void
LaqrSim::LearnGone(uint32_t j, uint64_t key)
{
    auto a = S[j].answers.find(key);
    if (a != S[j].answers.end())
    {
        a->second.Cancel(); // someone else has said it
        S[j].answers.erase(a);
    }
    if (S[j].gone.insert(key).second)
    {
        if (P.goneIds > 0)
        {
            S[j].goneRecent.emplace_front(Simulator::Now().GetSeconds(), key);
            S[j].goneRecent.resize(std::min<size_t>(S[j].goneRecent.size(), P.goneIds));
        }
        auto hit = S[j].held.find(key);
        if (hit != S[j].held.end())
        {
            hit->second.Cancel(); // holding a copy of a packet that has already arrived
            S[j].held.erase(hit);
            goneDrops++;
        }
    }
}

void
LaqrSim::NoticeHeard(uint32_t j, uint32_t s, uint64_t key, float depth, bool fresh)
{
    if (P.noticeRelay <= 0 || S[j].sink || S[j].dead)
    {
        return;
    }
    auto r = S[j].relays.find(key);
    if (r != S[j].relays.end())
    {
        if (depth >= Depth(j) && ++r->second.second >= P.relayCount)
        {
            r->second.first.Cancel(); // the news is already as far down as j could take it
            S[j].relays.erase(r);
            relaysCancelled++;
        }
        return;
    }
    double gain = Depth(j) - depth;
    auto sent = lastSend.find({j, key});
    if (!fresh || gain <= 0 || sent == lastSend.end())
    {
        return; // not news, not below the announcer, or j never sent this packet
    }
    double wait = P.k * (P.listLenMax - 1) + P.ackWait + P.retxJitter; // the longest wait before one retry
    if (Simulator::Now().GetSeconds() - sent->second > P.retx * wait)
    {
        return;
    }
    double tau = P.noticeRelay * (1.0 - std::min(1.0, gain / P.R)) +
                 std::uniform_real_distribution<double>(0, 0.25 * P.noticeRelay)(tsRng);
    S[j].relays[key] = {Simulator::Schedule(Seconds(tau), &LaqrSim::SendRelay, this, j, key), 0};
}

void
LaqrSim::SendRelay(uint32_t j, uint64_t key)
{
    S[j].relays.erase(key);
    if (S[j].dead)
    {
        return;
    }
    LaqrHeader h;
    h.type = 3;
    h.sender = j;
    h.txseq = UINT32_MAX;
    h.src = uint32_t(key >> 32);
    h.pktId = uint32_t(key & 0xffffffffu);
    h.depth = Depth(j);
    Ptr<Packet> out = Create<Packet>(0);
    out->AddHeader(h);
    if (!S[j].dev->Send(out, S[j].dev->GetBroadcast(), 0))
    {
        relaysFailed++;
        return;
    }
    relaysSent++;
    if (tr.is_open())
    {
        tr << "A," << Now() << "," << j << "," << h.src << "," << h.pktId << ",3\n"; // a relayed notice
    }
}

void
LaqrSim::ScheduleAnswer(uint32_t j, uint64_t key, uint8_t type, const std::vector<uint32_t>& list, bool open)
{
    if (P.answer < (type == 3 ? 1u : 2u) || !HoldingTimeAnypath() || S[j].sink || S[j].answers.count(key))
    {
        return;
    }
    if (type == 4 && P.answerAlive && !S[j].heardShallower.count(key) && S[j].retxDone[key] >= P.retx)
    {
        return; // our own branch has died: let the sender try again
    }
    auto pos = std::find(list.begin(), list.end(), j);
    double extra = 0;
    if (pos == list.end())
    {
        if (type != 3 || !P.answerOpen || !open)
        {
            return;
        }
        extra = std::uniform_real_distribution<double>(0, P.openSpan)(tsRng);
    }
    S[j].answers[key] = Simulator::Schedule(MilliSeconds(1) + Seconds(P.answerSlot * double(pos - list.begin()) + extra),
                                            &LaqrSim::SendAnswer,
                                            this,
                                            j,
                                            key,
                                            type);
}

void
LaqrSim::SendAnswer(uint32_t j, uint64_t key, uint8_t type)
{
    S[j].answers.erase(key);
    if (S[j].dead)
    {
        return;
    }
    LaqrHeader h;
    h.type = S[j].gone.count(key) ? 3 : type;
    h.sender = j;
    h.txseq = UINT32_MAX;
    h.src = uint32_t(key >> 32);
    h.pktId = uint32_t(key & 0xffffffffu);
    h.depth = Depth(j);
    if (h.type == 4)
    {
        auto a = S[j].ahead.find(key);
        h.depth = a == S[j].ahead.end() ? h.depth : std::min(h.depth, a->second.first);
    }
    Ptr<Packet> out = Create<Packet>(0);
    out->AddHeader(h);
    if (!S[j].dev->Send(out, S[j].dev->GetBroadcast(), 0))
    {
        answersFailed++;
        return;
    }
    (h.type == 3 ? answersGone : answersAhead)++;
    if (tr.is_open())
    {
        tr << "A," << Now() << "," << j << "," << h.src << "," << h.pktId << "," << int(h.type)
           << "\n"; // sensor j answers: 3 = delivered, 4 = already further up
    }
}

void
LaqrSim::SendNotice(uint32_t k, uint64_t key, uint32_t via)
{
    // a 30-byte header-only packet (type 3) carrying the delivered packet's id, sent by sink k. The
    // sequence field, unused by notices, names the node whose copy the sink decoded (same size; read
    // only by the free-sonar ranging, scripts/free_sonar.py)
    LaqrHeader h;
    h.type = 3;
    h.sender = k;
    h.txseq = via;
    h.src = uint32_t(key >> 32);
    h.pktId = uint32_t(key & 0xffffffffu);
    h.depth = Depth(k);
    for (uint64_t d : P.sinkShare ? recentDelivered : recentAt[k])
    {
        if (d != key && h.plist.size() < P.noticeLast)
        {
            h.plist.push_back(uint32_t((d >> 32) << 24) | uint32_t(d & 0xffffffu));
        }
    }
    if (P.sinkAgain > 0)
    {
        noticeAt[{k, key}] = Now();
    }
    Ptr<Packet> out = Create<Packet>(0);
    out->AddHeader(h);
    Ptr<UanPhy> phy = S[k].dev->GetPhy();
    bool cw = P.mac == "cw" && P.noticeDb > 0;
    double normal = cw ? S[k].normalDb : phy->GetTxPowerDb();
    uint64_t before = S[k].txStarts;
    if (P.noticeDb > 0)
    {
        phy->SetTxPowerDb(P.noticeDb); // ALOHA hands the packet to the PHY at once, so this applies
    }
    bool sent = S[k].dev->Send(out, S[k].dev->GetBroadcast(), 0);
    if (sent)
    {
        noticeTx++;
        if (tr.is_open())
        {
            tr << "K," << Now() << "," << k << "," << h.src << "," << h.pktId << "\n";
        }
    }
    if (cw && sent && S[k].txStarts == before)
    {
        S[k].noticeHigh = true; // queued behind carrier sense: restored when its transmission starts
        return;
    }
    if (!(cw && S[k].noticeHigh))
    {
        phy->SetTxPowerDb(normal);
    }
}

void
LaqrSim::TxStarted(uint32_t k)
{
    S[k].txStarts++;
    if (S[k].noticeHigh)
    {
        S[k].dev->GetPhy()->SetTxPowerDb(S[k].normalDb);
        S[k].noticeHigh = false;
    }
}

void
LaqrSim::Fire(uint32_t j, uint64_t key)
{
    S[j].held.erase(key);
    if (S[j].forwarded.count(key) || Gone(j, key))
    {
        return;
    }
    S[j].forwarded.insert(key);
    openSent += P.openRetry > 0 && steppedIn.count({j, key}) ? 1 : 0;
    SendData(j, uint32_t(key >> 32), uint32_t(key & 0xffffffffu));
}

void
LaqrSim::EndRound()
{
    gtRecv.clear();
    for (uint32_t i = 0; i < S.size(); ++i)
    {
        if (S[i].sink)
        {
            continue;
        }
        if (tr.is_open())
        {
            tr << "E," << Now() << "," << i << "," << Energy(i) << "\n";
        }
        if (anim)
        {
            anim->UpdateNodeCounter(energyCounter, i, Energy(i));
        }
    }
    for (auto& s : S)
    {
        s.heardFwd.clear();
        s.heardShallower.clear();
        s.ahead.clear();
        if (P.strictRetx == 0)
        {
            s.retxDone.clear();
        }
        for (auto& [k, e] : s.held)
        {
            holdsCut += e.IsPending();
            if (P.cutHolds)
            {
                e.Cancel();
            }
        }
        if (P.cutHolds)
        {
            s.held.clear();
        }
    }
    double pdr = gen ? double(delivered.size()) / gen : 0;
    if (P.fixedL > 0)
    {
        listLen = P.fixedL;
    }
    else if (pdr > P.pdrTh) // QLFR multipath suppression (Sec. IV-D)
    {
        listLen = std::max<uint32_t>(1, listLen - 1);
    }
    else
    {
        listLen = std::min<uint32_t>(P.listLenMax, listLen + 1);
    }
}

void
LaqrSim::Report() const
{
    double used = 0, minLife = 1e30, T = P.rounds * P.roundS;
    for (uint32_t i = 0; i < S.size(); ++i)
    {
        if (S[i].sink)
        {
            continue;
        }
        double u = P.eIni - S[i].src->GetRemainingEnergy();
        used += u;
        minLife = std::min(minLife, P.eIni * T / std::max(u, 1e-12));
    }
    double delay = 0;
    for (auto& [k, d] : delivered)
    {
        delay += d;
    }
    std::cout << P.protocol << "," << P.nSensors << "," << P.seed << "," << P.speed << ","
              << (gen ? double(delivered.size()) / gen : 0) << ","
              << (delivered.empty() ? NAN : delay / delivered.size()) << "," << used << ","
              << minLife << "," << double(dataTx) / std::max(gen, 1u) << "," << helloTx << ","
              << sendFails << std::endl;
    if (P.noticeRelay > 0 || P.helloDense > 0 || P.goneIds > 0 || P.route || P.openRetry > 0 || P.retryHeard > 0 || P.sinkAgain > 0)
    {
        std::cerr << "v5 routeLists=" << routeLists << " routeFallbacks=" << routeFallbacks << " openHeld=" << openHeld << " openSent=" << openSent << " openEmptySent=" << openEmptySent << " calmClosed=" << calmClosed << " retryCrowded=" << retryCrowded << " noticesAgain=" << noticesAgain << " noticeRelays=" << relaysSent << " relaysCancelled=" << relaysCancelled << " relaysFailed=" << relaysFailed
                  << " thinHellos=" << denseHellos << " goneIdsSent=" << goneIdsSent << " goneIdsNew=" << goneIdsNew << std::endl;
    }
    if (P.perPacket)
    {
        std::cerr << "packets pkts=";
        for (auto& [k, d] : delivered)
        {
            std::cerr << (k >> 32) << ":" << (k & 0xffffffffu) << ":" << d << ";";
        }
        std::cerr << std::endl;
    }
    {
        // richer metrics (diagnostic only, stderr): delay percentiles over delivered packets,
        // projected lifetime of every sensor (e_ini * T / energy used; the first-node lifetime
        // above is the minimum), and Jain's fairness index of energy use across sensors
        std::vector<double> d, life, use;
        for (auto& [k, v] : delivered)
        {
            d.push_back(v);
        }
        for (uint32_t i = 0; i < S.size(); ++i)
        {
            if (!S[i].sink)
            {
                double u = P.eIni - S[i].src->GetRemainingEnergy();
                use.push_back(u);
                life.push_back(P.eIni * T / std::max(u, 1e-12));
            }
        }
        auto pct = [](std::vector<double> v, double q) -> double {
            if (v.empty())
            {
                return std::nan("");
            }
            std::sort(v.begin(), v.end());
            return v[std::min(v.size() - 1, size_t(q * (v.size() - 1) + 0.5))];
        };
        double s1 = 0, s2 = 0;
        for (double u : use)
        {
            s1 += u;
            s2 += u * u;
        }
        double jain = s2 > 0 ? s1 * s1 / (use.size() * s2) : 1.0;
        // delivery per round of generation (learning curve): packets generated in round r and
        // delivered
        std::vector<double> gr(P.rounds + 1, 0.0), dr(P.rounds + 1, 0.0);
        for (auto& [k, t] : t0)
        {
            size_t r = std::min<size_t>(P.rounds, size_t(t / P.roundS));
            gr[r] += 1.0;
            dr[r] += delivered.count(k) ? 1.0 : 0.0;
        }
        std::cerr << "curve killed=" << killed << " pdr=";
        for (uint32_t r = 0; r < P.rounds; ++r)
        {
            std::cerr << (r ? ";" : "") << (gr[r] > 0 ? dr[r] / gr[r] : std::nan(""));
        }
        std::cerr << std::endl;
        std::cerr << "metrics delayP50=" << pct(d, 0.5) << " delayP90=" << pct(d, 0.9)
                  << " delayP99=" << pct(d, 0.99) << " lifeP10=" << pct(life, 0.1)
                  << " lifeP50=" << pct(life, 0.5) << " energyJain=" << jain << std::endl;
    }
    std::cerr << "debug meanRho=" << (rhoN > 0 ? rhoSum / rhoN : 0)
              << " qlarDist50m=" << qlarDist[0] << "/" << qlarDist[1] << "/" << qlarDist[2] << "/"
              << qlarDist[3] << "/" << qlarDist[4] << "/" << qlarDist[5]
              << " exhausted=" << retxExhausted << " exhaustedNoRx=" << exhaustedNoRx
              << " loopDrops=" << loopDrops << " holeCached=" << qlarHoleCached
              << " helloSkipped=" << helloSkipped << " helloRx=" << helloRx << " dataRx=" << dataRx
              << " candRx=" << candRx << " voidDrops=" << voidDrops << " gen=" << gen
              << " dataTx=" << dataTx << " fwdNodes=" <<
        [this] {
            size_t f = 0;
            for (auto& n : S)
            {
                f += n.forwarded.size();
            }
            return f;
        }()
              << " meanList=" << listSum / std::max(1u, dataTx) << " holdsCut=" << holdsCut
              << " retxTx=" << retxTx << " retrySent=" << retrySent
              << " retrySentSpurious=" << retrySentSpurious
              << " holdsKept=" << holdsKept << " retryBack=" << retryBackSum / std::max(1.0, retryBackN)
              << " retrySuppressed=" << retrySuppressed << " floorStops=" << floorStops
              << " noticeTx=" << noticeTx << " noticeRx=" << noticeRx << " goneDrops=" << goneDrops
              << " noticeCensored=" << noticeCensored
              << " whyMissed=" << whyMissed << " whyBefore=" << whyBefore << " whyHeld=" << whyHeld << " whyGone=" << whyGone
              << " whyStood=" << whyStood << " retryDead=" << retryDead << " dataDead=" << dataDead
              << " answersGone=" << answersGone << " answersAhead=" << answersAhead << " answersFailed=" << answersFailed
              << " earlyRetries=" << earlyRetries << " sinkRetries=" << sinkRetries << " deadEndLast=" << deadEndLast
              << [this] {
                     // --deploy: delivery and mean delay of the packets of vehicles and of anchored sources
                     if (!P.deploy)
                     {
                         return std::string();
                     }
                     double g[2] = {0, 0}, d[2] = {0, 0}, t[2] = {0, 0};
                     for (const auto& [k, start] : t0)
                     {
                         int m = kind[uint32_t(k >> 32)] == MOBILE;
                         auto it = delivered.find(k);
                         g[m]++;
                         d[m] += it != delivered.end();
                         t[m] += it != delivered.end() ? it->second : 0;
                     }
                     std::ostringstream o;
                     o << " pdrAnchored=" << (g[0] ? d[0] / g[0] : NAN) << " pdrMobile=" << (g[1] ? d[1] / g[1] : NAN)
                       << " delayAnchored=" << (d[0] ? t[0] / d[0] : NAN) << " delayMobile=" << (d[1] ? t[1] / d[1] : NAN)
                       << " maxSwing=" << maxSwing;
                     return o.str();
                 }()
              << " gatedOut=" << gatedOut << " gateReleased=" << gateReleased
              << " gateCleared=" << gateCleared << " gatedOnLast=" << gatedOnLast
              << " gateOpened=" << gateOpened << " candBehind=" << candBehind
              << " hiddenShare=" << (pairsN ? pairsHidden / pairsN : 0) << " lostFate=" <<
        [this] {
            // lost packets by fate: gate-held at exhaustion / exhausted otherwise /
            // gate-held at a cancelled retry / none of these
            uint32_t a = 0, b = 0, c = 0, o = 0;
            for (const auto& [k, t] : t0)
            {
                if (delivered.count(k))
                {
                    continue;
                }
                if (fateGateHeld.count(k))
                {
                    a++;
                }
                else if (fateExhausted.count(k))
                {
                    b++;
                }
                else if (fateSuppHeld.count(k))
                {
                    c++;
                }
                else
                {
                    o++;
                }
            }
            return std::to_string(a) + "/" + std::to_string(b) + "/" + std::to_string(c) + "/" +
                   std::to_string(o);
        }()
              << " suppressedSpurious=" << suppressedSpurious << " ackOk=" << ackOk
              << " ackFail=" << ackFail << " gtN=" << gtN << " estMean=" << (gtN ? gtY / gtN : 0)
              << " estCorr=" << (gtN ? gtYc / gtN : 0) << " trueMean=" << (gtN ? gtT / gtN : 0)
              << " allTrue=" << (allN ? allT / allN : 0) << " fnNotFwd=" << fnNotFwd
              << " fnMissed=" << fnMissed << " fpOther=" << fpOther << " hopN=" << hopN
              << " hopMiss=" << (hopN ? hopMiss / hopN : 0)
              << " hopPredRule=" << (hopN ? hopPredRule / hopN : 0)
              << " hopPredTrue=" << (hopN ? hopPredTrue / hopN : 0) << " cN=" << cN
              << " cTrue=" << (cN ? cT / cN : 0) << " cMarg=" << (cN ? cMarg / cN : 0)
              << " recN1=" << recN1 << " recY1=" << (recN1 ? recY1 / recN1 : 0)
              << " recYc1=" << (recN1 ? recYc1 / recN1 : 0)
              << " recT1=" << (recN1 ? recT1 / recN1 : 0)
              << " hopPredCond=" << (hopN ? hopPredCond / hopN : 0)
              << " hopPredRaw=" << (hopN ? hopPredRaw / hopN : 0)
              << " hopPredCB=" << (hopN ? hopPredCB / hopN : 0)
              << " hopPredMix=" << (hopN ? hopPredMix / hopN : 0)
              << " meanPi=" << (hopN ? piSum / hopN : 0) << " byL=";
    for (size_t b = 1; b <= 8; ++b)
    {
        std::cerr << (b > 1 ? ";" : "") << bN[b] << ":" << bMiss[b] << ":" << bMarg[b] << ":"
                  << bRule[b] << ":" << bMix[b];
    }
    std::cerr << " spurious=" << spurious << " retry=";
    for (size_t b = 1; b <= 8; ++b)
    {
        std::cerr << (b > 1 ? ";" : "") << a0N[b] << ":" << a0F[b] << ":" << a1N[b] << ":"
                  << a1F[b];
    }
    std::cerr << " theta=" << (thetaN ? thetaSum / thetaN : 0)
              << " dupRate=" << (dupN ? dupHeard / dupN : 0)
              << " fastFrac=" << fastRounds / std::max(1.0, double(S.size()) * P.rounds)
              << " g1=" << (g1N ? g1Sum / g1N : 0) << std::endl;
    if (P.protocol == "lqarp")
    {
        std::cerr << "lqarp decisions=" << lqarpDecisions
                  << " zeroRewardShare=" << lqarpZeroReward / std::max(1.0, lqarpDecisions)
                  << std::endl;
    }
    if (P.protocol == "lqt2or")
    {
        std::cerr << "lqt2or fibTx=" << fibTx << " wins=" << t2Wins << " noWin=" << t2NoWin
                  << " labelY1=" << t2Y1 << " labelY0=" << t2Y0
                  << " meanPnovoid=" << (t2PN ? t2PSum / t2PN : 0) << std::endl;
    }
    if (P.rangeCut > 0)
    {
        std::cerr << "range R=" << P.rangeCut << " receptionsBeyondR=" << rangeCutDrops << std::endl;
    }
}

// ------------------------------------------------------------------------------------------
// calibration
static void
Calibrate(Params P)
{
    // two nodes; node 0 sends 400 packets to broadcast at distance d; count receptions at node 1
    for (double d : {50.0, 100.0, 125.0, 150.0, 175.0, 200.0, 250.0})
    {
        NodeContainer nc;
        nc.Create(2);
        MobilityHelper mh;
        mh.SetMobilityModel("ns3::ConstantPositionMobilityModel");
        mh.Install(nc);
        nc.Get(0)->GetObject<MobilityModel>()->SetPosition(Vector(0, 0, 100));
        nc.Get(1)->GetObject<MobilityModel>()->SetPosition(Vector(d, 0, 100));
        UanTxMode mode = UanTxModeFactory::CreateMode(UanTxMode::PSK,
                                                      P.rateBps,
                                                      P.rateBps,
                                                      P.fcHz,
                                                      P.bwHz,
                                                      2,
                                                      "BPSK");
        UanModesList modes;
        modes.AppendMode(mode);
        UanHelper uan;
        uan.SetPhy("ns3::UanPhyGen",
                   "PerModel",
                   StringValue("ns3::UanPhyPerCommonModes"),
                   "SupportedModes",
                   UanModesListValue(modes),
                   "TxPower",
                   DoubleValue(P.txPowerDb),
                   "RxThreshold",
                   DoubleValue(P.rxThreshDb));
        uan.SetMac("ns3::UanMacAloha");
        Ptr<UanChannel> ch = CreateObject<UanChannel>();
        ch->SetPropagationModel(MakePropModel(P));
        ch->SetNoiseModel(CreateObject<UanNoiseModelDefault>());
        NetDeviceContainer devs = uan.Install(nc, ch);
        uint32_t rx = 0;
        devs.Get(1)->SetReceiveCallback(NetDevice::ReceiveCallback(
            [&rx](Ptr<NetDevice>, Ptr<const Packet>, uint16_t, const Address&) {
                rx++;
                return true;
            }));
        for (uint32_t t = 0; t < 400; ++t)
        {
            Simulator::Schedule(Seconds(t * 0.5), [&devs, &P]() {
                devs.Get(0)->Send(Create<Packet>(P.dataBytes), devs.Get(0)->GetBroadcast(), 0);
            });
        }
        Simulator::Run();
        Simulator::Destroy();
        std::cout << "calib," << P.txPowerDb << "," << d << "," << (P.rangeCut > 0 && d > P.rangeCut ? 0.0 : rx / 400.0) << std::endl;
    }
}

int
main(int argc, char* argv[])
{
    Params P;
    bool calib = false;
    CommandLine cmd(__FILE__);
    cmd.AddValue("protocol", "qlfr | laqr | dbr | qlar | lqarp | lqt2or", P.protocol);
    cmd.AddValue("lqarpAlpha", "LQARP learning rate (paper: 0.9)", P.lqarpAlpha);
    cmd.AddValue("lqarpGamma", "LQARP discount factor (not given in the paper)", P.lqarpGamma);
    cmd.AddValue("t2Alpha", "LQ-T2OR learning rate (paper: 0.1)", P.t2Alpha);
    cmd.AddValue("t2Gamma", "LQ-T2OR discount factor (paper: 0.9)", P.t2Gamma);
    cmd.AddValue("t2Mu0", "LQ-T2OR base holding-time rate mu0 (paper: 1)", P.t2Mu0);
    cmd.AddValue("t2Mu1", "LQ-T2OR holding-time rate gain mu1 (paper: 4)", P.t2Mu1);
    cmd.AddValue("t2Rho", "LQ-T2OR downstream link threshold for K3 (not given)", P.t2Rho);
    cmd.AddValue("t2Beta", "LQ-T2OR LNB-2 tracking step (not given)", P.t2Beta);
    cmd.AddValue("t2Bins", "LQ-T2OR bins per evidence feature (not given)", P.t2Bins);
    cmd.AddValue("nodes", "number of sensor nodes", P.nSensors);
    cmd.AddValue("sources", "number of source nodes on the sea floor (offered load)", P.nSources);
    cmd.AddValue("rounds", "packet rounds", P.rounds);
    cmd.AddValue("seed", "random seed / run", P.seed);
    cmd.AddValue("speed", "random-walk speed (m/s)", P.speed);
    cmd.AddValue("dataJitter", "max per-source data start jitter (s)", P.dataJitter);
    cmd.AddValue("roundS", "round length (s)", P.roundS);
    cmd.AddValue("k", "holding-time step (s)", P.k);
    cmd.AddValue("pdrTh", "QLFR multipath-suppression threshold", P.pdrTh);
    cmd.AddValue("fixedL",
                 "QLFR: fixed global list length (0 = adaptive, as in the paper)",
                 P.fixedL);
    cmd.AddValue("beta", "LAQR link EWMA rate", P.beta);
    cmd.AddValue("suppressHello",
                 "skip a beacon after data sent within this many rounds (0 = off)",
                 P.suppressHello);
    cmd.AddValue("fadingK", "Rician K of per-packet fading (< 0: off; 0: Rayleigh)", P.fadingK);
    cmd.AddValue("shadowDb",
                 "log-normal shadowing sigma, dB, per link and round (0: off)",
                 P.shadowDb);
    cmd.AddValue("fadeCorrS",
                 "coherence time of the Rician fading, s: each link's fade evolves as a Gauss-Markov "
                 "process with correlation exp(-dt/Tc) (0: independent per packet)",
                 P.fadeCorrS);
    cmd.AddValue("fadeTrace",
                 "replay a measured gain series (CSV: time_s, hydrophone columns) per link; overrides "
                 "--fadingK",
                 P.fadeTrace);
    cmd.AddValue("drainW", "drain-aware ranking weight (0 = off)", P.drainW);
    cmd.AddValue("rho", "LAQR per-hop reliability target", P.rho);
    cmd.AddValue("wLq", "LAQR link-quality weight", P.wLq);
    cmd.AddValue("prior", "LAQR prior link success", P.prior);
    cmd.AddValue("nSinks", "number of surface sinks", P.nSinks);
    cmd.AddValue("area", "side of the deployment cube (m); sources at its floor, sinks on its surface", P.area);
    cmd.AddValue("cutHolds", "cancel pending forwards at round end", P.cutHolds);
    cmd.AddValue(
        "mac",
        "MAC protocol: aloha | cw (UanMacCw) | rc (UanMacRc; cannot carry broadcast routing)",
        P.mac);
    cmd.AddValue("cw", "UanMacCw contention window (slots)", P.cw);
    cmd.AddValue("cwSlot", "UanMacCw slot time (s)", P.cwSlot);
    cmd.AddValue("maxAttempts",
                 "routing-layer retries when the MAC refuses a packet",
                 P.maxAttempts);
    cmd.AddValue(
        "ackMode",
        "0: beacon estimator (LAQR); 3: rank-attributed implicit ACKs (LAQR-CA); "
        "4: LAQR-CB, 3 + bias correction; 5: LAQR-CC, 4 + correlation-calibrated list rule",
        P.ackMode);
    cmd.AddValue("qForget",
                 "ackMode 4: per-round forgetting factor of overhearing counts",
                 P.qForget);
    cmd.AddValue("qMin", "ackMode 4: floor on the overhearing rate", P.qMin);
    cmd.AddValue("betaC", "ackMode 5: EWMA rate of hop-level statistics", P.betaC);
    cmd.AddValue("thetaMin", "ackMode 5: lower clamp on the correlation exponent", P.thetaMin);
    cmd.AddValue("thetaMax", "ackMode 5: upper clamp on the correlation exponent", P.thetaMax);
    cmd.AddValue("minHopSamples", "ackMode 5: hops before theta is used", P.minHopSamples);
    cmd.AddValue("lambda",
                 "laqr: > 0 uses the marginal-utility list rule (add a candidate while "
                 "miss * p_eff >= lambda) instead of the rho target",
                 P.lambda);
    cmd.AddValue(
        "coord",
        "laqr: > 0 skips candidates whose learned duplicate rate after a listed one exceeds it",
        P.coord);
    cmd.AddValue("betaDup", "laqr: EWMA rate of the pairwise duplicate estimate", P.betaDup);
    cmd.AddValue("ageModel",
                 "laqr: learned link-survival model g(age) from implicit ACKs (LAQR-A)",
                 P.ageModel);
    cmd.AddValue("ageOnly", "ageModel: 1 = links from beacons, only the survival factor g(age) is learned from data packets", P.ageOnly);
    cmd.AddValue("adaptBeacon",
                 "laqr: beacon every round while the learned g(1) is below this (0 = off)",
                 P.adaptBeacon);
    cmd.AddValue("adaptRetx",
                 "laqr: in fast mode (adaptBeacon), re-broadcast once when no forward is heard",
                 P.adaptRetx);
    cmd.AddValue(
        "thompson",
        "laqr: Bayesian censored bandit - Beta posteriors and Thompson-sampled lists (LAQR-TS)",
        P.thompson);
    cmd.AddValue("tsForget", "LAQR-TS: per-sample forgetting of the Beta counts", P.tsForget);
    cmd.AddValue("tsW", "LAQR-TS: weight of the sampled link quality in the ranking", P.tsW);
    cmd.AddValue("betaD", "ackMode 3: EWMA rate of data-plane samples", P.betaD);
    cmd.AddValue("minDataSamples",
                 "ackMode 3: samples before per-link pd is trusted",
                 P.minDataSamples);
    cmd.AddValue("retx", "implicit-ACK retransmissions per hop (any protocol)", P.retx);
    cmd.AddValue("ackWait", "listen time after the last candidate's holding time (s)", P.ackWait);
    cmd.AddValue("qlarAlpha", "QLAR learning rate", P.qlarAlpha);
    cmd.AddValue("qlarGamma", "QLAR discount factor", P.qlarGamma);
    cmd.AddValue("qlarTau", "QLAR hello interval factor (T_H = tau min LET)", P.qlarTau);
    cmd.AddValue("qlarRmax", "QLAR reward when the next hop is a sink", P.qlarRmax);
    cmd.AddValue("qlarRmin", "QLAR reward when the next hop has no neighbours", P.qlarRmin);
    cmd.AddValue("qlarHmin", "QLAR minimum hello interval (s)", P.qlarHmin);
    cmd.AddValue("qlarHmax", "QLAR maximum hello interval (s)", P.qlarHmax);
    cmd.AddValue("qlarHoleWait", "QLAR routing hole: retry interval (s)", P.qlarHoleWait);
    cmd.AddValue("qlarHoleTries", "QLAR routing hole: retries before dropping", P.qlarHoleTries);
    cmd.AddValue("qlarAdvance", "QLAR: only neighbours that advance toward a sink", P.qlarAdvance);
    cmd.AddValue("qlarRange", "QLAR communication range R used in LET (m)", P.qlarRange);
    cmd.AddValue("qlarReselect", "QLAR: retransmit to the next-best neighbour", P.qlarReselect);
    cmd.AddValue("qlarSinkRetx",
                 "QLAR: resend sink hops up to the retransmission limit",
                 P.qlarSinkRetx);
    cmd.AddValue("retxJitter", "random extra implicit-ACK timeout U(0, x) s", P.retxJitter);
    cmd.AddValue("gate",
                 "Audibility gating: 1 all better-ranked audible, 2 top-ranked audible, g >= 3 at most g - 2 "
                 "hidden",
                 P.gate);
    cmd.AddValue("gateRelease",
                 "With --gate: 1 = a sender's retry releases candidates that declined its copy",
                 P.gateRelease);
    cmd.AddValue("gateAttempts",
                 "With --gate: gate only the sender's first N attempts (0 = all, N = retx leaves "
                 "the last attempt open)",
                 P.gateAttempts);
    cmd.AddValue("notice",
                 "Delivery notices from sinks: 0 = off, 1 = receiving sink, 2 = every sink",
                 P.notice);
    cmd.AddValue("noticeFar", "1 = --rangeCut does not apply to the notices of buoys", P.noticeFar);
    cmd.AddValue("noticeDb", "Source level of delivery notices (dB re uPa; 0 = txPowerDb)", P.noticeDb);
    cmd.AddValue("noticeGap", "With --notice=2: stagger between the sinks' notices (s)", P.noticeGap);
    cmd.AddValue("noticeRepeat", "Extra copies of each delivery notice (0 = one notice)", P.noticeRepeat);
    cmd.AddValue("noticeRepeatGap", "Spacing of repeated notices (s)", P.noticeRepeatGap);
    cmd.AddValue("noticeCensor",
                 "1 = a hop with no forward heard whose packet a notice reported delivered before the "
                 "deadline is censored (no link samples)",
                 P.noticeCensor);
    cmd.AddValue("strictRetx",
                 "keep a packet's retry count when a round ends (0 = reset it, as in all results up to Dec 2026)",
                 P.strictRetx);
    cmd.AddValue("earlyRetry",
                 "LAQR: decide on a retry once P(no forward will follow) reaches this (0 = wait for the whole list)",
                 P.earlyRetry);
    cmd.AddValue("earlyPi", "earlyRetry: share of hops that fail for all candidates at once", P.earlyPi);
    cmd.AddValue("rankInv", "LAQR: rank candidates by Q - rankInv * k / p_eff (0 = Q only)", P.rankInv);
    cmd.AddValue("rankTime", "LAQR: rank by depth / rankTime + k / p_eff, rankTime in m/s (0 = off)", P.rankTime);
    cmd.AddValue("voidLast", "1 = beacons flag dead ends, which then go last in the list", P.voidLast);
    cmd.AddValue("sinkRetry",
                 "1 = with notices, retry a hop that listed a sink if neither a forward nor a notice was heard",
                 P.sinkRetry);
    cmd.AddValue("answer",
                 "candidates that will not forward answer the sender: 1 = packet delivered, 2 = also, on a repeat, packet "
                 "already further up (0 = stay silent)",
                 P.answer);
    cmd.AddValue("noticeRelay",
                 "a node that sent a packet repeats its delivery notice further down, within this many seconds (0 = off)",
                 P.noticeRelay);
    cmd.AddValue("goneIds", "each data packet names up to N packets its sender knows were delivered (0 = off)", P.goneIds);
    cmd.AddValue("goneAge", "goneIds: seconds after which an id is no longer passed on", P.goneAge);
    cmd.AddValue("route", "LAQR v5: 1 = candidates by the learned remaining time to a buoy instead of depth", P.route);
    cmd.AddValue("openRetry", "LAQR v5: from this retry on, nodes ahead of the sender that are not listed may take the copy (0 = off)", P.openRetry);
    cmd.AddValue("openHeard", "openRetry: step in only if at most this many nodes were heard sending the packet (0 = no limit)", P.openHeard);
    cmd.AddValue("retryHeard", "LAQR v5: no retry once this many different nodes were heard sending the packet (0 = off)", P.retryHeard);
    cmd.AddValue("sinkAgain", "LAQR v5: a buoy repeats its notice for a late copy, at most once in this time (s, 0 = off)", P.sinkAgain);
    cmd.AddValue("answerAlive", "answer=2: say 'already further up' only while that is likely true", P.answerAlive);
    cmd.AddValue("answerOpen", "answer: nodes that are not listed may answer an open retry with 'delivered'", P.answerOpen);
    cmd.AddValue("openFirst", "openRetry: 1 = the first copy is open too", P.openFirst);
    cmd.AddValue("openSparse", "openRetry: a sender that hears this many neighbours opens one copy later (0 = off)", P.openSparse);
    cmd.AddValue("helloTarget", "LAQR v5: beacon with probability min(1, M / nodes heard lately) each round (0 = off)", P.helloTarget);
    cmd.AddValue("t2Recover", "1 = LQ-T2OR with the recovery parts of LAQR v5 that need no candidate list", P.t2Recover);
    cmd.AddValue("depthErr", "standard deviation (m) of the constant error of every sensor's depth gauge", P.depthErr);
    cmd.AddValue("clockErr", "beacon times are off by a constant of up to +-X s per node: no common clock", P.clockErr);
    cmd.AddValue("thin", "LAQR v5: a node that hears fewer neighbours than this is generous (0 = off)", P.thin);
    cmd.AddValue("thinOpen", "thin: copies of such a node are open from this one on (0 = the first)", P.thinOpen);
    cmd.AddValue("openEmpty", "openRetry: 1 = a node with an empty list sends an open copy", P.openEmpty);
    cmd.AddValue("openSpan", "openRetry: longest wait for progress of a node that is not listed (s)", P.openSpan);
    cmd.AddValue("routeAge", "route: a value is used up to this many rounds after a buoy started it", P.routeAge);
    cmd.AddValue("routeFallback", "route: 1 = use the depth rule while no neighbour has a valid value", P.routeFallback);
    cmd.AddValue("routeLink", "route: 1 = links learned from data in the cost of a hop, 0 = links from beacons", P.routeLink);
    cmd.AddValue("routeAlpha", "route: learning rate", P.routeAlpha);
    cmd.AddValue("routeC", "route: cost of a hop is qHop + routeC / p (s; 0 = the holding step k)", P.routeC);
    cmd.AddValue("listGap", "route: list only candidates up to this many seconds behind the best (0 = no limit)", P.listGap);
    cmd.AddValue("helloWave", "share of a beacon's time that follows the depth, surface first (0 = random times)", P.helloWave);
    cmd.AddValue("relayCount", "noticeRelay: relays heard from the same depth or deeper that cancel an own one", P.relayCount);
    cmd.AddValue("helloDense", "beacon every round while fewer than N neighbours are heard (0 = off)", P.helloDense);
    cmd.AddValue("perPacket", "1 = print the delay of every delivered packet", P.perPacket);
    cmd.AddValue("answerSlot", "answer: slot per better-ranked candidate (s)", P.answerSlot);
    cmd.AddValue("sinkShare", "1 = the sinks share deliveries by radio, so a notice names packets of all sinks; 0 = only its own", P.sinkShare);
    cmd.AddValue("noticeLast", "each notice also names the last N delivered packets (4 bytes each)", P.noticeLast);
    cmd.AddValue("shadowRounds", "rounds a link keeps its shadowing value", P.shadowRounds);
    cmd.AddValue("progressMemory",
                 "1 = a candidate ignores a copy of a packet already heard from a node shallower "
                 "than the copy's sender",
                 P.progressMemory);
    cmd.AddValue("floorEta",
                 "LAQR-ST: floor-aware list stop, Q <= eta*pi/(1-pi) (0 = off)",
                 P.floorEta);
    cmd.AddValue("floorPiMin", "LAQR-ST: ignore floor estimates below this", P.floorPiMin);
    cmd.AddValue("retxSuppress",
                 "cancel a retry if a shallower node was overheard sending the packet (1: at retry "
                 "time, 2: after suppressWait more)",
                 P.retxSuppress);
    cmd.AddValue("retryBusy",
                 "N > 0: retry backoff U(0, retxJitter) * min(1, b/N), b = other packets decoded in the last "
                 "retryBusyS seconds (0 = fixed U(0, retxJitter) in the timer)",
                 P.retryBusy);
    cmd.AddValue("retryBusyS", "retryBusy, calm, loadBack: length of the look-back window (s)", P.retryBusyS);
    cmd.AddValue("calm", "N > 0: no open copies while a node heard N or more other packets in the last retryBusyS s", P.calm);
    cmd.AddValue("loadBack", "N > 0: the random retry wait grows with the other packets b heard lately: times max(1, b/N)", P.loadBack);
    cmd.AddValue("calmAll", "calm, loadBack: 1 = count every data copy decoded, 0 = different packets", P.calmAll);
    cmd.AddValue("expBack", "1 = the random retry wait doubles with every retry", P.expBack);
    cmd.AddValue("stepRetx", "openRetry: a node that stepped in retries at most this often (-1 = like every node)", P.stepRetx);
    cmd.AddValue("calmWait", "calm: extra listening time before a retry (s)", P.calmWait);
    cmd.AddValue("rankLink", "LAQR: rank candidates by Q - rankLink * (1 - learned p_eff) (0 = Q only)", P.rankLink);
    cmd.AddValue("listMax", "longest candidate list L_max (any protocol; QLFR paper: 8)", P.listLenMax);
    cmd.AddValue("sharedWorld", "1 = same drift and packet times for every protocol with the same seed (0: same start only)",
                 P.sharedWorld);
    cmd.AddValue("holdHidden",
                 "holding-time slots per better-ranked sensor the candidate cannot hear (1 = QLFR)",
                 P.holdHidden);
    cmd.AddValue("holdProgress",
                 "1 = a pending forward is cancelled only by a copy from a node shallower than the held copy's "
                 "sender (0 = by any copy, as QLFR)",
                 P.holdProgress);
    cmd.AddValue("suppressWait",
                 "retxSuppress=2: extra wait before the retry decision (s)",
                 P.suppressWait);
    cmd.AddValue("killRound", "round at which nodes fail (0 = never)", P.killRound);
    cmd.AddValue("killFrac", "fraction of non-source sensors that fail at killRound", P.killFrac);
    cmd.AddValue("killSink", "number of surface sinks that also fail at killRound", P.killSink);
    cmd.AddValue("mcm", "1 = meandering-current mobility (Caruso et al. 2008)", P.mcm);
    cmd.AddValue("mcmVz", "meandering current: vertical random-walk speed (m/s)", P.mcmVz);
    cmd.AddValue("qTime", "LAQR: Q-learning of the remaining time to a buoy: 1 = best candidate, 2 = expected over the list",
                 P.qTime);
    cmd.AddValue("qHop", "qTime: fixed time per hop: airtime and propagation (s)", P.qHop);
    cmd.AddValue("qDead", "qTime: remaining time of a node without a candidate (s)", P.qDead);
    cmd.AddValue("qAlpha", "qTime: learning rate", P.qAlpha);
    cmd.AddValue("qGamma", "qTime: discount of what was learned on top of the depth (1 = none, 0 = depth rule)", P.qGamma);
    cmd.AddValue("qNow", "qTime: 1 = order with the newest estimates when sending; the learning rate smooths V", P.qNow);
    cmd.AddValue("qLink", "qTime: 1 = Q-values use beacon links, links learned from data only choose the candidates", P.qLink);
    cmd.AddValue("deploy", "1 = node types: anchored sources, moored or floating relays, vehicles (0 = every sensor moves at --speed)",
                 P.deploy);
    cmd.AddValue("current", "deploy: peak speed of the meandering current (m/s)", P.current);
    cmd.AddValue("moorTilt", "deploy: angle of a mooring cable at the peak current (degrees)", P.moorTilt);
    cmd.AddValue("floatShare", "deploy: share of relays without a cable, drifting at constant depth", P.floatShare);
    cmd.AddValue("nMobile", "deploy: number of self-propelled vehicles", P.nMobile);
    cmd.AddValue("mobileSpeed", "deploy: speed of the vehicles (m/s)", P.mobileSpeed);
    cmd.AddValue("mobileSrc", "deploy: 1 = the vehicles are the first sources, 0 = they are relays", P.mobileSrc);
    cmd.AddValue("moveStep", "deploy: positions change every moveStep seconds", P.moveStep);
    cmd.AddValue("holeR",
                 "radius of a node-free sphere at the volume centre (m; 0 = none)",
                 P.holeR);
    cmd.AddValue("eIni", "initial battery energy per sensor (J); 1000 = as in the paper", P.eIni);
    cmd.AddValue("psiT", "modem transmit power draw (W); 2 = as in QLFR", P.psiT);
    cmd.AddValue("psiR", "modem receive power draw (W); 0.5 = as in QLFR", P.psiR);
    cmd.AddValue("psiIdle", "modem idle/listening power (W); 0 = as in the paper", P.psiIdle);
    cmd.AddValue("payloadBytes",
                 "fixed data payload, header added on top (0 = 63-byte total)",
                 P.payloadBytes);
    cmd.AddValue("adaptRho",
                 "self-tuning rho: target failed-hop rate (0 = fixed --rho)",
                 P.adaptRho);
    cmd.AddValue("rhoMin", "self-tuning rho: lower bound", P.rhoMin);
    cmd.AddValue("rhoMax", "self-tuning rho: upper bound", P.rhoMax);
    cmd.AddValue("rhoEta", "self-tuning rho: step in log10(1 - rho) per hop", P.rhoEta);
    cmd.AddValue("gmAlpha", "Gauss-Markov mobility memory per round (0 = random walk)", P.gmAlpha);
    cmd.AddValue("resetP", "reset p_hat when a neighbour times out", P.resetP);
    cmd.AddValue("txPowerDb", "UanPhyGen TxPower (dB re uPa)", P.txPowerDb);
    cmd.AddValue("rangeCut", "maximal range R (m): packets from farther are not received, as in the base paper; 0 = off", P.rangeCut);
    cmd.AddValue("helloWindow", "hello beacon window per round (s)", P.helloWindow);
    cmd.AddValue("freshRounds", "neighbour entry lifetime (rounds)", P.freshRounds);
    cmd.AddValue("helloEvery", "beacon period (rounds)", P.helloEvery);
    cmd.AddValue("rateBps", "modem bit rate (bit/s)", P.rateBps);
    cmd.AddValue("fcHz", "carrier frequency (Hz)", P.fcHz);
    cmd.AddValue("bwHz", "bandwidth (Hz)", P.bwHz);
    cmd.AddValue("calib", "run link calibration instead", calib);
    cmd.AddValue("trace", "write an event trace (CSV) for the HTML viewer", P.trace);
    cmd.AddValue("anim", "write a NetAnim XML animation", P.anim);
    cmd.AddValue("realtime", "run in wall-clock time (for the live viewer)", P.realtime);
    cmd.Parse(argc, argv);
    RngSeedManager::SetSeed(1);
    RngSeedManager::SetRun(P.seed);
    if (calib)
    {
        Calibrate(P);
        return 0;
    }
    if (P.realtime)
    {
        GlobalValue::Bind("SimulatorImplementationType", StringValue("ns3::RealtimeSimulatorImpl"));
    }
    LaqrSim sim(P);
    sim.Build();
    sim.Run();
    sim.Report();
    Simulator::Destroy();
    return 0;
}
