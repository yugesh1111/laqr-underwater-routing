// uwsim2: a second, independent simulator for the key comparison of the paper (journal step 10).
//
// It shares no code with the ns-3 port (ns3_port/scratch/laqr-sim). It re-implements, from the
// protocol rules, QLFR, QLFR with one retransmission, LAQR-E and LAQR-E with delivery notices, on its
// own event queue, channel, PHY, MAC and energy accounting. What differs from ns-3 on purpose:
//
//  * Interference. ns-3's UanPhyGen keeps the worst SINR seen during a packet and applies it to every
//    bit. Here each packet is cut into segments at every interferer arrival and departure, and the
//    bit error rate of each segment is applied to the bits of that segment (--per=seg, default).
//    --per=min applies the worst SINR to the whole packet instead, as ns-3 does.
//  * MAC. ns-3's UanMacAloha refuses a packet while the modem transmits and the caller retries one
//    packet time later. Here a node queues it and sends it when its transmission ends.
//  * Noise, loss and fading are written out from the textbook formulas (Wenz noise with shipping 0
//    and wind 1 m/s, Thorp absorption, spreading 1.5, Rician K per packet and link). Topologies and
//    every random draw come from this program's own generator, so no run matches an ns-3 run.
//
// Output: one CSV line per run:
//   protocol,sources,fading,seed,pdr,delay,energy_used,lifetime,data_tx_per_packet,beacons,notices

#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <deque>
#include <functional>
#include <map>
#include <memory>
#include <queue>
#include <random>
#include <set>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>

struct Opt
{
    std::string name = "qlfr";
    bool laqr = false; // false: QLFR list rule (global length); true: per-hop lists from estimates
    int nSensors = 300, nSources = 2, nSinks = 5, rounds = 50;
    unsigned seed = 0;
    double area = 500, speed = 3, roundS = 20, helloWindow = 6, dataJitter = 3.5, k = 0.15, R = 150;
    int helloEvery = 1, freshRounds = 1;
    double gamma = 0.8, alpha = 0.5, eIni = 1000, psiT = 2, psiR = 0.5;
    double pdrTh = 0.9;
    int listLen0 = 3, listLenMax = 8;
    double beta = 0.05, rho = 0.95, wLq = 0.25, prior = 0.9, betaD = 0.2;
    int minDataSamples = 3;
    bool ageModel = false;
    int retx = 0;
    double ackWait = 0.5, retxJitter = 1.0;
    bool notice = false, noticeCensor = false;
    bool retxSuppress = false, progressMemory = false;
    double noticeDb = 126;
    double fadingK = -1; // < 0: no fading
    double txDb = 114, threshDb = 10, fcKhz = 40, bwKhz = 20, rate = 20000, c = 1500;
    int dataBytes = 63, helloBytes = 30, noticeBytes = 30;
    bool perMin = false;
    // LAQR-E v4, v5 and v6 (docs/36, docs/38, docs/39), written from their rules
    bool qTime = false;      // Q-values = minus the expected time to a buoy
    double qGammaT = 1;      // discount towards the depth rule (v4: 0.8, v5: 1)
    bool dataLinks = true;   // candidates' links learned from data (v4); false: beacons only (v5)
    bool strict = false;     // the retry limit holds for a packet's whole life, not per round
    int noticeLast = 0;      // a notice repeats the last N deliveries
    bool sinkRetry = false;  // retry a last hop when no notice comes back
    bool oneSender = true;   // v5: step in only if one node was heard sending the packet
    int stepRetx = -1;       // v6: retries of a node that stepped in on an open copy (-1 = like every node)
    int openFrom = 0;        // copies are open from this attempt on (0 = never); thin areas: from the first
    int thin = 0;            // fewer neighbours heard than this = thin area
    int gateHidden = -1;     // >= 0: on the first copy, decline if more better-ranked nodes than this are hidden
    int goneIds = 0;         // data packets name N packets known to be delivered
    bool answer = false;     // a listed node that knows of the delivery says so
    double sinkAgain = 0;    // > 0: a buoy repeats a notice for late copies, at most every so many seconds
    double openSpan = 0.4, answerSlot = 0.05, goneAge = 15, rangeCut = 0;
    bool noticeFar = false; // the range cut does not apply to the notices of buoys
};

struct Pkt
{
    int type = 0; // 0 beacon, 1 data, 3 delivery notice
    int sender = 0, src = 0;
    uint32_t pktId = 0;
    int64_t txseq = 0;
    double V = 0, depth = 0, energy = 0;
    std::vector<int> plist;
    int attempt = 0;
    bool open = false;
    std::vector<uint64_t> known; // packets known to be delivered
    int bytes = 30;
    double slDb = 114;
    uint64_t Key() const { return (uint64_t(uint32_t(src)) << 32) | pktId; }
};
using PktP = std::shared_ptr<const Pkt>;

struct Nbr
{
    double V = 0, depth = 0, energy = 0;
    int lastRound = 0;
    double p = 0.9;
    int64_t lastSeq = -1;
    double pd = 0;
    int nd = 0;
};

