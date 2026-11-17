/*
 * Technical validation of the ns-3 UAN set-up used by laqr-sim: prints what ns-3 computes, so that an
 * independent script (ns3_port/validate_ns3.py) can compare it with first-principles formulas.
 *
 *   model,<d_m>,<pathloss_dB>,<delay_s>          UanPropModelThorp path loss and propagation delay
 *   noise,<f_kHz>,<dB_re_uPa_per_Hz>             UanNoiseModelDefault spectrum
 *   timing,<d_m>,<tx_s>,<rx_s>,<bytes>           one packet: send time, reception time, size on the air
 *   energy,<node>,<used_J>,<packets>,<airtime_s> AcousticModemEnergyModel after N packets
 *   link,<d_m>,<pdr>                             two-node delivery ratio (400 packets)
 *
 * Settings match laqr-sim: BPSK, 20 kbit/s, fc 40 kHz, B 20 kHz, 114 dB re uPa, RxThreshold 10 dB,
 * TX 2 W, RX 0.5 W, idle 0 W, 63-byte payload.
 */
#include "ns3/core-module.h"
#include "ns3/energy-module.h"
#include "ns3/mobility-module.h"
#include "ns3/network-module.h"
#include "ns3/uan-module.h"

#include <iostream>

using namespace ns3;

static UanTxMode
Mode()
{
    return UanTxModeFactory::CreateMode(UanTxMode::PSK, 20000, 20000, 40000, 20000, 2, "BPSK");
}

struct Pair
{
    NodeContainer nc;
    NetDeviceContainer devs;
    energy::EnergySourceContainer src;
};

static Pair
MakePair(double d, bool energy)
{
    Pair p;
    p.nc.Create(2);
    MobilityHelper mh;
    mh.SetMobilityModel("ns3::ConstantPositionMobilityModel");
    mh.Install(p.nc);
    p.nc.Get(0)->GetObject<MobilityModel>()->SetPosition(Vector(0, 0, 100));
    p.nc.Get(1)->GetObject<MobilityModel>()->SetPosition(Vector(d, 0, 100));
    UanModesList modes;
    modes.AppendMode(Mode());
    UanHelper uan;
    uan.SetPhy("ns3::UanPhyGen",
               "PerModel",
               StringValue("ns3::UanPhyPerCommonModes"),
               "SupportedModes",
               UanModesListValue(modes),
               "TxPower",
               DoubleValue(114),
               "RxThreshold",
               DoubleValue(10));
    uan.SetMac("ns3::UanMacAloha");
    Ptr<UanChannel> ch = CreateObject<UanChannel>();
    ch->SetPropagationModel(CreateObject<UanPropModelThorp>());
    ch->SetNoiseModel(CreateObject<UanNoiseModelDefault>());
    p.devs = uan.Install(p.nc, ch);
    if (energy)
    {
        BasicEnergySourceHelper esh;
        esh.Set("BasicEnergySourceInitialEnergyJ", DoubleValue(1000));
        p.src = esh.Install(p.nc);
        AcousticModemEnergyModelHelper emh;
        emh.Set("TxPowerW", DoubleValue(2.0));
        emh.Set("RxPowerW", DoubleValue(0.5));
        emh.Set("IdlePowerW", DoubleValue(0.0));
        emh.Set("SleepPowerW", DoubleValue(0.0));
        emh.Install(p.devs, p.src);
    }
    return p;
}

