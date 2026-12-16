// Offline numerical and navigation tests for this local design sheet. No server or browser required.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const page=fs.readFileSync(__dirname+'/index.html','utf8');
const controls={};
function box(){return {value:'0',children:[],add(x){this.children.push(x)},append(x){this.add(x)},setAttribute(k,v){this[k]=v}}}
for(const id of page.matchAll(/id="([a-z]+)"/g))controls[id[1]]=box();
Object.assign(controls.delta,{value:'1'});
const ctx={document:{getElementById:id=>controls[id],createElement:box},Option:function(name,value){return {name,value}}};
vm.runInNewContext(page.split('<script>')[1].split('</script>')[0]+';this.data=D;this.raw=raw;',ctx);
assert.equal(controls.nav.children.length,7);
assert.equal(controls.recipe.children.length,18);
assert.equal(Object.keys(ctx.data.resources).length,21);
let routes=0;
for(let i=0;i<7;i++){
 controls.nav.children[i].onclick();
 const e=ctx.economy(i);
 assert.equal(e.t,Math.min(i+1,6));
 const attempts=Array.from({length:e.cap},(_,n)=>(1-e.p)**n).reduce((a,b)=>a+b,0);
 assert.ok(Math.abs(attempts-e.tries)<1e-10);
 for(let j=0;j<18;j++){
    controls.recipe.value=String(j);controls.recipe.onchange();
    const [label,,a,,b,g,min]=ctx.data.recipes[j];
    const [x,y]=ctx.raw(a,b);
    assert.equal(3*x-y,8*a);assert.equal(3*y-x,8*b);
    assert.ok(controls.forge.innerHTML.includes(label));
    assert.equal(controls.forge.innerHTML.includes('Mẫu chưa mở'),min>i+1);
    assert.doesNotMatch(controls.forge.innerHTML+controls.hunt.innerHTML,/NaN|undefined/);
    const [, , , , X, , Y]=ctx.data.floors[i];
    for(const [sa,sb] of [[a,b],[a+1,0],[0,b],[0,0]]){
       controls.stocka.value=sa;controls.stockb.value=sb;controls.stocka.oninput();
       const needA=Math.max(0,a-sa),needB=Math.max(0,b-sb);
       assert.ok(controls.forge.innerHTML.includes((3*needA+needB)+' '+X+' + '+(needA+3*needB)+' '+Y));
    }
    routes++;
 }
 for(let m of [0,.05,.25,.7,1,1.1]){
    controls.delta.value=m;controls.delta.oninput();
    const y=ctx.yieldOf(e,m,50,5,1);
    assert.ok(y.zero>=0&&y.zero<=1);
    assert.equal(y.zero===0,m>=1);
    assert.equal(y.count===0,m===0);
    assert.equal(ctx.yieldOf(e,m,0,0,0).zero,1);
 }
 console.log(ctx.data.floors[i][0],e.t,e.tries.toFixed(2),e.avg.toFixed(2),(e.avg/e.normal).toFixed(1));
}
controls.stocka.value=4;controls.stockb.value=2;
controls.nav.children[0].onclick();
assert.equal(+controls.stocka.value+ +controls.stockb.value,0);
const first=ctx.economy(0);
assert.equal(ctx.yieldOf(first,1,50,5,1).count,10.25);
assert.ok(Math.abs(ctx.yieldOf(first,1,10,0,0).zero-.88**10)<1e-10);
assert.equal(ctx.economy(6).t,6);
assert.equal(routes,126);
console.log(routes,'floor x recipe pairs. Render in browser not tested.');
