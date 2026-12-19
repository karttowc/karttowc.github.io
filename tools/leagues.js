// 리그 도감: src/template.html의 리그 정의(LGD·JRCAL·ALT_TEAMS·ALTCAL·F1TR)와 data/*.json에서
// leagues/index.html과 leagues/img/*.png를 만든다. 리그를 바꾸면 다시 돌린다: node tools/leagues.js
const fs = require('fs'), path = require('path');
const ROOT = path.join(__dirname, '..');
const tpl = fs.readFileSync(path.join(ROOT, 'src/template.html'), 'utf8');
const rd = f => JSON.parse(fs.readFileSync(path.join(ROOT, f), 'utf8'));
const skin = rd('data/skin_f1_2026.json'), slogo = rd('data/series_logos.json');

// "const NAME=" 뒤의 {…}/[…] 한 덩어리를 잘라서 값으로 읽음
function grab(name) {
  const i = tpl.indexOf('const ' + name + '=');
  if (i < 0) throw new Error('no ' + name);
  let j = tpl.indexOf('=', i) + 1, d = 0, q = null;
  const s = j;
  for (; j < tpl.length; j++) {
    const c = tpl[j];
    if (q) { if (c === '\\') j++; else if (c === q) q = null; continue; }
    if (c === '/' && tpl[j + 1] === '/') j = tpl.indexOf('\n', j);
    else if (c === "'" || c === '"' || c === '`') q = c;
    else if (c === '{' || c === '[') d++;
    else if (c === '}' || c === ']') { d--; if (!d) break; }
  }
  return Function('return ' + tpl.slice(s, j + 1))();
}
const LGD = grab('LGD'), LG_OF = grab('LG_OF'), JRCAL = grab('JRCAL'), ALT_TEAMS = grab('ALT_TEAMS'), ALTCAL = grab('ALTCAL'), F1TR = grab('F1TR');
const SER = Object.fromEntries(skin.series.map(s => [s.id, s])), ALT = Object.fromEntries(skin.alt_series.map(s => [s.id, s]));
const F1T = Object.fromEntries(skin.teams.map(t => [t.id, t]));

// 그림 파일
const IMG = path.join(ROOT, 'leagues/img');
fs.mkdirSync(IMG, { recursive: true });
const png = (f, uri) => fs.writeFileSync(path.join(IMG, f), Buffer.from(uri.split(',')[1], 'base64'));
for (const k in slogo) if (!k.endsWith('_O')) png(k + '.png', slogo[k]);  // *_O = history-mode era logos, game only
for (const t of skin.teams) if (t.logo) png('t_' + t.id + '.png', t.logo);

// 공략 글(guides)과 같은 사실만. 숨긴 숫자(확률·관심도 기준)는 안 씀
const AGE = { KART: '14~19살', F4: '15~17살', FRECA: '16~19살', F3: '17~21살', F2: '18~24살', F1: '18살부터' };
const NEXT = { KART: 'F4 리그 중 한 곳', F4: 'FRECA 단계 리그 중 한 곳', FRECA: 'FIA F3', F3: 'FIA F2', F2: 'F1 (리저브·다른 무대로 가는 길도 있어요)' };
const MAIN = {
  KART: '모두가 여기서 시작해요. 나라별 카트 대회가 없는 나라 드라이버의 첫 시즌, 그리고 두 번째 시즌부터 뛰는 무대예요. 19살까지 남을 수 있지만 16살부터 성장이 느려져요.',
  F3: 'F1 아래 두 번째 계단. 우승하면 슈퍼 라이선스 30점, 상위권 두 시즌이면 충분해요. F1 팀 육성 계약이면 매 시즌 금요일 연습(FP1)에 나가요.',
  F2: 'F1 바로 아래 무대. 3위 안이면 슈퍼 라이선스 40점으로 한 번에 채워요. 최대 3시즌까지, 챔피언은 다음 시즌 F2에 못 나와요. 상위권 밖이면 인디 NXT로 갈아타자는 제안이 오기도 해요.',
  F1: '모두의 꿈의 무대. 11팀 22명. 레이스 시트엔 슈퍼 라이선스 40점(최근 3년)이 필요해요. 머신 판도는 3~4년마다 오는 대규정 때 크게 바뀌어요. 리저브는 금요일 연습으로 매년 슈퍼 라이선스 10점을 받아요.',
};
const ALTD = {
  WEC: ['차 한 대에 드라이버 3명이 함께 달리고 챔피언도 크루가 함께 차지해요. 르망 24시가 시즌 안에 있어요. F1 리저브와 겸직할 수 있어요.', '50살까지'],
  INDY: ['인디 500이 시즌 안에 있어요. 폴, 1위로 달린 랩에 보너스 점수가 있어요.', ''],
  FE: ['폴과 패스티스트 랩에 보너스 점수가 있어요.', ''],
  SF: ['일본 최고 무대. 퀄리파잉 1~3위도 점수를 받아요.', ''],
  GT3: ['퀄리파잉 1~3위도 점수를 받아요.', '50살까지'],
};
const ALTWAY = '다른 무대는 F2를 마쳤는데 F1 시트가 없을 때, 또는 F1에서 다른 리그로 전향할 때 와요. 여기서 챔피언이나 3위 안이면 F1 문이 다시 열려요(30대 초반까지).';
const TIER = { top: '상위권', mid: '중위권', bottom: '하위권' };