int
main(int argc, char* argv[])
{
    uint32_t bytes = 63;
    CommandLine cmd(__FILE__);
    cmd.AddValue("bytes", "payload bytes", bytes);
    cmd.Parse(argc, argv);

    // 1. propagation model and noise, queried directly
    Ptr<UanPropModelThorp> thorp = CreateObject<UanPropModelThorp>();
    Ptr<ConstantPositionMobilityModel> a = CreateObject<ConstantPositionMobilityModel>();
    Ptr<ConstantPositionMobilityModel> b = CreateObject<ConstantPositionMobilityModel>();
    for (double d : {10.0, 50.0, 100.0, 150.0, 175.0, 200.0, 500.0, 1000.0, 5000.0})
    {
        a->SetPosition(Vector(0, 0, 0));
        b->SetPosition(Vector(d, 0, 0));
        std::cout << "model," << d << "," << thorp->GetPathLossDb(a, b, Mode()) << ","
                  << thorp->GetDelay(a, b, Mode()).GetSeconds() << std::endl;
    }
    Ptr<UanNoiseModelDefault> noise = CreateObject<UanNoiseModelDefault>();
    for (double f : {1.0, 10.0, 30.0, 40.0, 50.0, 100.0})
    {
        std::cout << "noise," << f << "," << noise->GetNoiseDbHz(f) << std::endl;
    }

    // 2. timing of one packet at 150 m
    {
        Pair p = MakePair(150, false);
        double tx = 1.0, rx = -1;
        uint32_t sz = 0;
        p.devs.Get(1)->SetReceiveCallback(NetDevice::ReceiveCallback(
            [&rx](Ptr<NetDevice>, Ptr<const Packet>, uint16_t, const Address&) {
                rx = Simulator::Now().GetSeconds();
                return true;
            }));
        Ptr<UanPhy> phy = DynamicCast<UanNetDevice>(p.devs.Get(0))->GetPhy();
        phy->TraceConnectWithoutContext(
            "PhyTxBegin",
            MakeCallback(+[](uint32_t* s, Ptr<const Packet> pk) { *s = pk->GetSize(); })
                .Bind(&sz));
        Simulator::Schedule(Seconds(tx), [&p, bytes]() {
            p.devs.Get(0)->Send(Create<Packet>(bytes), p.devs.Get(0)->GetBroadcast(), 0);
        });
        Simulator::Run();
        Simulator::Destroy();
        std::cout << "timing,150," << tx << "," << rx << "," << sz << std::endl;
    }

    // 3. two-node link delivery ratio against distance
    for (double d : {50.0, 100.0, 125.0, 140.0, 150.0, 160.0, 170.0, 175.0, 180.0, 200.0, 250.0})
    {
        Pair p = MakePair(d, false);
        uint32_t rx = 0;
        p.devs.Get(1)->SetReceiveCallback(NetDevice::ReceiveCallback(
            [&rx](Ptr<NetDevice>, Ptr<const Packet>, uint16_t, const Address&) {
                rx++;
                return true;
            }));
        for (uint32_t t = 0; t < 400; ++t)
        {
            Simulator::Schedule(Seconds(t * 0.5), [&p, bytes]() {
                p.devs.Get(0)->Send(Create<Packet>(bytes), p.devs.Get(0)->GetBroadcast(), 0);
            });
        }
        Simulator::Run();
        Simulator::Destroy();
        std::cout << "link," << d << "," << rx / 400.0 << std::endl;
    }
    // 4. energy: 100 packets, 1 s apart, 150 m
    {
        // Allocated on the heap and deliberately not freed: destroying the energy objects after
        // Simulator::Destroy() crashes in ns-3.44 (Object::~Object); the process exits right after.
        Pair& p = *new Pair(MakePair(150, true));
        const uint32_t n = 100;
        for (uint32_t t = 0; t < n; ++t)
        {
            Simulator::Schedule(Seconds(1.0 + t), [&p, bytes]() {
                p.devs.Get(0)->Send(Create<Packet>(bytes), p.devs.Get(0)->GetBroadcast(), 0);
            });
        }
        Simulator::Stop(Seconds(n + 5.0));
        Simulator::Run();
        for (uint32_t i = 0; i < 2; ++i)
        {
            double used = 1000 - p.src.Get(i)->GetRemainingEnergy();
            std::cout << "energy," << i << "," << used << "," << n << std::endl;
        }
        Simulator::Destroy();
    }

    return 0;
}
