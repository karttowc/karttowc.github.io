const el=()=>({classList:{toggle(){},add(){},remove(){}},addEventListener(){},querySelectorAll(){return[]},set innerHTML(v){},hidden:false,click(){}});
global.Image=function(){};global.document={getElementById:()=>el(),createElement:()=>({getContext:()=>null}),fonts:null,body:{appendChild(){}}};
global.window={scrollTo(){}};global.localStorage={getItem(){return null},setItem(){},removeItem(){}};
const fs=require('fs');
// BOT=real: follow real players' choice rates (tools/bot_profile.json, made by tools/bot_profile.py). BOT=offer: only their offer rule
const BOFF=process.env.BOT==='offer',BOT=process.env.BOT==='real'?JSON.parse(fs.readFileSync(process.env.BOTFILE||require('path').join(__dirname,'bot_profile.json'),'utf8')):null;
eval(fs.readFileSync(process.env.GAME||require('path').join(__dirname,'../build/game.js'),'utf8')+`
let smart=false; // half the careers take the recommended program whenever it can change, half keep the style's program
function quickSeason(){if(BOT)return botSeason();S.train=S.p.morale<40?'rest':'focus';if(trOpen()){if(smart)setProg(recProg().id);S.progYear=S.year;S.progFree=null}startSeason();if(S.season.gacha)resolveGacha(Math.random()<.5);S.season.incidents.forEach(i=>applyIncident(i,ri(0,1)));finishSeason()}
const wpick=o=>{const ks=Object.keys(o);let r=Math.random()*ks.reduce((a,k)=>a+o[k],0);return ks.find(k=>(r-=o[k])<0)||ks[0]};
function botSeason(){const p=S.p;
  S.train=Math.random()<(BOT.rest[String(Math.min(Math.max(Math.floor(p.morale/10)*10,30),80))]||0)?'rest':'focus';
  if(trOpen()){const o={};for(const k in BOT.prog)if(progDef(k).st.some(s=>p.stats[s]<99))o[k]=BOT.prog[k];if(Object.keys(o).length)setProg(wpick(o));S.progYear=S.year;S.progFree=null}
  for(const e of [...(S.events||[])]){const d=evDef(e.id);if(!d)continue;const cnt=BOT.ev[e.id];
    const j=cnt?+wpick(Object.fromEntries(d.choices.map((c,i)=>[i,(cnt[i]||0)+.5]))):ri(0,d.choices.length-1),c=d.choices[j];
    applyEff(c.eff);if(c.risk&&Math.random()<c.risk.p)applyEff(c.risk.eff);S.evSeason=[...(S.evSeason||[]),{id:e.id,j}]}
  if(S.challenge)runChallenge();// challenge choice wasn't logged before v0.29.12: assume taken
  startSeason();const G=S.season.gacha;if(G)resolveGacha(Math.random()<(BOT.ga[G.id]??BOT.ga_all));
  // incidents: real players' share of %-choices vs fixed, and bets among %-choices, by team tier (season 'incr'). Old profile: best expected result
  if(BOT.inc){const IC=BOT.inc[currentLine().tier]||BOT.inc.mid,fxS=INC.filter(d=>d.choices.some(c=>c.fixed)).length/INC.length;
    S.season.incidents.forEach(i=>{const d=INC.find(x=>x.id===i.id),fx=d.choices.findIndex(c=>c.fixed);
      if(fx>=0&&Math.random()<Math.min(1,(1-IC.pick)/fxS))return applyIncident(i,fx);
      const want=Math.random()<IC.bet?'bet':'safe',k=d.choices.findIndex(c=>!c.fixed&&c.risk===want),k2=d.choices.findIndex(c=>!c.fixed);
      applyIncident(i,k>=0?k:k2>=0?k2:0)})}
  else S.season.incidents.forEach(i=>{const d=INC.find(x=>x.id===i.id),ev=c=>{if(c.fixed)return c.fixed.delta;const q=incChance(c),m=a=>(a[0]+a[1])/2;return q*m(c.good)+(1-q)*m(c.bad)+(1-q)*(c.dnf||0)*2*8};
    let b=0;d.choices.forEach((c,k)=>{if(ev(c)<ev(d.choices[b]))b=k});applyIncident(i,b)});
  finishSeason()}
// real players pick the fastest car, re-signing included (the default bot hops to any other F1 team even from a top car)
// v1.10.3-d3: the bots see what players see before signing (band + recent constructor finishes, mSeen), not the hidden next car; MSEEN=0 = old exact machine
const seenM=id=>process.env.MSEEN==='0'?teamDef(id).machine:-mSeen(id);
function botOffer(o,pr){const myM=S.p.series==='F1'&&S.p.role==='race'?seenM(S.p.team.id):null;
  const f=o.map(x=>({x,m:x.kind==='f1'?seenM(x.teamId):['resign','option','stay'].includes(x.kind)&&myM!=null?myM:null})).filter(y=>y.m!=null).sort((a,b)=>b.m-a.m);
  return f.length?f[0].x:[...o].sort((a,b)=>pr(a)-pr(b))[0]}
// BOT=real: which kind of offer, by real players' choices (Luce strengths per stage·age, tools/bot_profile.py); same kind -> fastest car / best tier
const botCat=x=>x.dual?'dual':x.kind==='f1'?'f1':['resign','option','stay'].includes(x.kind)?'keep':x.kind==='reserve'?'rsv':x.kind==='junior'?'jr:'+x.series:x.kind==='alt'?'alt:'+x.altId:x.kind==='retire'?'ret':null;
function botOfferReal(o,pr){const p=S.p,a=p.age,cx=(p.series==='ALT'?p.alt:p.series)+(p.role==='reserve'?'r':''),ab='a'+(a<24?'<24':a<30?'24':a<35?'30':'35');
  const R=o.find(x=>x.kind==='retire');if(R&&(o.length===1||Math.random()<(BOT.ret[cx+'|'+Math.min(a,45)]??BOT.ret_st[cx]??.05)))return R;
  // a race seat (new F1 team or staying) is one group: Luce strength of the union = sum, then the fastest car
  const W=BOT.off[cx+'|'+ab]||BOT.off[cx]||BOT.off['*'],w=k=>W[k]??BOT.off['*'][k]??.1,g={};o.forEach(x=>{let c=botCat(x);if(c==='f1'||c==='keep')c='seat';if(c&&c!=='ret')(g[c]=g[c]||[]).push(x)});
  const ks=Object.keys(g);if(!ks.length)return botOffer(o,pr);const c=ks.length>1?wpick(Object.fromEntries(ks.map(k=>[k,k==='seat'?(g[k].some(x=>x.kind==='f1')?w('f1'):0)+(g[k].some(x=>x.kind!=='f1')?w('keep'):0):w(k)]))):ks[0];
  if(c==='seat')return botOffer(g[c],pr);const T={top:0,mid:1,bottom:2};return[...g[c]].sort((x,y)=>(T[x.tier||x.team&&x.team.tier]??1)-(T[y.tier||y.team&&y.team.tier]??1)||pr(x)-pr(y))[0]}
let res={n:0,f1:0,ch1:0,ch5:0,debut:[],seasons:0,rs:0,rr:0,ys:0,yr:0};
// CF·AIT 시뮬 스위치는 v1.10.3-d14에 챔피언 부담·상위 팀 AI +1을 빼면서 없앰
if(process.env.RPC!=null)B.career.reserve_promote_chance=+process.env.RPC;
if(process.env.TOPX)B.career.f1_top_extra=+process.env.TOPX;// TOPX=6: try another top-team seat extra
if(process.env.SKB!=null)B.driver.skip_growth.bonus=+process.env.SKB;// SKB=0: 월반 growth bonus off
if(process.env.F2AI)AI_MEAN.F2=+process.env.F2AI;// F2AI=73: try another F2 AI mean
for(let i=0;i<300;i++){smart=i%2===0;
  const st=styleStats(45,'racer');newGame({name:'T',num:7,nat:process.env.NAT||'KOR',helmet:'#fff',style:'racer',stats:st,focus:['race','quali'],sy:+process.env.START||0});
  if(process.env.ACAD){S.p.academy=process.env.ACAD;S.p.academyBad=0}// ACAD=mercedes: every career starts in that academy (route check)
  let guard=0,skOff=0,skNo=process.env.SKIP50?Math.random()<.5:false;// SKIP50=1: half the careers decline 월반 (compare took vs declined)
  while(!S.p.retired&&guard++<40){quickSeason();
    {const L=S.last&&S.last.rec;if(L&&L.sid==='F2'&&L.pos<=3&&!S.p.debutYear){const k=L.titled?'f2champ':'f2top3';(res.tg=res.tg||{})[k]=(res.tg[k]||0)+1}}
    if(process.env.LGR)S.offers.sort(()=>Math.random()-.5);// LGR=1: pick F4/FRECA leagues at random (ties in priority)
    for(const x of S.offers)if(/승격|루트/.test(x.tag||''))(res.tg=res.tg||{})[x.tag]=(res.tg[x.tag]||0)+1;
    if(S.offers.some(x=>x.tag==='월반'))skOff=1;
    const o=BOT&&BOT.off?S.offers.flatMap(x=>x.kind==='combo'?[offerOf(x),x.w,x.r]:[x]):S.offers.map(offerOf);const pr=x=>x.dual?6:({f1:0,resign:1,junior:x.tag==='인디 루트'?7:x.tag==='월반'?(skNo?8:2):x.tag==='아카데미'?2.5:x.tag==='승격'?3:5,reserve:6,alt:7,retire:9}[x.kind]);
    const best=BOT&&BOT.off?botOfferReal(o,pr):BOT||BOFF?botOffer(o,pr):[...o].sort((a,b)=>{if(a.kind==='f1'&&b.kind==='f1')return seenM(b.teamId)-seenM(a.teamId);return pr(a)-pr(b)})[0];
    if(best.kind==='retire'&&S.p.age<38&&o.length>1&&!(BOT&&BOT.off)){applyOffer(o.find(x=>x.kind!=='retire'))}else applyOffer(best);}
  res.n++;(res.pk=res.pk||[]).push(S.p.peak);(res.pot=res.pot||[]).push(S.p.potential);(res.w=res.w||[]).push(S.p.tot.wins);if(S.p.debutYear){res.f1++;res.debut.push(S.p.debutYear-S.startYear+14)}
  {const H=S.p.history;for(let j=0;j+1<H.length;j++)if(H[j].dual){res.ds=(res.ds||0)+1;if(H[j+1].role==='race'&&H[j+1].lk==='F1')res.dr=(res.dr||0)+1}}
  {const H=S.p.history;for(let j=0;j+1<H.length;j++)if(H[j].role==='reserve'&&H[j].lk==='F1'){res.rs++;if(H[j+1].role==='race'&&H[j+1].lk==='F1')res.rr++;if(H[j].age<=30){res.ys++;if(H[j+1].role==='race'&&H[j+1].lk==='F1')res.yr++}}}
  {const F=S.p.history.filter(h=>h.lk==='F2');if(F.length){res.f2c=(res.f2c||0)+1;res.f2s=(res.f2s||0)+F.length;const t=F.filter(h=>h.titled).length;res.f2t=(res.f2t||0)+t;if(t){res.f2w=(res.f2w||0)+1;if(S.p.debutYear)res.f2wd=(res.f2wd||0)+1}else if(S.p.debutYear)res.f2nd=(res.f2nd||0)+1}}
  if(S.p.debutYear){const H=S.p.history,i=H.findIndex(h=>h.sid==='F1'&&h.role==='race'),F=H.slice(0,i).filter(h=>h.lk==='F2'&&h.role==='race'),L=F[F.length-1];res.dbn=(res.dbn||0)+1;if(L&&L.titled)res.dbc=(res.dbc||0)+1;else if(L&&L.pos<=3)res.db23=(res.db23||0)+1}
  if(S.p.acFrom)(res.af=res.af||{})[S.p.acFrom]=(res.af[S.p.acFrom]||0)+1;if(S.p.debutYear){const t=S.p.history.find(h=>h.sid==='F1'&&h.role==='race');if(t)(res.dt=res.dt||{})[t.tid]=(res.dt[t.tid]||0)+1}
  if(skOff){const k=skNo?'declined':'took',g=(res.sk=res.sk||{})[k]=res.sk[k]||{n:0,f1:0,c1:0,c5:0,pk:0};g.n++;if(S.p.debutYear)g.f1++;if(S.p.tot.titles>=1)g.c1++;if(S.p.tot.titles>=5)g.c5++;g.pk+=S.p.peak}
  if(S.p.tot.titles>=1)res.ch1++;if(S.p.tot.titles>=5)res.ch5++;if(S.p.tot.titles>=10)res.ch10=(res.ch10||0)+1;if(S.p.tot.titles>=8)res.ch8=(res.ch8||0)+1;if(S.p.tot.titles>=12)res.ch12=(res.ch12||0)+1;res.tmax=Math.max(res.tmax||0,S.p.tot.titles);(res.rage=res.rage||[]).push(S.p.age);
  if(process.env.DUMP)(res.dump=res.dump||[]).push({pot:S.p.pot0??S.p.potential,t:S.p.tot.titles,h:S.p.history.map(h=>[h.age,h.sid==='F1'?(h.role==='race'?'F':'R'):h.sid==='ALT'?'A':'J',h.pos||0,h.ovrAfter,h.titled?1:0,h.wins||0])});
  {const h0=S.p.history[0];if(h0&&LGD[h0.lk]&&LGD[h0.lk].home){const k=res.hk=res.hk||{n:0,t5:0,nx:0};k.n++;if(h0.pos&&h0.pos<=5)k.t5++;const f4=S.p.history.find(h=>h.sid==='F4');if(f4&&f4.lk===LGD[h0.lk].nx)k.nx++}}
  {const G=res.lgs=res.lgs||{};new Set(S.p.history.map(h=>h.lk).filter(k=>['F4','F4UK','F4ES','F4FR','F4DE','F4JP','F4US','FRECA','EFO','SFL','NXT'].includes(k))).forEach(k=>{const g=G[k]=G[k]||{n:0,f1:0,c:0};g.n++;if(S.p.debutYear)g.f1++;if(S.p.tot.titles)g.c++})}
  {const P=S.p.pot0??S.p.potential,b=P<70?'<70':P<75?'70-74':P<80?'75-79':'80+',G=res.pb=res.pb||{};const g=G[b]=G[b]||{n:0,f1:0,ov:{}};g.n++;if(S.p.debutYear)g.f1++;
   S.p.history.forEach(h=>{(g.ov[h.age]=g.ov[h.age]||[]).push(h.ovrAfter)})}
}
if(process.env.DUMP)fs.writeFileSync(process.env.DUMP,JSON.stringify(res.dump));
const avg=a=>a.reduce((x,y)=>x+y,0)/a.length;
const q=(a,p)=>[...a].sort((x,y)=>x-y)[Math.floor(a.length*p)];console.log('peak p10/50/90',q(res.pk,.1),q(res.pk,.5),q(res.pk,.9),'pot med',q(res.pot,.5),'wins med/p90',q(res.w,.5),q(res.w,.9));console.log('reserve->race',res.rr+'/'+res.rs,'age<=30',res.yr+'/'+res.ys);console.log('dual seasons',res.ds||0,'dual->F1 race',res.dr||0);console.log('champ8+/12+ count',res.ch8||0,res.ch12||0);console.log('champ10+',(res.ch10||0)/res.n,'max titles',res.tmax,'retire age avg',avg(res.rage).toFixed(1));{const AG=[16,18,20,22,24,26,28,30,32,34,36,38,40];console.log('pot   n  debut | OVR med @'+AG.join('/'));for(const b of ['<70','70-74','75-79','80+']){const g=(res.pb||{})[b];if(!g)continue;console.log(b.padEnd(6),String(g.n).padStart(3),(g.f1/g.n*100).toFixed(0).padStart(4)+'% |',AG.map(a=>g.ov[a]&&g.ov[a].length>=5?q(g.ov[a],.5):'-').join('/'))}}
if(res.sk)console.log('skip (n debut champ1+ 5+ peak)',Object.entries(res.sk).map(([k,g])=>k+' '+g.n+' '+(g.f1/g.n*100).toFixed(0)+'% '+(g.c1/g.n*100).toFixed(0)+'% '+(g.c5/g.n*100).toFixed(0)+'% '+(g.pk/g.n).toFixed(1)).join(' · '));
if(res.tg)console.log('route/promo offers',JSON.stringify(res.tg));
if(res.dt)console.log('debut team',JSON.stringify(res.dt),'academy origin',JSON.stringify(res.af||{}));
if(res.hk)console.log('home kart n',res.hk.n,'top5',(res.hk.t5/res.hk.n*100).toFixed(0)+'%','went to home F4',(res.hk.nx/res.hk.n*100).toFixed(0)+'%');
if(res.lgs)console.log('league (n debut champ1+)',Object.entries(res.lgs).map(([k,g])=>k+' '+g.n+' '+(g.f1/g.n*100).toFixed(0)+'% '+(g.c/g.n*100).toFixed(0)+'%').join(' | '));
if(res.f2c)console.log('F2 careers',res.f2c,'champ',(res.f2w/res.f2c*100).toFixed(0)+'%','season title',(res.f2t/res.f2s*100).toFixed(1)+'%','debut champ/not',(res.f2wd/res.f2w*100).toFixed(0)+'%',((res.f2nd||0)/(res.f2c-res.f2w)*100).toFixed(0)+'%');
if(res.dbn)console.log('debut last F2: champ',(res.dbc/res.dbn*100).toFixed(0)+'%','2-3',((res.db23||0)/res.dbn*100).toFixed(0)+'%');
console.log('F1 debut',res.f1/res.n,'champ1+',res.ch1/res.n,'champ5+',res.ch5/res.n,'debut age avg',avg(res.debut).toFixed(1));
`);