struct Arrival
{
    PktP p;
    double pw; // received power, linear (uPa^2)
    bool far = false;
};

struct Node
{
    double x = 0, y = 0, z = 0;
    bool sink = false;
    double used = 0;
    // routing state
    double V = 0;
    std::unordered_map<int, double> Q;
    std::map<int, Nbr> nbr;
    int64_t txseq = 0;
    double obsRate = 1, predRate = 1;
    std::array<double, 16> ageY;
    std::unordered_set<uint64_t> forwarded, gone;
    std::unordered_map<uint64_t, uint64_t> held; // packet -> token of the pending forward
    std::set<std::pair<uint64_t, int>> heardFwd;
    std::unordered_map<uint64_t, int> retxDone;
    std::set<uint64_t> steppedIn; // packets taken from an open copy without being listed
    std::unordered_set<uint64_t> passedOn; // packets overheard from a node shallower than this one
    std::unordered_map<uint64_t, std::pair<double, int>> best; // packet -> shallowest depth heard sending it, and who
    std::unordered_map<uint64_t, int> declined; // packet -> sender whose copy the gate declined
    std::unordered_map<uint64_t, uint64_t> answers; // packet -> token of the pending answer
    std::deque<std::pair<double, uint64_t>> news; // (time, packet) learned as delivered, newest first
    // modem state
    double txUntil = -1;
    std::deque<PktP> queue;
    bool locked = false;
    uint64_t lockId = 0;
    double lockPw = 0, lockStart = 0, lastT = 0, logS = 0, minSinr = 1e30;
    double sumPw = 0; // all arriving power, the locked packet included
    std::unordered_map<uint64_t, Arrival> arriving;
    Node() { ageY.fill(-1.0); }
};

class Sim
{
  public:
    explicit Sim(const Opt& o) : P(o), rng(o.seed * 7919u + 104729u) {}
    void Run();
    void Report() const;

  private:
    Opt P;
    std::mt19937_64 rng;
    std::vector<Node> S;
    double now = 0, noiseLin = 0;
    struct Ev
    {
        double t;
        uint64_t seq;
        std::function<void()> f;
        bool operator>(const Ev& o) const { return t != o.t ? t > o.t : seq > o.seq; }
    };
    std::priority_queue<Ev, std::vector<Ev>, std::greater<Ev>> evq;
    uint64_t evSeq = 0, arrSeq = 0, tokens = 0;
    int round = 0, listLen = 3;
    uint32_t gen = 0;
    long dataTx = 0, helloTx = 0, noticeTx = 0;
    std::unordered_map<uint64_t, double> t0, delivered;

    void At(double t, std::function<void()> f) { evq.push({t, evSeq++, std::move(f)}); }
    double U() { return std::uniform_real_distribution<double>(0, 1)(rng); }
    double N01() { return std::normal_distribution<double>(0, 1)(rng); }
    double Energy(int i) const { return P.eIni - S[i].used; }
    double Ce(double e) const { return 1.0 - e / P.eIni; }
    bool Fresh(const Nbr& n) const { return n.lastRound + P.freshRounds > round; }

    // channel
    static double Thorp(double f)
    {
        double f2 = f * f;
        return 0.11 * f2 / (1 + f2) + 44 * f2 / (4100 + f2) + 2.75e-4 * f2 + 0.003;
    }
    static double NoisePsdDb(double f) // Wenz/Coates, shipping 0, wind 1 m/s; f in kHz
    {
        double s = 0.0, w = 1.0, lf = std::log10(f);
        double nt = 17 - 30 * lf;
        double ns = 40 + 20 * (s - 0.5) + 26 * lf - 60 * std::log10(f + 0.03);
        double nw = 50 + 7.5 * std::sqrt(w) + 20 * lf - 40 * std::log10(f + 0.4);
        double nth = -15 + 20 * lf;
        return 10 * std::log10(std::pow(10, nt / 10) + std::pow(10, ns / 10) +
                               std::pow(10, nw / 10) + std::pow(10, nth / 10));
    }
    double LossDb(double d) const
    {
        d = std::max(d, 1.0);
        return 15.0 * std::log10(d) + d / 1000.0 * Thorp(P.fcKhz);
    }

    // modem
    void Send(int i, PktP p);
    void StartTx(int i, PktP p);
    void TxEnd(int i);
    void ArrivalStart(int j, uint64_t id, Arrival a);
    void ArrivalEnd(int j, uint64_t id);
    void Segment(Node& n);
    void AbortRx(int j);

