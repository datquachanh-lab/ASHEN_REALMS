// Run the local page in a disposable headless browser via private pipes.
const fs=require('node:fs'),path=require('node:path'),{spawn}=require('node:child_process'),{pathToFileURL}=require('node:url');
const grades=process.argv.includes('--grades');
const base=path.resolve(grades?'.runtime_sandbox/m4_dawnroads2':'.runtime_sandbox/m4_trail_walk'),dir=fs.mkdtempSync(path.join(base,'browser-'));
const child=spawn('C:/Program Files/Google/Chrome/Application/chrome.exe',['--headless=new','--disable-gpu','--no-first-run','--disable-background-networking','--no-default-browser-check','--disable-component-update','--disable-sync','--host-resolver-rules=MAP * ~NOTFOUND','--remote-debugging-pipe','--user-data-dir='+dir,'about:blank'],{stdio:['ignore','ignore','ignore','pipe','pipe'],windowsHide:true});
let id=0,buf='',tasks=new Map(),sessionId;
child.stdio[4].setEncoding('utf8').on('data',s=>{buf+=s;let end;while((end=buf.indexOf('\0'))>=0){let obj=JSON.parse(buf.slice(0,end));buf=buf.slice(end+1);if(obj.id){let t=tasks.get(obj.id);tasks.delete(obj.id);if(obj.error)t.reject(Error(obj.error.message));else t.resolve(obj.result)}}});
function call(method,params={}){return new Promise((resolve,reject)=>{tasks.set(++id,{resolve,reject});child.stdio[3].write(JSON.stringify({id,method,params,sessionId})+'\0')})}
async function run(fn){
 const r=await call('Runtime.evaluate',{expression:'('+fn.toString()+')()',awaitPromise:true,returnByValue:true});
 if(r.exceptionDetails)throw Error(r.exceptionDetails.exception.description);
 return r.result.value;
}
async function shot(name){
 const {data}=await call('Page.captureScreenshot',{format:'png'});
 fs.writeFileSync(path.join(base,name+'.png'),Buffer.from(data,'base64'))
}
async function main(){
 const {targetInfos}=await call('Target.getTargets');
 sessionId=(await call('Target.attachToTarget',{targetId:targetInfos.find(t=>t.type==='page').targetId,flatten:true})).sessionId;

 await call('Page.navigate',{url:pathToFileURL(path.resolve(grades?'review/m4/GRADE_BOOK.html':'review/m4/UPPER_BUILD.html')).href});
 for(const width of [390,1220]){
  await call('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:false});
  const info=await run(async()=>{
    for(let i=0;i<100&&!document.querySelector('nav button');i++)await new Promise(r=>setTimeout(r,50));
    const find=s=>document.querySelector(s),pages=[...document.querySelectorAll('nav button')];
    if(pages.length!==7||find("#world").textContent!=="floor_01_valthera")throw Error('navigation');
    return pages.map(b=>{
      b.click();
      let picker=find('#sites'),all=[];
      for(let i=0;i<picker.length;i++){
        picker.selectedIndex=i;picker.onchange();
        if(!find('#focus').childElementCount||document.documentElement.scrollWidth>innerWidth)throw Error('layout '+b.textContent+' '+i);
        all.push(find('#detail').textContent);
      }
      find('#near').click();if(find('svg').viewBox.baseVal.width!==470)throw Error('zoom');
      if(!find('#next').disabled){
        find('#next').click();
        if(!find('#ranges').textContent.startsWith('X'))throw Error('spans');
      }
      find('#all').click();
      return [find('#world').textContent,all];
    })
  });
  const rows=JSON.parse(fs.readFileSync(grades?'review/m4/grade-book.json':'review/m4/upper-build.json','utf8')).floors;
  for(const [i,r] of rows.entries()){
    let [id,a]=info[i];
    if(id!==r.world||a.length!==12+r.roads_xz.length+r.npc.length||!a[11].includes(r.guardian.rally.join(' ')))throw Error(id);
    for(const [j,n] of r.npc.entries())if(!a[12+r.roads_xz.length+j].includes(n.pos.join(' ')))throw Error('npc');
    if(grades)for(const [j,z] of r.zones.entries())if(!a[j+1].includes('nền phẳng '+z.spawn_width+' × '+z.spawn_width+' và cao thoáng '+z.spawn_air+' khối')||!a[j+1].includes(z.elite+' cần '+z.elite_width+' × '+z.elite_width+', cao '+z.elite_air+'.'))throw Error('spawn '+id+' '+j);
    for(const [j,p] of r.roads_xz.entries())if(!a[12+j].includes(p.map(pt=>pt.join(' ')).join(' → ')))throw Error('road');
  }
  console.log(width,info.map(v=>v[1].length));
  await run(()=>document.querySelectorAll('nav button')[0].click());
  await shot((grades?'grade-book-':'valthera-')+width);
  if(grades)console.log(await run(()=>{
    let anchors=0,spans=0;
    for(const b of document.querySelectorAll('nav button')){
      b.click();
      const pins=document.querySelectorAll('#map g[data-index] text');
      if(pins.length!==12)throw Error('pin count');
      for(const [i,pin] of [...pins].entries()){
        pin.dispatchEvent(new MouseEvent('click',{bubbles:true}));
        if(+sites.value!==i||map.viewBox.baseVal.width!==470||xInput.valueAsNumber!==choices[i][1][0]||z.valueAsNumber!==choices[i][1][1])throw Error('marker '+i);
      }
      for(const [j,n] of f.npc.entries()){
        sites.selectedIndex=12+f.roads_xz.length+j;sites.onchange();
        if($('#focus polyline').getAttribute('points')!==n.via.join(' ')||!$('#detail').textContent.includes(n.via.map(pt=>pt.join(' ')).join(' → ')))throw Error(n.id);
      }
      const rows=exportCSV().split('\r\n').slice(1);
      if(rows.length!==f.cross_sections.length)throw Error('CSV length');
      rows.forEach((line,i)=>{
        const [z,a,b,y,h,m]=f.cross_sections[i];
        if(line!==[f.world,z,a,b,y,y-1,y,y+h-1,m%2,Math.floor(m/2)%2,Math.floor(m/4)].join(','))throw Error('CSV '+i);
        spans++;
      });
      for(const [x,y,k] of [f.city,f.back,...f.minis.flatMap(m=>[m.stand,m.boss]),f.guardian.center,f.guardian.rally]){
        xInput.value=x;z.value=k;$('#look').click();
        if(!$('#height').textContent.startsWith('Y chân '+y+' · Nền '+(y-1)+' ·')||!$('#elevation').childElementCount)throw Error('grade '+f.floor+' '+x+' '+k);
        if((x===f.back[0]&&k===f.back[2]||x===f.city[0]&&k===f.city[2])&&!$('#height').textContent.includes('vàng'))throw Error('portal');
        if(k===f.guardian.rally[2]&&x===f.guardian.rally[0]&&!$('#height').textContent.includes('crying_obsidian'))throw Error('Guardian');
        anchors++;
      }
      xInput.value=1001;$('#look').click();if($('#elevation').childElementCount)throw Error('stale');
    }
    document.querySelector('nav button').click();
    return {anchors,spans};
  }));
 }
}
process.exitCode=1;
main().then(()=>process.exitCode=0).catch(console.error).finally(()=>{sessionId=undefined;call('Browser.close')});
