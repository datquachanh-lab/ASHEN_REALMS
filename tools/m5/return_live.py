"""Perform one no-login survey on the stopped 9-world towncity sandbox."""
from town_accept import *
import subprocess, socket, sqlite3, hashlib
work=c.dst/'walk05'
candidate=c.pf.sandbox/'m4_townwalk05/target/AshenRPG.jar'
plugins=c.server/'plugins'
db=plugins/'AshenRPG/ashen_realms.db'
def snapshot():
    assert db.is_file() and not list(db.parent.glob('*.db-*'))
    con=sqlite3.connect(db.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)
    try:
        assert con.execute('pragma integrity_check').fetchall()==[('ok',)]
        rows=list(con.iterdump())
        return hashlib.sha256('\n'.join(rows).encode()).hexdigest()
    finally:con.close()
def run(nexus=False,stone=False,fusion=False,star=False):
    version='12' if star else '10' if fusion else '09' if stone else '07' if nexus else '05'
    work=c.dst/('walk'+version)
    candidate=c.pf.sandbox/('m4_townwalk'+version)/'target/AshenRPG.jar'
    name='StarProbe' if star else 'FusionProbe' if fusion else 'StoneProbe' if stone else 'NexusProbe' if nexus else 'ReturnProbe'
    assert c.verify('fit','false')==read(root/'towns.json')['worlds']
    assert not work.exists() and not list(c.server.rglob('playerdata/*.dat'))
    with socket.socket() as sock:sock.bind(('127.0.0.1',25755))
    if star:
        assert c.pf.sha(candidate)==read(root.parent/'summit05/guardian-offline.json')['jar']
        assert c.pf.sha(c.dst/'walk10/fit.log')==read(root/'fusion-paper.json')['files']['fit.log']
    elif fusion:
        assert c.pf.sha(candidate)==read(root/'fusion-offline.json')['jar']
        assert c.pf.sha(c.dst/'walk09/fit.log')==read(root/'stone-paper.json')['files']['fit.log']
    elif stone:
        assert c.pf.sha(candidate)==read(root/'stone-offline.json')['jar']
        assert c.pf.sha(c.dst/'walk07/fit.log')==read(root/'nexus-paper.json')['files']['fit.log']
    elif nexus:
        assert c.pf.sha(candidate)==read(root/'nexus-offline.json')['jar']
        assert c.pf.sha(c.dst/'walk05/fit.log')==read(root/'return-paper.json')['files']['fit.log']
    else:assert c.pf.sha(candidate)==read(root/'guardian-return.json')['jar']=='9178839FDB53D5419A614949EAEE5A48EBADB6EF06A82E4E054D100C262B1773'.lower()
    old=plugins/'AshenRPG.jar'
    resident=plugins/'ResidentProbe.jar'
    assert c.pf.sha(old)==c.pf.sha(jar) and c.pf.sha(resident)==read(root/'towns.json')['sha'][resident.name]
    assert set(p.name for p in plugins.glob('*.jar'))=={old.name,resident.name,'BetterModel-2.2.0-paper.jar','ColdMapProbe.jar','ValtheraVisuals.jar'}
    before=snapshot()
    out=work/'classes'
    out.mkdir(parents=True)
    args=(c.dst/'resident.args').read_text().splitlines()[:7]
    args[4]=args[4].replace(old.as_posix(),candidate.as_posix())
    assert candidate.as_posix() in args[4]
    args[6]='"'+out.as_posix()+'"'
    argfile=work/'probe.args'
    source=Path('tools/m5')/(name+'.java')
    argfile.write_text('\n'.join(args+['review/m4/probe/BossHealthProbe.java',source.as_posix()]))
    subprocess.run(['javac','@'+str(argfile)],check=True)
    (out/'plugin.yml').write_text(f'name: {name}\nversion: "1"\napi-version: "1.21.4"\nmain: qa.{name}\ndepend: [AshenRPG, ValtheraVisuals]\n')
    probe=plugins/(name+'.jar')
    subprocess.run(['jar','cf',str(work/probe.name),'-C',str(out),'.'],check=True)
    shutil.copyfile(c.dst/'hosts',work/'hosts')
    c.dst=work
    log=work/'fit.log'
    old.rename(work/old.name)
    try:
        resident.rename(work/resident.name)
        shutil.copyfile(candidate,old)
        shutil.copyfile(work/probe.name,probe)
        assert c.pf.sha(old)==c.pf.sha(candidate)
        assert c.boot(False,fit=True)==read(root/'towns.json')['worlds']
    finally:
        if not log.exists() or 'All dimensions are saved' in log.read_text(errors='replace'):
            if probe.exists():probe.rename(work/'ran-probe.jar')
            if old.exists():old.rename(work/'ran-core.jar')
            (work/old.name).rename(old)
            if (work/resident.name).exists():(work/resident.name).rename(resident)
    assert c.pf.sha(old)==c.pf.sha(jar) and before==snapshot()
    text=log.read_text(errors='replace')
    assert ('survey-ended star=140' if star else 'survey-ended fusion=48' if fusion else 'survey-ended stone=350' if stone else 'survey-ended nexus=80' if nexus else 'survey-ended return=7 pads=35 modes=70') in text and 'survey-error' not in text
    tag='star-ok ' if star else 'fusion-ok ' if fusion else 'stone-ok ' if stone else 'nexus-ok ' if nexus else 'return-ok '
    rows=[s.split(tag)[1].split() for s in text.splitlines() if tag in s]
    assert not list(c.server.rglob('playerdata/*.dat'))
    if star:assert len(rows)==len({tuple(r[:3]) for r in rows})==140
    elif fusion:assert len(rows)==len({tuple(r[:3]) for r in rows})==48
    elif stone:assert len(rows)==len({(r[0],r[1]) for r in rows})==350
    else:assert len(rows)==len(set(r[0 if nexus else 2] for r in rows))==(8 if nexus else 7)
    result=dict(scope='Paper 1.21.4, real inventory and item meta, synthetic balances and effective gear, no player callbacks' if fusion else 'Paper 1.21.4, synthetic XZ, real blocks / menu, no players',visits=rows,dbLogicalHash=before,
                files={p.name:c.pf.sha(p) for p in (log,probe.parent/'.paper-remapped/AshenRPG.jar',work/'ran-core.jar',work/'ran-probe.jar',source)})
    path=root.parent/'summit05/guardian-paper.json' if star else root/('fusion-paper.json' if fusion else 'stone-paper.json' if stone else 'nexus-paper.json' if nexus else 'return-paper.json')
    with path.open('x') as f:json.dump(result,f,indent=2)
    print('Verified',len(rows),rows[:2])
if __name__=='__main__' and sys.argv[1:]==['--localhost']:run()
if __name__=='__main__' and sys.argv[1:]==['--nexus']:run(True)
if __name__=='__main__' and sys.argv[1:]==['--stone']:run(stone=True)
if __name__=='__main__' and sys.argv[1:]==['--fusion']:run(fusion=True)
if __name__=='__main__' and sys.argv[1:]==['--star']:run(star=True)
