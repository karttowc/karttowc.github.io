"""Fetch the anonymous play log (Google Sheet via Apps Script, tools/logsheet.gs) and print a quick summary.
Usage: LOG_KEY=... python3 tools/logs.py [--old] [--since VER] [log files...]
  The key is the Apps Script KEY (not committed). Only records newer than the last run are fetched
  (cursor in play_logs_state.json); everything is kept in play_logs.json (both gitignored), the summary uses it all.
  --old  also fetch the whole first (v1) sheet once, to merge its records in.
  --since VER  compare careers started before / from that version (default PATCH = the latest balance patch).
  At the end (점검): feedback new since the last run, each with the sender's career at that moment
  (season, team, rank, age, OVR, path, stats, offers), and new flagged (ranking-excluded) careers. --fb N = last N feedback instead.
  Log files = "플레이 기록 파일 받기" downloads (unsent queue), merged in.
  --stats  read only the sheet's '통계' tab (players per day/hour, seconds) and rewrite docs/stats.md. Nothing else.
  --del UID  wipe what that device sent (same as the game's '보낸 플레이 기록 삭제'; needs the logsheet.gs with del), and drop it from play_logs.json.
  Every normal run also drops devices deleted from the game (GET dels).
  --devs FROM [TO]  devices first seen FROM~TO (YYYY-MM-DD, Seoul) and how many still come back: reads only the hidden '기기' tab (seconds). Needs logsheet.gs with devs=1.
  Cache (private repo karttowc/karttowc-logs cloned next to this repo): pulled when play_logs.json is missing, pushed after new records (--cache-push: push anyway). --no-cache skips.
  --stats-init  (once) fill the '통계'·'기기' tabs from all records fetched so far (needs the new logsheet.gs deployed).
"""
import os,sys,json,urllib.request,urllib.parse,collections
URL='https://script.google.com/macros/s/AKfycbyX4SNr2nLxr47Ot3Dm4FgiSl8-VbTGa_XwUGHV86p1vHwZopyYtp8_YzRZRMiO9wAxPA/exec'  # v3 sheet file (tools/logsheet.gs), from 2026-12-10
# earlier sheet files, read only (Google stopped taking rows in the v2 file on 2026-12-09 17:10 KST: 'grown too large' at only 1.7M cells).
# Each sheet keeps its own read cursor in play_logs_state.json: v2 under tab/row (as before), v3 under tab3/row3.
SHEETS=[('https://script.google.com/macros/s/AKfycbyvaW_ZcP86QI4zMVgIvp67PHEpDinuXji1EfBDgQUT11YoB62IAw9qDwIOfyilME89vQ/exec',''),(URL,'3')]
OLD_URL='https://script.google.com/macros/s/AKfycbwQLNST9m47Rbh9GRou9a2Yrl0L0cYt8ImopVt-ZC0TKSZcxVAWrTCNkuFCChwJuKIE/exec'
DB,ST='play_logs.json','play_logs_state.json'
PATCH='1.10.10'  # latest balance patch: update this whenever a balance change goes public (CLAUDE.md)
WINS=['1.8.10','1.9.0','1.9.2','1.10.0','1.10.3','1.10.6','1.10.7','1.10.10']  # balance windows for the main tables (start of each; add PATCH here too when it changes, CLAUDE.md)
key=os.environ.get('LOG_KEY');args=sys.argv[1:];old='--old' in args
if '--since' in args:i=args.index('--since');PATCH=args[i+1];del args[i:i+2]
FBN=0
def stats_md(rows):
    # rows = '통계' tab as text, header first, newest day first; visits from GoatCounter when reachable (proxy has its key)
    import datetime
    H,D=rows[0],[r for r in rows[1:] if r[0]]
    vis={}
    try:
        a=(datetime.date.fromisoformat(min(r[0] for r in D))-datetime.timedelta(days=2)).isoformat();b=(datetime.date.fromisoformat(max(r[0] for r in D))+datetime.timedelta(days=1)).isoformat()
        g=json.load(urllib.request.urlopen(urllib.request.Request(f'https://lchanwoo05.goatcounter.com/api/v0/stats/total?start={a}&end={b}',headers={'Content-Type':'application/json'}),timeout=60))
        vis={x["day"]:x["daily"] for x in g["stats"]}  # start 2 days early: GoatCounter cuts the first day short
    except Exception as e:print('(GoatCounter 방문 수 못 받음:',type(e).__name__+')',file=sys.stderr)
    n=lambda v:f"{int(v):,}" if str(v).strip() not in('','-') else '-'
    top=lambda r:max(range(24),key=lambda h:int(r[7+h] or 0))
    L=['# 플레이 인원 기록','','`python3 tools/logs.py --stats`가 시트 \'통계\' 탭에서 다시 만든다(직접 고치지 말 것). 기준: 기록이 시트에 도착한 시각(한국), 기기(uid) 수. 기록 끈 사람은 빠짐.',
       '방문은 GoatCounter(게임 안 한 사람 포함). 맨 위 날은 그날 도중 값일 수 있음.','',
       f'## 누적: 플레이 {n(D[0][4])}명 (마지막 {D[0][0]})','',
       '| 날짜 | 플레이 | 처음 온 사람 | 돌아온 사람 | 누적 | 새 커리어 | 은퇴 | 가장 많은 시간 | 방문 |','|---|---|---|---|---|---|---|---|---|']
    for r in D:L.append(f"| {r[0]} | {n(r[1])} | {n(r[2])} | {n(r[3])} | {n(r[4])} | {n(r[5])} | {n(r[6])} | {top(r)}시 ({n(r[7+top(r)])}) | {n(vis[r[0]]) if r[0] in vis else '-'} |")
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','docs','stats.md'),'w').write('\n'.join(L)+'\n')
    for r in D[:7]:print(r[0],'플레이',r[1],'처음',r[2],'돌아옴',r[3],'누적',r[4],'방문',vis.get(r[0],'-'))
