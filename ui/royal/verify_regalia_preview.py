from pathlib import Path
import tempfile,subprocess,re
here=Path(__file__).resolve().parent
script="""(async()=>{
 try {
 let count=0, skins=new Set(), outfits=new Set(), noArmor=new Set();
 const pixels=()=>{let d=c.getImageData(0,0,660,500).data,h=0;for(let i=0;i<d.length;i+=16)h=Math.imul(h^d[i]^d[i+1]<<8^d[i+2]<<16,16777619);return h};
 for(const race of controls.race.options){
  controls.race.value=race.value;
  for(const role of controls.role.options){
   controls.role.value=role.value;
   for(const tier of controls.tier.options){
    controls.tier.value=tier.value;
    await draw();outfits.add(pixels());count++;
   }
  }
 }
 for(const id of ['head','chest','legs','feet'])controls[id].checked=false;
 for(const race of controls.race.options)for(const gender of controls.gender.options)for(const arms of controls.arms.options)for(const role of controls.role.options){
   for(let [id,opt] of Object.entries({race,gender,arms,role}))controls[id].value=opt.value;
   await draw();skins.add(pixels());count++;
 }
 const toggles=new Set([pixels()]);
 for(const id of ['head','chest','legs','feet']){controls[id].checked=true;await draw();toggles.add(pixels());controls[id].checked=false;}
 document.body.textContent='CHECK '+[count,outfits.size,skins.size,toggles.size].join('/');
 }catch(e){document.body.textContent='ERROR '+String(e)}
})();"""
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
 p=Path(tmp)/'check.html'
 p.write_text((here/'Regalia.html').read_text('utf8').replace(';draw();\n</script>', ';'+script+'\n</script>'),encoding='utf8')
 proc=subprocess.run([r'C:\Program Files\Google\Chrome\Application\chrome.exe','--headless','--disable-background-networking','--disable-component-update','--no-first-run','--disable-sync','--host-resolver-rules=MAP * ~NOTFOUND','--user-data-dir='+tmp+'/tmpchrome','--virtual-time-budget=45000','--dump-dom',p.as_uri()],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=45)
 proc.check_returncode()
 if b'CHECK 308/196/112/5</body>' not in proc.stdout:raise RuntimeError(proc.stdout[-180:])
 print('308 previews, 196 distinct outfits, 112 class skins, 5 toggle states')