    // protocol
    void StartRound();
    void Move();
    void SendHello(int i);
    void UpdateQ();
    void GenerateData();
    void EndRound();
    std::vector<int> List(int i);
    double Peff(int i, int j);
    double Survival(int i, int age) const;
    void SendData(int i, int src, uint32_t id);
    void Receive(int j, const PktP& p);
    void Fire(int j, uint64_t key, uint64_t token);
    void CheckList(int i, uint64_t key, std::vector<int> list, std::vector<int> ages);
    void SendNotice(int k, uint64_t key);
    void SendAnswer(int j, uint64_t key, uint64_t token);
    void LearnGone(int j, uint64_t key);
    int Heard(int i) const
    {
        int c = 0;
        for (const auto& [j, n] : S[i].nbr)
        {
            c += Fresh(n) ? 1 : 0;
        }
        return c;
    }
    bool Thin(int i) const { return P.thin > 0 && Heard(i) < P.thin; }
    double TimeValue(int i, int j); // expected time from i to a buoy through j, as a negative number
    std::deque<uint64_t> recent;    // last deliveries, known to every buoy
    std::map<std::pair<int, uint64_t>, double> noticeAt;
};

// ---------------------------------------------------------------------------------------- modem

void
Sim::Send(int i, PktP p)
{
    Node& n = S[i];
    if (n.txUntil > now || !n.queue.empty())
    {
        n.queue.push_back(std::move(p));
        return;
    }
    StartTx(i, std::move(p));
}

void
Sim::StartTx(int i, PktP p)
{
    Node& n = S[i];
    double dur = p->bytes * 8.0 / P.rate;
    AbortRx(i); // half duplex: transmitting ends any reception in progress
    n.txUntil = now + dur;
    if (!n.sink)
    {
        n.used += P.psiT * dur;
    }
    for (int j = 0; j < int(S.size()); ++j)
    {
        if (j == i)
        {
            continue;
        }
        double dx = S[j].x - n.x, dy = S[j].y - n.y, dz = S[j].z - n.z;
        double d = std::sqrt(dx * dx + dy * dy + dz * dz);
        bool far = P.rangeCut > 0 && d > P.rangeCut && !(P.noticeFar && p->type == 3 && S[p->sender].sink); // beyond the maximal range: only interferes
        double rxDb = p->slDb - LossDb(d);
        if (P.fadingK >= 0)
        {
            double los = std::sqrt(P.fadingK / (P.fadingK + 1)), sc = std::sqrt(0.5 / (P.fadingK + 1));
            double re = los + sc * N01(), im = sc * N01();
            rxDb += 10 * std::log10(std::max(re * re + im * im, 1e-12));
        }
        double pw = std::pow(10.0, rxDb / 10.0);
        if (pw < noiseLin * 0.03) // more than 15 dB below the noise: negligible
        {
            continue;
        }
        uint64_t id = ++arrSeq;
        double delay = d / P.c;
        At(now + delay, [this, j, id, p, pw, far] { ArrivalStart(j, id, {p, pw, far}); });
        At(now + delay + dur, [this, j, id] { ArrivalEnd(j, id); });
    }
    At(now + dur, [this, i] { TxEnd(i); });
}

void
Sim::TxEnd(int i)
{
    Node& n = S[i];
    while (!n.queue.empty())
    {
        PktP p = n.queue.front();
        n.queue.pop_front();
        if (p->type == 1 && P.notice && n.gone.count(p->Key()))
        {
            continue; // a notice arrived while this copy waited
        }
        StartTx(i, p);
        return;
    }
}

void
Sim::Segment(Node& n)
{
    double sinr = n.lockPw / (noiseLin + n.sumPw - n.lockPw);
    n.minSinr = std::min(n.minSinr, sinr);
    double bits = (now - n.lastT) * P.rate;
    double ber = std::min(0.5, 0.5 * std::erfc(std::sqrt(sinr)));
    n.logS += bits * std::log1p(-ber);
    n.lastT = now;
}

void
Sim::AbortRx(int j)
{
    Node& n = S[j];
    if (n.locked)
    {
        if (!n.sink)
        {
            n.used += P.psiR * (now - n.lockStart);
        }
        n.locked = false;
    }
}

void
Sim::ArrivalStart(int j, uint64_t id, Arrival a)
{
    Node& n = S[j];
    if (n.locked)
    {
        Segment(n);
    }
    double before = n.sumPw;
    n.sumPw += a.pw;
    n.arriving.emplace(id, a);
    if (!n.locked && n.txUntil <= now)
    {
        double sinr = a.pw / (noiseLin + before);
        if (10 * std::log10(sinr) >= P.threshDb)
        {
            n.locked = true;
            n.lockId = id;
            n.lockPw = a.pw;
            n.lockStart = now;
            n.lastT = now;
            n.logS = 0;
            n.minSinr = sinr;
        }
    }
}

void
Sim::ArrivalEnd(int j, uint64_t id)
{
    Node& n = S[j];
    auto it = n.arriving.find(id);
    if (it == n.arriving.end())
    {
        return;
    }
    Arrival a = it->second;
    n.arriving.erase(it);
    bool mine = n.locked && n.lockId == id;
    if (n.locked)
    {
        Segment(n);
    }
    n.sumPw = std::max(0.0, n.sumPw - a.pw);
    if (n.arriving.empty())
    {
        n.sumPw = 0; // clear rounding drift
    }
    if (!mine)
    {
        return;
    }
    double ps;
    if (P.perMin)
    {
        double ber = std::min(0.5, 0.5 * std::erfc(std::sqrt(n.minSinr)));
        ps = std::exp(a.p->bytes * 8.0 * std::log1p(-ber));
    }
    else
    {
        ps = std::exp(n.logS);
    }
    AbortRx(j); // charges the reception energy and unlocks
    if (U() < ps && !a.far)
    {
        Receive(j, a.p);
    }
}

