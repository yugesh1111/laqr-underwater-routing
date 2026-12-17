"""Where the end-to-end delay of delivered packets goes (docs/34_full_variant_and_delay.md).

For every delivered packet, the path is rebuilt backwards from the sink through the event trace (R: which node's
transmission each hop decoded; T: when that node sent). Delay = wait at the source + hold at each relay (from the
first copy it received to the send the next hop decoded; includes holding time and retries) + flight (sound and
airtime). Also compares the delay of the same packets when both QLFR and another protocol delivered them.

Usage: python3 ns3_port/report_delay_anatomy.py TRACE_DIR   (traces tr_<variant>_<nodes>_<seed>.csv from run_full_dev.sh)
"""
import glob, os
import sys, collections, statistics as st
def load(fn):
    G={}; D={}; T=collections.defaultdict(list); R=collections.defaultdict(list)
    for l in open(fn):
        if l[0]=='#': continue
        f=l.rstrip('\n').split(',')
        k=f[0]
        if k=='G': G[int(f[3])]=(float(f[1]),int(f[2]))
        elif k=='D': D[int(f[4])]=(float(f[1]),int(f[2]),float(f[5]))
        elif k=='T' and f[3]=='1': T[int(f[5])].append((float(f[1]),int(f[2])))
        elif k=='R': R[int(f[5])].append((float(f[1]),int(f[2]),int(f[3]),int(f[6])))
    return G,D,T,R
def path(pkt,G,D,T,R):
    t_d,sink,delay=D[pkt]; src=G[pkt][1]; t0=G[pkt][0]
    cur=sink; tcur=t_d; hops=[]; guard=0
    while guard<40:
        guard+=1
        rs=[r for r in R[pkt] if r[1]==cur and abs(r[0]-tcur)<1e-9] if cur==sink else [r for r in R[pkt] if r[1]==cur and r[0]<=tcur+1e-9]
        if cur!=sink: rs=sorted(rs)[:1]   # first copy this node received
        if not rs: return None
        tr,rx,tx,att=rs[0]
        ts=[t for (t,n) in T[pkt] if n==tx and t<=tr+1e-9]
        if not ts: return None
        tsend=max(ts)
        hops.append(dict(tx=tx,att=att,tsend=tsend,trecv=tr))
        if tx==src: break
        cur=tx; tcur=tr
    hops.reverse()
    # hold at each node = its send time - time it first got the copy (source: send - generation)
    holds=[]; prev=t0
    for h in hops: holds.append(h['tsend']-prev); prev=h['trecv']
    flight=sum(h['trecv']-h['tsend'] for h in hops)
    return dict(n=len(hops), hold=sum(holds), flight=flight, retries=sum(1 for h in hops if h['att']>1), delay=delay, holds=holds)
res=collections.defaultdict(list); deliv={}
files=sorted(glob.glob(os.path.join(sys.argv[1], 'tr_*.csv')))
for fn in files:
    v,n,s=os.path.basename(fn)[3:-4].rsplit('_',2)
    G,D,T,R=load(fn); deliv[(v,n,s)]={p:D[p][2] for p in D}
    for p in D:
        a=path(p,G,D,T,R)
        if a: res[(v,n)].append(a)
for (v,n),L in sorted(res.items()):
    m=lambda k: st.mean(x[k] for x in L)
    src_hold=st.mean(x['holds'][0] for x in L); relay=st.mean(sum(x['holds'][1:]) for x in L)
    print(f"{v:11s} n={n}: delivered={len(L):4d} hops={m('n'):.2f} delay={m('delay'):.2f} = source wait {abs(src_hold):.2f} + relay holds {relay:.2f} + flight {m('flight'):.2f};  mean relay hold/hop={relay/max(1e-9,m('n')-1):.2f}s")
# paired delay vs QLFR on packets both delivered
for n in ('100','300'):
    for v in ('qlfr_r','laqr_e_n','laqr_pm2_n'):
        a=[];b=[]
        for s in ('101','102','103','104','105'):
            q=deliv.get(('qlfr',n,s),{}); o=deliv.get((v,n,s),{})
            for p in set(q)&set(o): a.append(q[p]); b.append(o[p])
        if a: print(f"n={n} same packets QLFR vs {v}: {len(a)} pkts, QLFR {st.mean(a):.2f}s vs {st.mean(b):.2f}s")

print()
for (v,n),L in sorted(res.items()):
    H=[h for x in L for h in x['holds'][1:]]; S=sum(H)
    long_=[h for h in H if h>=0.9]
    print(f"{v:11s} n={n}: relay hops held >= 0.9 s: {100*len(long_)/len(H):.0f}% of hops, {100*sum(long_)/S:.0f}% of all relay hold time")
