const assert=require('node:assert/strict'),fs=require('node:fs'),src=fs.readFileSync('review/scale-04b/skills.html','utf8')
class E{
 constructor(value){this.value=value;this.attrs={}}
 setAttribute(k,v){this.attrs[k]=v}
 replaceChildren(...c){this.children=c}
 focus(){}
}
const dom={},document={createElement:()=>new E(),getElementById:id=>dom[id]??=new E(({role:'ranger',race:'seraphim',turn:-32})[id])}
eval(src.split('<script>')[1].split('</script>')[0]+ `
let visits=0,found=new Set(),outside=0;
for(const r of ['ranger','arcanist','vanguard','warden'])for(const f of ['human','high_elf','dwarf','seraphim','beastfolk','umbrakin','drakari']){
 el('role').value=r;el('race').value=f;update();
 assert.equal(el('slots').children.length,7);
 for(let q=1;q<=7;q++){
  el('slots').children[q-1].onclick();
  assert.equal(el('purpose').textContent,chosen[15]);assert(chosen[15].length>0);
  assert.equal(el('details').innerHTML.includes('AGI'),q===1);
  assert.equal(chosen[0],q);assert.equal(chosen[1],q===6?f:r);
  assert.equal(el('slots').children[q-1].attrs['aria-pressed'],'true');
  assert(!/undefined|NaN/.test(el('details').innerHTML));
  visits++;found.add(chosen[2]);
  for(let a=-180;a<=180;a+=10){
   el('turn').value=a;view();
   const matches=[...el('dots').innerHTML.matchAll(/translate[(]([0-9.-]+) ([0-9.-]+)[)]/g)];
   assert.equal(matches.length,q===1?6:12);
   for(let [,x,y] of matches)if(x<6||x>554||y<6||y>274)outside++;
  }
 }
}
console.log({visits,size:found.size,outside});assert.equal(outside,0);assert.equal(found.size,31)
`)