// ------------------------------------------------------------------------------------- protocol

void
Sim::Run()
{
    double lo = P.fcKhz - P.bwKhz / 2, hi = P.fcKhz + P.bwKhz / 2;
    int steps = 400;
    double df = (hi - lo) / steps, acc = 0;
    for (int s = 0; s < steps; ++s)
    {
        acc += std::pow(10.0, NoisePsdDb(lo + (s + 0.5) * df) / 10.0) * df * 1000.0;
    }
    noiseLin = acc;
    int N = P.nSensors + P.nSinks;
    S.resize(N);
    for (int i = 0; i < N; ++i)
    {
        S[i].sink = i >= P.nSensors;
        S[i].x = U() * P.area;
        S[i].y = U() * P.area;
        S[i].z = S[i].sink ? 0.0 : (i < P.nSources ? P.area : U() * P.area);
    }
    for (int i = 0; P.qTime && i < P.nSensors; ++i)
    {
        S[i].V = -S[i].z / 250.0; // start: 250 m of depth per second
    }
    listLen = P.listLen0;
    for (int r = 0; r < P.rounds; ++r)
    {
        double t = r * P.roundS;
        At(t, [this] { StartRound(); });
        At(t + P.helloWindow, [this] { UpdateQ(); });
        At(t + P.helloWindow + 0.1, [this] { GenerateData(); });
        At(t + P.roundS - 1e-3, [this] { EndRound(); });
    }
    double stop = P.rounds * P.roundS;
    while (!evq.empty() && evq.top().t <= stop)
    {
        Ev e = evq.top();
        evq.pop();
        now = e.t;
        e.f();
    }
    now = stop;
    for (int j = 0; j < N; ++j)
    {
        AbortRx(j); // charge receptions still in progress
    }
}

void
Sim::StartRound()
{
    round = int(std::lround(now / P.roundS));
    if (round > 0)
    {
        Move();
    }
    for (int i = 0; i < int(S.size()); ++i)
    {
        if ((round + i) % P.helloEvery == 0)
        {
            At(now + U() * (P.helloWindow - 0.2), [this, i] { SendHello(i); });
        }
    }
}

void
Sim::Move()
{
    double step = P.speed * P.roundS;
    for (int i = 0; i < int(S.size()); ++i)
    {
        if (S[i].sink)
        {
            continue;
        }
        double dx = N01(), dy = N01(), dz = N01(), m = std::sqrt(dx * dx + dy * dy + dz * dz);
        double c[3] = {S[i].x + step * dx / m, S[i].y + step * dy / m, S[i].z + step * dz / m};
        for (double& v : c)
        {
            v = std::fabs(v);
            v = P.area - std::fabs(P.area - v); // reflect at the walls
        }
        if (i < P.nSources)
        {
            c[2] = P.area; // sources stay on the sea floor
        }
        S[i].x = c[0];
        S[i].y = c[1];
        S[i].z = c[2];
    }
}

void
Sim::SendHello(int i)
{
    auto p = std::make_shared<Pkt>();
    p->type = 0;
    p->sender = i;
    p->V = S[i].V;
    p->depth = S[i].z;
    p->energy = Energy(i);
    p->txseq = S[i].txseq + 1;
    p->bytes = P.helloBytes;
    p->slDb = P.txDb;
    S[i].txseq++; // beacons count in the sequence that lets neighbours see gaps
    helloTx++;
    Send(i, p);
}

void
Sim::UpdateQ()
{
    std::vector<double> newV(S.size());
    for (int i = 0; i < int(S.size()); ++i)
    {
        newV[i] = S[i].V;
        if (S[i].sink)
        {
            newV[i] = 0;
            continue;
        }
        if (P.qTime)
        {
            double b = -30; // no shallower neighbour: as good as 30 s
            for (auto& [j, n] : S[i].nbr)
            {
                if (Fresh(n) && n.depth < S[i].z)
                {
                    b = std::max(b, TimeValue(i, j));
                }
            }
            newV[i] = (1 - P.alpha) * S[i].V + P.alpha * b;
            continue;
        }
        double ei = Energy(i), di = S[i].z, best = -1e18;
        bool any = false;
        for (auto& [j, n] : S[i].nbr)
        {
            if (!Fresh(n))
            {
                continue;
            }
            double cd = 0.5 * (1.0 - (di - n.depth) / P.R);
            double r = -Ce(ei) - (S[j].sink ? 0.0 : Ce(n.energy)) - cd;
            if (P.laqr)
            {
                r -= P.wLq * (1.0 - n.p);
            }
            double& q = S[i].Q[j];
            q = P.alpha * (r + P.gamma * n.V) + (1 - P.alpha) * q;
            best = std::max(best, q);
            any = true;
        }
        if (any)
        {
            newV[i] = best;
        }
    }
    for (int i = 0; i < int(S.size()); ++i)
    {
        S[i].V = newV[i];
    }
}

