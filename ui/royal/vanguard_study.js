// Hand-drafted Human Vanguard worn layers. Coordinates use a 256 x 128 design grid.
function vanguard(tier){
 const layer=()=>{const b=document.createElement('canvas');b.width=512;b.height=256;return b.getContext('2d')};
 const shell=layer(),inner=layer();
 const steel=['#4a465a','#9897ae','#edecfa','#c9c9db','#85849c','#5b5a71'],
 gold=['#83501c','#dc8c26','#ffdf7c','#fff1ac','#edab39','#ad601b'],
 blue=['#101a44','#203781','#395ccb','#2347ad','#182f79','#101d51'],
 hide=['#321c1a','#653321','#96522e','#713c24','#492418','#331b1a'],
 ink='#201c30',seam='#42354a',sun='#ffefa1',white='#fffbff',ochre='#8c501e',brass='#e6a437',shade='#56546c';
 function panel(ctx,x,y,w,h,draw){
  ctx.save();ctx.scale(2,2);ctx.translate(x,y);ctx.beginPath();ctx.rect(0,0,w,h);ctx.clip();
  const grad=(colors,offset=0,end=w)=>{let g=ctx.createLinearGradient(offset,0,end,0);colors.forEach((c,i)=>g.addColorStop([0,.16,.34,.56,.81,1][i],c));return g};
  const box=(color,x,y,a,b)=>{ctx.fillStyle=color;ctx.fillRect(x,y,a,b)};
  // Integer scanlines keep every texel opaque or transparent at UV borders.
  function poly(color,...p){
   let ys=p.filter((_,i)=>i%2);
   for(let j=Math.max(0,Math.min(...ys)*2);j<Math.min(2*h,Math.max(...ys)*2);j++){
    let q=(j+.5)/2,cuts=[];
    for(let a=0,b=p.length-2;a<p.length;b=a,a+=2){
     let m=p[a+1],n=p[b+1];
     if((m>q)!=(n>q))cuts.push(Math.round(2*(p[a]+(p[b]-p[a])*(q-m)/(n-m))));
    }
    cuts.sort((a,b)=>a-b);
    for(let k=0;k<cuts.length;k+=2)box(color,cuts[k]/2,j/2,(cuts[k+1]-cuts[k])/2,.5);
   }
  }
  const diamond=(c,x,y,rx,ry)=>poly(c,x,y-ry,x+rx,y,x,y+ry,x-rx,y);
  const rim=(c,y,d,b)=>poly(c,0,y,w/2,y+d,w,y,w,y+b,w/2,y+d+b,0,y+b);
  draw(box,poly,diamond,rim,grad(steel),grad(gold),grad(blue),grad(hide),grad);
  ctx.restore()
 }
 for(let x of [0,32,64,96])panel(shell,x,32,32,32,(b,p,d,r,S,G,B,H,g)=>{
  b(ochre,0,8,32,5);b(G,0,7.5,32,4.5);b(sun,0,7.5,32,.75);b('#513724',0,12,32,1);
  if(x!==32){b(B,0,8.5,32,2.5);d(ochre,16,9.5,3.5,4);d(brass,16,9.5,3,3.5);d(sun,16,9,1.5,2);return}
  for(let a of [3,29]){
   p(ochre,a-2,12,a-1,7,a,5,a+1,7,a+2,12,a,14);
   d('#ffce58',a,9.5,1.5,4);d(sun,a,8.5,.5,2)
  }
  p(ochre,8,9,11,6,13,6,16,0,19,6,21,6,24,9,20,12,16,18,12,12);
  p(g(gold,9,23),9,9,12,7,14,6,16,.5,18,6,20,7,23,9,19,11,16,17,13,11);
  d(sun,16,9,4,6);d('#48311b',16,9,3.25,5);d('#11328e',16,9,2.75,4.5);
  p('#37acff',13.25,9,16,4.5,18.75,9,16,7.5);p('#2172df',16,7.5,18.75,9,16,13.5);
  d('#ccf9ff',15.5,7.5,.75,1.5)
 });
 for(let x of [80,112,176])panel(shell,x,64,x===176?16:32,16,(b,p,d,r,S)=>b(S,0,0,32,16));
 for(let [x,w] of [[64,16],[80,32],[112,16],[128,32]])panel(shell,x,80,w,48,(b,p,d,r,S,G,B,H,g)=>{
  b(ink,0,0,w,48);b(S,0,0,w,35);p(shade,0,15,6,23,6,36,0,36);p(shade,w,15,w-6,23,w-6,36,w,36);b(H,0,37,w,9);b(brass,0,37,w,1);
  if(w===16){b(B,3,0,10,34);b(seam,0,22,16,3);return}
  if(x===128){
   b(B,0,0,32,48);
   for(const a of [1,29])b(G,a,0,2,48);
   r(ink,0,6,4);r(G,0,6,2.5);r(sun,0,6,.5);
   // Heraldic lion rampant, facing left, with forked tail.
   const lion=g(gold,8,24);const emblem=(...points)=>p(lion,...points.map((v,i)=>Math.round((i%2?3+v*.85:5+v*.7)*2)/2));
   emblem(8,13,12,11,12,9,15,11,18,10,17,13,20,17,17,16,19,20,16,19,18,24,21,26,22,29,21,33,24,36,19,36,19,34,16,30,13,28,10,31,6,30,5,32,4,27,9,28,13,24,11,21,13,16,9,17,7,15);
   emblem(14,17,11,20,6,18,5,15,4,20,10,23,15,22);
   emblem(16,28,14,33,9,35,8,39,12,38,12,36,17,35,19,30);
   emblem(20,28,25,24,25,20,22,17,23,13,27,11,26,16,24,16,27,20,27,25,21,30);
   b(ink,12.5,14,1.5,1);r(G,41,4,2);r(sun,41,4,.5);return
  }
  // Broad articulated steel planes, shadow under each overlap.
  for(let y of [29,22]){r(seam,y,6,4);r(shade,y,6,2);r(white,y,6,.75)}
  p(B,0,0,32,0,27,6,16,12,5,6);
  p(ink,0,4,6,8,16,12,26,8,32,4,29,10,16,16,3,10);
  p(G,0,3,6,7,16,11,26,7,32,3,29,8,16,14,3,8);
  p(white,1,10,7,13,11,14,7,14);p('#aaa9c1',30,11,25,14,21,14);
  for(const [dy,size,col] of [[1,11,seam],[0,10.5,ochre],[0,9.5,g(gold,7,25)]]){
   let y=17+dy;
   p(col,16,y-size,19,y-3,16+size,y,19,y+3,16,y+size+2,13,y+3,16-size,y,13,y-3);
  }
  p(sun,16,7,16,17,6,17,13,14);p('#bd6618',16,17,25,17,19,20,16,28);
  d('#fff5ba',16,17,3,4);d('#f7b530',16,17,1.5,2);
  b(ochre,11,37,10,9);b(g(gold,11,21),11,36,10,9);b(ink,13,38,6,5);b('#2648a2',14,39,4,3);for(let x of [7,24]){b(ink,x,37,1,9);b('#b47648',x+1,37,1,8);d(brass,x-2,41,.75,.75)}
 });
 for(let i=0;i<4;i++){
  panel(shell,160+i*16,80,16,48,(b,p,d,r,S,G,B,H)=>{
   b(ink,0,0,16,41);b(B,0,0,16,26);b(S,0,0,16,18);
   for(let y of [14,7]){
    r(seam,y,3,4);r(G,y,3,y===7?2:1);r(sun,y,3,.5)
   }
   r(white,0,2,1);p(shade,0,1,3,4,3,7,0,6);p('#807e96',16,1,13,4,13,7,16,6);p('#ffffff',4,3,8,4,12,3,8,5);
   p('#0e1636',0,18,8,21,16,18,16,20,8,23,0,20);b(H,0,25,16,5);b('#b37640',2,25,1,4);d(brass,5,27,1,1);b(S,0,30,16,10);b(G,0,29,16,2);b(ochre,0,39,16,2);b(G,0,38,16,2);
   p(shade,0,31,3,32,3,38,0,38);p(shade,16,31,13,32,13,38,16,38);r(white,31,1,.5);if(i===1||i===0)d(sun,8,6,1,1)
  });
  panel(inner,16*i,80,16,48,(b,p,d,r,S,G,B,H)=>{
   b(ink,0,0,16,48);b(B,0,0,16,15);b(S,0,29,16,17);
   if(i===1){
    p(S,0,0,8,0,7,11,0,16);p(G,0,14,7,9,7,11,0,16);
    b(G,8,0,1.5,14);p(G,8,13,16,16,16,18,8,15);
    b(brass,14.5,4,1.5,9);b(brass,11,7,5,1.5);d(sun,15.5,8,1.5,2)
   }else {r(G,12,1,1.5)}
   if(i===3){b('#16152a',0,16,16,15);b(H,0,19,16,3);b(H,0,25,16,3);r(shade,29,1,1);return}
   if(i!==1){b(H,0,19,16,3);b(H,0,25,16,3);d(S,8,24,6,6);d(brass,8,24,1.5,1.5);return}
   p(ochre,0,22,8,18,16,22,15,28,8,33,1,28);
   p(G,0,22,8,18,16,22,15,27,8,32,1,27);
   p(S,2,23,8,20,14,23,13,27,8,30,3,27);
   p('#787794',8,20,14,23,13,27,8,30);p(white,2,23,8,20,8,21,3,24);
  });
  panel(shell,i*16,80,16,48,(b,p,d,r,S,G,B,H)=>{
   b(ink,0,35,16,13);b(S,0,34,16,11);
   r(ochre,34,-3,3);r(G,34,-3,2);r(sun,34,-3,.5);
   p(shade,0,37,3,38,3,41,0,42);p(shade,16,37,13,38,13,41,16,42);b(shade,0,40,16,2);b(white,0,41,16,1);b(G,0,44,16,1);
  });
 }
 panel(shell,32,64,16,16,(b)=>b(ink,0,0,16,16));
 panel(inner,16,64,32,16,(b,p,d,r,S,G,B)=>b(B,0,0,32,16));
 for(let x of [64,80,112,128])panel(inner,x,80,x===64||x===112?16:32,48,(b,p,d,r,S,G,B,H)=>{b(H,0,37,32,9);b(B,0,46,32,2)});
 if(tier===2)for(let x of [0,32,64,96])panel(shell,x,32,32,32,(b,p,d,r,S,G,B,H)=>{
   for(let a of [6,26]){d(ochre,a,9,2.5,4.5);d('#ffd165',a,8.5,2,4);d(sun,a,8,1,2)}
 });
 return [shell.canvas,inner.canvas]
}