// 서킷 목록(같은 이름 겹치면 한 번만)
const uniq = a => [...new Set(a)];
function circuits(id) {
  if (id === 'F1') return F1TR.map(x => x[0] + ' GP');
  if (ALTCAL[id]) return uniq(ALTCAL[id].map(x => x[0]));
  const c = (LGD[id] && LGD[id].cal) || JRCAL[id];
  return c ? uniq(c.t) : [];
}

const L = [];
function add(o) { L.push(o); }
// 카트·F4·FRECA 단계: LGD
for (const step of ['KART', 'F4', 'FRECA']) {
  for (const id of LG_OF[step]) {
    const g = LGD[id] || {}, s = SER[step];
    const teams = g.t ? g.t.map(([n, tr]) => ({ n, tr })) : (skin.junior_teams[step] || []).map(t => ({ n: t.name, tr: t.tier }));
    const d = id === 'KART' ? MAIN.KART : g.home ? '그 나라 드라이버의 첫 카트 시즌이 여기서 열려요. 유럽 대회와 같은 실력의 상대, 이름과 서킷만 달라요.' + (g.nxp ? ` ${g.nxp}위 안이면 ${LGD[g.nx].n} 제안이 꼭 와요.` : '') : null;
    let nx = NEXT[step];
    if (g.nx && !g.home) nx += ` · ${LGD[g.nx].n} 제안이 꼭 와요`;
    if (g.sf) nx += ' · 3위 안이면 일본 슈퍼포뮬러 제안';
    if (g.ind) nx += ' · 3위 안이면 인디카 제안';
    add({ id, step, name: g.n || s.name, short: id === 'KART' ? '유럽 무대 · 기본 카트 대회' : (g.d || ''), desc: d,
      age: g.age ? `${g.age[0]}~${g.age[1]}살` : AGE[step], races: g.races || s.races, field: g.field || s.field,
      f1: g.f1 || [], teams: id === 'FRECA' ? teams : g.home ? [] : teams, cir: circuits(g.home || g.cal ? id : step), next: nx, logo: slogo[id] ? id : null, home: !!g.home });
  }
}
for (const id of ['F3', 'F2', 'F1']) {
  const s = SER[id];
  add({ id, step: id, name: s.name, short: { F3: 'F1 아래 두 번째 계단', F2: 'F1 바로 아래, 슈퍼 라이선스의 지름길', F1: '모두의 꿈의 무대' }[id], desc: MAIN[id],
    age: AGE[id], races: s.races, field: s.field, f1: [], teams: id === 'F1' ? skin.teams.map(t => ({ n: t.name, lo: t.id })) : skin.junior_teams[id].map(t => ({ n: t.name, tr: t.tier })),
    cir: circuits(id), next: NEXT[id] || '', logo: id });
}
for (const s of skin.alt_series) {
  const T = ALT_TEAMS[s.id] || [];
  add({ id: s.id, step: 'ALT', name: s.name, short: ALTD[s.id][0].split('.')[0], desc: ALTD[s.id][0] + ' ' + ALTWAY, age: ALTD[s.id][1],
    races: s.races, field: s.field, f1: uniq(T.filter(t => t.f1).map(t => t.f1)), teams: T.map(t => ({ n: t.n, tr: t.tier, f1: t.f1 })),
    cir: circuits(s.id), next: '', logo: slogo[s.id] ? s.id : null });
}

