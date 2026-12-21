// Golden wing inlays at the wrists, knee cabochon and articulated toe cap.
if(tier===2)for(let i=0;i<4;i++){
 panel(shell,160+i*16,80,16,48,(b,p,d,r,S,G,B)=>{
  r(ochre,32,3,2);r(G,32,3,1);r(sun,32,3,.5);
  if(i===1||i===0){d(ochre,8,34,3,4);d(G,8,33.5,2.5,3.5);d(B,8,33.5,1.5,2);d('#92edff',8,33,.5,1)}
 });
 panel(inner,16*i,80,16,48,(b,p,d,r,S,G,B)=>{
  if(i===1){d(ochre,8,25,3.5,5);d(G,8,24.5,3,4.5);d(B,8,24.5,2,3);d('#9be2ff',7.5,24,1,1.5)}
  else r(G,18,1,1);
 });
 panel(shell,16*i,80,16,48,(b,p,d,r,S,G,B)=>{
  r(ochre,40,-2,2);r(G,40,-2,1);
  if(i===1){d(ochre,8,39,3,3.5);d(G,8,38.5,2.5,3);d(sun,8,38,1,1.5)}
 });
}
