const code=require("fs").readFileSync(require("path").join(__dirname,"Preview.html"),"utf8").split('<script>')[1].split('</script>')[0];
class El {value=-32;selectedIndex=0;style={};children=[];setAttribute(){}focus(){}append(i){if(i.src&&!i.src.startsWith('data:image/png;base64,iVBOR'))throw Error('bad image');this.children.push(i)}replaceChildren(...a){this.children=a}}
const elements={scene:{value:"0"},speed:{value:"2"},level:{value:"1"},role:{value:"ranger"},race:{value:"seraphim"},pages:{children:['fx','profile','book','smith'].map(mode=>Object.assign(new El,{dataset:{mode}}))}};
global.document={getElementById:k=>elements[k]??=new El,createElement:()=>new El};
global.setInterval=f=>global.go=f;
eval(code+`
for(const r of ["ranger","warden","arcanist","vanguard"])for(const a of ["human","high_elf","umbrakin","dwarf","seraphim","beastfolk","drakari"])for(let g of [0,1]){
 el("role").value=r;el("race").value=a;el("gender").selectedIndex=g;update();
 for(let i=0;i<4;i++){el('pages').children[i].onclick();if(el('panel').children.length!==[0,4,8,27][i])throw Error('layers')}
 for(let i=0;i<7;i++){switchMode('book');el("bar").children[i].onclick();go();if(mode!=='fx'||el("dots").innerHTML.includes("NaN")||el("bar").children[i].innerHTML.includes("undefined"))throw Error("bad")}
}
const seen=new Set();
let clocks=0,events=0,bursts=0;
for(const d of data){
 el('role').value=d[0]===6?'vanguard':d[1];
 el('race').value=d[0]===6?d[1]:'human';
 slot=d[0];update();
 if(chosen[2]!==d[2])throw Error('binding');
 seen.add(d[2]);
 for(const scene of ['0','1']){
  el('scene').value=scene;el('scene').onchange();
  const first=trace.hits[0];
  if(scene==='1'&&trace.hits.length)throw Error('empty scene');
  if(trace.glints.length!==(first===undefined?0:1)||trace.glints[0]!==first)throw Error('cue');
  for(let i=0;i<=endTick;i++){
   el('cursor').value=i;el('cursor').oninput();go();
   const visual=el('contact').innerHTML;
   if(tick!==i||playing||visual.includes('NaN')||visual.includes('undefined'))throw Error('seek');
   const rays=visual.split('rotate(').length-1;
   if(rays!==(i>=first&&i<first+5?5:0)||(scene==='1'&&visual))throw Error('ray count');
   clocks++;
  }
  for(const button of el('events').children){
   button.onclick();if(tick!==button.at||playing)throw Error('marker');
  }
  events+=trace.hits.length;bursts+=trace.glints.length;
  seek(endTick);el('play').onclick();go();go();if(tick!==0)throw Error('loop');
 }
}
if(seen.size!==31||contacts.meteor_fall[0].hits[0]!==34||contacts.rapid_volley[0].hits.join()!=='6,6,6,6,6')throw Error('timing');
console.log(seen.size+' skills, '+clocks+' frames, '+events+' damage events and '+bursts+' glints checked');
let prices=0;
for(const key of Object.keys(samples)){
 const [race,role,level]=key.split('/');
 el('race').value=race;el('role').value=role;el('level').value=level;
 for(let n=1;n<=7;n++){
  slot=n;update();
  const entry=samples[key][n-1];
  if(entry[0]!==chosen[2] || !el('price').textContent.startsWith(entry[1]) ||
    (n===1 && (!entry[2] || !el('price').textContent.includes(entry[2]))))throw Error('quote');
  prices++;
 }
}
if(prices!==588)throw Error('sample count');
console.log(prices+' journal prices checked');
switchMode('smith');
const click=title=>el('panel').children.find(e=>e.title===title).onclick();
let checks=0;
for(const role of ["vanguard","arcanist","ranger","warden"]){
 el('role').value=role;update();
 for(const [i,name] of smithLabels.entries()){
  click(name);
  if(i===0||i===5)for(const item of forge.gear){click(item.title);if(!smithInfo()[0].startsWith(item.title))throw Error('name');checks++}
  if(i===1||i===4)for(const rule of forge.up){click(rule.from+' → '+rule.to);if(!smithInfo()[0].includes(rule.to))throw Error('rule');checks++}
  if(i===3)for(const run of forge.runes){click(run['display-name']);if(!smithInfo()[0].includes(run['display-name']))throw Error('rune');checks++}
  if(i===2)for(let amount of [0,10,100]){el('smithSlider').value=amount;el('smithSlider').oninput();if(smithInfo()[3]!==((amount===0?0:10+2*amount)+' vàng'))throw Error('repair');checks++}
 }
}
console.log("224 pages, 392 slots and "+checks+" smith checks OK")`)
