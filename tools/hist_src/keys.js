const el=()=>({classList:{toggle(){},add(){},remove(){}},addEventListener(){},querySelectorAll(){return[]},set innerHTML(v){},hidden:false,click(){}});
global.Image=function(){};global.document={getElementById:()=>el(),createElement:()=>({getContext:()=>null}),fonts:null,body:{appendChild(){}}};
global.window={scrollTo(){}};global.localStorage={getItem(){return null},setItem(){},removeItem(){}};
eval(require('fs').readFileSync('/home/user/karttowc.github.io/build/game.js','utf8')+`
const o={};K.drivers.forEach(d=>o[d.id]=[d.name,d.nationality,d.birth_year]);BENCH0.forEach(b=>o[b[0]]=[b[1],b[2],b[3]]);for(const k in HI.drivers)o[k]=[HI.drivers[k][0],HI.drivers[k][1],HI.drivers[k][2]];
require('fs').writeFileSync('/home/user/karttowc.github.io/tools/hist_src/keys.json',JSON.stringify(o));console.log(Object.keys(o).length)`);
