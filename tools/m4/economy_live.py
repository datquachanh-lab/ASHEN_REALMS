"""Two local boots on a separate nine-world sandbox. No client. No production inputs."""
from pathlib import Path
import sys,shutil,json,subprocess,sqlite3,uuid,socket
from contextlib import closing
sys.path.insert(0,str(Path('tools/m5').resolve()))
from town_accept import c,root,read,jar
assert __debug__
base=c.dst
source=c.server
work=c.pf.sandbox/'m4_townwalk17'/'economy'
server=work/'server'
plugins=server/'plugins'
candidate=work.parent/'target/AshenRPG.jar'
fixture=c.pf.sandbox/'m4_trade/gate-input'
seed=fixture/'fixture.db'
docs=Path('review/m4')
sha=c.pf.sha
assert sha(candidate)==read(docs/'vault-readback.json')['jar']
assert sha(seed)==read(docs/'trade-paper.json')['hashes']['.runtime_sandbox/m4_trade/gate-input/fixture.db']
assert not list(seed.parent.glob('fixture.db-*'))
assert not list(source.rglob('playerdata/*.dat')) and not any(p.is_symlink() or p.is_junction() for p in source.rglob('*'))
assert sha(source/'plugins/AshenRPG.jar')==sha(jar)
assert c.verify('fit','false')==read(root/'towns.json')['worlds']
resume=sys.argv[1:]==['--resume-path-check']
if resume:
    log=(work/'fresh/fit.log').read_text(errors='replace')
    assert 'cold-error java.lang.IllegalStateException: sandbox only' in log and 'All dimensions are saved' in log
    assert 'survey-ended' not in log and 'joined the game' not in log and not (work/'warm').exists()
    assert sha(plugins/'AshenRPG/ashen_realms.db')==sha(seed)
    assert not list(plugins.rglob('*.db-*')) and not list(server.rglob('playerdata/*.dat'))
    (work/'fresh').rename(work/'path-rejected')
    db=plugins/'AshenRPG/ashen_realms.db'
    test=server/'economy17'
else:
    assert not work.exists() and shutil.disk_usage(base).free>2_600_000_000
    with socket.socket() as sock:sock.bind(('127.0.0.1',25755))
    assert not list(source.rglob('*.db-*')) and (source/'eula.txt').read_text().strip().endswith('eula=true')
    out=work/'classes'
    out.mkdir(parents=True)
    args=(base/'resident.args').read_text().splitlines()[:7]
    args[4]=args[4].replace((source/'plugins/AshenRPG.jar').as_posix(),candidate.as_posix())
    assert candidate.as_posix() in args[4]
    args[6]='"'+out.as_posix()+'"'
    probe=docs/'probe/EconomyProbe.java'
    (work/'probe.args').write_text('\n'.join(args+['review/m4/probe/BossHealthProbe.java',probe.as_posix()]))
    subprocess.run(['javac','@'+str(work/'probe.args')],check=True)
    (out/'plugin.yml').write_text('name: EconomyProbe\nversion: "1"\napi-version: "1.21.4"\nmain: qa.EconomyProbe\ndepend: [AshenRPG, ValtheraVisuals]\n')
    shutil.copytree(source,server,ignore=shutil.ignore_patterns('logs','*.db','character_recovery*','ResidentProbe.jar','AshenRPG.jar','.paper-remapped','*.lock'))
    assert not list(server.rglob('*.db'))
    shutil.copyfile(base/'hosts',work/'hosts')
    shutil.copyfile(candidate,plugins/'AshenRPG.jar')
    db=plugins/'AshenRPG/ashen_realms.db'
    shutil.copyfile(seed,db)
    test=server/'economy17'
    test.mkdir()
    shutil.copyfile(fixture/'owners.txt',test/'owners.txt')
    ids=[str(uuid.uuid4()) for _ in range(4)]
    (test/'ids.txt').write_text('\n'.join(ids))
    assert sha(db)==sha(seed)
    subprocess.run(['jar','cf',str(plugins/'EconomyProbe.jar'),'-C',str(out),'.'],check=True)
    assert {p.name for p in plugins.glob('*.jar')}=={'ColdMapProbe.jar','EconomyProbe.jar','BetterModel-2.2.0-paper.jar','ValtheraVisuals.jar','AshenRPG.jar'}
assert server.resolve()==(c.pf.sandbox/'m4_townwalk17/economy/server').resolve()
assert sha(plugins/'ColdMapProbe.jar')==sha(source/'plugins/ColdMapProbe.jar')
cold=work/'map-check'
cold.mkdir()
src=Path('tools/m5/ColdMapProbe.java').read_text(encoding='utf8')
old='base.endsWith(Path.of(".runtime_sandbox","m4_towncity01","server"))'
assert src.count(old)==1
(cold/'ColdMapProbe.java').write_text(src.replace(old,'base.equals(Path.of("'+server.resolve().as_posix()+'"))'),encoding='utf8')
args=(work/'probe.args').read_text().splitlines()[:7]
args[6]='"'+cold.as_posix()+'"'
(work/'map.args').write_text(chr(10).join(args+[str((cold/'ColdMapProbe.java').as_posix())]))
subprocess.run(['javac','@'+str(work/'map.args')],check=True)
from zipfile import ZipFile
with ZipFile(plugins/'ColdMapProbe.jar') as z:(cold/'plugin.yml').write_bytes(z.read('plugin.yml'))
(plugins/'ColdMapProbe.jar').rename(work/'prior-map-check.jar')
subprocess.run(['jar','cf',str(plugins/'ColdMapProbe.jar'),'-C',str(cold),'.'],check=True)
c.server=server
for warm in (False,True):
    c.dst=work/('warm' if warm else 'fresh')
    c.dst.mkdir()
    shutil.copyfile(work/'hosts',c.dst/'hosts')
    if warm:(test/'restart').touch(exist_ok=False)
    assert sha(plugins/'AshenRPG.jar')==sha(candidate)
    assert c.boot(False,fit=True)==read(root/'towns.json')['worlds']
    log=(c.dst/'fit.log').read_text(errors='replace')
    assert 'survey-error' not in log and log.count('survey-ended economy warm='+str(warm).lower()+' owners=5 history=29')==1
    assert not list(db.parent.glob('*.db-*'))
    shutil.copyfile(db,c.dst/'after.db')
    with closing(sqlite3.connect((c.dst/'after.db').resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as conn:
        assert conn.execute('pragma integrity_check').fetchone()==('ok',)
        assert conn.execute("select count(*) from item_tx_ledger where state='DELIVERED'").fetchone()==(7,)
print('economy live finished')