def get(u,q):
    # the sheet (or the proxy) sometimes drops a long page: retry a few times
    import time
    for k in range(5):
        try:return json.load(urllib.request.urlopen(u+'?'+urllib.parse.urlencode(q),timeout=300))
        except Exception as e:
            if k==4:raise
            print('retry',k+1,type(e).__name__,file=sys.stderr);time.sleep(5*(k+1))
def parse(rows):
    for r in rows:
        try:x=json.loads(r[4])
        except Exception:continue
        # a row is one record, or (logsheet.gs batch rows) a list of records
        if isinstance(x,list):yield from (d for d in x if isinstance(d,dict))
        else:yield x
if '--stats' in args:
    if not key:sys.exit('LOG_KEY needed')
    r=get(URL,{'key':key,'stats':1})
    if 'stats' not in r:sys.exit('시트에 새 logsheet.gs가 아직 배포 안 됨 (통계 탭 없음)')
    stats_md(r['stats']);sys.exit()
if '--devs' in args:
    # who came first in a date range and are they still playing: reads only the sheet's hidden '기기' tab (first/last day per device), no full download
    if not key:sys.exit('LOG_KEY needed')
    import datetime
    i=args.index('--devs');a,b=args[i+1],args[i+2] if len(args)>i+2 and not args[i+2].startswith('--') else args[i+1]
    r=get(URL,{'key':key,'devs':1})
    if 'devs' not in r:sys.exit("시트에 새 logsheet.gs가 아직 배포 안 됨 ('기기' 탭 읽기 없음)")
    D=[x for x in r['devs'] if len(x)>=3 and a<=x[1]<=b];today=max(x[2] for x in r['devs'] if x[2])
    print(f'처음 온 날 {a}~{b}: {len(D)}대 (마지막 기록 날 {today})')
    for n in (1,3,7,14):
        since=(datetime.date.fromisoformat(today)-datetime.timedelta(days=n-1)).isoformat();k=sum(1 for x in D if x[2]>=since)
        print(f'  최근 {n}일 안에 다시 옴: {k}대 ({k/max(1,len(D))*100:.0f}%)')
    c=collections.Counter(x[2] for x in D);print('  마지막 온 날:',', '.join(f'{d} {n}' for d,n in sorted(c.items())[-10:]))
    sys.exit()
if '--del' in args:
    i=args.index('--del');u=args[i+1]
    r=json.load(urllib.request.urlopen(urllib.request.Request(URL+'?del=1',data=json.dumps({'uid':u}).encode(),headers={'Content-Type':'text/plain'}),timeout=300))
    print('del',u,r)
    if not r.get('ok'):sys.exit(1)
    if os.path.exists(DB):
        a=json.load(open(DB));b=[d for d in a if str(d.get('uid') or '')!=u];json.dump(b,open(DB,'w'),ensure_ascii=False);print('play_logs.json',len(a)-len(b),'records dropped')
    sys.exit()
