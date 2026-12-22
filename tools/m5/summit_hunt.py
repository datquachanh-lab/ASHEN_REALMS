"""Use only the offline Summit V5 staging server. Preserve its original database, config and plugin."""
from pathlib import Path
import sys,shutil,json,subprocess,socket,zipfile
from trail_paper import c,archive,out as summit,read
assert __debug__ and sys.argv[1].isalnum()
old=c.dst
server=c.server
plugins=server/'plugins'
prior=read(summit/'paper.json')
sha=c.pf.sha
assert sha(archive)==prior['archive']==c.manifest['sha256']
for key,h in prior['files'].items():
    if key.startswith('server/') or key.endswith('.log'):assert sha(old/key)==h
assert sha(plugins/'BetterModel-2.2.0-paper.jar')=='625b96e1e710c530656eba4973070b4433b349f4636c1fe92f4249d238ff83af'
assert sha(plugins/'ValtheraVisuals.jar')=='1171ceb6933b167d99298a0bf86d959114d4fef9e1b3437e4cf4ba678c99e912'
assert c.verify('restart','false')==prior['worlds']
layout=summit.parent/'arrival01/Town-V4-layouts.zip'
assert sha(layout)==prior['files'][layout.name]
with zipfile.ZipFile(layout) as z:
    for name in z.namelist():assert z.read(name)==(plugins/'AshenRPG'/name).read_bytes()
assert len(sys.argv) in (2,3)
mode=sys.argv[2] if len(sys.argv)==3 else 'hunt'
profiles={
    'direct':(45,'DirectTowerProbe','63 directions','19f7e868f1e410e77e4a1f3444b641e53ce961a21fb0e78e24f56c9dbf667cd3'),
    'economyvisit':(44,'EconomyVisitProbe','12 economy visits','02565b9c80174708e689fed70ab1e3683ae78e88266962b4d0c1a0c15799e968'),
    'tradevisit':(43,'TradeVisitProbe','4 trade visits','090ab64f645c8f894fa6865ba80c94f69b23bccd438f20284ba6a182d21f4472'),
    'partyStage':(42,'PartyStageProbe','21 stage pairs','538be694713eea4fe745284e3c97af478d520a5c2934ae40d41ce475afb7d511'),
    'partyLate':(42,'PartyLateProbe','7 mailbox cases','538be694713eea4fe745284e3c97af478d520a5c2934ae40d41ce475afb7d511'),
    'padclosed':(41,'EndlessPadProbe','35 pads','1b465eda2bb5e7ae8c0793d86258f79349292cdb1de3ffdd1ecfae2f56062b30'),
    'padopen':(41,'EndlessPadProbe','35 pads','1b465eda2bb5e7ae8c0793d86258f79349292cdb1de3ffdd1ecfae2f56062b30'),
    'historyread':(40,'ReceiptPageProbe','24 receipts','bf991db06389bb62285ea8eb07b865821ca3075b40d37ea78a6b7b529700aea0'),
    'history':(40,'ReceiptPageProbe','24 receipts','bf991db06389bb62285ea8eb07b865821ca3075b40d37ea78a6b7b529700aea0'),
    'keycheck':(36,'PartyKeyReadProbe','7 keys','b5add328dfd2260efea58564609ff80d2ae538af5b1219879c2e2adfd93bf252'),
    'keys':(36,'PartyKeyProbe','7 keys','b5add328dfd2260efea58564609ff80d2ae538af5b1219879c2e2adfd93bf252'),
    'trails':(35,'HuntTrailProbe','126 hunts','92849fb2f52cded8589a7f4502783fc648e3f3dcbecbfc68144a2404f7b62403'),
    'objectives':(35,'ObjectiveProbe','196 objectives','92849fb2f52cded8589a7f4502783fc648e3f3dcbecbfc68144a2404f7b62403'),
    'compass':(34,'CompassProbe','16 compass','8c85264714bcb6837d2f0adb2cdc607bd13ef8f8d4e8cd61ceb3aace583aaba8'),
    'progress':(33,'GateProgressProbe','28 progress','a9ab7a6a6744652cc90afeb206bb300e9b0bfbadbf7d071e4a7ef3a3edbe3e09'),
    'hunt':(23,'SummitHuntProbe','42','fc33d71c5a5bbc4369df71693b9d635d6051822c1a2500ac7933d6c5ad95cd05'),
    'ranges':(25,'SummitHuntProbe','42','1c140f07e922200a8c13db711a5d1d12244a151d315b622613a296a9270ef039'),
    'turns':(25,'SummitHuntProbe','7 turns','1c140f07e922200a8c13db711a5d1d12244a151d315b622613a296a9270ef039'),
    'return':(29,'NexusReturnProbe','126 returns','e79f57a5bfdb5d8f809f8928087ec7d6cda810f2193e69df60a38e4aad2d5421'),
    'plaza':(30,'PlazaProbe','25 plaza','ac00a84420b147c78b6072f05c9a66263ca9040ecc0f4ff0fe69f6cd1ef56b4c'),
    'council':(31,'CouncilReadProbe','7 council','bf9aa816cc3074fd8164e34b1d1226d1022f892b5fd7a5bdbebed1893704025e'),
    'rewards':(33,'QuestRewardsProbe','56 rewards','a9ab7a6a6744652cc90afeb206bb300e9b0bfbadbf7d071e4a7ef3a3edbe3e09'),
    'circuit':(33,'TowerCircuitProbe','16 circuit','a9ab7a6a6744652cc90afeb206bb300e9b0bfbadbf7d071e4a7ef3a3edbe3e09'),
}
version,name,expected,jar_hash=profiles[mode]
work=c.pf.sandbox/f'm4_townwalk{version}'/('summit-'+sys.argv[1])
candidate=work.parent/'target/AshenRPG.jar'
assert sha(candidate)==jar_hash
council=mode in ('council','rewards','padclosed','padopen','partyStage','partyLate','direct')
with zipfile.ZipFile(candidate) as z:
    classes=work.parent/'target/classes'
    files=list((classes/'com/ashenrealms/rpg').rglob('*.class'))
    assert len(files)>=754 and all(z.read(f.relative_to(classes).as_posix())==f.read_bytes() for f in files)
