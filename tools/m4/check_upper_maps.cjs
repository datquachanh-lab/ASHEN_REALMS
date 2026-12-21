// Exercise exactly the editor embedded in the delivered page, without a browser or the network.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),path=require('node:path');
const html=fs.readFileSync('review/m4/MAP_BUILDER.html','utf8').replaceAll('\r','');
const script=html.split('<script>')[1].split('</script>')[0];
for(const src of ['map_editor','map_hunts'])
    assert.ok(script.includes(fs.readFileSync('tools/m4/'+src+'.js','utf8').replaceAll('\r','').trim()));
const elements={},document={getElementById(id){return elements[id]??={selectedIndex:0,setAttribute(){}}}};
const ui=vm.runInNewContext(script+'\n;({chooseWorld,paintPoint,filename,exportLayout,map:()=>survey,data})',{document},{timeout:5000});
const baseline=ui.exportLayout();
const results=[];
for(let i=1;i<7;i++){
    ui.chooseWorld(i);
    assert.equal(ui.exportLayout(),'');
    assert.equal(elements.sites.hidden,true);
    const f=ui.data[i], left=155+20*i;
    elements.paint0.onclick();
    ui.paintPoint(440,-145);
    ui.paintPoint(left,-450);
    elements.useFields.onclick();
    assert.ok(f.hunt_boxes,elements.fieldStatus.textContent);
    assert.equal(ui.filename(),f.folder+'-hunts.yml');
    const layout=ui.exportLayout();
    assert.ok(layout.startsWith('world: '+f.folder+'\nhunts:\n  - ['+left+','));
    assert.equal(layout.trim().split('\n').length,8);
    const points=ui.map().points;
    for(const [j,[x,z]] of points.entries()){
        assert.equal(ui.map().zone(x+.5,z+.5),j);
        assert.ok(elements.info.innerHTML.includes('X '+x+' · Z '+z));
    }
    results.push({world:f.folder,file:ui.filename(),layout,points});
}
for(let i=6;i>=1;i--){
    ui.chooseWorld(i);
    assert.equal(ui.exportLayout(),results[i-1].layout);
    assert.equal(Number(elements.range0_0.value),155+20*i);
}
ui.chooseWorld(0);
assert.equal(ui.exportLayout(),baseline);
assert.equal(elements.sites.hidden,false);
ui.chooseWorld(1);
elements.resetFields.onclick();
assert.equal(ui.exportLayout(),'');
ui.chooseWorld(2);
assert.equal(ui.exportLayout(),results[1].layout);
if(process.argv[2]==='--sandbox'){
    const dest='.runtime_sandbox/m4_upper_maps/exports';
    fs.mkdirSync(dest);
    for(const row of results){
        assert.match(row.file,/^floor_0[2-7]_[a-z_]+-hunts\.yml$/);
        fs.writeFileSync(path.join(dest,row.file),row.layout,{flag:'wx'});
        fs.writeFileSync(path.join(dest,row.world+'.txt'),row.points.map(p=>p.join(',')).join('\n'),{flag:'wx'});
    }
}
console.log(JSON.stringify(results,null,2));
