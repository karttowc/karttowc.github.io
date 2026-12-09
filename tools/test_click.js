// Click smoke test (Playwright, phone size): presses the main buttons in index.html and fails on any page error.
// test_render.js only draws screens; a broken click handler (v1.10.3-d18: nothing could be pressed) needs real clicks.
// Usage: node tools/test_click.js   → last line "click ok" when it passes (INDEX=path to test another build)
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const R=path.join(__dirname,'..'),URL='file://'+(process.env.INDEX||path.join(R,'index.html')),FX=f=>fs.readFileSync(path.join(R,'tools/fixtures',f),'utf8');
(async()=>{const b=await chromium.launch(),errs=[];let n=0;
  const page=async save=>{const pg=await b.newPage({viewport:{width:390,height:844}});pg.on('pageerror',e=>errs.push(String(e)));
    await pg.route(/goatcounter|gc\.zgo\.at/,r=>r.abort());await pg.goto(URL);
    await pg.evaluate(s=>{localStorage.clear();localStorage.setItem('k2wc-log-off','1');if(s)localStorage.setItem('k2wc-save-v1',s)},save);await pg.reload();await pg.waitForTimeout(400);return pg};
  // click the first visible match; missing is only an error when need is set
  const click=async(pg,sel,need=true)=>{let ok=false;
    try{const l=pg.locator(sel).locator('visible=true').first();if(await l.count()){await l.click({timeout:3000});ok=true}}catch(e){errs.push('click failed: '+sel+' '+String(e).split('\n')[0])}
    if(!ok&&need)errs.push('missing: '+sel);if(ok){n++;await pg.waitForTimeout(150)}return ok};
  const close=async pg=>{if(!await click(pg,'#closeSheet',false))await pg.keyboard.press('Escape')};

  // 1) no save: new career opens the creation screen
  {const pg=await page(null);const before=await pg.content();await click(pg,'button:has-text("새 커리어")');
    if(await pg.content()===before)errs.push('새 커리어 did nothing');await pg.close()}

  // 2) junior and F1 saves: every tab, paddock pills and leagues, team info from the feed, info sheets
  for(const f of ['save_junior.json','save_f1.json']){const pg=await page(FX(f));
    await click(pg,'#tCont');await pg.waitForTimeout(300);await click(pg,'.lights');await pg.waitForTimeout(300);// 이어하기 plays the start lights first: tap to skip
    for(const t of ['paddock','react','home','driver','records'])await click(pg,`[data-tab="${t}"]`);
    await click(pg,'[data-tab="paddock"]');
    for(const k of ['con','mac','drv'])await click(pg,`[data-padtab="${k}"]`,false);
    await click(pg,'[data-nmore]',false);
    if(await click(pg,'.fl[data-tbrief]',false))await close(pg);
    for(const lg of await pg.$$eval('[data-padlg]',bs=>bs.map(b=>b.dataset.padlg)))await click(pg,`[data-padlg="${lg}"]`);
    // info sheets on home and driver: open each, then close
    for(const t of ['home','driver']){await click(pg,`[data-tab="${t}"]`);
      const sh=await pg.$$eval('.ibtn[data-sheet], .infobtn[data-sheet]',bs=>[...new Set(bs.filter(b=>b.offsetParent).map(b=>b.dataset.sheet))]);
      for(const s of sh.slice(0,12)){await click(pg,`[data-sheet="${s}"]`,false);await close(pg)}}
    await click(pg,'#menuBtn',false);await close(pg);
    await pg.close()}
  await b.close();
  if(errs.length){console.log('FAIL',n,'clicks\n'+errs.slice(0,10).join('\n'));process.exit(1)}
  console.log('click ok',n,'clicks')})();
