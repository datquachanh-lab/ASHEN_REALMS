from pathlib import Path
import tempfile, subprocess, re, json, html, sys
d=Path(__file__).resolve().parent
chrome = sys.argv[1] if len(sys.argv)>1 else r'C:\Program Files\Google\Chrome\Application\chrome.exe'
code=(d/'index.html').read_text('utf8')
check="""<script>
window.onload=async()=>{
let over=new Set(),n=0,bad=[],icons=new Set();
try{
 for(let nav of $('nav').children){
  nav.click();
  for(let opt of $('recipe').options){
   $('recipe').value=opt.value;
   $('recipe').dispatchEvent(new Event('change'));
   for(let obj of document.querySelectorAll('main,section,article,label,.well,nav,select,input,.row,.tools')){
    if(obj.getBoundingClientRect().right>innerWidth+1||obj.scrollWidth>obj.clientWidth+1)over.add(obj.id||obj.className||obj.tagName);
   }
   if(!$('forge').innerText.includes(opt.text))bad.push(opt.text);
   n++;
  }
  for(let img of document.images){if(img.src)icons.add(img.src)}
 }
 let images=[...icons].map(src=>{let im=new Image();im.src=src;return im});
setTimeout(()=>parent.document.body.innerText=JSON.stringify({width:innerWidth,n,over:[...over],bad,icons:images.filter(i=>i.naturalWidth>0).length}),500);
}catch(e){document.body.innerText=String(e)}
}
</script>"""
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
 p=Path(tmp)/'test.html'
 p.write_text(code.replace('</html>',check+'</html>'),'utf8')
 src=html.escape(p.read_text('utf8'),quote=True)
 for w in [320,360,1280]:
  p.write_text(f'<iframe width="{w}" height="850" srcdoc="{src}"></iframe>','utf8')
  proc=subprocess.run([chrome,'--headless','--disable-background-networking','--disable-component-update','--no-first-run','--disable-sync','--host-resolver-rules=MAP * ~NOTFOUND','--user-data-dir='+tmp+'/tmpchrome','--hide-scrollbars','--window-size=1400,850','--virtual-time-budget=5000','--dump-dom',p.as_uri()],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30)
  proc.check_returncode()
  body=re.search(rb'<body>({[^<]+})</body>',proc.stdout)
  if not body:
   raise RuntimeError(f'No layout result for {w}px')
  result=json.loads(body.group(1))
  print(result)
  if result != dict(width=w,n=126,over=[],bad=[],icons=21):
   raise RuntimeError(f'Layout check failed for {w}px')
