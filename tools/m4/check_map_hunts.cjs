// Run from the worktree root. Compare the generated, self-contained builder to the tested plugin.
const fs=require('node:fs'), vm=require('node:vm'), path=require('node:path'), os=require('node:os');
const {execFileSync}=require('node:child_process'), assert=require('node:assert/strict');
const jar='.runtime_sandbox/m4_hunt_guide/target/AshenRPG.jar';
assert.equal(require('node:crypto').createHash('sha256').update(fs.readFileSync(jar)).digest('hex'),
    '6c169e02701f1c59be64da4b1290d7aa9bd3e0316d9b0b8c4fc84a87ce4f2552');
const cp=[jar,path.join(os.homedir(),'.m2/repository/org/yaml/snakeyaml/2.2/snakeyaml-2.2.jar')];
const java=execFileSync('java',['--class-path',cp.join(path.delimiter),'review/m4/probe/HuntMapCheck.java'],{encoding:'utf8'});
const points=java.trim().split(/\r?\n/).map(line=>JSON.parse(line));
assert.equal(points.length,8);
const html=fs.readFileSync('review/m4/MAP_BUILDER.html','utf8');
const code=html.replaceAll('\r','').split('<script>')[1].split('</script>')[0];
assert.ok(code.includes(fs.readFileSync('tools/m4/map_hunts.js','utf8').replaceAll('\r','').trim()));
const elements={};
const document={getElementById(id){return elements[id]??={selectedIndex:0,setAttribute(){}}}};
const evaluate=vm.runInNewContext(code+'\n;(i)=>{chooseWorld(i);return [survey,data[i],exportLayout,paintPoint]}',{document},{timeout:5000});
function verify(layout,expected){
    const folder=fs.mkdtempSync(path.join(os.tmpdir(),'ashen-map-'));
    const file=path.join(folder,'valthera-layout.yml');
    try{
        fs.writeFileSync(file,layout,{flag:'wx'});
        const actual=execFileSync('java',['--class-path',cp.join(path.delimiter),'review/m4/probe/HuntMapCheck.java',file],{encoding:'utf8'});
        assert.deepEqual(actual.trim().split(/\r?\n/).map(row=>JSON.parse(row)),JSON.parse(JSON.stringify(expected)));
    }finally{
        fs.unlinkSync(file);
        fs.rmdirSync(folder);
    }
}
for(let i=0;i<8;i++){
    const [survey,f]=evaluate(i%7);
    assert.deepEqual(JSON.parse(JSON.stringify(survey.points)),points[i]);
    for(const [j,[x,z]] of points[i].entries()){
        assert.equal(survey.describe(x,z),(j+1)+' · '+f.zones[j].name);
        assert.ok(elements.info.innerHTML.includes('X '+x+' · Z '+z));
    }
    assert.ok(survey.describe(f.arena[0],f.arena[2]).startsWith('G · '));
    for(const [id,[x,,z]] of Object.entries(f.lairs))assert.ok(survey.describe(x,z).endsWith(f.species[id].name));
    if(!i){
        const [x,z]=points[0][4];
        elements.site.selectedIndex=f.npc.length+Object.keys(f.lairs).length;
        elements.site.onchange();
        elements.ex.value=String(x);
        elements.ez.value=String(z);
        elements.apply.onclick();
        assert.ok(elements.status.textContent.startsWith('Đã đặt'),elements.status.textContent);
        assert.ok(elements.info.innerHTML.includes('X '+points[7][4][0]+' · Z '+points[7][4][1]));
        const layout=evaluate(0)[2]();
        assert.ok(layout.startsWith('guardian: '+JSON.stringify([x,74,z])+'\n'));
        verify(layout,[points[7],[x,74,z],[-10,10]]);
    }
}
assert.notDeepEqual(points[0][4],points[7][4]);
const [,floor,save,paint]=evaluate(0);
elements.useFields.onclick();
assert.ok(floor.hunt_boxes,elements.fieldStatus.textContent);
const applied=save();
verify(applied,[evaluate(0)[0].points,floor.arena,floor.first_hunt]);
function rectangle(a,b,c,d){
    elements.paint0.onclick();
    paint(c,d);paint(a,b);
    elements.useFields.onclick();
}
for(const [coords,reason] of [
    [[-1001,-180,-880,59],'tọa độ nguyên'],
    [[-100,-180,-6,59],'96 × 96'],
    [[-101,-180,39,59],'chồng lên'],
    [[70,90,165,185],'vòng sinh quái'],
]){
    rectangle(...coords);
    assert.ok(elements.fieldStatus.textContent.includes(reason),elements.fieldStatus.textContent);
    assert.equal(save(),applied);
    elements.save.onclick();
    assert.match(elements.status.textContent,/bản nháp/);
}
rectangle(360,-170,455,-75);
assert.match(elements.fieldStatus.textContent,/Đã áp dụng/);
assert.equal(floor.first_hunt[0]>=360,true);
const custom=evaluate(0)[0].points;
verify(save(),[custom,floor.arena,floor.first_hunt]);
assert.equal(evaluate(0)[0].describe(-10,10),'Ngoài bãi săn');
elements.ex.value=405;elements.ez.value=-122;
elements.apply.onclick();
assert.match(elements.status.textContent,/vòng sinh quái/);
assert.deepEqual(Array.from(floor.arena),[...points[0][4].slice(0,1),74,points[0][4][1]]);
elements.resetFields.onclick();
assert.ok(!save().includes('hunts:')&&!save().includes('first_hunt:'));
assert.deepEqual(JSON.parse(JSON.stringify(evaluate(0)[0].points)),points[7]);
console.log(JSON.stringify({floors:7,checked:60,default:points.slice(0,7),relocated:points[7],custom,
    offlineValthera:{layouts:3,zones:6,directions:8,distance:28,rollsPerDirection:250,distinctPerLayout:18},
    invalidRejected:['bounds','width','overlap','blocked ring','arena over new field']},null,1));
