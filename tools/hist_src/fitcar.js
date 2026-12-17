// 역사 모드 차 성능 거꾸로 맞추기 (v2.0.0-d22)
// 팀마다 '팀 점수 절반 + 에이스 점수 절반'으로 차 값을 정한다. 팀메이트가 점수를 못 낸 팀(2024 레드불 등)도 에이스 덕분에 차가 덜 깎인다.
// 입력: tools/hist_src/points.json {해:{D:[[영어 이름,영어 팀,점수]],C:[[영어 팀,점수]]}} (위키 시즌 페이지 최종 순위)
// 출력: data/history.json mach[해] = {팀id: 머신} (맨 앞 팀 92에 맞춤). 실행: node tools/hist_src/fitcar.js [해...]
const fs=require('fs'),path=require('path'),ROOT=path.join(__dirname,'../..');
const el=()=>({classList:{toggle(){},add(){},remove(){}},addEventListener(){},querySelectorAll(){return[]},set innerHTML(v){},hidden:false,click(){}});
global.Image=function(){};global.document={getElementById:()=>el(),createElement:()=>({getContext:()=>null}),fonts:null,body:{appendChild(){}}};
global.window={scrollTo(){}};global.localStorage={getItem(){return null},setItem(){},removeItem(){}};
const P=JSON.parse(fs.readFileSync(path.join(__dirname,'points.json'),'utf8'));
global.__P=P;global.__args=process.argv.slice(2).map(Number);
eval(fs.readFileSync(path.join(ROOT,'build/game.js'),'utf8')+`
// 영어 이름 → 게임 드라이버 id
const DMAP={verstappen:'d01',hadjar:'d02',leclerc:'d03',hamilton:'d04',russell:'d05',antonelli:'d06',norris:'d07',piastri:'d08',alonso:'d09',stroll:'d10',gasly:'d11',
  lawson:'d13',albon:'d15',sainz:'d16',ocon:'d17',bearman:'d18',hulkenberg:'d19',bortoleto:'d20',perez:'d21',bottas:'d22',tsunoda:'b01',doohan:'b02',zhou:'b03',
  'michaelschumacher':'h_mschumacher','mickschumacher':'h_schumacher','vandergarde':'h_vandergarde','delarosa':'h_delarosa','digrassi':'h_digrassi','diresta':'h_diresta',
  'dambrosio':'h_dambrosio','devries':'h_devries','vandoorne':'h_vandoorne'};
const norm=s=>s.normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').toLowerCase().replace(/[^a-z ]/g,'');
function did(name){const n=norm(name),w=n.split(' '),full=w.join('');if(DMAP[full])return DMAP[full];
  for(let i=w.length-1;i>=0;i--){const s=w.slice(i).join('');if(DMAP[s])return DMAP[s];if(HI.drivers['h_'+s])return'h_'+s}return null}
// 영어 팀 이름 → 게임 팀 id
const TMAP=[[/red bull/,'redbull'],[/toro rosso|alphatauri|racing bulls|^rb|visa cash app/,'racingbulls'],[/force india|racing point|aston martin/,'astonmartin'],
  [/team lotus|lotus racing|caterham/,'caterham'],[/renault|lotus|alpine/,'alpine'],[/sauber|alfa romeo|kick|stake|bmw/,'audi'],[/virgin|marussia|manor/,'marussia'],
  [/hrt|hispania/,'hrt'],[/mercedes/,'mercedes'],[/ferrari/,'ferrari'],[/mclaren/,'mclaren'],[/williams/,'williams'],[/haas/,'haas']];
const tid=s=>{const n=norm(s);for(const[r,id]of TMAP)if(r.test(n))return id;return null};
function fit(y){const R=__P[y];if(!R)return null;
  newGame({name:'T',num:7,nat:'KOR',helmet:'#fff',style:'racer',stats:styleStats(45,'racer'),focus:['race','quali'],sy:y});
  if(S.year!==y)return null;
  const T=S.teams.filter(t=>!t.gone&&S.f1.some(d=>d.team===t.id)),ids=T.map(t=>t.id);
  // 실제 몫: 팀 점수, 팀 에이스(그 팀 라인업 드라이버 중 가장 많이 딴 사람) 점수
  const cT={},tot=R.C.reduce((a,c)=>a+c[1],0)||1;R.C.forEach(([n,p])=>{const i=tid(n);if(i)cT[i]=(cT[i]||0)+p/tot});
  const dP={},dTot=tot;// 드라이버 몫도 전체 점수(컨스트럭터 합) 기준: 드라이버 목록이 빠진 해가 있어서
  R.D.forEach(([n,t,p])=>{const k=did(n);if(k)dP[k]=(dP[k]||0)+p/dTot});
  const miss=S.f1.filter(d=>dP[d.id]==null).map(d=>d.id);
  const hasAce={};ids.forEach(i=>hasAce[i]=S.f1.some(d=>d.team===i&&dP[d.id]!=null));// 그 팀 드라이버 점수를 모르면 팀 점수만
  // v2.0.0-d22: 시뮬로 거꾸로 맞추면 게임 드라이버 실력 차가 커서 상위 팀 차가 깎임(2012 자우버가 1위 등) → 실제 점수에서 바로:
  // 지표 = 팀 점수 절반 + 에이스 점수 절반(드라이버 1명 기준), 1위 팀 92, 아래로 5.8×ln(지표 비율), 72 밑으로는 안 감. 점수 거의 없는 팀(1% 밑)은 원래 서열 값, 단 맞춘 팀 밑
  const m={},m0={};T.forEach(t=>m[t.id]=m0[t.id]=t.machine);
  const v={};ids.forEach(i=>v[i]=hasAce[i]?(.5*(cT[i]||0)/2+.5*Math.max(0,...S.f1.filter(d=>d.team===i).map(d=>dP[d.id]||0))):(cT[i]||0)/2);
  const fitIds=ids.filter(i=>(cT[i]||0)>=.01),top=Math.max(...fitIds.map(i=>v[i]));
  fitIds.forEach(i=>m[i]=Math.round(Math.max(72,92+5.8*Math.log(v[i]/top))*10)/10);
  const lo=Math.min(...fitIds.map(i=>m[i]));ids.filter(i=>!fitIds.includes(i)).forEach(i=>m[i]=Math.round(Math.min(m0[i],lo-.5)*10)/10);
  const real=v,s=v,err=0;
  return{m,miss,err:Math.round(err*1000)/1000,real,sim:s}}
const H=JSON.parse(require('fs').readFileSync(require('path').join(process.cwd(),'data/history.json'),'utf8'));H.mach=H.mach||{};
const ys=__args.length?__args:Object.keys(__P).map(Number);
for(const y of ys){const r=fit(y);if(!r){console.log(y,'skip');continue}H.mach[y]=r.m;
  const ord=Object.entries(r.m).sort((a,b)=>b[1]-a[1]);
  console.log(y,'err',r.err,r.miss.length?'MISSING '+r.miss.join(','):'',ord.map(([i,v])=>i+' '+v+' ('+Math.round(r.real[i]*100)+'/'+Math.round(r.sim[i]*100)+')').join(' | '))}
require('fs').writeFileSync(require('path').join(process.cwd(),'data/history.json'),JSON.stringify(H));
`);