if '--fb' in args:i=args.index('--fb');FBN=int(args[i+1]);del args[i:i+2]
files=[a for a in args if not a.startswith('--')]
# cache: a new cloud session has no play_logs.json, and the full sheet download takes minutes. The private repo
# karttowc/karttowc-logs (cloned next to this repo, or LOG_CACHE=path) keeps play_logs.json (xz, 90MB parts) + the state file:
# pulled in when play_logs.json is missing, pushed back (one orphan commit, force) after a run that got new records. --no-cache skips both.
import glob,subprocess,shutil
CACHE=os.environ.get('LOG_CACHE') or os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','karttowc-logs')
DBF=DB  # DB is reused below as a set (F1 debut careers)
CACHE_ON=os.path.isdir(os.path.join(CACHE,'.git')) and '--no-cache' not in args
def cache_pull():
    P=sorted(glob.glob(os.path.join(CACHE,'play_logs.json.xz.*')))
    if not P:return
    subprocess.run('cat '+' '.join(map(shlex_q,P))+' | xz -dc > '+shlex_q(DB),shell=True,check=True)
    if os.path.exists(os.path.join(CACHE,ST)):shutil.copy(os.path.join(CACHE,ST),ST)
    print(f"cache: play_logs.json from {CACHE} ({len(P)} part(s))")
def cache_push():
    for f in glob.glob(os.path.join(CACHE,'play_logs.json.xz.*')):os.remove(f)
    subprocess.run(f'xz -T0 -6 -c {shlex_q(DBF)} | split -b 90m -d - {shlex_q(os.path.join(CACHE,"play_logs.json.xz."))}',shell=True,check=True)
    shutil.copy(ST,os.path.join(CACHE,ST))
    g=lambda *a:subprocess.run(['git','-C',CACHE,*a],check=True,capture_output=True)
    g('checkout','-q','--orphan','tmp');g('add','-A');g('commit','-q','-m',f'play logs {len(recs)} records');g('branch','-M','main')
    for k in range(4):
        r=subprocess.run(['git','-C',CACHE,'push','-q','-f','origin','main'],capture_output=True,text=True)
        if r.returncode==0:print('cache: pushed to',CACHE);return
        import time;time.sleep(2**(k+1))
    print('cache: push failed',r.stderr.strip()[-300:],file=sys.stderr)
def shlex_q(x):
    import shlex;return shlex.quote(x)
if CACHE_ON and not os.path.exists(DB):cache_pull()
recs=json.load(open(DB)) if os.path.exists(DB) else []
n0=len(recs)
if key and old:recs+=parse(get(OLD_URL,{'key':key}))
if key and URL:
    st0=json.load(open(ST)) if os.path.exists(ST) else {}
    for su,sx in SHEETS:
        cur={'tab':st0.get('tab'+sx,''),'row':st0.get('row'+sx,1)}
        while True:
            r=get(su,{'key':key,**cur})
            if 'error' in r:sys.exit('sheet error: '+r['error'])
            recs+=parse(r['rows']);cur=r['next']
            if not r['more']:break
        st0={**st0,'tab'+sx:cur['tab'],'row'+sx:cur['row']}
    # sheet file size (current file): Google's 10M-cell limit (the v2 file stopped taking rows far below it, at 1.7M cells, so watch the date of the newest row too)
    if r.get('cells'):
        c=r['cells'];print(f"sheet cells {c:,} / 10,000,000 ({c/1e5:.0f}%)")
        if c>=7e6:print('!! 시트 용량 70% 넘음: 새 시트 파일로 바꿀 때예요 (CLAUDE.md 남은 할 일)')
    json.dump(st0,open(ST,'w'))
for f in files:recs+=json.load(open(f))
nA=len(recs)
if not recs:sys.exit('no records (LOG_KEY env var or log files needed)')
if key:
    # devices that deleted their records (game settings or --del): drop the local copy too
    dels=set()
    for su,_ in SHEETS:
        try:dels|=set(get(su,{'key':key,'dels':1}).get('dels') or [])
        except Exception:pass
    if dels:k0=len(recs);recs=[d for d in recs if str(d.get('uid') or '') not in dels];print(f"deleted devices {len(dels)} ({k0-len(recs)} records dropped)") if k0>len(recs) else None