double
Sim::Survival(int i, int age) const
{
    const auto& y = S[i].ageY;
    if (age == 0 || y[0] <= 0)
    {
        return 1.0;
    }
    double g = 1.0;
    for (int a = 1; a <= std::min(age, 15); ++a)
    {
        if (y[a] >= 0)
        {
            g = std::min(g, std::max(0.02, y[a] / y[0]));
        }
    }
    return g;
}

double
Sim::Peff(int i, int j)
{
    const Nbr& n = S[i].nbr[j];
    double pb = std::clamp(n.p, 0.0, 1.0), pe;
    if (S[j].sink)
    {
        pe = pb;
    }
    else if (n.nd >= P.minDataSamples)
    {
        pe = std::clamp(n.pd, 0.0, 1.0);
    }
    else
    {
        pe = pb * std::min(1.0, S[i].obsRate / std::max(1e-3, S[i].predRate));
    }
    if (P.ageModel && !S[j].sink)
    {
        pe *= Survival(i, round - n.lastRound);
    }
    return pe;
}

double
Sim::TimeValue(int i, int j)
{
    const Nbr& n = S[i].nbr[j];
    double rule = -n.depth / 250.0;
    double onward = S[j].sink ? 0.0 : rule + P.qGammaT * (n.V - rule);
    return -(0.1 + P.k / std::clamp(n.p, 0.02, 1.0)) + onward;
}

std::vector<int>
Sim::List(int i)
{
    double di = S[i].z;
    std::vector<std::pair<double, int>> c;
    for (auto& [j, n] : S[i].nbr)
    {
        if (Fresh(n) && n.depth < di)
        {
            auto q = S[i].Q.find(j);
            c.emplace_back(P.qTime ? TimeValue(i, j) : q == S[i].Q.end() ? 0.0 : q->second, j);
        }
    }
    std::stable_sort(c.begin(), c.end(), [](auto& a, auto& b) { return a.first > b.first; });
    std::vector<int> out;
    if (P.qTime)
    {
        if (P.dataLinks && int(c.size()) > P.listLenMax)
        {
            // more candidates than places: links learned from data choose them, the time to a buoy orders them
            auto w = [&](const std::pair<double, int>& a) {
                double pb = std::clamp(S[i].nbr[a.second].p, 0.02, 1.0);
                return a.first + P.k / pb - P.k / std::max(0.02, Peff(i, a.second));
            };
            std::stable_sort(c.begin(), c.end(), [&](auto& a, auto& b) { return w(a) > w(b); });
            c.resize(P.listLenMax);
            std::stable_sort(c.begin(), c.end(), [](auto& a, auto& b) { return a.first > b.first; });
        }
        for (int n = 0; n < int(c.size()) && n < P.listLenMax; ++n)
        {
            out.push_back(c[n].second);
        }
        return out;
    }
    if (P.laqr)
    {
        double miss = 1.0;
        for (auto& [q, j] : c)
        {
            out.push_back(j);
            miss *= 1.0 - Peff(i, j);
            if (1.0 - miss >= P.rho || int(out.size()) >= P.listLenMax)
            {
                break;
            }
        }
    }
    else
    {
        for (int n = 0; n < int(c.size()) && n < listLen; ++n)
        {
            out.push_back(c[n].second);
        }
    }
    return out;
}

void
Sim::GenerateData()
{
    for (int s = 0; s < P.nSources; ++s)
    {
        uint32_t id = gen++;
        uint64_t key = (uint64_t(uint32_t(s)) << 32) | id;
        double jitter = U() * P.dataJitter;
        t0[key] = now + jitter;
        S[s].forwarded.insert(key);
        At(now + jitter, [this, s, id] { SendData(s, s, id); });
    }
}

void
Sim::SendData(int i, int src, uint32_t id)
{
    auto p = std::make_shared<Pkt>();
    p->type = 1;
    p->src = src;
    p->pktId = id;
    p->sender = i;
    p->V = S[i].V;
    p->depth = S[i].z;
    p->energy = Energy(i);
    p->txseq = S[i].txseq + 1;
    p->plist = List(i);
    p->bytes = P.dataBytes;
    p->slDb = P.txDb;
    uint64_t key = p->Key();
    if (P.openFrom > 0)
    {
        p->attempt = S[i].retxDone.count(key) ? S[i].retxDone[key] : 0;
        p->open = p->plist.empty() || p->attempt >= (Thin(i) ? 0 : P.openFrom);
    }
    if (p->plist.empty() && !p->open)
    {
        return; // void: no shallower neighbour
    }
    for (auto& [t, k] : S[i].news)
    {
        if (now - t < P.goneAge)
        {
            p->known.push_back(k);
        }
    }
    if (P.notice && S[i].gone.count(key))
    {
        return;
    }
    S[i].txseq++;
    dataTx++;
    std::vector<int> list = p->plist;
    bool open = p->open;
    Send(i, p);
    if (P.laqr || P.retx > 0)
    {
        double wait = P.k * (double(list.size()) - 1) + P.ackWait + U() * P.retxJitter + (open ? P.k + 1.25 * P.openSpan : 0.0);
        std::vector<int> ages;
        for (int j : list)
        {
            ages.push_back(S[j].sink ? 0 : round - S[i].nbr[j].lastRound);
        }
        At(now + wait, [this, i, key, list, ages] { CheckList(i, key, list, ages); });
    }
}