assert all(sha(f)==sha(work.parent/f) for f in [Path('pom.xml'),*(p for p in Path('src').rglob('*') if p.is_file())])
seed=plugins/'AshenRPG/ashen_realms.db'
seedHash=sha(seed)
assert not list(plugins.rglob('*.db-*'))
assert not list(server.rglob('playerdata/*.dat')) and shutil.disk_usage(server).free>1450000000
assert {p.name for p in plugins.glob('*.jar')}=={'AshenRPG.jar','ColdMapProbe.jar','BetterModel-2.2.0-paper.jar','ValtheraVisuals.jar'}
with socket.socket() as sock:sock.bind(('127.0.0.1',25755))
out=work/'classes'
resume=mode=='progress' and out.is_dir()
if resume:
    assert {p.name for p in work.iterdir()}=={'classes','snapshots','GateProgressProbe.java','probe.args'}
    assert sha(work/'GateProgressProbe.java')==sha(Path('tools/m5/GateProgressProbe.java'))
    assert len(list((work/'snapshots').iterdir()))==28
else:
    out.mkdir(parents=True)
args=(c.pf.sandbox/'m4_townwalk17/economy/probe.args').read_text().splitlines()[:7]
args[4]=args[4].replace((c.pf.sandbox/'m4_townwalk17/target/AshenRPG.jar').as_posix(),candidate.as_posix())
assert candidate.as_posix() in args[4]
args[6]='"'+out.as_posix()+'"'
probe=Path('tools/m5')/(name+'.java')
shutil.copyfile(probe,work/probe.name)
(work/'probe.args').write_text('\n'.join(args+['review/m4/probe/BossHealthProbe.java',probe.as_posix()]))
subprocess.run(['javac','-encoding','UTF-8','@'+str(work/'probe.args')],check=True)
(out/'plugin.yml').write_text(f'name: {name}\nversion: "1"\napi-version: "1.21.4"\nmain: qa.{name}\ndepend: [AshenRPG, ValtheraVisuals]\n')
if mode=='ranges':(out/'range-control.txt').write_text('sandbox-only')
if mode=='turns':(out/'turns.txt').write_text('sandbox-only')
if mode=='padopen':(out/'expect-open').write_text('sandbox-only')
if mode in ('history','historyread','tradevisit','economyvisit'):
    fixture=Path('.runtime_sandbox/m4_trade/gate-input/fixture.db')
    assert not list(fixture.parent.glob('*.db-*'))
    assert sha(fixture)==read(Path('review/m4/trade-paper.json'))['hashes'][fixture.as_posix()]
    owners=fixture.with_name('owners.txt')
    assert sha(owners)=='6008100bddbc586e5c81e88932862b28d0c0f261d7a52166fa60de7b707e14bc'
    shutil.copyfile(owners,out/'owners.txt')
    if mode=='history':(out/'create-sample.txt').write_text('new sample only')
    if mode=='historyread':
        import sqlite3,contextlib
        fixture=Path('.runtime_sandbox/m4_townwalk40/summit-history01/ran-AshenRPG/ashen_realms.db')
        assert not list(fixture.parent.glob('*.db-*'))
        assert sha(fixture)==read(Path('review/m4/history-pages-paper.json'))['files'][fixture.as_posix()]
        seller=owners.read_text().splitlines()[1]
        sealed=[]
        with contextlib.closing(sqlite3.connect(fixture.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as db:
            for action,n in [('DIRECT_TRADE_V1',12),('AH_CANCEL_V1',6),('GUILD_RESERVE_V1',6)]:
                refs=db.execute('SELECT request_key FROM item_tx_ledger WHERE owner_uuid=? AND owner_generation_id=1 AND action=? ORDER BY rowid DESC',(seller,action)).fetchall()
                assert len(refs)==n
                sealed.extend(key.removeprefix('lot1/') for key, in refs)
        assert len(set(sealed))==24
        (out/'sealed.txt').write_text('\n'.join(sealed))
if mode in ('keys','keycheck'):
    fixture=Path('.runtime_sandbox/m4_guardlevel/classkit-a2/RANGER/floor-4.db')
    assert not list(fixture.parent.glob(fixture.name+'-*'))
    assert sha(fixture)==read(Path('review/m4/classkit-sqlite.json'))['hashes'][fixture.as_posix()]
if council:
    chamber=c.pf.sandbox/'m4_endless/chamber3/server'
    fixture=chamber/'plugins/AshenRPG/ashen_realms.db'
    assert not list(fixture.parent.glob('*.db-*'))
    assert sha(fixture)=='662615924a5150febe4452b93ce5e9b01a27316fb6954cd9ff71ab15f464e069'
    assert sha(chamber/'owners.txt')=='37a017e199bca244c4c2a898a521860be46df05e396fff9d87f14c7038f4e901'
    shutil.copyfile(chamber/'owners.txt',out/'council-owners.txt')
if mode=='progress':
    reference=read(Path('review/m4/classkit-sqlite.json'))
    copies=work/'snapshots'
    if not resume:copies.mkdir()
    if not resume and sys.platform=='win32':
        subprocess.run(['compact','/c','/q',str(copies.resolve())],check=True)
    entries=[]
    for role in ['VANGUARD','ARCANIST','RANGER','WARDEN']:
        for n in range(1,8):
            original=Path('.runtime_sandbox/m4_guardlevel/classkit-a2')/role/f'floor-{n}.db'
            assert not list(original.parent.glob(original.name+'-*'))
            digest=reference['hashes'][original.as_posix()]
            assert sha(original)==digest
            copied=copies/f'{role}-{n}.db'
            if not resume:shutil.copyfile(original,copied)
            assert copied.resolve().parent==copies.resolve() and copied.stat().st_nlink==1
            assert not copied.samefile(original)
            assert sha(copied)==digest
            entries.append(f"{role} {n} {reference['roles'][role]['owner']} {digest}")
            if role=='RANGER' and n==4:fixture=original
    (out/'snapshots.txt').write_text(str(copies.resolve())+'\n'+'\n'.join(entries),encoding='utf-8')
    assert shutil.disk_usage(server).free>1450000000
probe_jar=name+'.jar'
subprocess.run(['jar','cf',str(work/probe_jar),'-C',str(out),'.'],check=True)
cfg=plugins/'AshenRPG'
staged=work/'new-data'
shutil.copytree(cfg,staged,ignore=shutil.ignore_patterns('*.db','character_recovery*'))
if mode in ('padclosed','padopen','partyStage','partyLate','direct'):
    config=staged/'config.yml'
    assert config.stat().st_nlink==1 and not config.samefile(cfg/'config.yml')
    raw=config.read_bytes()
    assert raw.count(b'eternal-council:')==1 and b'endless-tower:' not in raw
    if mode in ('padopen','partyStage','partyLate','direct'):
        config.write_bytes(raw.replace(b'eternal-council:',b'eternal-council:\n  endless-tower: true'))
    assert (cfg/'config.yml').read_bytes()==raw
source=fixture if council or mode in ('progress','keys','keycheck','history','historyread','tradevisit','economyvisit') else seed
source_hash=sha(source)
shutil.copyfile(source,staged/'ashen_realms.db')
assert sha(source)==sha(staged/'ashen_realms.db')
backup=work/'prior'
backup.mkdir()
safe=True
def move_folder(src,dest):
    import time
    for attempt in range(11):
        try:
            return src.rename(dest)
        except PermissionError:
            if attempt==10 or dest.exists() or not src.is_dir():raise
            time.sleep(.25)
try:
    for name in ['AshenRPG','AshenRPG.jar']:move_folder(plugins/name,backup/name)
    move_folder(staged,cfg)
    shutil.copyfile(candidate,plugins/'AshenRPG.jar')
    shutil.copyfile(work/probe_jar,plugins/probe_jar)
    assert sha(backup/'AshenRPG/ashen_realms.db')==seedHash
    assert sha(seed)==source_hash and sha(plugins/'AshenRPG.jar')==sha(candidate)
    c.dst=work
    shutil.copyfile(old/'hosts',work/'hosts')
    safe=False
    try:
        assert c.boot(False,fit=True)==prior['worlds']
    finally:
        log=work/'fit.log'
        text=log.read_text(errors='replace') if log.exists() else ''
        safe='All dimensions are saved' in text and not list(cfg.glob('*.db-*'))
    assert safe and 'survey-error' not in text and text.count('survey-ended summit '+expected)==1
    for data in c.manifest['floors'].values():
        assert text.count('summit-ok {world} {chunks} {changed} {clear}'.format(**data))==1
finally:
    if safe:
        if (plugins/probe_jar).exists():move_folder(plugins/probe_jar,work/'ran.jar')
        for p in list(backup.iterdir()):
            dest=plugins/p.name
            if dest.exists():move_folder(dest,work/('ran-'+p.name))
            move_folder(p,dest)
assert sha(seed)==seedHash and sha(plugins/'AshenRPG.jar')==prior['files']['server/plugins/AshenRPG.jar']
print('restored',seedHash)