const GROUPS = [
  ['KART', '카트', '첫 계단. 유럽 대회가 기본이고, 나라별 대회는 그 나라 드라이버의 첫 시즌에만 열려요.'],
  ['F4', 'F4', '일곱 리그 중 하나를 골라요. 리그마다 상대와 지켜보는 F1 팀이 달라요.'],
  ['FRECA', 'FRECA 단계', 'F3로 가는 네 갈래 길. 일본·미국 사다리도 여기서 갈라져요.'],
  ['F3', 'F3·F2', 'F1 바로 아래 두 계단.'],
  ['F1', 'F1', ''],
  ['ALT', '다른 무대', 'F1 말고도 챔피언을 노릴 수 있는 곳.'],
];
const grp = g => g === 'F2' ? 'F3' : g;

const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
// 카드 배지: 로고 그림이 없으면 나라·리그 글자
const badge = l => { const g = l.logo || (slogo[l.step] ? l.step : null); return g ? `<img src="img/${g}.png" alt="">` : ''; };

// 카트·F4는 로고 아래 나라 이름만, 나머지는 리그 이름 한 줄씩(로고는 창에서만)
const CTY = { KART: '유럽', KKOR: '한국', KJPN: '일본', KGBR: '영국', KITA: '이탈리아', KGER: '독일', KFRA: '프랑스', KESP: '스페인', KNED: '네덜란드', KBRA: '브라질', KUSA: '미국',
  F4: '이탈리아', F4UK: '영국', F4ES: '스페인', F4FR: '프랑스', F4DE: '독일', F4JP: '일본', F4US: '미국' };
const cards = GROUPS.map(([g, title, sub]) => {
  const ls = L.filter(l => grp(l.step) === g), byCty = g === 'KART' || g === 'F4';
  const body = byCty
    ? `<img class="slogo" src="img/${g}.png" alt="${esc(title)}"><div class="cty">${ls.map(l => `<button type="button" class="card" data-id="${l.id}">${esc(CTY[l.id])}</button>`).join('')}</div>`
    : `<div class="rows">${ls.map(l => `<button type="button" class="card" data-id="${l.id}"><span class="rl">${l.logo ? `<img src="img/${l.logo}.png" alt="">` : ''}</span><b>${esc(l.name)}</b><i>›</i></button>`).join('')}</div>`;
  return `<section class="lg" id="g-${g}"><h2>${title}</h2>${sub ? `<p class="sub">${sub}</p>` : ''}${body}</section>`;
}).join('\n');

// 창에 들어갈 내용(JSON으로 넣고 브라우저에서 그림)
const DATA = Object.fromEntries(L.map(l => [l.id, {
  n: l.name, b: badge(l), d: l.desc || l.short, a: l.age, r: l.races, fd: l.field, nx: l.next,
  f1: l.f1.map(id => [F1T[id].name, id]), t: l.teams.map(t => [t.n, t.tr ? TIER[t.tr] : '', t.f1 && F1T[t.f1] ? F1T[t.f1].name : '', t.lo || '']), c: l.cir,
  st: GROUPS.find(x => x[0] === grp(l.step))[1],
}]));

