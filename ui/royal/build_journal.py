from pathlib import Path as P
import subprocess,hashlib,zipfile,tempfile,shutil
d=P(__file__).resolve().parent
src=d/'AshenRoyalForge.zip'
assert hashlib.sha1(src.read_bytes()).hexdigest()=='acd534aab715db203e342fec560a8ba3028eede7'
with tempfile.TemporaryDirectory() as temp:
 w=P(temp)
 for n in ['panel.png','atlas.png']:shutil.copyfile(d/n,w/n)
 code=(d/'ForgeArt.java').read_text(encoding='utf8')
 assert code.count('case 3 -> new int[]{13,19')==1
 code=code.replace('case 3 -> new int[]{13,19','case 3 -> new int[]{4,19')
 code=code.split(' public static void main(')[0]+''' public static void main(String[] args)throws Exception{
   plate=ImageIO.read(new File("panel.png"));icons=ImageIO.read(new File("atlas.png"));
   page(3,false);cut(3);save("page3",out);
 }
}
'''
 (w/'ForgeArt.java').write_text(code,encoding='utf8')
 subprocess.run(['java','-Djava.awt.headless=true','-Dfile.encoding=UTF-8','ForgeArt.java'],cwd=w,check=True)
 with zipfile.ZipFile(src) as z:before={n:z.read(n) for n in z.namelist()}
 new=before.copy()
 for i in range(12):
  n=f'assets/ashen/textures/font/bg3_{i}.png'
  new[n]=(w/'draw'/P(n).name).read_bytes()
 changed={n for n in new if new[n]!=before[n]}
 print(changed)
 assert changed=={f'assets/ashen/textures/font/bg3_{i}.png' for i in [1,2,5,6]}
 out=d/'AshenRoyalJournal.zip'
 with zipfile.ZipFile(out,'w') as z:
  for n,b in sorted(new.items()):z.writestr(zipfile.ZipInfo(n),b,compress_type=zipfile.ZIP_DEFLATED)
 print(hashlib.sha1(out.read_bytes()).hexdigest())
