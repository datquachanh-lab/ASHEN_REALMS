// Run the local page in a disposable headless browser via private pipes.
const fs=require('node:fs'),path=require('node:path'),{spawn}=require('node:child_process'),{pathToFileURL}=require('node:url');
const dawn=process.argv.includes('--dawnwatch');
const base=path.resolve(dawn?'.runtime_sandbox/m4_dawnroads2':'.runtime_sandbox/m4_arena_final'),dir=fs.mkdtempSync(path.join(base,'browser-'));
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

 await call('Page.navigate',{url:pathToFileURL(path.resolve(dawn?'review/m4/DAWNWATCH_ROUTES.html':'review/m4/ROUTE_BOOK.html')).href});
 for(const width of [390,1220]){
  await call('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:false});
  await run(async()=>{
    for(let i=0;i<100&&!document.querySelector('nav button');i++)await new Promise(r=>setTimeout(r,50));
    if(document.querySelectorAll('nav button').length!==7)throw Error('navigation');
  });
  await shot('routes-'+width);
  const info=await run(()=>{
    let checked=0,steps=0;
    function verify(ok,msg){if(!ok)throw Error([msg,f.name,src,dst].join(' '))}
    const pages=[...document.querySelectorAll('nav button')];
    for(let i=0;i<7;i++){
      pages[i].click();
      verify(dst===1&&src===0&&f.floor===i+1,'floor');
      for(const [key,route] of Object.entries(f.paths)){
        const [s,t]=key.split('-').map(Number);
        originPicker.value=s;originPicker.onchange();
        verify(!destination.options[t-1].disabled,'disabled');
        destination.value=t;destination.onchange();
        verify(path===route&&src===s&&dst===t,'selection');
        verify($('#note').textContent.includes('Mộ cổ')===(i===0&&['4-5','4-7','5-4','5-9','5-10','6-9'].includes(key)),'exposure');
        verify(document.documentElement.scrollWidth<=innerWidth,'page width');
        verify($('#steps').scrollWidth<=$('#steps').clientWidth+2,'step width');
        let view=svg.viewBox.baseVal;
        verify(path.every(([a,b])=>a>=view.x&&a<=view.x+view.width&&b>=view.y&&b<=view.y+view.height),'box');
        verify($('#steps').children.length===route.length,'list');
        let data=csv().trim().split('\r\n').slice(1);
        verify(data.length===route.length,'csv');
        data.forEach((row,j)=>{
           let [world,from,to,n,x,y,z,h]=row.split(',');
           verify(world===f.world&&from===String(pins[src].key)&&to===String(pins[dst].key)&&+n===j+1&&+x===route[j][0]&&+z===route[j][1]&&h===sha,'coords');
           verify(y===String(j===0&&!s?f.city[1]:j===route.length-1&&t>=7?(t===11?f.guardian.rally[1]:f.minis[t-7].stand[1]):''),'height');
           steps++;
        });
        $('#steps').lastElementChild.click();
        verify(mode==='pin'&&mark===path.length-1,'zoom');
        verify($('#next').disabled,'last marker');
        $('#previous').click();
        verify(mark===path.length-2,'previous');
        $('#next').click();
        verify(mark===path.length-1&&$('#xy').textContent.includes('Z '+path.at(-1)[1]),'next');
        $('#all').click();
        verify(mode==='all'&&mark===-1,'reset');
        checked++;
      }
    }
    return {checked,steps};
  });
  if(info.checked!==455)throw Error('paths');
  console.log(width,info);
  await run(()=>{chooseFloor(6);destination.value=9;destination.onchange();$('#all').click()});
  await shot('islands-'+width);
  await run(()=>chooseFloor(0));
 }
}
process.exitCode=1;
main().then(()=>process.exitCode=0).catch(console.error).finally(()=>{sessionId=undefined;call('Browser.close')});
