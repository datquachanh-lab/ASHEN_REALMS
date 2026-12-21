"""Offline dev sandbox only. Reuse stopped M4 Prestige caches and synthetic profiles."""
import shutil, socket, subprocess, sys, time, re
from pathlib import Path

sys.stdout.reconfigure(encoding="utf8")
seal=sys.argv[1:]==['--trialseal']
rail=sys.argv[1:]==['--rallyjoin']
if rail:sys.argv[1]='--groundjoin'
if seal:sys.argv[1]='--triallock'
resume=sys.argv[1:]==['--path','--restart-only']
if resume:sys.argv.pop()
if sys.argv[1:] not in ([], ['--seal'], ['--divine'], ['--endless'], ['--chamber'], ['--desk'], ['--path'], ['--party'], ['--share'], ['--guild'], ['--vault'], ['--trade'], ['--auction'], ['--display'], ['--support'], ['--membership'], ['--boundary'], ['--crossing'], ['--supply'], ['--huntguide'], ['--uppermaps'], ['--participation'], ['--minimum'], ['--bosshud'], ['--worldcap'], ['--terrain'], ['--compass'], ['--mission'], ['--scroll'], ['--transit'], ['--pads'], ['--motion'], ['--cadence'], ['--combo'], ['--frames'], ['--replay'], ['--floorpack'], ['--packstack'], ['--towerpack'], ['--forecast'], ['--strength'], ['--direction'], ['--journal'], ['--columns'], ['--dens'], ['--obstruction'], ['--clearance'], ['--flanks'], ['--awakening'], ['--receipts'], ['--return'], ['--refuge'], ['--rebirth'], ['--roads'], ['--axes'], ['--beacon'], ['--trail'], ['--farm'], ['--approach'], ['--expiry'], ['--field'], ['--ground'], ['--payout'], ['--contest'], ['--signup'], ['--notice'], ['--passage'], ['--forgewallet'], ['--stonepath'], ['--gather'], ['--forgeproof'], ['--climb'], ['--location'], ['--dawnroads'], ['--guardadvice'], ['--guardlevel'], ['--kitprofile'], ['--passhint'], ['--sealroute'], ['--giverwalk'], ['--giverpad'], ['--dawnservice'], ['--practiceload'], ['--practicecold'], ['--firstlesson'], ['--townlight'], ['--fieldexit'], ['--trialguard'], ['--groundjoin'], ['--triallock'], ['--bossbook'], ['--course']):
    raise SystemExit('usage: run_surge.py [--seal|--divine|--endless|--chamber|--desk|--path|--party|--share|--guild|--vault|--trade|--auction|--display|--support|--membership|--boundary|--crossing|--supply|--huntguide|--uppermaps|--participation|--minimum|--bosshud|--worldcap|--terrain|--compass|--mission|--scroll|--transit|--pads|--motion|--cadence|--combo|--frames|--replay|--floorpack|--packstack|--towerpack|--forecast|--strength|--direction|--journal|--columns|--dens|--obstruction|--clearance|--flanks|--awakening|--receipts|--return|--refuge|--rebirth|--roads|--axes|--beacon|--trail|--farm|--approach|--expiry|--field|--ground|--payout|--contest|--signup|--notice|--passage|--forgewallet|--stonepath|--gather|--forgeproof|--climb|--location|--dawnroads|--guardadvice|--guardlevel|--kitprofile|--passhint|--sealroute|--giverwalk|--giverpad|--dawnservice|--practiceload|--practicecold|--firstlesson|--townlight|--fieldexit|--trialguard|--groundjoin|--triallock|--bossbook|--course]')
