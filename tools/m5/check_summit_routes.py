"""Offline self-check in a disposable browser profile, no connection to the user's session."""
from pathlib import Path
import subprocess,tempfile
root=Path('review/m5/summit05').resolve()
page=(root/'walk.html').read_text(encoding='utf8')
import json,hashlib
doc=json.loads((root/'routes.json').read_bytes())
tracks=json.loads(page.split('const data=')[1].split(',el=id')[0])
assert len(tracks)==2
for floor,info in zip(doc['floors'],tracks):
    assert len(info['tracks'])==85
    for key,(start,steps) in info['tracks'].items():
        row=floor['routes'].get(key)
        path=[start]
        for c in steps:
            pos='NESWnesw0123'.index(c)
            dx,dz=[(0,-1),(1,0),(0,1),(-1,0)][pos%4]
            x,y,z=path[-1]
            path.append([x+dx,y+[0,1,-1][pos//4],z+dz])
        def verify(seq,r):
            assert len(seq)==r['steps']+1 and seq[0]==r['start'] and seq[-1]==r['end']
            assert hashlib.sha256(json.dumps(seq,separators=(',',':')).encode()).hexdigest()==r['sha256']
        if row:verify(path,row)
        else:
            i,j=map(int,key.split('-'))
            assert 1<=i<=10 and j in (0,11)
            city=path.index(floor['routes']['0-11']['start'])
            if j==11:verify(path[city:],floor['routes']['0-11'])
            else:assert city==len(path)-1
            out=path[:city+1][::-1]
            road=floor['routes'][f'0-{i}']
            verify(out[:road['steps']+1],road)
            if i<=6:verify(out[road['steps']:],floor['routes'][info['labels'][i].split(' · ')[0]])
            else:assert len(out)==road['steps']+1
        assert path[-1][::2]==info['pins'][int(key.split('-')[1])]
    for k in ['court','warden',*['zone'+str(i) for i in range(1,7)],*['B'+str(i) for i in range(1,5)]]:
        assert (root.parent/floor['world'][9:]/'frame04'/(k+'.png')).is_file()
check='''
<script>
let count=0
function ok(v){if(!v)throw Error('route '+count)}
for(const floor of ['fire','sky']){
 el(floor).click()
 for(let a=0;a<=10;a++){
 s.value=a;s.onchange()
 for(const b of Array.from(e.options)){
 e.value=b.value;e.onchange()
 ok(+bar.value===0 && el('step').textContent.startsWith('0 /'))
 el('next').click();ok(+bar.value===25)
 el('prev').click();ok(+bar.value===0)
 el('last').click()
 ok(+bar.value===path.length-1 && el('here').textContent===path.at(-1).join(' / '))
 ok(path.at(-1)[0]===d.pins[e.value][0] && path.at(-1)[2]===d.pins[e.value][1])
 ok(document.documentElement.scrollWidth<=document.documentElement.clientWidth)
 count++
 }
 }
}
ok(count===170)
parent.document.body.textContent='routes-ok-'+innerWidth;
</script>'''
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
        assert result.returncode==0 and f'<body>routes-ok-{width}<'.encode() in result.stdout