void
Sim::Receive(int j, const PktP& p)
{
    Node& me = S[j];
    int s = p->sender;
    if (p->type == 3)
    {
        LearnGone(j, p->Key());
        for (uint64_t k : p->known)
        {
            LearnGone(j, k);
        }
        if (!S[s].sink)
        {
            me.heardFwd.insert({p->Key(), s}); // an answer: s has the packet
        }
        return;
    }
    Nbr& n = me.nbr[s];
    if (n.lastRound + P.freshRounds <= round)
    {
        n.lastSeq = -1;
        n.p = P.prior;
    }
    if (n.lastSeq >= 0)
    {
        int64_t gap = p->txseq - n.lastSeq - 1;
        for (int64_t g = 0; g < std::min<int64_t>(gap, 5); ++g)
        {
            n.p += P.beta * (0.0 - n.p);
        }
    }
    n.p += P.beta * (1.0 - n.p);
    n.lastSeq = p->txseq;
    n.V = p->V;
    n.depth = p->depth;
    n.energy = p->energy;
    n.lastRound = round;
    if (p->type != 1)
    {
        return;
    }
    for (uint64_t k : p->known)
    {
        if (!me.sink)
        {
            LearnGone(j, k);
        }
    }
    uint64_t key = p->Key();
    // was this packet already heard from another node, shallower than this copy's sender?
    auto [front, first] = me.best.try_emplace(key, p->depth, s);
    bool stale = !first && front->second.second != s && front->second.first < p->depth;
    if (p->depth < front->second.first)
    {
        front->second = {p->depth, s};
    }
    if (p->depth < me.z)
    {
        me.passedOn.insert(key);
    }
    me.heardFwd.insert({key, s});
    me.held.erase(key); // overheard a copy while holding: suppress
    auto dec = me.declined.find(key);
    bool released = dec != me.declined.end() && dec->second == s; // the sender whose copy we declined tries again
    if (dec != me.declined.end())
    {
        me.declined.erase(dec);
    }
    if (me.sink)
    {
        if (!delivered.count(key))
        {
            delivered[key] = now - t0[key];
            if (P.notice)
            {
                recent.push_front(key);
                recent.resize(std::min<size_t>(recent.size(), P.noticeLast + 1));
                At(now + 0.001, [this, j, key] { SendNotice(j, key); });
            }
        }
        else if (P.sinkAgain > 0 && (!noticeAt.count({j, key}) || now - noticeAt[{j, key}] > P.sinkAgain))
        {
            noticeAt[{j, key}] = now;
            At(now + 0.001, [this, j, key] { SendNotice(j, key); });
        }
        return;
    }
    auto pos = std::find(p->plist.begin(), p->plist.end(), j);
    bool listed = pos != p->plist.end();
    if (P.notice && me.gone.count(key))
    {
        if (P.answer && listed && !me.answers.count(key))
        {
            uint64_t t = me.answers[key] = ++tokens;
            At(now + 0.001 + P.answerSlot * double(pos - p->plist.begin()), [this, j, key, t] { SendAnswer(j, key, t); });
        }
        return;
    }
    if (me.forwarded.count(key))
    {
        return;
    }
    if (!listed)
    {
        // an open copy may be taken by a shallower node that has heard nobody else send the packet
        int senders = 0;
        for (auto h = me.heardFwd.lower_bound({key, -1}); h != me.heardFwd.end() && h->first == key; ++h)
        {
            senders++;
        }
        if (!p->open || me.z >= p->depth || (P.oneSender && senders > 1))
        {
            return;
        }
    }
    if (P.progressMemory && stale)
    {
        return; // the packet is already further up: this copy would only start a duplicate path
    }
    if (P.gateHidden >= 0 && p->attempt == 0 && listed && !released && !Thin(j))
    {
        int hidden = 0;
        for (auto r = p->plist.begin(); r != pos; ++r)
        {
            auto nb = me.nbr.find(*r);
            hidden += !S[*r].sink && (nb == me.nbr.end() || !Fresh(nb->second)) ? 1 : 0;
        }
        if (hidden > P.gateHidden)
        {
            me.declined[key] = s; // leave it to the others unless s has to try again
            return;
        }
    }
    double tau = P.k * double(pos - p->plist.begin());
    if (!listed)
    {
        double gain = std::clamp((p->depth - me.z) / P.R, 0.0, 1.0);
        tau += P.openSpan * (1.0 - gain) + U() * P.openSpan / 4;
        me.steppedIn.insert(key);
    }
    else
    {
        me.steppedIn.erase(key);
    }
    uint64_t tok = ++tokens;
    me.held[key] = tok;
    At(now + tau, [this, j, key, tok] { Fire(j, key, tok); });
}