seen=set();recs=[d for d in recs if not((d.get('uid'),d.get('t'),d.get('kind')) in seen or seen.add((d.get('uid'),d.get('t'),d.get('kind'))))]
CHG=nA>n0 or len(recs)!=nA  # rewrite the 700MB file (~30s) only when records came in or were dropped
if CHG:json.dump(recs,open(DB,'w'),ensure_ascii=False)
if '--stats-init' in args:
    # rebuild the sheet's '통계' (per day, hourly) and '기기' (first/last day, hours on last day) tabs from every record, Seoul time
    import datetime
    if 'stats' not in get(URL,{'key':key,'stats':1}):sys.exit('시트에 새 logsheet.gs가 아직 배포 안 됨')
    kst=datetime.timezone(datetime.timedelta(hours=9));day=collections.defaultdict(set);hr=collections.defaultdict(set);nw=collections.Counter();rt=collections.Counter();dev={}
    for d in recs:
        t,u=d.get('t'),str(d.get('uid') or '')[:40]
        if not t or not u:continue
        t=t/1000 if t>1e11 else t
        if t<1.7e9:continue
        x=datetime.datetime.fromtimestamp(t,kst);k=x.date().isoformat()
        day[k].add(u);hr[k,x.hour].add(u);nw[k]+=d.get('kind')=='new';rt[k]+=d.get('kind')=='retire'
        f,l,b=dev.get(u,(k,k,0))
        b=b|(1<<x.hour) if k==l else (1<<x.hour if k>l else b)
        dev[u]=(min(f,k),max(l,k),b)
    first=collections.Counter(f for f,l,b in dev.values());cum=0;rows=[]
    for k in sorted(day):cum+=first[k];rows.append([k,len(day[k]),first[k],len(day[k])-first[k],cum,nw[k],rt[k]]+[len(hr[k,h]) for h in range(24)])
    devs=[[u,f,l,b] for u,(f,l,b) in dev.items()]
    q=urllib.parse.urlencode({'key':key,'init':1})
    r=json.load(urllib.request.urlopen(urllib.request.Request(URL+'?'+q,data=json.dumps({'days':rows[::-1],'devs':devs}).encode(),headers={'Content-Type':'application/json'}),timeout=300))
    print('stats-init',r);stats_md([['날짜']]+[[str(v) for v in x] for x in rows[::-1]]);sys.exit()
print(f"new records {len(recs)-n0}")
# the sheet stops taking rows without telling the game's players (2026-12-09 'grown too large'): show how old the newest record is
_tn=max((d.get('t') or 0 for d in recs),default=0)
if _tn:
    import datetime;_h=(datetime.datetime.now().timestamp()-_tn/1000)/3600
    print(f"newest record {datetime.datetime.fromtimestamp(_tn/1000,datetime.timezone(datetime.timedelta(hours=9))):%Y-%m-%d %H:%M} KST ({_h:.1f}h ago)"+('  !! 6시간 넘게 새 기록 없음: 시트가 막혔는지 확인' if _h>6 else ''))
print(f"records {len(recs)} · players {len({d['uid'] for d in recs})} · careers {len({d['cid'] for d in recs})} (new {sum(d.get('kind')=='new' for d in recs)}, retired {sum(d.get('kind')=='retire' for d in recs)})")
K=collections.defaultdict(list)
for d in recs:K[d.get('kind')].append(d)
R=K['retire']
if R:
    n=len(R);pct=lambda c:f"{100*sum(1 for d in R if c(d))/n:.0f}%"
    print(f"retired {n}: F1 debut {pct(lambda d:d['debut'])} · champ1+ {pct(lambda d:d['titles']>=1)} · champ5+ {pct(lambda d:d['titles']>=5)} · avg age {sum(d['age'] for d in R)/n:.1f}")