label = sys.argv[1][2:] if len(sys.argv)>1 else 'surge'
job = {'seal':'m4_seal','surge':'m4_ashfall','divine':'m4_divine2','endless':'m4_endless','chamber':'m4_endless','desk':'m4_nexus_desk','path':'m4_quest_path','party':'m4_party','share':'m4_hunt_share','guild':'m4_guild4','vault':'m4_vault','trade':'m4_trade','auction':'m4_auction2','display':'m4_display2','support':'m4_social_support','membership':'m4_membership','boundary':'m4_boundary','crossing':'m4_boundary','supply':'m4_supply','huntguide':'m4_hunt_guide','uppermaps':'m4_upper_maps','participation':'m4_active_share','minimum':'m4_guard_min','bosshud':'m4_boss_hud','worldcap':'m4_worldcap','terrain':'m4_terrain_v4','compass':'m4_compass','mission':'m4_mission','scroll':'m4_scroll','transit':'m4_transit','pads':'m4_transit','motion':'m4_motion','cadence':'m4_cadence','combo':'m4_combo','frames':'m4_guardlevel','replay':'m4_guardlevel','floorpack':'m4_guardlevel','packstack':'m4_forgewallet','towerpack':'m4_guardlevel','forecast':'m4_forecast','strength':'m4_strength','direction':'m4_direction','journal':'m4_journal','columns':'m4_columns','dens':'m4_dens','obstruction':'m4_trialguard','clearance':'m4_clearance','flanks':'m4_flanks','awakening':'m4_flanks','receipts':'m4_receipts','return':'m4_return','refuge':'m4_return','rebirth':'m4_rebirth','roads':'m4_roads','axes':'m4_axes','beacon':'m4_guardian_road','trail':'m4_trail_walk','farm':'m4_farm_walk','approach':'m4_arena_final','expiry':'m4_arena_final','field':'m4_field_final','ground':'m4_party_ground','payout':'m4_party_ground','contest':'m4_party_ground','signup':'m4_signup','notice':'m4_notice','passage':'m4_passage','forgewallet':'m4_forgewallet','stonepath':'m4_stonepath','gather':'m4_gather_local','forgeproof':'m4_forgeproof','climb':'m4_forgeproof','location':'m4_location2','dawnroads':'m4_dawnroads2','guardadvice':'m4_guardadvice','guardlevel':'m4_guardlevel','kitprofile':'m4_kitprofile2','passhint':'m4_passhint','sealroute':'m4_sealroute','giverwalk':'m4_sealroute','giverpad':'m4_sealroute','dawnservice':'m4_dawnservice','practiceload':'m4_practiceload','practicecold':'m4_practiceload','firstlesson':'m4_firstlesson','townlight':'m4_townlight','fieldexit':'m4_fieldexit','trialguard':'m4_trialguard','groundjoin':'m4_groundjoin','triallock':'m4_triallock','bossbook':'m4_bossbook','course':'m4_bossbook'}[label]
probe_name = 'ObstructionProbe' if label=='clearance' else label.capitalize()+'Probe'
root = Path.cwd()
if seal:job='m4_trialseal'
if rail:job='m4_rallyjoin'
base = root / '.runtime_sandbox' / job
seed = base.parent / 'm4_heritage/gate-input'
template = base.parent / 'm4_prestige/play'
play = base / ('refuge-flat' if label=='refuge' else label if label in ('course','practicecold','giverpad','giverwalk','kitprofile','frames','replay','floorpack','packstack','towerpack','dawnroads','climb','obstruction','clearance','flanks','awakening','receipts','expiry','payout','contest') else 'native' if label=='dens' else 'pads' if label=='pads' else 'chamber3' if label=='chamber' else 'crossing' if label=='crossing' else 'play')
server = play / 'server'
plugin = server / 'plugins/AshenRPG'
if not __debug__:
    raise RuntimeError('checks required')
for log in ('focused3.log' if label=='farm' else 'focused.log','regression.log'):
    assert 'BUILD SUCCESS' in (base/log).read_text(errors='replace')
for f in list((root/'src').rglob('*'))+[root/'pom.xml']:
    if f.is_file():
        assert f.read_bytes() == (base/f.relative_to(root)).read_bytes(), f
