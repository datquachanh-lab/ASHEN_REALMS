let motion,bounds,request;
const labels={idle:'Đứng yên',walk:'Đi bộ',run:'Chạy',stagger:'Choáng',hurt:'Trúng đòn',death:'Gục ngã',attack:'Tấn công',skill_1:'Kỹ năng 1',skill_2:'Kỹ năng 2'};
function interpolate(keys,t){
 const i=keys.findIndex(k=>k[0]>=t);
 if(i<1)return keys[i<0?keys.length-1:0].slice(1,4);
 const a=keys[i-1],b=keys[i],p=keys[i-2]||a,q=keys[i+1]||b,f=(t-a[0])/(b[0]-a[0]);
 return [1,2,3].map(j=>a[4]||b[4]?
 a[j]+.5*f*((b[j]-p[j])+f*((2*p[j]-5*a[j]+4*b[j]-q[j])+f*(3*(a[j]-b[j])+q[j]-p[j]))):
 a[j]+f*(b[j]-a[j]));
}
function sample(clip,t){
 const bones=[];
 if(!clip)return bones;
 for(const [id,ch,keys] of clip[3]){
  bones[id]??=[[0,0,0],[0,0,0]];
  bones[id][ch]=interpolate(keys,t);
 }
 return bones.map(([[rx,ry,rz],[dx,dy,dz]],id)=>{
  const [u,v,w]=current.pivots[id];
  return ([x,y,z])=>{
   const [a,b,c]=rotate(x-u,y-v,z-w,[-rx,-ry,rz]);
   return [u+a-dx,v-b+dy,w+c+dz]
  }
 });
}
function pauseMotion(){
 cancelAnimationFrame(request);request=null;$('play').textContent='Phát';
}
function seek(t){
 for(const b of $('marks').children)b.setAttribute('aria-pressed',Math.abs(t*20-Number(b.dataset.tick))<.5);
 $('time').value=t;
 $('clock').textContent=motion?t.toFixed(2)+' / '+motion[1]+'s':'Tĩnh';
 render()
}
function changeMotion(){
 pauseMotion();bounds=null;
 motion=current.clips[+$('clip').value];
 const move=motion&&current.timing[motion[0]];
 $('cast').hidden=!move;
 $('marks').replaceChildren();
 if(move){
  const {windup,active,recovery,area,release}=move;
  $('phases').replaceChildren(...[windup,active,recovery].map((n,i)=>{
   const bar=document.createElement('span');bar.style.flex=n;bar.style.background=['#b57826','#ac4224','#4b7760'][i];return bar
  }));
  $('rhythm').textContent='Báo đòn '+windup+' · Thi triển '+active+' · Hồi thế '+recovery+' tick';
  for(const tick of release){
   const b=document.createElement('button');b.dataset.tick=tick;b.textContent='Mốc '+tick+' · '+fmt(tick/20)+' s';
   b.onclick=()=>{pauseMotion();seek(tick/20)};$('marks').append(b)
  }
  $('kind').textContent='Nhấn mốc để xem tư thế. Nhịp cơ sở ở 20 tick/giây. Mốc kích hoạt có thể khác lúc trúng đích.';
 }
 $('time').disabled=$('play').disabled=!motion?.[3].length;
 $('time').max=motion?motion[1]:1;
 const jumps=motion&&motion[2]==='loop'&&motion[3].some(([,ch,k])=>[1,2,3].some(j=>k[0][j]!==k.at(-1)[j]));
 $('seam').textContent=jumps?'Kiểm tra điểm nối · Tư thế đầu và cuối khác nhau':'';
 if(motion&&!motion[3].length)$('seam').textContent='Thiếu chuyển động trong BBMODEL';
 seek(0)
}
function resetMotion(){
 $('clip').replaceChildren(new Option('Tư thế gốc',-1),...current.clips.map(([key,,mode],i)=>new Option((labels[key]||key.replaceAll('_',' '))+(mode==='loop'?' ↻':''),i)));
 changeMotion()
}
$('clip').onchange=changeMotion;
$('time').oninput=()=>{pauseMotion();seek(+$('time').value)};
$('play').onclick=()=>{
 if(request!=null)return pauseMotion();
 const len=motion[1],start=performance.now()-1000*(+$('time').value>=len?0:+$('time').value);
 $('play').textContent='Tạm dừng';
 let last=-Infinity;
 function tick(now){
  const t=Math.max(0,(now-start)/1000);
  if(t>=len&&motion[2]!=='loop'){seek(len);pauseMotion();return}
  if(now-last>=1000/24-1){seek(t%len);last=now}
  request=requestAnimationFrame(tick)
 }
 request=requestAnimationFrame(tick)
};
