// Run the local page in a disposable headless browser via private pipes.
const fs=require('node:fs'),path=require('node:path'),{spawn}=require('node:child_process'),{pathToFileURL}=require('node:url');
const base=path.resolve('.runtime_sandbox/m4_fieldguide'),dir=fs.mkdtempSync(path.join(base,'browser-'));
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
 await call('Page.navigate',{url:pathToFileURL(path.resolve('review/m4/FIELD_GUIDE.html')).href});
 for(let i=0;i<100;i++){await new Promise(r=>setTimeout(r,100));if(await run(()=>!!document.querySelector('#list button')&&!!texture))break}
 await shot('desktop');
 console.log(await run(()=>{
 let shares=0,rolls=0;
 for(const floorButton of $('floors').children){
  floorButton.click();
  for(const button of $('list').children){
   button.click();
   const d=current,m=d.mob;
   $('player').value=Math.min(49,+$('level').value);
   $('shareSize').value=3;$('surge').checked=true;payout();
   if(m.tier==='WORLD_GUARDIAN'){
    if(!$('huntOptions').hidden||$('split').textContent||$('stoneNote').textContent)throw Error('guardian rewards');
    continue;
   }
   const p=+$('player').value,l=+$('level').value;
   if($('huntOptions').hidden||+$('mate').options[0].value!==Math.max(1,p-5)||+$('mate').options[$('mate').options.length-1].value!==Math.min(49,p+5))throw Error('bounds');
   for(const n of [2,3,4,5]){
    $('shareSize').value=n;
    $('mate').value=Math.min(49,p+5);payout();
    const pct=d.factors[l][p-1],matePct=d.factors[l][+$('mate').value-1];
    const xp=Math.round(m.xp*(pct/100)),each=Math.floor(Math.min(xp,Math.round(m.xp*(matePct/100)))/n);
    if(!$('summary').textContent.includes('· '+fmt(xp-(n-1)*each)+' XP')||!$('split').textContent.includes('nhận '+fmt(each)+' XP.'))throw Error('split '+m.id);
    shares++;
   }
   const pct=d.factors[l][p-1],key='stone_t'+Math.min(floor,6);
   const base=d.rewards[pct].items[key][0],retry=({NORMAL:2,ELITE:5}[m.tier]||0)*pct/100;
   const cell=[...$('loot').rows].find(r=>r.cells[0].textContent===key).cells[1];
   if(Math.abs(parseFloat(cell.textContent.replace(',','.'))-(base+(100-base)*retry/100))>1e-6)throw Error('event '+m.id);
   rolls++;
  }
 }
 $('shareSize').value=1;$('surge').checked=false;$('floors').firstElementChild.click();$('list').firstElementChild.click();
 return {shares,rolls}
 }));
 console.log(await run(()=>{
 let checked=0;
 for(const floorButton of $('floors').children){
 floorButton.click();
 const boss=Array.from($('list').children).find(b=>data[b.dataset.key].mob.tier==='WORLD_GUARDIAN');
 boss.click();
 const loot=$('loot').textContent;
 for(let n=1;n<=5;n++){
 $('partySize').value=n;$('partySize').onchange();
 const cells=$('stats').querySelectorAll('dd');
 const [hp,dmg,adds]=current.party[n-1];
 if($('groupPanel').hidden||cells[0].textContent!==fmt(hp)||cells[1].textContent!==fmt(dmg)||
    adds!==(n<3?0:2)||!$('wave').textContent.includes(n<3?'không gọi':'gọi 2')||$('loot').textContent!==loot)throw Error('guardian '+floor+' '+n);
 checked++;
 }
 $('list').firstElementChild.click();
 if(!$('groupPanel').hidden)throw Error('group state');
 boss.click();
 }
 return {guardianChecks:checked}
 }));
 await new Promise(r=>setTimeout(r,250));await shot('guardian-five');
 await run(()=>{$('partySize').value=1;$('partySize').onchange();$('floors').firstElementChild.click();$('list').firstElementChild.click()});
 console.log(await run(async()=>{
 const assert=(b,x)=>{if(!b)throw Error(x)};
 const seen=new Set(),unchanged=[];let min=Infinity,levels=0,clips=0,empty=0,seams=0,animated=0;
 for(const button of $('floors').children){
 button.click();assert($('list').children.length===23,'size');
 for(const b of $('list').children){
 b.click();
 let d=current;
 assert(d.floor===floor&&$('model').textContent===d.mob.id+'.bbmodel'&&!seen.has(d.mob.id),d.mob.id);
 seen.add(d.mob.id);
 for(let i=0;i<100&&!texture;i++)await new Promise(r=>setTimeout(r,5));
 assert(texture,'atlas');
 for(let a of [-32,125]){
 $('angle').value=a;$('angle').oninput();
 let pixels=$('preview').getContext('2d').getImageData(0,0,400,336).data,n=0;
 for(let k=3;k<pixels.length;k+=4)if(pixels[k])n++;
 assert(n>500,'blank '+d.mob.id);min=Math.min(n,min);
 }
 for(const [name,len,mode,tracks] of d.clips){
 clips++;
 if(!tracks.length){empty++;continue}
 if(mode==='loop'&&tracks.some(([,ch,k])=>[1,2,3].some(j=>k[0][j]!==k.at(-1)[j])))seams++;
 for(const time of [0,len/2,len])for(const transform of sample([name,len,mode,tracks],time)){
 if(transform)assert(transform([0,0,0]).every(Number.isFinite),d.mob.id+' '+name)
 }
 }
 $('clip').value=d.clips.findIndex(c=>c[0]==='attack');changeMotion();
 const before=$('preview').toDataURL();
 seek(motion[1]*.4);
 if([.4,.2,.6,.8,1].some(t=>{seek(motion[1]*t);return before!==$('preview').toDataURL()}))animated++;
 else unchanged.push(d.mob.id);
 for(const l in d.factors){
 $('level').value=l;
 for(let p=1;p<=50;p++){
 $('player').value=p;payout();
 const cells=$('stats').querySelectorAll('dd');
 assert(cells[0].textContent===fmt(d.strength[l][0])&&cells[1].textContent===fmt(d.strength[l][1]),'strength '+d.mob.id+' '+l);
 let rows=$('loot').rows,v=d.rewards[d.factors[l][p-1]];
 assert(rows.length===3&&[...rows].every(r=>r.cells[1].textContent===fmt(v.items[r.cells[0].textContent][0])+'%'),'loot');
 levels++;
 }
 }
 }
 }
 $('search').value='notfound';filter();assert($('sheet').hidden,'search');
 $('search').value='';$('tier').value='WORLD_GUARDIAN';filter();assert($('list').children.length===1,'guardian');
 $('angle').value=-32;
 assert(levels===42550&&seen.size===161&&clips===1463,'count');
 assert(empty===0&&seams===0&&animated===161,'missing motion or seam '+unchanged.join(','));
 return {models:seen.size,minPixels:min,levels,clips,empty,seams,animated,unchanged}
 }));
 await run(async()=>{
 $('clip').value=current.clips.findIndex(c=>c[0]==='walk');changeMotion();$('play').click();
 await new Promise(resolve=>setTimeout(resolve,350));$('play').click();
 if(request!=null||+$('time').value===0)throw Error('playback')
 });
 await shot('motion');
 console.log(await run(async()=>{
 $('floors').children[5].click();$('search').value='storm_serpent';filter();
 for(let i=0;i<100&&!texture;i++)await new Promise(r=>setTimeout(r,5));
 if(!texture||current.mob.id!=='draconis_storm_serpent')throw Error('serpent');
 const clips=['idle','walk','stagger','hurt','death','skill_1'];
 for(const key of clips){
 $('clip').value=current.clips.findIndex(c=>c[0]===key);changeMotion();
 const start=$('preview').toDataURL();
 seek(motion[1]/2);
 if($('play').disabled||$('preview').toDataURL()===start)throw Error(key);
 if(motion[2]==='loop'){
 seek(motion[1]);if($('preview').toDataURL()!==start)throw Error(key+' loop');
 }
 }
 return clips
 }));
 await shot('serpent');
 console.log(await run(async()=>{
 let count=0;
 for(const d of all)for(const [key,m] of Object.entries(d.timing)){
 const clip=d.clips.find(c=>c[0]===key);
 if(!clip||m.release.length!==m.area.hits||m.release.at(-1)>=clip[1]*20)throw Error(d.mob.id+' '+key);
 count++
 }
 if(count!==484)throw Error('move count');
 for(const [index,slug] of [[1,'grove_moth'],[2,'crystal_bat']]){
 $('floors').children[index].click();$('search').value=slug;filter();
 for(let i=0;i<100&&!texture;i++)await new Promise(r=>setTimeout(r,5));
 if(!texture||!current.mob.id.endsWith(slug))throw Error(slug);
 $('clip').value=current.clips.findIndex(c=>c[0]==='skill_1');changeMotion();
 const buttons=[...$('marks').children];
 if($('cast').hidden||buttons.map(b=>b.dataset.tick).join()!=='14,17,20')throw Error(slug+' marks');
 const poses=new Set();
 for(const b of buttons){
 b.click();
 if(+$('time').value!==+b.dataset.tick/20||b.getAttribute('aria-pressed')!=='true')throw Error(slug+' scrub');
 poses.add($('preview').toDataURL());
 }
 if(poses.size!==3)throw Error(slug+' repeated pose')
 }
 return {timings:count,reviewed:2}
 }));
 await shot('cadence');
 console.log(await run(()=>{
 let links=0,entries=0,pairs=0,reduced=0;
 for(const button of $('floors').children){
 button.click();
 for(let i=1;i<=6;i++){
 setZone(String(i));
 if($('list').children.length!==5)throw Error('missing roster');
 let total=0,elite=0;
 const zone=patch(current);
 for(const b of $('list').children){
 b.click();entries++;
 const p=patch(current);total+=p.weight;
 if(current.mob.tier==='ELITE')elite++;
 if($('level').length!==p.max-p.min+1||+$('level').options[0].value!==p.min||+$('level').options[p.max-p.min].value!==p.max)throw Error('range');
 for(let player=p.low;player<=p.high;player++)for(let l=p.min;l<=p.max;l++){
 $('player').value=player;$('level').value=l;payout();pairs++;
 const pct=current.factors[l][player-1];if(pct<100)reduced++;
 // Match ValtheraLoot's Math.round(mob.xp()*factor), including Java double precision.
 const xp=player===50?0:Math.round(current.mob.xp*(pct/100));
 if(current.mob.id==='noctharis_iron_executioner'&&pct===70&&xp!==248)throw Error('half-edge');
 if(!$('summary').textContent.includes(fmt(xp)+' XP')||$('factor').textContent!=='Hệ số '+pct+'%')throw Error('reward '+current.mob.id);
 }
 }
 if(total!==40000||elite!==1)throw Error('weight');
 for(let lv=zone.low;lv<=zone.high;lv++){
 history.replaceState(null,'','#f'+floor+'-z'+i+'-l'+lv);fromRoute();
 if(+$('zone').value!==i||+$('player').value!==lv||$('list').children.length!==5)throw Error('link');
 links++
 }
 }
 }
 if(entries!==210||links!==100||pairs!==1196||reduced!==348)throw Error([entries,links,pairs,reduced].join());
 return {entries,links,pairs,reduced}
 }));
 await new Promise(r=>setTimeout(r,200));await shot('v4-zone');
 await call('Emulation.setDeviceMetricsOverride',{width:375,height:880,deviceScaleFactor:1,mobile:true});
 await new Promise(r=>setTimeout(r,250));
 await shot('mobile');
 if(await run(()=>document.documentElement.scrollWidth>innerWidth))throw Error('overflow');
}
process.exitCode=1;
main().then(()=>process.exitCode=0).catch(console.error).finally(()=>{sessionId=undefined;call('Browser.close')});