# before / after the latest balance patch, by the version a career started in
vt=lambda v:tuple(int(x) for x in str(v or '0').split('-')[0].split('.')) if str(v or '0').split('-')[0].replace('.','').isdigit() else (0,)
cv={d['cid']:d.get('v') for d in K['new']}
if R:
    print(f"balance patch v{PATCH} (careers by start version):")
    HX0={d['cid'] for d in K['new'] if (d.get('sy') or 2026)<2026}
    for lb,f in (('before',lambda c:vt(cv.get(c))<vt(PATCH)),('after',lambda c:c in cv and vt(cv[c])>=vt(PATCH))):
        G=[d for d in R if f(d['cid']) and d['cid'] not in HX0];n=len(G)
        if not n:print(f"  {lb}: no retired careers yet");continue
        pc=lambda c:f"{100*sum(1 for d in G if c(d))/n:.0f}%"
        print(f"  {lb} {n}: F1 debut {pc(lambda d:d['debut'])} · champ1+ {pc(lambda d:d['titles']>=1)} · champ5+ {pc(lambda d:d['titles']>=5)} · avg age {sum(d['age'] for d in G)/n:.1f}")
    ac=sum(1 for c in cv if vt(cv[c])>=vt(PATCH));print(f"  careers started from v{PATCH}: {ac} (retired ones above; unfinished ones not counted)")
# main yardsticks (CLAUDE.md 밸런스 목표): retired-only counts keep just the careers that went well, so
# (1) every started career by start version (unfinished ones count what they have so far: the newest window reads low until careers end)
# (2) title rate of top-team F1 race seasons by career titles before that season, by the version the season was played in
# 역사 모드(v2.0.0~, 2026 전 시작)는 판도·이적이 달라서 기준 표에서 빼고 아래에 시작 연도별로 따로
SY={d['cid']:(d.get('sy') or 2026) for d in K['new']};HX={c for c,y in SY.items() if y<2026}
FX={d['cid'] for d in K['flag']}|HX;RC={d['cid'] for d in R};WT=[vt(w) for w in WINS]
win=lambda v:next((WINS[i] for i in range(len(WT)-1,-1,-1) if vt(v)>=WT[i]),None)
SB=collections.defaultdict(list)
for d in K['season']:SB[d['cid']].append(d)
TT=collections.Counter();DB=set()
for c,L in SB.items():
    for d in L:
        if d.get('lk')=='F1' and d.get('role')=='race':DB.add(c);TT[c]+=bool(d.get('titled'))
print("all started careers by start version (flagged out; titles so far):")
for w in WINS:
    G=[c for c in cv if win(cv[c])==w and c not in FX];n=len(G)
    if not n:continue
    pc=lambda k:f"{100*sum(TT[c]>=k for c in G)/n:.1f}%"
    print(f"  v{w}~ {n} (not retired {sum(c not in RC for c in G)}): F1 debut {100*sum(c in DB for c in G)/n:.0f}% · champ1+ {pc(1)} · champ5+ {pc(5)} · champ10+ {pc(10)}")
if HX:
    print(f"history-mode careers by start year (left out of the tables above and below; titles so far):")
    for lb,a,b in (('2026',2026,2026),('2018~2025',2018,2025),('2010~2017',2010,2017),('~2009',0,2009)):
        G=[c for c in cv if a<=SY.get(c,2026)<=b and c not in {d['cid'] for d in K['flag']}];n=len(G)
        if not n:continue
        pc=lambda k:f"{100*sum(TT[c]>=k for c in G)/n:.1f}%"
        print(f"  {lb} {n} (not retired {sum(c not in RC for c in G)}): F1 debut {100*sum(c in DB for c in G)/n:.0f}% · champ1+ {pc(1)} · champ5+ {pc(5)} · champ10+ {pc(10)}")
# v2.0.1-d1: 모드(새 커리어 mode)·역사 사건(season hs)
MD=[d for d in K['new'] if d.get('mode')]
if MD:
    n=len(MD);h=[d for d in MD if d['mode']=='h']
    print(f"mode (new careers with mode, v2.0.1-d1~): {n} · history {100*len(h)/n:.1f}% (of which 2026 start {100*sum((d.get('sy') or 2026)>=2026 for d in h)/max(1,len(h)):.0f}%)")
HS=collections.Counter();OPN={}
for d in K['season']:
    for t in d.get('hs') or []:
        k=t.split(':');HS[k[0]+(':'+k[1] if k[0] in('open','sw') else ':'+k[1]+':'+k[2] if k[0]=='abu' else '')]+=1
        if k[0]=='open':OPN[d['cid']]=max(OPN.get(d['cid'],0),int(k[1]))
if HS:
    print("history events (season hs; open:1 taken/0 offered not taken, seat = took a real driver's seat, chg = real move blocked, sw = mid-season swap, abu:choice:ok):")
    print("  "+" · ".join(f"{k} {v}" for k,v in sorted(HS.items())))
    for lb,g in (('surprise seat taken',[c for c,v in OPN.items() if v==1]),('offered, not taken',[c for c,v in OPN.items() if v==0])):
        if g:print(f"  {lb} {len(g)}: champ1+ {100*sum(TT[c]>=1 for c in g)/len(g):.1f}% · champ5+ {100*sum(TT[c]>=5 for c in g)/len(g):.1f}%")
