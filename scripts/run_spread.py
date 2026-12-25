"""Run-to-run spread: for every case and protocol, the standard deviation of delivery, delay and energy over the seeds."""
import csv,collections,statistics as st,sys,math
R='ns3_port/results/'
def rows():
    for f in ('ns3_v5_main','ns3_v5_buoys','ns3_v5_shortlist','ns3_v5_real','ns3_v5_harsh','ns3_v5_trace','ns3_v5_scale','ns3_v5_cw'):
        for r in csv.DictReader(open(R+f+'.csv')):
            yield (f[7:],r['experiment'],r['scenario'],r['nodes'],r['sources'],r['speed'],r['fadingK'],r['extra']),r['variant'],r['seed'],100*float(r['pdr']),float(r['delay']),float(r['energy_used'])
    N={'QLFR (base paper)':'qlfr95','LAQR-E v4 (ours)':'laqr_v4','LAQR-E v5 (ours)':'laqr_v5','QLFR + our recovery parts':'qlfr_v5','DBR':'dbr'}
    for f in ('paper_v5','paper_v5_rare'):
        for r in csv.DictReader(open(R+f'paper_tests/v5/{f}.csv')):
            yield (f,r['nodes'],r['k_s'],r['speed_mps']),N[r['protocol']],r['seed'],100*float(r['pdr']),float(r['delay_s']),float(r['energy_J'])
d=collections.defaultdict(dict)
for c,v,s,p,t,e in rows(): d[c,v][s]=(p,t,e)
by=collections.defaultdict(list); out=[]
for (c,v),x in d.items():
    if len(x)<4: continue
    p=[a[0] for a in x.values()]; sd=st.stdev(p); by[v].append((sd,st.stdev([a[1] for a in x.values()])/st.mean([a[1] for a in x.values()]),st.stdev([a[2] for a in x.values()])/st.mean([a[2] for a in x.values()]),c,min(p),max(p),st.mean(p)))
    for s,a in x.items():
        o=[b[0] for k,b in x.items() if k!=s]; so=st.stdev(o)
        if so>0 and abs(a[0]-st.mean(o))>5*so and abs(a[0]-st.mean(o))>3: out.append((v,c,s,round(a[0],1),round(st.mean(o),1),round(so,2)))
print('protocol: cases, delivery SD median / 90% / worst (points), delay SD median (% of mean), energy SD median (% of mean)')
for v,l in sorted(by.items()):
    q=sorted(i[0] for i in l); print(f"{v:10s} {len(l):3d}  {st.median(q):.2f} / {q[int(.9*len(q))]:.2f} / {q[-1]:.2f}   {100*st.median(i[1] for i in l):.1f}%  {100*st.median(i[2] for i in l):.1f}%")
print('\nwidest v5 cases:')
for i in sorted(by['laqr_v5'],reverse=True,key=lambda i:i[0])[:8]: print(f"  SD {i[0]:.1f}, {i[4]:.1f}-{i[5]:.1f}%, mean {i[6]:.1f}%",i[3])
print('\nsingle runs far from the other runs of their case (over 5 SD and 3 points):',len(out)); [print('  ',o) for o in out[:12]]
# are the odd runs hard layouts (every other protocol is also below its own mean on that seed) or errors of one protocol?
low=0; same=0
for v,c,s,x,mo,so in out:
    if x>=mo: continue
    low+=1; o=[(d[c,w][s][0],st.mean(a[0] for k,a in d[c,w].items() if k!=s)) for w in by if (c,w) in d and w!=v and s in d[c,w]]
    same+=sum(a<b for a,b in o)>=len(o)*2/3
    if not sum(a<b for a,b in o)>=len(o)*2/3: print('   only this protocol:',v,c,s,x,mo)
print('odd runs below the mean:',low,'of',len(out),'; at least two thirds of the other protocols also low on that seed:',same)
