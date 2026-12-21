// Run the local page in a disposable headless browser via private pipes.
const fs=require('node:fs'),path=require('node:path'),{spawn}=require('node:child_process'),{pathToFileURL}=require('node:url');
const base=path.resolve('.runtime_sandbox/m4_rebirth'),dir=fs.mkdtempSync(path.join(base,'browser-'));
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

 await call('Page.navigate',{url:pathToFileURL(path.resolve('review/m4/ARENA_ROADS.html')).href});
 for(const width of [390,1220]){
  await call('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:false});
  const info=await run(async()=>{
    for(let i=0;i<100&&!document.querySelector('#f7');i++)await new Promise(r=>setTimeout(r,50));
    const sections=[...document.querySelectorAll('section')];
    const links=document.querySelectorAll('nav a[href^="#"]');
    if(links.length!==7||sections.length!==7||document.documentElement.scrollWidth>innerWidth)throw Error('layout');
    for(const [i,s] of sections.entries()){
      if(s.id!==links[i].hash.slice(1)||s.querySelectorAll('article').length!==4||s.querySelectorAll('svg circle').length!==10)throw Error('content '+i);
      links[i].click();
      if(location.hash!==links[i].hash)throw Error('anchor');
    }
    return [...document.querySelectorAll('article')].map(a=>a.textContent)
  });
  const rows=JSON.parse(fs.readFileSync('review/m4/arena-roads.json','utf8'));
  for(const [i,l] of rows.flatMap(r=>r.links).entries()){
   if(!info[i].includes(l.stand.join(' '))||!info[i].includes(l.boss.join(' ')))throw Error('position '+i);
  }
  console.log(width,info.length);
  await shot('arenas-'+width);
 }
}
process.exitCode=1;
main().then(()=>process.exitCode=0).catch(console.error).finally(()=>{sessionId=undefined;call('Browser.close')});
