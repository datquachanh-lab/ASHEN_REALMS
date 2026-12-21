// Run the local page in a disposable headless browser via private pipes.
const fs=require('node:fs'),path=require('node:path'),{spawn}=require('node:child_process'),{pathToFileURL}=require('node:url');
const base=path.resolve('.runtime_sandbox/m4_terrain_v4'),dir=fs.mkdtempSync(path.join(base,'browser-'));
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
 await call('Emulation.setDeviceMetricsOverride',{width:1220,height:940,deviceScaleFactor:1,mobile:false});
 await call('Page.navigate',{url:pathToFileURL(path.resolve('review/m4/FARM_ROUTE_V4.html')).href});
 for(let i=0;i<100;i++){await new Promise(r=>setTimeout(r,80));if(await run(()=>document.querySelectorAll('#choices article').length===2))break}
 console.log(await run(()=>{
 for(let level=1;level<=50;level++){
   get('lv').value=level;refresh();
   const selected=Array.from(document.querySelectorAll('.floor tr.on'));
   if(selected.length!==2||get('choices').children.length!==2||selected.some((r,i)=>!r.innerText.includes(get('choices').children[i].querySelector('h3').textContent)))throw Error('level '+level+' rows '+selected.length);
   if(!document.querySelector(get('go').hash))throw Error('missing plan');
   const pair=rates.filter(x=>x.low<=level&&level<=x.high);
   if(!get('paceRows').children[pair[0].floor-1].classList.contains('active'))throw Error('wrong pace floor');
   pair.forEach((z,i)=>{
    const card=get('choices').children[i];
    const drops=card.querySelectorAll('dd');
    if(drops.length!==3||z.loot[level].some(([name,n],j)=>!(n>0)||drops[j].previousElementSibling.textContent!==name||drops[j].textContent!==n.toLocaleString('vi-VN',{maximumFractionDigits:2})))throw Error('drops '+level);
    if(level===4&&z.loot[level][2][1]!==[5.76,6.54][i])throw Error('stone expectation');
    if(card.querySelector('a').getAttribute('href')!=='FIELD_GUIDE.html#f'+z.floor+'-z'+z.zone+'-l'+level)throw Error('link '+level);
    if(level===50?z.xp[level]!==0:!(z.xp[level]>0)||!card.querySelector('b').textContent.includes(' '+Math.ceil(xp[level]/z.xp[level])+' '))throw Error('xp '+level)
   });
 }
 get('lv').value=4;refresh();get('route').scrollIntoView();
 return get('choices').innerText;
 }));
 await new Promise(r=>setTimeout(r,300));
 await shot('farm-route');
 console.log(await run(()=>{
   get('pace').open=true;
   get('lv').value=40;refresh();
   for(const sec of [3,10,6])for(const pct of [90,50]){
     get('speed').value=sec;get('speed').onchange();
     get('quantile').value=pct;get('quantile').onchange();
     const rows=get('paceRows').querySelectorAll('span');
     if(rows.length!==14)throw Error('missing chart');
     for(const [i,cell] of rows.entries()){
       let row=paceData.find(r=>r.strategy===i%2&&r.floor===1+Math.floor(i/2)&&r.seconds===sec);
       if(cell.textContent!==Math.round(row['minutes'+pct]).toLocaleString('vi-VN')+' phút'||cell.firstChild.offsetWidth<1)throw Error('duration');
     }
   }
   get('pace').scrollIntoView({behavior:'instant'});
   return get('totals').textContent;
 }));
 await shot('farm-pace');
 await call('Emulation.setDeviceMetricsOverride',{width:390,height:850,deviceScaleFactor:1,mobile:true});
 await new Promise(r=>setTimeout(r,300));
 if(await run(()=>document.documentElement.scrollWidth>innerWidth))throw Error('overflow');
 await run(()=>get('pace').scrollIntoView({behavior:'instant'}));
 await shot('farm-pace-mobile');
 const sites=await run(()=>{
   get('pace').open=false;get('spawnPanel').open=true;
   const out=[];
   for(const [index,r] of rates.entries()){
     get('lv').value=r.low;get('lv').dispatchEvent(new Event('change'));
     const sel=get('patchPick');
     if(sel.options.length!==6||+sel.value!==index-index%2)throw Error('selection '+index);
     sel.value=index;sel.onchange();
     const count=()=>+get('eligible').dataset.count;
     const center=count();
     if(!center||center>5200)throw Error('center '+index);
     get('toGate').click();const gate=count();
     if(gate!==0||!get('eligible').textContent.includes('ngoài bãi'))throw Error('gate '+index);
     get('toCenter').click();
     if(count()!==center)throw Error('reset '+index);
     get('spot').dispatchEvent(new KeyboardEvent('keydown',{key:'ArrowRight'}));
     if(!get('location').textContent.startsWith('X '+(r.center[0]+1)+'　'))throw Error('keyboard '+index);
     out.push([r.floor,r.zone,center,gate]);
   }
   get('toCenter').click();get('spawnPanel').scrollIntoView({behavior:'instant'});
   if(document.documentElement.scrollWidth>innerWidth)throw Error('map overflow');
   return out;
 });
 console.log('sites',sites.length,'minimum',Math.min(...sites.map(r=>r[2])),'outside',sites.filter(r=>!r[3]).length);
 fs.writeFileSync(path.join(base,'cells.json'),JSON.stringify(sites));
 await shot('spawn-mobile');
 await call('Emulation.setDeviceMetricsOverride',{width:1220,height:940,deviceScaleFactor:1,mobile:false});
 await run(()=>get('spawnPanel').scrollIntoView({behavior:'instant'}));
 await shot('spawn-desktop');
}
process.exitCode=1;
main().then(()=>process.exitCode=0).catch(console.error).finally(()=>{sessionId=undefined;call('Browser.close')});
