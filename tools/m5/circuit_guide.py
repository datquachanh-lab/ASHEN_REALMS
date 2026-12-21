"""Build a self-contained guide from the verified 16-leg trace."""
import json
from pathlib import Path
from itertools import groupby
from html import escape
import xml.etree.ElementTree as ET

root=Path('review/m5/summit05')
data=json.loads((root/'circuit.json').read_bytes())
legs=data['legs']
cfg=Path('src/main/resources/config')
towns=json.loads((cfg/'town_walk_v4.json').read_bytes())
def plaza(name):
    return dict(x=-60,z=-60,tiles=(cfg/name).read_text().splitlines())
hub=plaza('nexus_walk_v4.txt')
towns.append(plaza('eternal_walk_v5.txt'))
names=['Valthera','Sylvaris','Khazrund','Drak’Gor','Noctharis','Draconis','Aetherion','Eternal Nexus']
labels=['01','02','03','04','05','06','07','✦']
def xyz(coords):return ' / '.join(map(str,coords))
def map_svg(t,grid,title):
    path=t['path']
    x0,z0=grid['x'],grid['z']
    w=len(grid['tiles'][0]);h=len(grid['tiles'])
    assert w==h
    a,b=path[0]
    x,_,z=t['gate']
    s=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0-1} {z0-1} {w+2} {w+2}" role="img"><title>{escape(title)}</title>']
    d=[]
    for j,line in enumerate(grid['tiles']):
        start=x0
        for value,group in groupby(line):
            n=len(list(group))
            if value=='.':d.append(f'M{start} {j+z0}h{n}v1h-{n}Z')
            start+=n
    s.append('<path fill="#254745" d="'+''.join(d)+'"/>')
    for i in range(x0,x0+w):
        if i%10==0:s.append(f'<path stroke="#41635f" stroke-width=".14" d="M{i} {z0}v{h}"/>')
    for j in range(z0,z0+h):
        if j%10==0:s.append(f'<path stroke="#41635f" stroke-width=".14" d="M{x0} {j}h{w}"/>')
    if grid is hub:
        for n in range(8):
            i,_,j=legs[2*n]['gate']
            s.append(f'<rect x="{i-1}" y="{j-1}" width="3" height="3" fill="#917555"/>')
            s.append(f'<text x="{i+.5}" y="{j+(7 if j>0 else -4)}" text-anchor="middle" font-size="3.3" fill="#ffdfa0">{labels[n]}</text>')
    points=' '.join(f'{i+.5},{j+.5}' for i,j in path)
    s.append(f'<polyline points="{points}" stroke="#ffcf70" stroke-linejoin="round" stroke-width="1.25" fill="none"/>')
    s.append(f'<circle cx="{a+.5}" cy="{b+.5}" r="1.7" fill="#7efce0" stroke="#102425" stroke-width=".5"/>')
    s.append(f'<rect x="{x-1}" y="{z-1}" width="3" height="3" fill="#ffd47e" stroke="#fff4c4" stroke-width=".6"/>')
    s.append(f'<text x="{x0+4}" y="{z0+7}" font-size="4" fill="#eff5e6">↑ BẮC</text></svg>')
    svg=''.join(s)
    ET.fromstring(svg)
    return svg
def card(t,grid,heading,arrival):
    x,y,z=t['gate']
    side='nam' if t['path'][-1][1]<z else 'bắc'
    path=t['path']
    directions={(0,1):'Nam',(0,-1):'Bắc',(-1,0):'Tây',(1,0):'Đông'}
    steps=[directions[(i-a,j-b)] for (a,b),(i,j) in zip(path,path[1:])]
    assert len(steps)==t['steps'] and steps[-1].lower()==side
    moves=' · '.join(f'{key} {len(list(group))}' for key,group in groupby(steps))
    return f"""<article><h3>{heading} <small>{t['steps']} bước</small></h3>{map_svg(t,grid,heading)}
    <dl><dt>● Xuất phát</dt><dd>{xyz(t['start'])}</dd><dt>◆ Tâm cổng</dt><dd>{xyz(t['gate'])}</dd>
    <dt>Đáp ở {arrival}</dt><dd>{xyz(t['arrival'][1:])}</dd></dl><p>{moves}</p></article>"""
parts=['''<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Cổng Thất Giới · Summit V5</title>
<style>
*{box-sizing:border-box}html{scroll-padding-top:95px}body{max-width:1050px;margin:auto;padding:24px;background:#0e1e21;color:#f8edcf;font:16px/1.6 system-ui}
header{color:#eaba76;letter-spacing:.14em;font-size:13px}h1,h2{font: bold 2.35rem Georgia,serif;margin:.45em 0}h2{font-size:1.85rem}
nav{position:sticky;top:0;display:flex;gap:6px;background:#0e1e21;padding:12px 0;overflow:auto}
a{color:#ffe1a1}nav a{border:1px solid #647269;padding:.35em .8em;text-decoration:none;border-radius:5px;white-space:nowrap}nav a:hover,nav a:focus{background:#274846}
section{border-top:1px solid #516965;margin-bottom:32px}section:target h2,small{color:#ffcf70}small{float:right}
article{border:1px solid #36514e;background:#13282a;padding:16px;border-radius:12px;min-width:0}
div{display:grid;grid-template-columns:1fr 1fr;gap:16px}svg{width:100%;display:block;background:#0b1c1f}h3{margin:0 0 12px;font-size:1rem}
dl{display:grid;grid-template-columns:auto auto;font-size:15px}dd{text-align:right;font-variant-numeric:tabular-nums;margin:0}dt:first-child{color:#7efce0}dt:nth-child(3){color:#ffcf70}
p,footer{color:#b8ceca}article p{margin:0;font-size:14px}@media(max-width:720px){body{padding:12px}div{grid-template-columns:1fr}}@media print{nav{display:none}section{break-inside:avoid}}
</style><header>ASHEN REALMS　/　SUMMIT V5</header><h1>Cổng Thất Giới</h1>
<p>Đi từ tâm Nexus đến Valthera, sau đó trở về Nexus trước mỗi chặng. Khi đã đủ bảy ấn, hãy kiểm tra điều kiện tới Eternal Nexus. Dùng <b>/ashen tower</b> để xem hướng dẫn trong game.</p>
<p>Đọc tọa độ theo X / Y / Z. Đi từ chấm xanh đến mép nền vàng. Mỗi bước là một khối ngang. Bản đồ dùng lưới chỉ dẫn của Core. Đường vàng là một lối đã kiểm trên Paper, có thể khác đường sáng trong game.</p><nav>''']
for k in range(8):parts.append(f'<a href="#leg{k}">{labels[k]} {names[k]}</a>')
parts.append('</nav>')
for k,name in enumerate(names):
    parts.append(f'<section id="leg{k}"><h2>{labels[k]}　{name}</h2><div>')
    parts.append(card(legs[k*2],hub,'Từ Nexus',name))
    parts.append(card(legs[k*2+1],towns[k],'Đường về','Nexus'))
    parts.append('</div></section>')
parts.append(f"""<footer>Paper 1.21.4 · {data['steps']} bước · {data['columns']} cột khối đối chiếu với ZIP. Đây là phép đo địa hình, chưa thử dịch chuyển bằng người chơi thật. <a href="circuit.json">Dữ liệu gốc</a></footer></html>""")
html=''.join(parts)
assert html.count('<svg ')==16 and html.count('<article>')==16
target=root/'circuit.html'
if target.exists():assert target.read_text(encoding='utf8')==html
else:target.write_bytes(html.encode('utf8'))