void
Sim::Fire(int j, uint64_t key, uint64_t token)
{
    auto it = S[j].held.find(key);
    if (it == S[j].held.end() || it->second != token)
    {
        return; // cancelled
    }
    S[j].held.erase(it);
    if (S[j].forwarded.count(key) || (P.notice && S[j].gone.count(key)))
    {
        return;
    }
    S[j].forwarded.insert(key);
    SendData(j, int(key >> 32), uint32_t(key & 0xffffffffu));
}

void
Sim::CheckList(int i, uint64_t key, std::vector<int> list, std::vector<int> ages)
{
    Node& me = S[i];
    int m = -1;
    bool hasSink = false;
    for (int r = 0; r < int(list.size()); ++r)
    {
        if (S[list[r]].sink)
        {
            hasSink = true;
            continue;
        }
        if (me.heardFwd.count({key, list[r]}))
        {
            m = r;
            break;
        }
    }
    if (P.laqr && P.dataLinks)
    {
        int last = m >= 0 ? m : int(list.size()) - 1;
        bool censored = P.noticeCensor && m < 0 && me.gone.count(key);
        for (int r = 0; !censored && r <= last && r < int(list.size()); ++r)
        {
            int j = list[r];
            if (S[j].sink)
            {
                continue;
            }
            double y = r == m ? 1.0 : 0.0;
            if (P.ageModel)
            {
                double& a = me.ageY[std::min(ages[r], 15)];
                a = a < 0 ? y : a + P.betaD * (y - a);
            }
            Nbr& n = me.nbr[j];
            n.pd = n.nd == 0 ? y : n.pd + P.betaD * (y - n.pd);
            n.nd++;
            me.obsRate += P.betaD * (y - me.obsRate);
            me.predRate += P.betaD * (std::clamp(n.p, 0.0, 1.0) - me.predRate);
        }
    }
    bool lastHop = hasSink && P.sinkRetry && !me.gone.count(key); // no notice came back
    int limit = P.stepRetx >= 0 && me.steppedIn.count(key) ? std::min(P.retx, P.stepRetx) : P.retx;
    if (m < 0 && (!hasSink || lastHop) && P.retx > 0 && me.retxDone[key] < limit)
    {
        me.retxDone[key]++;
        if (P.retxSuppress && me.passedOn.count(key))
        {
            return; // a shallower node was overheard sending it: no retry
        }
        if (P.notice && me.gone.count(key))
        {
            return; // delivered: no retry
        }
        SendData(i, int(key >> 32), uint32_t(key & 0xffffffffu));
    }
}

void
Sim::SendNotice(int k, uint64_t key)
{
    auto p = std::make_shared<Pkt>();
    p->type = 3;
    p->sender = k;
    p->src = int(key >> 32);
    p->pktId = uint32_t(key & 0xffffffffu);
    p->depth = S[k].z;
    p->bytes = P.noticeBytes;
    p->slDb = P.noticeDb;
    for (uint64_t d : recent)
    {
        if (d != key && int(p->known.size()) < P.noticeLast)
        {
            p->known.push_back(d);
        }
    }
    noticeAt[{k, key}] = now;
    noticeTx++;
    Send(k, p);
}

void
Sim::SendAnswer(int j, uint64_t key, uint64_t token)
{
    auto a = S[j].answers.find(key);
    if (a == S[j].answers.end() || a->second != token)
    {
        return; // someone else has said it
    }
    S[j].answers.erase(a);
    auto p = std::make_shared<Pkt>();
    p->type = 3;
    p->sender = j;
    p->src = int(key >> 32);
    p->pktId = uint32_t(key & 0xffffffffu);
    p->depth = S[j].z;
    p->bytes = P.noticeBytes;
    p->slDb = P.txDb;
    noticeTx++;
    Send(j, p);
}

void
Sim::LearnGone(int j, uint64_t key)
{
    Node& me = S[j];
    me.answers.erase(key);
    if (me.gone.insert(key).second)
    {
        me.held.erase(key); // cancel a pending forward of a delivered packet
        if (P.goneIds > 0)
        {
            me.news.emplace_front(now, key);
            me.news.resize(std::min<size_t>(me.news.size(), P.goneIds));
        }
    }
}

void
Sim::EndRound()
{
    for (auto& s : S)
    {
        s.heardFwd.clear();
        if (!P.strict)
        {
            s.retxDone.clear();
        }
        s.passedOn.clear();
        s.best.clear();
    }
    double pdr = gen ? double(delivered.size()) / gen : 0;
    if (!P.laqr)
    {
        listLen = pdr > P.pdrTh ? std::max(1, listLen - 1) : std::min(P.listLenMax, listLen + 1);
    }
}