assert 'All dimensions are saved' in (template/'paper.log').read_text(errors='replace')
if label=='pads':
    import hashlib
    seed=base.parent/'m4_scroll/gate-input'
    assert hashlib.sha256((base/'target/AshenRPG.jar').read_bytes()).hexdigest()=='7643c955eaadb1a30316ceae43db72a69923b004e7590da88f75725a61f38f32'
    assert 'All dimensions are saved' in (base/'play/restart.log').read_text(errors='replace')
if label=='crossing':
    seed=base/'gate-input'
    import hashlib
    assert hashlib.sha256((base/'target/AshenRPG.jar').read_bytes()).hexdigest()=='bdb94a1bb5fc3062907df47245addc220163d5b1025910179fca667e27b718da'
if label in ('payout','contest'):
    import hashlib
    seed=base.parent/'m4_hunt_share/gate-input'
    assert hashlib.sha256((seed/'fixture.db').read_bytes()).hexdigest()=='0a39a0ba22583f4de1f7f9fa956dedaa0f445be88c3d4eb497bb1399d0d5e312'
    assert not list(seed.glob('fixture.db-*'))
    assert hashlib.sha256((base/'target/AshenRPG.jar').read_bytes()).hexdigest()=='8e9a5c6d603ec2548880097d08ebaf184d1f1a0e90689e04606da356f8b1ddb5'
if label=='climb':
    import hashlib,json
    proof=json.loads(Path('review/m4/climb-sqlite.json').read_bytes())
    source=base/'climb-b/run/floor-7.db'
    assert not list(source.parent.glob(source.name+'-*'))
    assert hashlib.sha256(source.read_bytes()).hexdigest()==proof['hashes'][source.relative_to(root).as_posix()]=='fd0148c6ca9aaaba68eee56b37b379d9b8689b778db3f5cc9a8b4ef8aa858bb2'
    assert hashlib.sha256((base/'target/AshenRPG.jar').read_bytes()).hexdigest()=='067c1ae4b924e8f20adf77c7ca40a8f56077275e28a740db2eebcb575c6061f8'
    seed=base/'climb-b/input'
    seed.mkdir()
    shutil.copyfile(source,seed/'fixture.db')
    (seed/'owners.txt').write_text(proof['owner'],encoding='ascii')
if label=='forgewallet':
    import hashlib
    source=base.parent/'m4_stonepath/play'
    fixture=source/'after-first.db'
    assert 'All dimensions are saved' in (source/'restart.log').read_text(errors='replace')
    assert hashlib.sha256(fixture.read_bytes()).hexdigest()=='c78ef91971e381e7f3b0b86032699fc6418c652abe1698b5d5935eb3f5beb05d'
    assert not list(source.glob('after-first.db-*'))
    seed=base/'gate-input'
    seed.mkdir()
    shutil.copyfile(fixture,seed/'fixture.db')
    shutil.copyfile(source/'server/owners.txt',seed/'owners.txt')
    for file in (source/'server/plugins/AshenRPG').glob('character_recovery*'):
        shutil.copyfile(file,seed/file.name)
if label=='stonepath':
    import hashlib
    seed=base.parent/'m4_hunt_share/gate-input'
    assert hashlib.sha256((seed/'fixture.db').read_bytes()).hexdigest()=='0a39a0ba22583f4de1f7f9fa956dedaa0f445be88c3d4eb497bb1399d0d5e312'
if label=='forgeproof':
    import hashlib
    seed=base.parent/'m4_journal/gate-input'
    assert hashlib.sha256((seed/'fixture.db').read_bytes()).hexdigest()=='3ad9ec0762d67f717ff9f377ae2d20e7be66c00accbe194deeadbf6619d4170c'
if label=='journal':
    import hashlib
    seed=base/'gate-input'
    assert (seed/'owners.txt').is_file() and (seed/'fixture.db').is_file()
    assert hashlib.sha256((base/'target/AshenRPG.jar').read_bytes()).hexdigest()=='a074f95efe8813cc33c22eca5029dd94a9815790e438c2b3c632629f94530d5e'
