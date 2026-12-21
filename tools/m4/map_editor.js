let v=data[0];
const site=el('site'), axes=['ex','ey','ez'];
const marks=[...v.npc.map((n,i)=>({name:'N'+(i+1)+' · '+n.name,p:n.pos,r:0})),
    ...Object.entries(v.lairs).map(([id,p],i)=>({name:'B'+(i+1)+' · '+id.slice(9).replaceAll('_',' '),p,r:v.territories[id].radius})),
    {name:'G · Fallen Guardian',p:v.arena,r:v.radius}];
site.innerHTML=marks.map(m=>'<option>'+m.name+'</option>').join('');
function loadSite(){
    axes.forEach((id,i)=>el(id).value=marks[site.selectedIndex].p[i]);
    el('status').textContent='';
}
site.onchange=loadSite;
loadSite();
const lowBoxes=[[-100,-180,39,59],[-240,-180,-101,59],[-100,60,59,369],[-260,60,-101,259],[-600,-580,79,-370],[100,-580,730,-370]];
const highBoxes=[[150,-450,440,-145],[150,145,440,450],[-440,-450,-150,-145],[-440,145,-150,450],[-750,-900,-80,-500],[80,-900,750,-500]];
let fieldDefaults=lowBoxes;
const drafts=new Map();
function filename(){return v===data[0]?'valthera-layout.yml':v.folder+'-hunts.yml'}
const fieldNote=el('fieldStatus');
let activeField=-1,corner=null;
el('ranges').innerHTML='<table><thead><tr><th>Bãi</th><th>X đầu</th><th>Z đầu</th><th>X cuối</th><th>Z cuối</th></tr></thead><tbody>'+
    v.zones.map((z,i)=>'<tr id="row'+i+'"><td><button id="paint'+i+'" title="'+z.name+'">Vẽ '+(i+1)+'</button></td>'+
        ['X đầu','Z đầu','X cuối','Z cuối'].map((t,k)=>'<td><input type="number" min="-1000" max="999" aria-label="Bãi '+(i+1)+' '+t+'" id="range'+i+'_'+k+'"></td>').join('')+'</tr>').join('')+'</tbody></table>';
