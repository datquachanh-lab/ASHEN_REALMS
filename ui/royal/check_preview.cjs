const code=require("fs").readFileSync(require("path").join(__dirname,"Preview.html"),"utf8").split('<script>')[1].split('</script>')[0];
class El {value=-32;selectedIndex=0;style={};children=[];setAttribute(){}focus(){}append(i){if(i.src&&!i.src.startsWith('data:image/png;base64,iVBOR'))throw Error('bad image');this.children.push(i)}replaceChildren(...a){this.children=a}}
const elements={level:{value:"1"},role:{value:"ranger"},race:{value:"seraphim"},pages:{children:['fx','profile','book','smith'].map(mode=>Object.assign(new El,{dataset:{mode}}))}};
global.document={getElementById:k=>elements[k]??=new El,createElement:()=>new El};
global.setInterval=f=>global.go=f;
eval(code+`
for(const r of ["ranger","warden","arcanist","vanguard"])for(const a of ["human","high_elf","umbrakin","dwarf","seraphim","beastfolk","drakari"])for(let g of [0,1]){
 el("role").value=r;el("race").value=a;el("gender").selectedIndex=g;update();
 for(let i=0;i<4;i++){el('pages').children[i].onclick();if(el('panel').children.length!==[0,4,8,27][i])throw Error('layers')}
 for(let i=0;i<7;i++){switchMode('book');el("bar").children[i].onclick();go();if(mode!=='fx'||el("dots").innerHTML.includes("NaN")||el("bar").children[i].innerHTML.includes("undefined"))throw Error("bad")}
}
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