if label in ('direction','scroll','path','share','participation','guild','vault','trade','auction','display','support','membership','supply','huntguide','uppermaps','boundary') and not resume:
    fixture={'direction':'Scroll','support':'Display','membership':'Guild','boundary':'Guild','supply':'Guild','huntguide':'Guild','uppermaps':'Guild','participation':'Share'}.get(label,label.title())
    seed=base/'gate-input'
    assert not seed.exists()
    args=(base.parent/'m4_heritage/fixture.args').read_text().replace('m4_heritage',job)
    assert args.count(job)==2 and (base/'target/test-classes').is_dir()
    (base/'fixture.args').write_text(args)
    with (base/'fixture.log').open('x') as out:
        subprocess.run(['javac','-proc:none','-encoding','UTF-8','@fixture.args','-d','.',str(root/f'review/m4/probe/{fixture}Fixture.java')],cwd=base,stdout=out,stderr=subprocess.STDOUT,check=True)
        subprocess.run(['java','@fixture.args',f'com.ashenrealms.rpg.database.{fixture}Fixture'],cwd=base,stdout=out,stderr=subprocess.STDOUT,check=True)
assert not list(seed.glob('fixture.db-*'))
assert (template/'hosts').read_text().strip() == '127.0.0.1 localhost'
with socket.socket() as s:
    s.bind(('127.0.0.1',25755))
if resume:
    old=(play/'paper.log').read_text(encoding='utf8')
    assert 'path-verified warm=false' in old and 'All dimensions are saved' in old and not (play/'restart.log').exists()
    assert (server/'plugins/AshenRPG.jar').read_bytes()==(base/'target/AshenRPG.jar').read_bytes()
    assert (play/'hosts').read_text().strip()=='127.0.0.1 localhost'
    assert {'server-ip=127.0.0.1','server-port=25755','enable-rcon=false','enable-query=false'}<=set((server/'server.properties').read_text().splitlines())
    assert not list(plugin.glob('ashen_realms.db-*'))
    shutil.copyfile(plugin/'ashen_realms.db',play/'after-first.db')
