"""Use the stopped economy sandbox. Preserve the entire prior data directory and restore it after shutdown."""
from pathlib import Path
import sys,shutil,json,subprocess,uuid,socket,zipfile
sys.path.insert(0,str(Path('tools/m5').resolve()))
from town_accept import c,root,read
assert __debug__ and sys.argv[1].isalnum()
old=c.pf.sandbox/'m4_townwalk17/economy'
work=c.pf.sandbox/'m4_townwalk22'/('paper-'+sys.argv[1])
candidate=work.parent/'target/AshenRPG.jar'
c.server=server=old/'server'
plugins=server/'plugins'
docs=Path('review/m4')
prior=read(docs/'economy-paper.json')
sha=c.pf.sha
assert sha(candidate)=='d58d80dc6070d36dafba1951aab64c17b2e24928f7399e02127a53e032778f80'
with zipfile.ZipFile(candidate) as z:
    classes=work.parent/'target/classes'
    files=list((classes/'com/ashenrealms/rpg').rglob('*.class'))
    assert len(files)>=754 and all(z.read(f.relative_to(classes).as_posix())==f.read_bytes() for f in files)
assert all(sha(f)==sha(work.parent/f) for f in [Path('pom.xml'),*(p for p in Path('src').rglob('*') if p.is_file())])
assert sha(server/'paper-1.21.4.jar')==prior['paper']
assert sha(plugins/'AshenRPG.jar')==prior['jar']
assert sha(plugins/'AshenRPG/ashen_realms.db')==prior['runs'][-1]['db']
fixture=c.pf.sandbox/'m4_trade/gate-input'
seed=old/'warm/after.db'
assert sha(seed)==prior['runs'][-1]['db']
assert not list(seed.parent.glob('fixture.db-*')) and not list(plugins.rglob('*.db-*'))
assert not list(server.rglob('playerdata/*.dat')) and shutil.disk_usage(server).free>1450000000
assert {p.name for p in plugins.glob('*.jar')}=={'AshenRPG.jar','ColdMapProbe.jar','EconomyProbe.jar','BetterModel-2.2.0-paper.jar','ValtheraVisuals.jar'}
with socket.socket() as sock:sock.bind(('127.0.0.1',25755))
c.dst=old/'warm'
assert c.verify('fit','false')==read(root/'towns.json')['worlds']
test=server/'mini22'
assert not test.exists()
out=work/'classes'
out.mkdir(parents=True)
args=(old/'probe.args').read_text().splitlines()[:7]
args[4]=args[4].replace((old.parent/'target/AshenRPG.jar').as_posix(),candidate.as_posix())
assert candidate.as_posix() in args[4]
args[6]='"'+out.as_posix()+'"'
probe=docs/'probe/MiniHintProbe.java'
shutil.copyfile(probe,work/probe.name)
(work/'probe.args').write_text('\n'.join(args+['review/m4/probe/BossHealthProbe.java',probe.as_posix()]))
subprocess.run(['javac','-encoding','UTF-8','@'+str(work/'probe.args')],check=True)
(out/'plugin.yml').write_text('name: MiniHintProbe\nversion: "1"\napi-version: "1.21.4"\nmain: qa.MiniHintProbe\ndepend: [AshenRPG, ValtheraVisuals]\n')
subprocess.run(['jar','cf',str(work/'MiniHintProbe.jar'),'-C',str(out),'.'],check=True)
cfg=plugins/'AshenRPG'
staged=work/'new-data'
shutil.copytree(cfg,staged,ignore=shutil.ignore_patterns('*.db','character_recovery*'))
shutil.copyfile(seed,staged/'ashen_realms.db')
info=work/'case'
info.mkdir()
shutil.copyfile(fixture/'owners.txt',info/'owners.txt')
assert (info/'owners.txt').read_text().splitlines()==prior['ownerIds']
backup=work/'prior'
backup.mkdir()
safe=True
try:
    for name in ['AshenRPG','AshenRPG.jar','EconomyProbe.jar']:(plugins/name).rename(backup/name)
    staged.rename(cfg)
    info.rename(test)
    shutil.copyfile(candidate,plugins/'AshenRPG.jar')
    shutil.copyfile(work/'MiniHintProbe.jar',plugins/'MiniHintProbe.jar')
    assert sha(cfg/'ashen_realms.db')==sha(seed)
    for label in ['fresh']:
        c.dst=work/label
        c.dst.mkdir()
        shutil.copyfile(old/'hosts',c.dst/'hosts')
        warm=label=='warm'
        if warm:(test/'restart').touch(exist_ok=False)
        assert sha(plugins/'AshenRPG.jar')==sha(candidate)
        safe=False
        try:
            assert c.boot(False,fit=True)==read(root/'towns.json')['worlds']
        finally:
            log=c.dst/'fit.log'
            text=log.read_text(errors='replace') if log.exists() else ''
            safe='All dimensions are saved' in text and not list(cfg.glob('*.db-*'))
        assert safe and 'survey-error' not in text and text.count('survey-ended mini hints=2800')==1
        shutil.copyfile(cfg/'ashen_realms.db',c.dst/'after.db')
finally:
    if safe:
        if test.exists():test.rename(info)
        if (plugins/'MiniHintProbe.jar').exists():(plugins/'MiniHintProbe.jar').rename(work/'ran.jar')
        for p in list(backup.iterdir()):
            dest=plugins/p.name
            if dest.exists():dest.rename(work/('ran-'+p.name))
            p.rename(dest)
assert sha(cfg/'ashen_realms.db')==prior['runs'][-1]['db'] and sha(plugins/'AshenRPG.jar')==prior['jar']
print('restored',sha(cfg/'ashen_realms.db'))