function writeBox(i,b){b.forEach((x,k)=>el('range'+i+'_'+k).value=x)}
function readBoxes(){
    return fieldDefaults.map((b,i)=>b.map((_,k)=>{
        const s=el('range'+i+'_'+k).value;
        return s===''?NaN:Number(s);
    }));
}
function endPaint(){
    if(activeField>=0)el('row'+activeField).className='';
    activeField=-1;corner=null;
}
function paintPoint(x,z){
    if(activeField<0)return;
    if(!corner){
        corner=[x,z];
        fieldNote.textContent='Góc đầu tại '+x+', '+z+'. Chọn góc đối diện.';
        return;
    }
    const [a,b]=corner;
    writeBox(activeField,[Math.min(a,x),Math.min(b,z),Math.max(a,x),Math.max(b,z)]);
    fieldNote.textContent='Đã vẽ nháp bãi '+(activeField+1)+'. Bấm Áp dụng để kiểm tra cả sáu bãi.';
    endPaint();
}
function switchFields(){
    if(v!==data[floor.selectedIndex]){
        drafts.set(v,readBoxes());
        endPaint();
        v=data[floor.selectedIndex];
        fieldDefaults=v===data[0]?lowBoxes:highBoxes;
        (drafts.get(v)||fieldDefaults).forEach((b,i)=>writeBox(i,b));
        el('status').textContent='';
        showFields();
        if(JSON.stringify(readBoxes())!==JSON.stringify(v.hunt_boxes||fieldDefaults))fieldNote.textContent='Bản nháp chưa áp dụng.';
    }
    el('fieldTitle').textContent=v.title+' · Vẽ sáu bãi săn';
    el('save').textContent='Xuất '+filename();
    v.zones.forEach((z,i)=>el('paint'+i).title=z.name);
}
fieldDefaults.forEach((b,i)=>{
    writeBox(i,b);
    el('paint'+i).onclick=()=>{
        endPaint();activeField=i;draw();
        el('row'+i).className='active';
        fieldNote.textContent='Chọn góc đầu của bãi '+(i+1)+' · '+v.zones[i].name;
    };
});
switchFields();
el('fields').ontoggle=()=>{if(!el('fields').open)endPaint()};
el('ranges').oninput=()=>{endPaint();fieldNote.textContent='Bản nháp chưa áp dụng.'};
function inspectBoxes(boxes){
    const excluded=[[v.center,v.reset],[v.arena,v.radius],...Object.entries(v.lairs).map(([id,p])=>[p,v.territories[id].radius])];
    function openPoint(l,t,r,b){
        for(let x=l+44;x<=r-44;x+=8)for(let z=t+44;z<=b-44;z+=8)
            if(excluded.every(([p,radius])=>Math.hypot(x-p[0],z-p[2])>radius+44))return [x,z];
        return null;
    }
    let first;
    for(const [i,box] of boxes.entries()){
        const [l,t,r,b]=box, name='Bãi '+(i+1);
        if(!box.every(n=>Number.isInteger(n)&&n>=-1000&&n<=999))return {error:name+' cần tọa độ nguyên từ −1000 đến 999.'};
        if(r-l+1<96||b-t+1<96)return {error:name+' cần ít nhất 96 × 96 khối. Kiểm tra thứ tự hai góc.'};
        const j=boxes.slice(0,i).findIndex(([a,c,d,e])=>l<=d&&a<=r&&t<=e&&c<=b);
        if(j>=0)return {error:name+' chồng lên bãi '+(j+1)+'.'};
        const open=openPoint(l,t,r,b);
        if(!open)return {error:name+' thiếu vòng sinh quái trống 44 khối ngoài thành và sân boss.'};
        if(!i)first=open;
    }
    const test=huntSurvey({...v,hunt_boxes:boxes});
    if(test.points.some(p=>!p))return {error:'Không xác định đủ sáu mốc săn.'};
    const [x,z]=test.points[0];
    return {first:test.zone(x,z)===0?[x,z]:first};
}
function showFields(){
    if(v!==data[0]){
        fieldNote.textContent=v.hunt_boxes?'Đã áp dụng sáu bãi của '+v.title:'Đang dùng bãi mặc định. Áp dụng bản nháp nếu muốn xuất sáu hình chữ nhật.';
        return;
    }
    fieldNote.textContent=v.hunt_boxes?'Đã áp dụng · Điểm hướng dẫn X '+v.first_hunt[0]+' Z '+v.first_hunt[1]:'Đang dùng bãi mặc định.';
}
el('useFields').onclick=()=>{
    if(activeField>=0){fieldNote.textContent='Chọn đủ hai góc của bãi đang vẽ.';return}
    const boxes=readBoxes(),result=inspectBoxes(boxes);
    if(result.error){fieldNote.textContent=result.error;return}
    v.hunt_boxes=boxes;
    if(v===data[0])v.first_hunt=result.first;
    draw();showFields();
};
el('resetFields').onclick=()=>{
    endPaint();delete v.hunt_boxes;delete v.first_hunt;
    fieldDefaults.forEach((b,i)=>writeBox(i,b));
    draw();showFields();
};
map.onclick=e=>{
    const p=new DOMPoint(e.clientX,e.clientY).matrixTransform(map.getScreenCTM().inverse());
    if(activeField>=0){paintPoint(Math.floor(p.x),Math.floor(p.y));return}
    if(floor.selectedIndex || !el('sites').open)return;
    el('ex').value=Math.floor(p.x);el('ez').value=Math.floor(p.y);
    el('status').textContent='Kiểm tra Y rồi bấm Đặt mốc.';
};
function validate(m,p){
    const [x,y,z]=p,r=m.r,d=q=>Math.hypot(x-q[0],z-q[2]);
    if(!p.every(Number.isInteger)||y< -63||y>310||Math.min(x,z)-r< -1000||Math.max(x,z)+r>999)return 'Kiểm tra tọa độ nguyên, cao độ và biên tầng.';
    if(!r && d(v.center)>120)return 'NPC cần nằm trong thành.';
    if(!r && Math.abs(x-95)<=1 && Math.abs(z-212)<=1)return 'Vị trí thuộc cổng về Nexus.';
    if(m.p===v.npc.find(n=>n.id==='npc_world_01_waystone').pos && Math.hypot(x+.5-v.center[0],z+.5-v.center[2])>120)
        return 'Tâm khối đáp phải nằm trong thành.';
    if(r && d(v.center)<=125+r)return 'Sân chạm vùng an toàn.';
    if(v.heritage.sites.some(q=>d(q)<=r+1))return 'Chừa lối tương tác tại mốc nhiệm vụ chủng tộc.';
    if(r && !v.hunt_boxes && d([-10,66,10])<=r)return 'Sân che điểm hướng dẫn săn đầu tiên.';
    for(const other of marks)if(other!==m && d(other.p)<=r+other.r)return 'Trùng vị trí hoặc chạm sân '+other.name;
    return '';
}
el('apply').onclick=()=>{
    if(v!==data[0])return;
    const m=marks[site.selectedIndex],p=axes.map(k=>el(k).value===''?NaN:Number(el(k).value));
    const error=validate(m,p);
    el('status').textContent=error||'Đã đặt '+m.name+' tại '+p.join(', ')+'. Xuất tệp trước khi đóng trang.';
    if(!error){
        const previous=m.p.slice();
        m.p.splice(0,3,...p);
        if(v.hunt_boxes && m.r){
            const check=inspectBoxes(v.hunt_boxes);
            if(check.error){m.p.splice(0,3,...previous);el('status').textContent=check.error;return}
            v.first_hunt=check.first;showFields();
        }
        draw(!m.r);
    }
};
function exportLayout(){
    if(v!==data[0])return v.hunt_boxes?['world: '+v.folder,'hunts:',...v.hunt_boxes.map(b=>'  - '+JSON.stringify(b)),''].join('\n'):'';
    return ['guardian: '+JSON.stringify(v.arena),'npcs:',...v.npc.map(n=>'  '+n.id+': '+JSON.stringify(n.pos)),
        'lairs:',...Object.entries(v.lairs).map(([id,p])=>'  '+id+': '+JSON.stringify(p)),
        ...(v.hunt_boxes?['hunts:',...v.hunt_boxes.map(b=>'  - '+JSON.stringify(b)),'first_hunt: '+JSON.stringify(v.first_hunt)]:[]),''].join('\n');
}
el('save').onclick=()=>{
    if(activeField>=0 || JSON.stringify(readBoxes())!==JSON.stringify(v.hunt_boxes||fieldDefaults)){
        el('status').textContent='Áp dụng bản nháp bãi săn hoặc dùng lại mặc định trước khi xuất.';return;
    }
    if(v!==data[0] && !v.hunt_boxes){
        el('status').textContent='Tầng này đang dùng mặc định. Áp dụng sáu bãi trước khi xuất.';return;
    }
    if(v===data[0] && !v.hunt_boxes && huntSurvey(v).zone(-10,10)!==0){
        el('status').textContent='Sân che điểm hướng dẫn mặc định. Dời sân hoặc áp dụng sáu bãi tùy chỉnh.';return;
    }
    if(v===data[0] && axes.some((k,i)=>el(k).value===''||Number(el(k).value)!==marks[site.selectedIndex].p[i])){
        el('status').textContent='Bấm Đặt mốc trước khi xuất.';return;
    }
    const link=document.createElement('a');
    link.href=URL.createObjectURL(new Blob([exportLayout()],{type:'text/plain;charset=utf-8'}));
    link.download=filename();link.click();setTimeout(()=>URL.revokeObjectURL(link.href),1000);
};
