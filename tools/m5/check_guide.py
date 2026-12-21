"""Offline self-check in a disposable browser profile, no connection to the user's session."""
from pathlib import Path
import subprocess,tempfile
root=Path('review/m5/arrival01').resolve()
page=(root/'index.html').read_text(encoding='utf8')
check="""
<script>
function ok(v){if(!v)throw Error('bad guide')}
let count=0;
for(let n=0;n<8;n++){
 el('towns').children[n].click();
 const t=towns[n];
 for(let j=0;j<t.npc.length;j++){
  el('places').children[j].click();
  const v=t.npc[j];
  ok(el('person').textContent===v.name);
  ok(document.documentElement.scrollWidth<=document.documentElement.clientWidth);
  ok(v.path[0][0]===t.start[0]&&v.path[0][1]===t.start[2]);
  ok(v.path.at(-1)[0]===v.x&&v.path.at(-1)[1]===v.z);
  v.path.forEach(([x,z],i)=>{ok(t.tiles[z-t.b][x-t.a]==='1');if(i)ok(Math.abs(x-v.path[i-1][0])+Math.abs(z-v.path[i-1][1])===1)});
  count++;
 }
}
ok(count===30);
for(let i=0;i<4;i++){
 el('job').value=i;
 ['iron','moss','gold'].forEach((k,j)=>el(k).value=items[i][j+2]);
 el('gold').value--;el('gold').dispatchEvent(new Event('input',{bubbles:true}));
 ok(el('cost').textContent.endsWith('thiếu 1 vàng.'));
 el('gold').value++;el('gold').dispatchEvent(new Event('input',{bubbles:true}));
 ok(el('cost').textContent.endsWith('Đã đủ tài nguyên.'));
}
parent.document.body.textContent='guide-ok-'+innerWidth;
</script>"""
chrome=Path('C:/Program Files/Google/Chrome/Application/chrome.exe')
for width in [390,1280]:
    with tempfile.TemporaryDirectory(dir='.runtime_sandbox') as folder:
        base=Path(folder).resolve()
        html=base/'guide.html'
        import html as codec
        src=page.replace('<script>',"""<script>window.onerror=(m,s,l)=>parent.document.body.textContent='error-'+m+'-'+l+'-'+document.documentElement.scrollWidth+'-'+innerWidth;</script><script>""").replace('</html>',check+'</html>')
        html.write_text(f'<!doctype html><meta charset="utf-8"><iframe width="{width}" height="900" srcdoc="{codec.escape(src)}"></iframe>',encoding='utf8')
        result=subprocess.run([str(chrome),'--headless','--disable-gpu','--no-first-run','--disable-background-networking','--disable-component-update','--disable-sync','--host-resolver-rules=MAP * ~NOTFOUND','--user-data-dir='+str(base/'profile'),'--window-size='+str(width)+',900','--dump-dom',html.as_uri()],capture_output=True,timeout=35)
        print(result.returncode,result.stdout.split(b'<body>')[-1][:100])
        assert result.returncode==0 and f'<body>guide-ok-{width}<'.encode() in result.stdout
