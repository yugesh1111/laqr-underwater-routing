import csv,collections,statistics as st,math
R='ns3_port/results/'
def corr(a,b):
    ma,mb=st.mean(a),st.mean(b); s=math.sqrt(sum((x-ma)**2 for x in a)*sum((y-mb)**2 for y in b)); return sum((x-ma)*(y-mb) for x,y in zip(a,b))/s if s else float('nan')
# 1. widest cases: the same seeds are hard for every protocol?
d=collections.defaultdict(dict)
for f in ('paper_v5','paper_v5_rare'):
    for r in csv.DictReader(open(R+f'paper_tests/v5/{f}.csv')): d[f,r['nodes'],r['k_s'],r['speed_mps'],r['protocol'][:9]][int(r['seed'])]=100*float(r['pdr'])
for c in (('paper_v5','100','0.05','1'),('paper_v5','100','0.05','3')):
    print(c)
    for p in ('QLFR (bas','LAQR-E v4','LAQR-E v5','QLFR + ou'): print('  ',p,' '.join('%5.1f'%d[c+(p,)][s] for s in range(380,390)))
    a=d[c+('LAQR-E v5',)]
    print('   correlation over seeds of v5 with v4 %.2f, QLFR+parts %.2f, QLFR %.2f'%tuple(corr([a[s] for s in a],[d[c+(p,)][s] for s in a]) for p in ('LAQR-E v4','QLFR + ou','QLFR (bas')))
# 2. half-width of the 95% interval by node count (paired v5-v4 and v5 alone)
print('\npaper settings: 95% half-width of v5 alone / of v5-v4 paired, worst over the 5 (k, speed) pairs')
for n in range(100,501,50):
    A=[];B=[]
    for k,v in (('0.01','3'),('0.05','1'),('0.05','3'),('0.05','5'),('0.1','3')):
        x,y=d['paper_v5',str(n),k,v,'LAQR-E v5'],d['paper_v5',str(n),k,v,'LAQR-E v4']
        A.append(2.262*st.stdev(x.values())/math.sqrt(10)); B.append(2.262*st.stdev([x[s]-y[s] for s in x])/math.sqrt(10))
    print(n,'%.1f / %.1f'%(max(A),max(B)))
# 3. old and new seeds: v4 on seeds 350-359 (tested 20 Dec) against 390-399 (tested today), same 32 cases
def load(f,v):
    o=collections.defaultdict(list)
    for r in csv.DictReader(open(R+f)):
        if r['variant']==v: o[r['scenario'],r['nodes'],r['sources'],r['speed'],r['fadingK'],r.get('extra','')].append((100*float(r['pdr']),float(r['delay']),float(r['energy_used']),int(r['seed'])))
    return o
a,b=load('ns3_eval_v4.csv','laqr_v4'),load('ns3_v5_main.csv','laqr_v4')
C=[c for c in b if c in a]; print('\nv4 old seeds',sorted({x[3] for c in C for x in a[c]})[:12],'cases in both',len(C))
z=0;dif=[]
for c in C:
    x,y=[i[0] for i in a[c]],[i[0] for i in b[c]]; se=math.sqrt(st.variance(x)/len(x)+st.variance(y)/len(y)); dd=st.mean(y)-st.mean(x); dif.append(dd); z+=abs(dd)>2.1*se if se else 0
print('delivery new-old: mean %+.2f, worst %+.2f points; cases where the difference is beyond its 95%% range: %d of %d'%(st.mean(dif),max(dif,key=abs),z,len(C)))
print('delay new/old mean x%.3f, energy x%.3f'%(st.mean(st.mean(i[1] for i in b[c])/st.mean(i[1] for i in a[c]) for c in C),st.mean(st.mean(i[2] for i in b[c])/st.mean(i[2] for i in a[c]) for c in C)))