const html = `<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>리그 도감 - 카트부터 월챔까지</title>
<meta name="description" content="카트부터 월챔까지에 나오는 리그 ${L.length}개를 한곳에. 나라별 카트 대회, 이탈리아·영국·스페인·프랑스·독일·일본·미국 F4, 포뮬러 리저널 유럽·유로포뮬러 오픈·슈퍼포뮬러 라이츠·인디 NXT, F3·F2·F1, WEC·인디카·포뮬러E·슈퍼포뮬러·DTM의 나이, 레이스 수, 팀, 서킷, 지켜보는 F1 팀.">
<link rel="canonical" href="https://karttowc.github.io/leagues/">
<meta name="theme-color" content="#0E0F12">
<meta property="og:type" content="website">
<meta property="og:site_name" content="카트부터 월챔까지">
<meta property="og:title" content="리그 도감 - 카트부터 월챔까지">
<meta property="og:description" content="카트부터 F1, 다른 무대까지 리그 ${L.length}개 모음.">
<meta property="og:url" content="https://karttowc.github.io/leagues/">
<meta property="og:image" content="https://karttowc.github.io/og.png">
<meta property="og:locale" content="ko_KR">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="../favicon.ico">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;700&family=IBM+Plex+Sans+KR:wght@400;500;700&display=swap">
<link rel="stylesheet" href="../guides/guides.css">
<style>
section.lg{gap:12px}
.sub{color:#C3C7CF;font-size:15px}
.slogo{height:44px;width:auto;align-self:flex-start}
.cty{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}
.cty .card{all:unset;box-sizing:border-box;cursor:pointer;background:var(--surface-2);border-radius:12px;padding:13px 6px;text-align:center;font-size:16px;font-weight:700}
.rows{display:flex;flex-direction:column;gap:8px}
.rows .card{all:unset;box-sizing:border-box;cursor:pointer;background:var(--surface-2);border-radius:12px;padding:14px 16px;font-size:16px;font-weight:700;display:flex;align-items:center;gap:14px}
.rows .card .rl{flex:none;width:64px;height:28px;display:flex;align-items:center;justify-content:center}
.rows .card .rl img{max-width:64px;max-height:28px;object-fit:contain}
.rows .card b{flex:1;color:var(--fg)}
.rows .card i{font-style:normal;color:var(--muted);font-size:20px;font-weight:400}
.card:hover{background:#2E323A}.card:focus-visible{outline:2px solid #fff;outline-offset:2px}
.dlg .lo{display:flex;align-items:center;min-height:0}
.dlg .lo img{max-height:44px;max-width:140px;object-fit:contain;margin-bottom:6px}
dialog.dlg{background:var(--surface);color:var(--fg);border:0;border-radius:20px;padding:0;width:min(560px,calc(100% - 24px));max-height:calc(100% - 32px)}
dialog.dlg::backdrop{background:rgba(0,0,0,.65)}
.dlg .in{padding:20px;display:flex;flex-direction:column;gap:12px}
.dlg .hd{display:flex;align-items:flex-start;justify-content:space-between;gap:10px}
.dlg .st{font-size:14px;color:var(--accent);font-weight:700}
.dlg h3{font-size:21px;margin:2px 0 0;line-height:1.35}
.dlg .x{all:unset;cursor:pointer;font-size:22px;line-height:1;padding:6px 10px;border-radius:10px;background:var(--surface-2)}
.dlg .x:focus-visible{outline:2px solid #fff}
.facts{display:grid;grid-template-columns:repeat(3,1fr);gap:6px}
.facts div{background:var(--surface-2);border-radius:12px;padding:8px 10px}
.facts small{display:block;color:#B9BEC8;font-size:13px}
.facts b{font-size:16px}
.dlg p{font-size:16px;line-height:1.7}
.dlg h4{font-size:15px;color:#C3C7CF;margin:6px 0 -2px;font-weight:700}
.chips{display:flex;flex-wrap:wrap;gap:8px}
.chips span{background:var(--surface-2);border-radius:10px;padding:7px 11px;font-size:15px;display:inline-flex;align-items:center;gap:6px}
.chips img{height:20px;width:20px;object-fit:contain}
.chips em{font-style:normal;color:#B9BEC8;font-size:13px}
</style>
<script data-goatcounter="https://lchanwoo05.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>
</head>
<body>
<a class="skip" href="#main">본문으로 건너뛰기</a>
<main id="main">
<nav class="top"><a class="home" href="../" aria-label="카트부터 월챔까지 홈으로"><img src="../guides/logo-wide.png" alt="카트부터 월챔까지" width="152" height="23"></a><a class="back" href="../guides/">공략 모음</a></nav>
<header>
  <div class="eyebrow">KART TO WC · LEAGUES</div>
  <h1>리그 도감</h1>
  <p class="lead">게임에 나오는 리그 ${L.length}개를 모았어요. 리그를 누르면 나이, 레이스 수, 팀, 서킷, 지켜보는 F1 팀을 볼 수 있어요.</p>
</header>
${cards}
<section>
  <h2>더 알아보기</h2>
  <div class="next">
    <a href="../guides/junior-ladder.html">주니어 사다리: 리그 고르기·슈퍼 라이선스 →</a>
    <a href="../guides/other-stages.html">다른 무대: WEC·인디카·트리플 크라운 →</a>
    <a href="../">지금 바로 플레이하기 →</a>
  </div>
</section>
<footer>
  카트부터 월챔까지 · 비수익 F1 팬 게임<br>
  공식 F1 게임이 아니며 Formula 1, FIA, 각 팀과 관계가 없습니다.<br>
  팀·리그·선수 이름과 로고는 각 권리자에게 있습니다. 팀·서킷은 게임용으로 정리한 것으로 실제와 다를 수 있습니다.<br>
  <a href="../">게임 하러 가기</a> · <a href="../guides/">공략 모음</a> · <a href="../privacy.html">개인정보 처리방침</a>
</footer>
</main>
<dialog class="dlg" id="dlg" aria-labelledby="dlgT"><div class="in" id="dlgIn"></div></dialog>
<script>
const D=${JSON.stringify(DATA)};
const e=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const dlg=document.getElementById('dlg'),box=document.getElementById('dlgIn');
function open(id){const l=D[id];if(!l)return;
  const f=[['나이',l.a],['레이스',l.r+'번'],['출전',l.fd+(id==='WEC'?'대':'명')]].filter(x=>x[1]);
  box.innerHTML='<div class="hd"><div><div class="lo">'+l.b+'</div><div class="st">'+e(l.st)+'</div><h3 id="dlgT">'+e(l.n)+'</h3></div><button class="x" type="button" aria-label="닫기">✕</button></div>'
   +'<p>'+e(l.d)+'</p><div class="facts">'+f.map(x=>'<div><small>'+x[0]+'</small><b>'+e(x[1])+'</b></div>').join('')+'</div>'
   +(l.nx?'<h4>다음 단계</h4><p>'+e(l.nx)+'</p>':'')
   +(l.f1.length?'<h4>지켜보는 F1 팀</h4><div class="chips">'+l.f1.map(t=>'<span><img src="img/t_'+t[1]+'.png" alt="">'+e(t[0])+'</span>').join('')+'</div>':'')
   +(l.t.length?'<h4>'+(id==='F1'?'팀':'팀 (차 수준)')+'</h4><div class="chips">'+l.t.map(t=>'<span>'+(t[3]?'<img src="img/t_'+t[3]+'.png" alt="">':'')+e(t[0])+(t[1]?' <em>'+t[1]+'</em>':'')+(t[2]?' <em>· '+e(t[2])+' 연결</em>':'')+'</span>').join('')+'</div>':'')
   +(l.c.length?'<h4>서킷</h4><div class="chips">'+l.c.map(c=>'<span>'+e(c)+'</span>').join('')+'</div>':'');
  box.querySelector('.x').onclick=()=>dlg.close();
  dlg.showModal();history.replaceState(null,'','#'+id)}
document.querySelectorAll('.card').forEach(b=>b.onclick=()=>open(b.dataset.id));
dlg.addEventListener('click',ev=>{if(ev.target===dlg)dlg.close()});
dlg.addEventListener('close',()=>history.replaceState(null,'',location.pathname));
if(location.hash&&D[location.hash.slice(1)])open(location.hash.slice(1));
</script>
</body>
</html>
`;
fs.writeFileSync(path.join(ROOT, 'leagues/index.html'), html);
console.log('leagues ok', L.length, 'leagues');
