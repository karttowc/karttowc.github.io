"""Build tools/bot_profile.json (choice frequencies of real players) from play_logs.json (made by tools/logs.py).
Usage: python3 tools/bot_profile.py   then   BOT=real node tools/test_balance.js
Only aggregate counts go into the profile (no uid/cid), so it can be committed.
v1.9.1: + offer choice (Luce strengths per category, by stage·age, from season 'pick'), + race incident risk (from 'incr')."""
import json,collections,math
R=json.load(open('play_logs.json'))
PAIR={'quali+race':'speed','consistency+quali':'sim','mental+race':'craft','consistency+tyre':'longrun','tyre+wet':'rainx','mental+wet':'mind'}
S=collections.defaultdict(list)
for d in R:
    if d.get('kind')=='season':S[d['cid']].append(d)
ev=collections.defaultdict(lambda:collections.Counter());ga=collections.defaultdict(lambda:[0,0])
prog=collections.Counter();rest=collections.defaultdict(lambda:[0,0])
inc=collections.defaultdict(lambda:[0,0,0])  # tier -> [incidents, risky picks (had a %), bets]
# offers: same categories as test_balance.js botCat()
def cat(k):
    a=k.split(':');kd=a[0];x=a[1] if len(a)>1 else ''
    if kd=='f1':return'f1'
    if kd in('resign','option','stay'):return'keep'
    if kd=='reserve':return'rsv'
    if kd=='junior':return'jr:'+x
    if kd=='alt':return'alt:'+x
    if kd=='retire':return'ret'
    return None
def ageb(a):return'a'+('<24' if a<24 else '24' if a<30 else '30' if a<35 else '35')
def ctx(prev,pk):
    """stage before the choice: 'from' + 'r' if the season before it was a reserve season (d['role'] is the season after the pick)"""
    st=pk.get('from') or '?'
    if prev and prev.get('role')=='reserve':st+='r'
    return st
sets=collections.defaultdict(list)
hz=collections.defaultdict(lambda:[0,0])  # ctx|age -> [retired, stayed on with retire offered]
def ageb2(a):return str(min(a,45))  # ctx -> [(set of cats, chosen cat)]
for L in S.values():
    L.sort(key=lambda d:d['t'])
    for i,d in enumerate(L):
        for e in d.get('ev') or []:
            k,j=e.split(':');ev[k][int(j)]+=1
        if d.get('ga'):
            k,r=d['ga'].split(':');ga[k][0]+=1;ga[k][1]+=r!='rest'
        m=d.get('morale0')
        if m is not None:
            b=str(min(max(m//10*10,30),80));rest[b][0]+=1;rest[b][1]+=d.get('train')=='rest'
        if d.get('incr') is not None and d.get('inc'):
            t=str(d.get('tier') or '?');g=inc[t];g[0]+=d['inc'];g[1]+=len(d['incr'])
            g[2]+=sum(1 for x in d['incr'] if int(x.split(':')[0])<55)  # safe 60~80%, bet 25~45%
        pk=d.get('pick')
        if pk and pk.get('offers') and pk.get('pick'):
            p=pk['pick'];c='dual' if p.endswith(':dual') else cat(p)
            cs={cat(k) for k in pk['offers']}-{None}
            if 'alt:WEC' in cs and 'rsv' in cs:cs.add('dual')
            a=pk.get('age',d.get('age',20));cx=ctx(L[i-1] if i else None,pk)
            if 'ret' in cs:hz[cx+'|'+ageb2(a)][1]+=c!='ret'
            cs.discard('ret')  # retiring ends the career, so it never shows up as a pick: hazard below instead
            if c and c in cs and len(cs)>1:
                sets[cx+'|'+ageb(a)].append((cs,c));sets[cx].append((cs,c));sets['*'].append((cs,c))
        if d.get('train')!='focus':continue
        g=d.get('prog') or PAIR.get('+'.join(sorted(d.get('focus') or [])))  # old logs: focus pair -> program
        if g:prog[g]+=1
MAXA=json.load(open('data/balance.json'))['career']['player_max_age']
for d in R:
    if d.get('kind')!='retire' or d.get('age',99)>=MAXA:continue  # max age: retire is the only offer
    L=S.get(d.get('cid'))
    if not L:continue
    last=L[-1];st=last.get('lk') or '?'  # F1 / alt id (junior leagues like F4UK don't match 'from', rare)
    if last.get('role')=='reserve':st+='r'
    hz[st+'|'+ageb2(d['age'])][0]+=1
def luce(obs,it=300):
    """Luce choice strengths (MM algorithm), +0.5 pseudo-win each so never-picked items stay > 0."""
    items=set().union(*[s for s,_ in obs]);w={i:1.0 for i in items};win=collections.Counter(c for _,c in obs)
    for _ in range(it):
        den=collections.Counter()
        for s,_ in obs:
            t=sum(w[j] for j in s)
            for j in s:den[j]+=1/t
        w={i:(win[i]+.5)/den[i] for i in items};z=sum(w.values())/len(w);w={i:v/z for i,v in w.items()}
    return w
def blend(w,par,n,n0=60):
    """shrink a small context toward its parent (log scale); items it never saw come from the parent"""
    out=dict(par)
    for i,v in w.items():out[i]=math.exp((n*math.log(v)+n0*math.log(par.get(i,v)))/(n+n0))
    return out
off={'*':luce(sets['*'])}
for k in sorted(sets,key=lambda k:k.count('|')):
    if k=='*' or len(sets[k])<30:continue
    par=off.get(k.split('|')[0],off['*']) if '|' in k else off['*']
    off[k]=blend(luce(sets[k]),par,len(sets[k]))
off={k:{i:round(v,4) for i,v in w.items()} for k,w in off.items()}
P={'careers':len(S),
   'ev':{k:[v[j] for j in range(max(v)+1)] for k,v in ev.items()},
   'ga':{k:round(v[1]/v[0],2) for k,v in ga.items()},
   'ga_all':round(sum(v[1] for v in ga.values())/max(1,sum(v[0] for v in ga.values())),2),
   'prog':dict(prog.most_common()),
   'rest':{k:round(v[1]/v[0],3) for k,v in sorted(rest.items())},
   'ret':{k:round(v[0]/(v[0]+v[1]),3) for k,v in sorted(hz.items()) if v[0]+v[1]>=30},
   'ret_st':{st:round(sum(v[0] for k,v in hz.items() if k.split('|')[0]==st)/max(1,sum(v[0]+v[1] for k,v in hz.items() if k.split('|')[0]==st)),3) for st in {k.split('|')[0] for k in hz}},
   'off':off,'off_n':{k:len(v) for k,v in sets.items() if k in off},
   'inc':{k:{'pick':round(v[1]/v[0],3),'bet':round(v[2]/max(1,v[1]),3)} for k,v in sorted(inc.items()) if v[0]>=50}}
json.dump(P,open('tools/bot_profile.json','w'),ensure_ascii=False,indent=1)
print('careers',P['careers'],'choice sets',len(sets['*']),'contexts',len(off),'inc',P['inc'])