else:
    play.mkdir()
    shutil.copyfile(template/'hosts',play/'hosts')
    shutil.copytree(template/'server',server,ignore=shutil.ignore_patterns(
        'PrestigeProbe.jar','.paper-remapped','logs','ashen_realms.db*','character_recovery*','AshenRPG.jar'))
    assert 'eula=true' in (server/'eula.txt').read_text().splitlines()
    props=server/'server.properties'
    text=props.read_text()
    assert {'server-ip=127.0.0.1','server-port=25741','enable-rcon=false','enable-query=false'}<=set(text.splitlines())
    props.write_text(text.replace('server-port=25741','server-port=25755'))
    if label in ('motion','cadence','combo','frames','replay','floorpack','packstack','towerpack','forecast','strength','direction','journal','columns','dens','obstruction','clearance','flanks','awakening','receipts','return','refuge','rebirth','roads','axes','beacon','trail','farm','approach','expiry','field','ground','payout','contest','signup','notice','passage','forgewallet','stonepath','gather','forgeproof','climb','location','dawnroads','guardadvice','guardlevel','kitprofile','passhint','sealroute','giverwalk','giverpad','dawnservice','practiceload','practicecold','firstlesson','townlight','fieldexit','trialguard','groundjoin','triallock','bossbook','course'):
        import json
        dest=server/'plugins/BetterModel/models'
        dest.rename(play/'baseline-models')
        subprocess.run([sys.executable,'-B','tools/m4/model_ownership.py','--check','--export',str(dest)],check=True)
        if label in ('combo','frames','replay'):
            pairs=json.loads(Path('tools/m4/combo_windows.json').read_bytes())
            assert pairs==json.loads((base.parent/'m4_cadence/combo/pairs.json').read_bytes())
            (server/'pairs.txt').write_text(''.join(k.replace('/',' ')+' '+v['observed']['next']+' '+str(v['observed']['delay'])+'\n' for k,v in pairs.items()),encoding='ascii')
        names=[]
        for model in sorted(dest.glob('*.bbmodel')):
            clips=json.loads(model.read_bytes())['animations']
            assert all(c['animators'] for c in clips)
            names.append(' '.join([model.stem]+[c['name'] for c in clips]))
        assert len(names)==161
        (server/'motion.txt').write_text('\n'.join(names)+'\n',encoding='ascii')
    if label in ('course','trialguard','groundjoin','triallock','bossbook','fieldexit','townlight','firstlesson','practicecold','practiceload','dawnservice','giverpad','giverwalk','sealroute','passhint','kitprofile','guardlevel','guardadvice','dawnroads','location','climb','forgeproof','forgewallet','stonepath','gather','passage','notice','signup','contest','payout','ground','field','expiry','approach','farm','trail','beacon','axes','roads','rebirth','refuge','return','receipts','awakening','obstruction','clearance','flanks','dens','columns','journal','direction','strength','forecast','frames','replay','floorpack','packstack','towerpack','combo','cadence','motion','terrain','compass','mission','scroll','transit','pads'):
        layouts=list(Path('review/m4/terrain-v4').glob('*.yml'))
        assert len(layouts)==7
        for layout in layouts:
            assert not (plugin/layout.name).exists()
            shutil.copyfile(layout,plugin/layout.name)
    if label=='uppermaps':
        subprocess.run(['node','tools/m4/check_upper_maps.cjs','--sandbox'],check=True,stdout=subprocess.DEVNULL)
        maps=list((base/'exports').glob('*.yml'))
        assert len(maps)==6
        for layout in maps:
            assert not (plugin/layout.name).exists()
            shutil.copyfile(layout,plugin/layout.name)
            expected=layout.name.removesuffix('-hunts.yml')+'.txt'
            shutil.copyfile(base/'exports'/expected,server/expected)
    if label=='guardadvice':
        import sqlite3,contextlib
        src=seed/'fixture.db'
        assert not list(seed.glob('fixture.db-*'))
        with contextlib.closing(sqlite3.connect(src.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as db:
            fresh=[row[0] for row in db.execute('SELECT uuid FROM players WHERE level=1 AND NOT EXISTS (SELECT 1 FROM item_tx_ledger WHERE owner_uuid=players.uuid) ORDER BY uuid')]
        assert len(fresh)==7 and set(fresh).isdisjoint((seed/'owners.txt').read_text().splitlines())
        (server/'unkeyed.txt').write_text('\n'.join(fresh)+'\n',encoding='ascii')
    if label=='dawnroads':
        import hashlib
        book=Path('review/m4/DAWNWATCH_ROUTES.html').read_text(encoding='utf8')
        assert hashlib.sha256((base/'target/AshenRPG.jar').read_bytes()).hexdigest() in book
        floor=json.loads(book.split('const worlds=',1)[1].split(",sha='",1)[0])[0]
        cells=set()
        for dst in range(1,12):
            points=floor['paths'][f'0-{dst}']
            for (x,z),(u,v) in zip(points,points[1:]):
                steps=max(abs(x-u),abs(z-v))
                for i in range(steps+1):
                    for a in (-6,6):
                        for b in (-6,6):
                            cells.add(((round(x+(u-x)*i/steps)+a)//16,(round(z+(v-z)*i/steps)+b)//16))
        assert 0<len(cells)<1200
        (server/'roads.txt').write_text(''.join(f'{x} {z}\n' for x,z in sorted(cells)),encoding='ascii')
    cfg=plugin/'config.yml'
    text=cfg.read_text(encoding='utf8')
    if label in ('minimum','bosshud'):
        assert text.count('\nprogression:')==1 and 'guardian-minimum-contribution:' not in text
        text=text.replace('\nprogression:', '\nprogression:\n  guardian-minimum-contribution: true')
    if label=='participation':
        assert text.count('\nprogression:')==1 and 'active-party-hunt:' not in text
        text=text.replace('\nprogression:', '\nprogression:\n  active-party-hunt: true')
    if label=='display':
        assert text.count('\nprogression:')==1 and 'player-directory:' not in text
        text=text.replace('\nprogression:', '\nprogression:\n  player-directory: true')
    assert text.count('eternal-council:')==1
    if label in ('seal','divine','endless','chamber'):
        assert '  passive-recovery: false' in text
        text=text.replace('  passive-recovery: false','  passive-recovery: true').replace('eternal-council:', 'eternal-council:\n  eternal-seal: true')
    if label in ('endless','chamber'):
        text=text.replace('eternal-council:', 'eternal-council:\n  endless-tower: true')
    if label in ('divine','endless'):
        text=text.replace('eternal-council:', 'eternal-council:\n  divine-ascension: true')
    if label=='course':
        from course import prepare
        prepare(server,base/'target/AshenRPG.jar')
    if label in ('practiceload','practicecold','firstlesson','course'):
        for key in ('valthera-training','nexus-training-gate'):
            assert text.count(f'  {key}: false')==1
            text=text.replace(f'  {key}: false',f'  {key}: true')
        with (plugin/'combat.yml').open('x',encoding='utf8') as f:
            x,z=(205,71) if label=='practicecold' else (45,52)
            f.write(f'valthera-training-spawn: {{world: floor_01_valthera, x: {x}.5, y: 66, z: {z}.5}}\n')
    cfg.write_text(text.replace('eternal-council:', 'eternal-council:\n  ashen-surge: true'),encoding='utf8')
    shutil.copyfile(seed/'fixture.db',plugin/'ashen_realms.db')
    for f in seed.glob('character_recovery*'):
        shutil.copyfile(f,plugin/f.name)
    if label in ('climb','forgeproof','forgewallet','stonepath','journal','direction','scroll','path','share','participation','guild','vault','trade','auction','display','support','membership','supply','huntguide','uppermaps','boundary','crossing','pads','payout','contest'):shutil.copyfile(seed/'owners.txt',server/'owners.txt')
    assert (server/'owners.txt').read_bytes()==(seed/'owners.txt').read_bytes()
    shutil.copyfile(base/'target/AshenRPG.jar',server/'plugins/AshenRPG.jar')
    if label=='packstack':
        import hashlib
        regalia=base.parent/'m35_armature/grip09_qa/AshenRoyalRegalia.zip'
        assert hashlib.sha256(regalia.read_bytes()).hexdigest()=='9bf1f28849485195ee3825d5d695aa92d8bdf8f8aeda2a100f85f93acfc58c10'
        assert not (plugin/regalia.name).exists()
        shutil.copyfile(regalia,plugin/regalia.name)
    if label in ('floorpack','towerpack','packstack'):
        visual=server/'plugins/ValtheraVisuals.jar'
        visual.rename(play/'baseline-visual.jar')
        subprocess.run([sys.executable,'-B','tools/m4/visuals/build.py',str(server),str(base/'target/AshenRPG.jar'),str(play/'ValtheraVisuals.jar')],check=True)
        shutil.copyfile(play/'ValtheraVisuals.jar',visual)
    probe=play/'probe'
    probe.mkdir()
    args=(template/'probe.args').read_text().replace('m4_prestige',job).replace('PrestigeProbe',probe_name)
    if label in ('course','practicecold','giverpad','giverwalk','kitprofile','frames','replay','floorpack','packstack','towerpack','dawnroads','climb','obstruction','clearance','flanks','awakening','receipts','refuge','expiry','payout','contest'):args=args.replace(job+'/play/',job+'/'+play.name+'/')
    if label=='dens':args=args.replace('m4_dens/play/','m4_dens/native/')
    if label=='pads':
        args=args.replace('m4_transit/play/','m4_transit/pads/')
        assert 'm4_transit/play' not in args and 'm4_transit/pads/probe' in args
    if label=='crossing':
        args=args.replace('m4_boundary/play/',f'm4_boundary/{play.name}/')
        assert 'm4_boundary/play' not in args and f'm4_boundary/{play.name}/probe' in args
    if label=='chamber':
        args=args.replace('m4_endless/play/',f'm4_endless/{play.name}/')
        assert 'm4_endless/play' not in args and f'm4_endless/{play.name}/probe' in args
    (play/'probe.args').write_text(args+'\nreview/m4/probe/BossHealthProbe.java\n')
    subprocess.run(['javac','@'+str(play/'probe.args')],check=True)
    (probe/'plugin.yml').write_text((template/'probe/plugin.yml').read_text().replace('PrestigeProbe',probe_name))
    subprocess.run(['jar','cf',str(server/'plugins'/(probe_name+'.jar')),'-C',str(probe),'.'],check=True)
for warm in ([True] if resume else [False,True] if label!='surge' else [False]):
    if warm and label in ('course','trialguard','groundjoin','triallock','bossbook','fieldexit','townlight','firstlesson','practicecold','practiceload','dawnservice','giverpad','giverwalk','sealroute','passhint','kitprofile','guardlevel','guardadvice','dawnroads','location','climb','forgeproof','forgewallet','stonepath','gather','passage','notice','signup','contest','payout','ground','field','expiry','approach','farm','trail','beacon','axes','roads','rebirth','refuge','return','receipts','awakening','obstruction','clearance','flanks','dens','columns','journal','direction','strength','forecast','frames','replay','floorpack','packstack','towerpack','combo','cadence','motion','minimum','bosshud','worldcap','terrain','compass','mission','scroll','transit','pads','share','participation','guild','vault','trade','auction','display','support','membership','supply','huntguide','uppermaps','boundary','crossing'):
        assert not list(plugin.glob('ashen_realms.db-*'))
        shutil.copyfile(plugin/'ashen_realms.db',play/'after-first.db')
    if label=='ground' and warm:
        config=plugin/'config.yml'
        data=config.read_text(encoding='utf8')
        assert data.count('\nprogression:')==1 and 'active-party-hunt:' not in data
        config.write_text(data.replace('\nprogression:', '\nprogression:\n  active-party-hunt: true'),encoding='utf8')
    logfile = play/('restart.log' if warm else 'paper.log')
    with logfile.open('x',encoding='utf8') as log:
        p=subprocess.Popen(['java','-Xms512m','-Xmx1800m','-Dfile.encoding=UTF-8','-Djdk.net.hosts.file='+str(play/'hosts'),
            *(['-Dvalthera.pack.local=true'] if label in ('towerpack','packstack') else []),
            f'-Dvalthera.visual.trace={str(label in ("motion","cadence","combo","frames","replay")).lower()}',f'-Dqa.{label}=true',f'-Dqa.warm={str(warm).lower()}','-jar','paper-1.21.4.jar','--nogui'],cwd=server,stdin=subprocess.PIPE,stdout=log,stderr=subprocess.STDOUT)
        deadline=time.monotonic()+(1800 if label=='course' else 960 if label=='expiry' else 300)
        while p.poll() is None and time.monotonic()<deadline:
            time.sleep(1)
            if label+'-finished' in (logfile).read_text(encoding='utf8',errors='replace'):break
        if p.poll() is None:
            p.stdin.write(b'stop\n')
            p.stdin.flush()
        print('Paper exit',p.wait())
    lines=(logfile).read_text(encoding='utf8',errors='replace')
    print('\n'.join(line for line in lines.splitlines() if label+'-' in line))
    assert p.returncode==0 and label+'-verified' in lines and 'All dimensions are saved' in lines
