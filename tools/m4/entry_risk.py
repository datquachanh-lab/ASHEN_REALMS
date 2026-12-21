"""Aetherion entry risk projection. No changes to the packaged game."""
from pathlib import Path
import subprocess, hashlib, csv, json, tempfile
if not __debug__:raise RuntimeError("checks required")
root=Path.cwd()
base=root/'.runtime_sandbox/m4_trail_walk'
jar=base/'target/AshenRPG.jar'
review=root/'review/m4'
source=root/'tools/m4/EntryRisk.java'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(jar)=='e0e779629071afaecb4304335be5913280a6617de4dd05cdd1baf283410a6188'
import math,zipfile,collections,sys
with zipfile.ZipFile(jar) as archive:
    monsters=json.loads(archive.read('config/tower_mobs.json'))
    areas={str(r['zone']):r for r in json.loads(archive.read('config/terrain_v4.json')) if r['floor']==7}
    for name in ('items','runes','classes','stats','races','skills'):
        file='config/'+name+'.yml'
        assert archive.read(file)==(base/'src/main/resources'/file).read_bytes()==(root/'src/main/resources'/file).read_bytes()
args=(base.parent/'m4_supply/fixture.args').read_text()
deps=[d for d in args.split('"')[1].split(';')[3:] if d]
assert all('.m2/' in dep.replace('\\','/') for dep in deps)
with tempfile.TemporaryDirectory(dir=base,prefix='journey_') as folder:
    work=Path(folder)
    cp=work/'cp.args'
    cp.write_text('-cp\n"'+work.name+';target/AshenRPG.jar;'+';'.join(deps)+'"\n')
    subprocess.run(['javac','-encoding','UTF-8','-proc:none','@'+str(cp),'-d',work,source],cwd=base,check=True)
    for name in ('a','b'):
        subprocess.run(['java','-Xmx384m','@'+str(cp),'com.ashenrealms.rpg.world.valthera.EntryRisk',work/name,review/'terrain-v4'],cwd=base,check=True)
    assert sha(work/'a')==sha(work/'b')
    data=(work/'a').read_text(encoding='utf8')

rows=list(csv.DictReader(data.splitlines(),delimiter='\t'))
groups=collections.defaultdict(list)
for r in rows:
    a=lambda k:float(r[k])
    defense=a('def') if r['type']=='PHYSICAL' else a('res')
    d=max(1,a('base')*a('scale')/a('hits')*max(.20,150/(150+defense)))*a('hits')
    s=a('power')*(1+.025*a('str'))*a('multiplier')*max(.20,150/(150+a('mobDef')))
    assert abs(d-a('direct'))<.000001 and abs(s-a('primary'))<.000001
    assert d>0 and s>0 and a('hp')>0 and a('mobHp')>0
    r['n']=math.ceil(a('mobHp')/s)
    assert abs(1/(1+.45*a('agi')/(a('agi')+150))-a('cadence'))<1e-7
    r['seconds']=(r['n']-1)*a('cadence')
    r['hit']=100*d/a('hp')
    groups[r['race'],int(r['mask']),r['zone'],r['rank']].append(r)
assert len(groups)==7*16*2*2
assert len(rows)==6048 and all(r['type']=='PHYSICAL' for r in rows)
assert {int(r['mask']) for r in rows}==set(range(16))
assert {r['race'] for r in rows}==set("HUMAN HIGH_ELF DWARF DRAKARI BEASTFOLK UMBRAKIN SERAPHIM".split())
assert all(r['seconds']>6 for r in rows)
summary=['race\tmask\tzone\trank\tmaxHP\tDEF\tRES\tminBasic\tmaxBasic\tmaxDirectPct\tworstMob\tlevel\tmove\tmaxBasicMob\tminSeconds\tmaxSeconds']
for (race,m,z,rank),g in sorted(groups.items()):
    assert {r['mob'] for r in g}=={r['mob'] for r in groups['HUMAN',0,z,rank]}
    assert len(set(r['mob'] for r in g))==(4 if rank=='NORMAL' else 1)
    ix=lambda r:(r['mob'],r['mobLevel'],r['move'])
    assert len(set(map(ix,g)))==len(g)
    assert set(map(ix,g))==set(map(ix,groups['HUMAN',0,z,rank]))
    for mob in {r['mob'] for r in g}:
        mcfg=monsters[mob]
        assert mcfg['floor']==7 and mcfg['tier']==rank
        area=areas[z]
        assert (mob==area['elite'])==(rank=='ELITE')
        valid=range(max(area['low'],mcfg['minLevel']),min(area['high'],mcfg['maxLevel'])+1)
        assert {int(r['mobLevel']) for r in g if r['mob']==mob}==set(valid)
    b=max(g,key=lambda r:r['hit'])
    w=max(g,key=lambda r:r['n'])
    fields=[race,m,z,rank,b['hp'],b['def'],b['res'],min(r['n'] for r in g),w['n'],round(b['hit'],4),b['mob'],b['mobLevel'],b['move'],w['mob'],round(min(r['seconds'] for r in g),3),round(max(r['seconds'] for r in g),3)]
    summary.append('\t'.join(map(str,fields)))
    if race=='HUMAN' and m in [0,15]:print(*fields)
    for bit in [1,2,4,8]:
        if m&bit:continue
        more={ix(r):r for r in groups[race,m|bit,z,rank]}
        assert len(more)==len(g)
        for r in g:
            assert more[ix(r)]['hit']<=r['hit']+1e-8 and more[ix(r)]['n']<=r['n']
for m in [0,1,2,4,8,15]:
    q=[r for r in rows if int(r['mask'])==m]
    print(m,max(r['hit'] for r in q),max(r['n'] for r in q),max(r['n'] for r in q if r['rank']=='NORMAL'))
print(len(rows),len(summary)-1,set(r['type'] for r in rows),set(r['mobLevel'] for r in rows))
assert sys.argv[1:] in ([],['--write'])
for dest,body in [('entry-risk.tsv','\n'.join(summary)+'\n'),('entry-hits.tsv',data)]:
    if '--write' in sys.argv:(review/dest).write_bytes(body.encode())
    else:assert (review/dest).read_bytes()==body.encode()