void
Sim::Report() const
{
    double used = 0, minLife = 1e30, T = P.rounds * P.roundS;
    for (const Node& n : S)
    {
        if (n.sink)
        {
            continue;
        }
        used += n.used;
        minLife = std::min(minLife, P.eIni * T / std::max(n.used, 1e-12));
    }
    double delay = 0;
    for (auto& [k, d] : delivered)
    {
        delay += d;
    }
    std::printf("%s,%d,%s,%u,%.4f,%.4f,%.2f,%.1f,%.3f,%ld,%ld\n",
                P.name.c_str(),
                P.nSources,
                P.fadingK >= 0 ? "K9" : "none",
                P.seed,
                gen ? double(delivered.size()) / gen : 0.0,
                delivered.empty() ? NAN : delay / delivered.size(),
                used,
                minLife,
                double(dataTx) / std::max(gen, 1u),
                helloTx,
                noticeTx);
}

// ------------------------------------------------------------------------------------------ main

int
main(int argc, char** argv)
{
    Opt o;
    std::string proto = "qlfr";
    for (int a = 1; a < argc; ++a)
    {
        std::string s = argv[a];
        auto eq = s.find('=');
        std::string k = s.substr(0, eq), v = eq == std::string::npos ? "1" : s.substr(eq + 1);
        if (k == "--protocol") proto = v;
        else if (k == "--seed") o.seed = unsigned(std::stoul(v));
        else if (k == "--sources") o.nSources = std::stoi(v);
        else if (k == "--nodes") o.nSensors = std::stoi(v);
        else if (k == "--rounds") o.rounds = std::stoi(v);
        else if (k == "--speed") o.speed = std::stod(v);
        else if (k == "--fadingK") o.fadingK = std::stod(v);
        else if (k == "--noticeDb") o.noticeDb = std::stod(v);
        else if (k == "--per") o.perMin = v == "min";
        else if (k == "--sinks") o.nSinks = std::stoi(v);
        else if (k == "--k") o.k = std::stod(v);
        else if (k == "--txDb") o.txDb = std::stod(v);
        else if (k == "--rangeCut") o.rangeCut = std::stod(v);
        else if (k == "--noticeFar") o.noticeFar = std::stoi(v) != 0;
        else if (k == "--pdrTh") o.pdrTh = std::stod(v);
        else
        {
            std::fprintf(stderr, "unknown option %s\n", s.c_str());
            return 2;
        }
    }
    o.name = proto;
    if (proto == "qlfr") { }
    else if (proto == "qlfr_r") { o.retx = 1; }
    else if (proto == "qlfr_sr_n" || proto == "qlfr_sr_n_max" || proto == "qlfr_all_max")
    {
        // QLFR given our add-ons: sparse beacons, notices and 1 retry; _all: also memory and a 2nd, cancellable retry;
        // _max: without the 0.90 delivery cap, so its list can grow to 8
        bool all = proto == "qlfr_all_max";
        o.retx = all ? 2 : 1;
        o.retxSuppress = o.progressMemory = all;
        o.notice = true;
        o.helloEvery = o.freshRounds = 2;
        o.pdrTh = proto == "qlfr_sr_n" ? 0.90 : 1.01;
    }
    else if (proto == "laqr_full" || proto == "laqr_full_long")
    {
        o.laqr = o.ageModel = o.notice = o.noticeCensor = o.retxSuppress = o.progressMemory = true;
        o.retx = 2;
        o.helloEvery = o.freshRounds = 2;
        o.rho = proto == "laqr_full" ? 0.95 : 0.9999;
    }
    else if (proto == "laqr_v4" || proto == "laqr_v5" || proto == "qlfr_v5" || proto == "laqr_v6" || proto == "qlfr_v6")
    {
        o.laqr = o.qTime = proto.substr(0, 4) == "laqr";
        o.notice = o.noticeCensor = o.retxSuppress = o.progressMemory = o.strict = o.sinkRetry = true;
        o.retx = o.noticeLast = 3;
        o.helloEvery = o.freshRounds = 2;
        o.pdrTh = 1.01; // qlfr_v5, qlfr_v6: the list grows to the longest allowed
        if (proto == "laqr_v4")
        {
            o.ageModel = true;
            o.qGammaT = 0.8;
        }
        else
        {
            o.dataLinks = false;
            o.openFrom = 2;
            o.thin = 10;
            o.gateHidden = 2;
            o.goneIds = 2;
            o.listLenMax = 6;
            o.answer = true;
            o.sinkAgain = 0.5;
            if (proto.substr(5) == "v5")
            {
                o.ackWait = 0.3;
                o.retxJitter = 0.5;
            }
            else
            {
                o.stepRetx = 1; // docs/39; the waits are v4's again, no gate
                o.gateHidden = -1;
                o.oneSender = false;
            }
        }
    }
    else if (proto == "laqr_e" || proto == "laqr_e_n")
    {
        o.laqr = true;
        o.retx = 1;
        o.ageModel = true;
        o.helloEvery = 2;
        o.freshRounds = 2;
        if (proto == "laqr_e_n")
        {
            o.notice = true;
            o.noticeCensor = true;
        }
    }
    else
    {
        std::fprintf(stderr, "unknown protocol %s\n", proto.c_str());
        return 2;
    }
    Sim sim(o);
    sim.Run();
    sim.Report();
    return 0;
}
