// Exercise the catalog's selectors without claiming browser or game validation.
const fs=require("fs"), assert=require("node:assert/strict");
const html=fs.readFileSync('index.html','utf8'),code=html.split('<script>')[1].split('</script>')[0];
const files=new Set();
function check(p,w,h){
    if(files.has(p))return;
    const f=fs.readFileSync(p);
    assert.equal(f.readUInt32BE(16),w);
    assert.equal(f.readUInt32BE(20),h);
    files.add(p);
}
class El {
    style={};dataset={};children=[];
    append(x){this.children.push(x)}
    replaceChildren(){this.children=[]}
    setAttribute(k,v){this[k]=v}
    getContext(){return {drawImage:(...args)=>this.last=args}}
}
const nodes={};
for(let id of ['race','gender','role','tier']){
    let x=nodes[id]=new El();
    for(const [_,i,t] of html.split('<div id="'+id+'">')[1].split('</div>')[0].matchAll(/data-i="(\d+)"[^>]*>([^<]+)<\/button>/g)){
        let b=new El();b.dataset.i=i;b.textContent=t;x.append(b)
    }
}
const document={createElement:()=>new El(),getElementById:id=>nodes[id]??=new El()};
class Image {set src(p){this.file=p;check(p,1260,1320);this.onload()}}
eval(code);
let count=0;
for(const r of nodes.race.children){
    r.onclick();
    for(const g of nodes.gender.children){
        g.onclick();
        for(const c of nodes.role.children){
            c.onclick();
            for(const t of nodes.tier.children){
                t.onclick();
                const q=nodes.strip.children[t.dataset.i];
                const race=r.textContent.toLowerCase().replace(' ','_'),gender=+g.dataset.i?'FEMALE':'MALE';
                assert.equal(nodes.strip.children.length,7);
                assert.equal(nodes.focus.last[0],q);
                assert.equal(q.last[1],180*t.dataset.i);
                assert.equal(q.last[2],330*c.dataset.i);
                assert.equal(q.last[0].file,race+'_'+gender+'.png');
                for(const [index,node] of [nodes.front,nodes.rear].entries()){
                    assert.equal(node.src,'mixed/'+race+'_'+c.textContent.toLowerCase()+'_'+gender+'_'+index+'.png');
                    check(node.src,900,330);
                }
                count++;
            }
        }
    }
}
assert.equal(count,392);assert.equal(files.size,126);
console.log(count,'selections,',files.size,'boards');