TS=collections.defaultdict(lambda:[0,0])
for c,L in SB.items():
    if c in FX:continue
    L=sorted(L,key=lambda d:d.get('year',0));T=0;prev=False
    for d in L:
        f1=d.get('lk')=='F1' and d.get('role')=='race';w=win(d.get('v'))
        if f1 and w and d.get('tier')=='top':
            b='0' if T==0 else '1-4' if T<5 else '5-9' if T<10 else '10+'
            for k in [(b,'all',w)]+([] if T==0 else [(b,'after title' if prev else 'not',w)]):TS[k][0]+=1;TS[k][1]+=bool(d.get('titled'))
        t=f1 and bool(d.get('titled'));T+=t;prev=t
print("top-team F1 season title rate by career titles before it (season version; n seasons):")
for b in ['0','1-4','5-9','10+']:
    for s2 in ['all','after title','not']:
        if not any((b,s2,w) in TS for w in WINS):continue
        print(f"  {b:>4} {s2:<11}"+''.join(f" | v{w}~ "+(f"{100*TS[b,s2,w][1]/TS[b,s2,w][0]:.1f}% ({TS[b,s2,w][0]})" if TS[b,s2,w][0] else "-") for w in WINS))
# F1 team moves (v1.10.3: hidden next car, rare buyouts, settling-in): share of back-to-back F1 race seasons where the team changed,
# by career titles before the move and the later season's version window
MV=collections.defaultdict(lambda:[0,0])
for c,L in SB.items():
    if c in FX:continue
    L=sorted((d for d in L if d.get('lk')=='F1' and d.get('role')=='race'),key=lambda d:d.get('year',0));T=0
    for a2,b2 in zip(L,L[1:]):
        T+=bool(a2.get('titled'));w=win(b2.get('v'))
        if not w or b2.get('year')!=a2.get('year',0)+1:continue
        k=('0' if T==0 else '1-4' if T<5 else '5-9' if T<10 else '10+',w);MV[k][0]+=1;MV[k][1]+=a2.get('team')!=b2.get('team')
print("F1 team moves per back-to-back race season, by career titles before (later season version; n pairs):")
for b in ['0','1-4','5-9','10+']:
    if any((b,w) in MV for w in WINS):print(f"  {b:>4}"+''.join(f" | v{w}~ "+(f"{100*MV[b,w][1]/MV[b,w][0]:.1f}% ({MV[b,w][0]})" if MV[b,w][0] else "-") for w in WINS))
S=K['season']
if S:
    print('seasons by series:',dict(collections.Counter(d['lk'] for d in S)))
    m0=[d['morale0'] for d in S if d.get('morale0') is not None]
    if m0:print(f"stamina at season start: avg {sum(m0)/len(m0):.0f}, <60 {100*sum(1 for x in m0 if x<60)/len(m0):.0f}%")
    print('training:',dict(collections.Counter(d.get('train') for d in S)))
    ch=[d['ch'] for d in S if d.get('ch')]
    if ch:print('challenge go/no:',dict(collections.Counter(c.split(':')[1] for c in ch)))
    ev=collections.Counter(e for d in S for e in d.get('ev') or [])
    if ev:print('event picks (id:choice):',dict(ev.most_common()))
    # per-stat change: in season (growth + break gamble) = stats - s0; preseason (events) = s0 - previous season's stats
    prev={};pre=collections.Counter();ins=collections.Counter();cnt=0
    for d in sorted(S,key=lambda d:(d['cid'],d['year'])):
        s0=d.get('s0')
        if s0:
            cnt+=1
            for k,v in d['stats'].items():ins[k]+=v-s0[k]
            p=prev.get(d['cid'])
            if p:
                for k in s0:pre[k]+=s0[k]-p[k]
        prev[d['cid']]=d['stats']
    if cnt:print('avg stat change / season (in season):',{k:round(v/cnt,2) for k,v in ins.items()});print('total preseason change:',dict(pre))
    ga=collections.Counter((d.get('ga') or '').split(':')[1] for d in S if d.get('ga'))
    if ga:print('break gamble:',dict(ga))
    ir=[x.split(':') for d in S for x in d.get('incr') or []]
    if ir:
        B=collections.defaultdict(lambda:[0,0])
        for pc,ok in ir:b=B[int(pc)//10*10];b[0]+=1;b[1]+=int(ok)
        print('race incidents (shown % -> actual):',' · '.join(f"{k}%대 {v[1]}/{v[0]} = {100*v[1]/v[0]:.0f}%" for k,v in sorted(B.items())))
# where careers stop: last series of careers with no retire record
last={}
for d in S:last[d['cid']]=d['lk']
stop=collections.Counter(v for c,v in last.items() if c not in RC)
if stop:print('unfinished careers stopped at:',dict(stop))
# --- 점검: feedback with the sender's situation, flagged careers (only what's new since the last check) ---
import datetime
kst=lambda t:datetime.datetime.fromtimestamp(t/1000,datetime.timezone(datetime.timedelta(hours=9))).strftime('%m-%d %H:%M')
st=json.load(open(ST)) if os.path.exists(ST) else {}
BY=collections.defaultdict(list)
for d in recs:BY[d.get('cid')].append(d)
SN={'quali':'퀄리','race':'레이스','tyre':'타이어','wet':'빗길','consistency':'일관성','mental':'멘탈'}
def situ(f):
    """the sender's career as it was when the feedback was sent"""
    C=sorted((d for d in BY.get(f.get('cid'),[]) if d['t']<=f['t']),key=lambda d:d['t'])
    S2=[d for d in C if d.get('kind')=='season'];R2=[d for d in C if d.get('kind')=='retire']
    if not S2:return ['기록 없음 (기록 끄기·다른 기기·커리어 시작 전)']
    L=S2[-1];rl={'reserve':' 리저브','test':' 테스트'}.get(L.get('role'),'')
    out=[f"{L['year']} {L['lk']}{rl} {L.get('team') or ''} {L['pos']}/{L['field']}위 · {L['age']}세 · OVR {L['ovr0']}→{L['ovr1']} (잠재 {L.get('pot')}) · {len(S2)}시즌째"+(' · 은퇴함' if R2 else '')]
    path=[d['lk']+('r' if d.get('role')=='reserve' else '') for d in S2];deb=next((d['year'] for d in S2 if d['lk']=='F1' and d.get('role')=='race'),None)
    tt=sum(1 for d in S2 if d['lk']=='F1' and d.get('titled'));w=sum(d.get('wins',0) for d in S2 if d['lk']=='F1')
    out.append('경로 '+('…>' if len(path)>12 else '')+'>'.join(path[-12:])+(f" · F1 데뷔 {deb}" if deb else ' · F1 데뷔 없음')+(f" · F1 우승 {w} · 월챔 {tt}" if deb else ''))
    if L.get('s0') and L.get('stats'):
        ch=[f"{SN.get(k,k)} {v}{'(%+d)'%(v-L['s0'][k]) if v!=L['s0'][k] else ''}" for k,v in L['stats'].items()]
        out.append('능력치 '+' · '.join(ch))
    pk=L.get('pick')
    if pk:out.append(f"이번 제안 {len(pk.get('offers') or [])}개: {', '.join(pk.get('offers') or [])} → 고름 {pk.get('pick')}")
    if any(d.get('x') for d in R2):out.append(f"조작 표시 x={R2[-1].get('x')}")
    return out
FB=sorted(K['fb'],key=lambda d:d['t'])
if FB:
    show=FB[-FBN:] if FBN else [d for d in FB if d['t']>st.get('fbSeen',0)]
    print(f"\nfeedback {len(FB)} · new since last check {sum(1 for d in FB if d['t']>st.get('fbSeen',0))}"+('' if show else ' (older: --fb N)'))
    for d in show:
        print(f"\n[{kst(d['t'])}] v{d.get('v')} {d.get('lk') or d.get('phase')} | "+d['text'].replace('\n',' / '))
        for x in situ(d):print('   ',x)
    if not FBN:st['fbSeen']=FB[-1]['t']
X=[d for d in R if d.get('x')]
if X:
    nx=[d for d in X if d['t']>st.get('xSeen',0)]
    print(f"\nflagged careers (ranking excluded) {len(X)} · new {len(nx)} (x=1 numbers, x=2 console random)")
    for d in nx:print(f"  [{kst(d['t'])}] v{d.get('v')} x={d['x']} · 월챔 {d['titles']} · 우승 {d['wins']}/{d['starts']} · peak {d['peak']} · pot {d['pot']}")
    st['xSeen']=max(d['t'] for d in X)
# missed by the in-game check (ranking may have it): retire pot > 101 (97 max + awaken 4) or > start pot + 4, or OVR over the age cap
NP={d['cid']:d.get('pot') for d in K['new']}
cap=lambda a:70+8*(a-14) if a<=17 else 99
MS=[d for d in R if not d.get('x') and (d.get('pot',0)>101 or (isinstance(NP.get(d['cid']),(int,float)) and d.get('pot',0)>NP[d['cid']]+4) or any(isinstance(s.get('ovr1'),(int,float)) and s['ovr1']>cap(s['age']) for s in BY.get(d['cid'],[]) if s.get('kind')=='season'))]
if MS:
    print(f"\nsuspicious careers not flagged in game {len(MS)} (check the ranking, delete by cid in Supabase)")
    for d in MS:print(f"  [{kst(d['t'])}] cid {d['cid']} v{d.get('v')} · 월챔 {d['titles']} · 우승 {d['wins']}/{d['starts']} · pot {NP.get(d['cid'])}→{d['pot']}")
# helmet gallery reports (v1.8.18-d3): new or increased since the last check, with the drawing as text. delete in Supabase: delete from hz_gallery where id = N;
def hz_reports():
    import urllib.request,re
    rq=urllib.request.Request('https://nylfktkmicqqlgkjfvyg.supabase.co/rest/v1/rpc/hz_reported',data=b'{}',method='POST',
        headers={'apikey':'sb_publishable_oIyy0JrrciMA_g_iX70j_A_coEepIDF','Content-Type':'application/json'})
    try:A=json.load(urllib.request.urlopen(rq,timeout=20))
    except Exception as e:return
    seen=st.get('hzSeen',{});new=[r for r in A if r['reports']>seen.get(str(r['id']),0)]
    print(f"\nhelmet gallery reports: {len(A)} reported · new {len(new)}")
    for r in new:
        d=''.join(c*int(n or 1) for c,n in re.findall(r'([^0-9])(\d*)',r['dz'][1:]));w=int(round(len(d)**.5)) or 1
        print(f"  id {r['id']} · {r['name']}{' by '+r['author'] if r.get('author') else ''} · 신고 {r['reports']} · {r['created_at'][:16]}")
        rows=[d[i:i+w].replace('.',' ') for i in range(0,len(d),w)]
        for x in rows:
            if x.strip():print('    |'+''.join('#' if c!=' ' else ' ' for c in x)+'|')
    st['hzSeen']={str(r['id']):r['reports'] for r in A}
hz_reports()
# helmet gallery likes/uses jumps (v1.9.1-d7): no server limit, so show helmets that rose 20+ since the last check. fix in Supabase: update hz_gallery set likes = N, uses = M where id = X;
def hz_jumps():
    import urllib.request,time
    rq=urllib.request.Request('https://nylfktkmicqqlgkjfvyg.supabase.co/rest/v1/hz_gallery?select=id,name,likes,uses&order=id.asc&limit=5000',
        headers={'apikey':'sb_publishable_oIyy0JrrciMA_g_iX70j_A_coEepIDF'})
    try:A=json.load(urllib.request.urlopen(rq,timeout=20))
    except Exception as e:return
    old=st.get('hzCnt',{});t0=st.get('hzCntT');now=time.time()
    if old:
        J=[(r,r['likes']-old.get(str(r['id']),[0,0])[0],r['uses']-old.get(str(r['id']),[0,0])[1]) for r in A]
        J=[x for x in J if x[1]>=20 or x[2]>=20]
        print(f"\nhelmet gallery jumps since last check ({(now-t0)/86400:.1f} days ago): {len(J)}" if t0 else f"\nhelmet gallery jumps: {len(J)}")
        for r,dl,du in J:print(f"  id {r['id']} · {r['name']} · 좋아요 +{dl} (지금 {r['likes']}) · 사용자수 +{du} (지금 {r['uses']})")
    st['hzCnt']={str(r['id']):[r['likes'],r['uses']] for r in A};st['hzCntT']=now
hz_jumps()
json.dump(st,open(ST,'w'))
if CACHE_ON and (CHG or '--cache-push' in args):cache_push()
