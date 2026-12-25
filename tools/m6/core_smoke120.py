"""Repackage a core-only revision and run its isolated Paper probe plus a clean restart."""
from copy import copy
from zipfile import ZipFile
import json, os, subprocess, sys, yaml
from pathlib import Path
from landmarks110 import s, check, prev, smoke, verify_late
review=s.ROOT/'review/m4'
from rest116 import base as visuals
port=25757

# Only audited cases are allowed. New cases must explicitly pin their parent and probe.
cases={
    'keyboard140': (139,'lair139',140,'KeyBoard140Probe','KeyBoard140 verified 63 distinct market links, orders, balances and reopen'),
    'lair139': (138,'fragments138',139,'Lair139Probe','Lair139 verified 28 loaded sites with synthetic viewers'),
    'fragments138': (136,'regalia136',138,'Fragments138Probe','Fragments138 verified shard purchase, bound access, chest and reopen'),
    'market137': (136,'regalia136',137,'Market137Probe','Market137 verified preview, contested purchase, withdrawal and reopen'),
    'regalia136': (135,'mapfix135',136,'Regalia136Probe','Regalia136 verified server offer, success, decline and viewer isolation'),
    'mapfix135': (134,'passage134',135,'Mapfix135Probe','Mapfix135 verified NDC archive and GPS listener'),
    'passage134': (132,'expedition132',134,'Passage134Probe','Passage134 verified 43 training routes, 7 returns and 6 low-level exclusions'),
    'expedition132': (131,'visuals131',132,'Expedition132Probe','Expedition132 verified external mode and Hunt content without R4'),
    'visuals131': (130,'materials130',131,'Visuals131Probe','Visuals131 verified Guardian HP and isolated death cleanup max=5320'),
    'materials130': (129,'arrival129',130,'Materials130Probe','Materials130 verified 14 quest materials and 100 level routes'),
    'arrival129': (128,'forge128',129,'Arrival129Probe','Arrival129 verified 6 landing pads and 48 messages'),
    'forge128': (127,'frame127',128,'Forge128Probe','Forge128 verified 3 tooltips and 11 clearance cases'),
    'hunt126': (125,'pursuit125',126,'Hunt126Probe','Hunt126 verified 14 boards and 756 slots'),
    'training120': (119,'menu119',120,'Training120Probe','Training120 verified 20 bar states'),
    'hunt122': (120,'training120',122,'Hunt122Probe','Hunt122 verified personal and shared components'),
    'atlas124': (123,'atlas123',124,'Atlas124Probe','Atlas124 matched 46 links and 9 live rosters'),
    'pursuit125': (124,'atlas124',125,'Pursuit125Probe','Pursuit125 matched Core and Paper HP for boar and warbear'),
}
check(len(sys.argv)==3 and sys.argv[1] in cases and sys.argv[2] in ('--run','--report-only'),'case')
case=sys.argv[1]
hunt=case=='hunt126'
atlas=case=='atlas124'
pursuit=case=='pursuit125'
forge=case=='forge128'
local_ndc=case=='regalia136'
ndc=case=='mapfix135'
external=case=='expedition132' or ndc
show=local_ndc or case in ('visuals131','expedition132')
frame=forge or show or ndc or case in ('arrival129','materials130','passage134','market137','fragments138','lair139','keyboard140')
modern=atlas or pursuit or hunt or frame
entries=762 if frame else 761 if modern else 756
plugins_expected=11 if frame else 10
if atlas:
    import atlas123
    review=s.ROOT/'review/m5'
if pursuit or hunt or frame:
    smoke.SRC=s.QA/'m4_rest116/server'
parent,parent_case,version,name,marker=cases[case]
source=s.QA/f'Summit{parent}{"b" if hunt or forge else ""}-private.zip'
base=json.loads(((s.ROOT/'review/m5' if pursuit else review)/f'{parent_case}-paper.json').read_bytes())
offline=json.loads((review/f'{case}-offline.json').read_bytes())
build='138c' if case=='fragments138' else '137m' if case=='market137' else '134gps' if case=='passage134' else '122b' if case=='hunt122' else str(version)
jar=s.QA/f'm4_townwalk{build}/target/AshenRPG.jar'
kit=s.QA/f'Summit{version}{"b" if pursuit else ""}-private.zip'
dest=s.QA/f'm4_{case}{"b" if pursuit else ""}'
regalia='17ebd541986714aedd9e1277e2e513af5362b57a86a6f0a849f607768fa6a158' if hunt else base['regalia']
bridge='1e293e8beaa77e1c3e07a2de39fada6d804cec7ff0c5282472578c4152b3d278' if show else base.get('bridge',visuals['bridge'])
if local_ndc:
    import mapfix135
    local_pack=s.QA/'Regalia136.zip'
    proof=mapfix135.verify_local(s.QA/'Regalia126.zip',local_pack)
    regalia=proof['sha256']
    bridge=offline['bridge']
if external:
    import expedition132
    bridge='c81cd9678227ae82b63cf3a21226960713174623d683693cc7523837cf72b585'
    archive=s.QA/'AshenExpedition132.zip'
    check(expedition132.digest(archive)==expedition132.PIN,'Expedition archive')
    if ndc:
        import mapfix135
        mapped=s.QA/mapfix135.NAME
        proof=mapfix135.verify(archive,mapped)
        archive=mapped


def bundle(create):
    check(s.digest(jar.read_bytes())==offline['jar'] and s.digest(source.read_bytes())==base['kit'],'inputs')
    with ZipFile(source) as src:
        check(len(set(src.namelist()))==len(src.namelist())==entries and s.digest(src.read(s.JAR))==base['core'],'base')
        check(s.digest(src.read(s.PACK))==base['regalia'],'regalia')
        changes={s.JAR:jar.read_bytes()}
        if show:
            changes['plugins/ValtheraVisuals.jar']=(s.QA/f'ValtheraVisuals{version}.jar').read_bytes()
            check(s.digest(changes['plugins/ValtheraVisuals.jar'])==bridge,'visual adapter')
        if local_ndc:
            changes[s.PACK]=local_pack.read_bytes()
        if hunt:
            changes[s.PACK]=(s.QA/'Regalia126.zip').read_bytes()
            check(s.digest(changes[s.PACK])==regalia,'Hunt pack')
        if create:
            with ZipFile(kit,'x') as out:
                for item in src.infolist():
                    k=item.filename
                    out.writestr(copy(item),changes[k] if k in changes else src.read(k),compresslevel=6)
        with ZipFile(kit) as ready:
            check(ready.namelist()==src.namelist(),'layout')
            for k in ready.namelist():
                check(ready.read(k)==(changes[k] if k in changes else src.read(k)),k)
            return (kit,s.digest(kit.read_bytes())),yaml.safe_load(src.read(s.MAP_CFG))['static-markers']


def instrument(server):
    out=dest/'check'
    out.mkdir()
    args=out/'probe.args'
    cp=[server/s.JAR,*sorted((server/'libraries').rglob('*.jar'))]
    args.write_text('-cp "'+os.pathsep.join(p.as_posix() for p in cp)+'"',encoding='utf8')
    subprocess.run(['javac','-proc:none','-encoding','UTF-8','@'+str(args),'-d',out,Path(__file__).with_name(f'{name}.java')],check=True)
    probe=server/f'plugins/{name}.jar'
    with ZipFile(probe,'x') as z:
        z.writestr('plugin.yml',f"name: {name}\nmain: qa.{name}\napi-version: '1.21.4'\nversion: '1'\ndepend: [AshenRPG]\n")
        z.write(out/f'qa/{name}.class',f'qa/{name}.class')
    return probe


def run(create):
    check(not create or not dest.exists(),'occupied')
    data,points=bundle(create and not ((pursuit or show or ndc or case in ('passage134','market137','fragments138','lair139','keyboard140')) and kit.exists()))
    smoke.PROOF['pins'].update({smoke.TOWER:visuals['art']['tower'],s.a.REGALIA:regalia,'ValtheraVisuals.jar':bridge})
    if create:
        snapshot=prev.directory.preflight()
        server=smoke.prepare(dest,archives=[data],port=port,shared_cache=pursuit or hunt or frame)
        (dest/'preflight.json').write_text(json.dumps(snapshot))
        probe=instrument(server)
        if local_ndc:
            props=server/'server.properties'
            saved=props.read_bytes()
            rows=props.read_text().splitlines()
            for setting in (smoke.QA_PACK,smoke.QA_ID,smoke.QA_HASH):
                key=setting.split('=')[0]+'='
                check(rows.count(key)==1,key)
                rows[rows.index(key)]=setting
            props.write_text('\n'.join(rows)+'\n')
        if external:
            cfg=server/s.CONFIG
            original=cfg.read_bytes()
            check('royal-ui' not in yaml.safe_load(original),'existing Royal UI settings')
            temporary=original+b'\nroyal-ui:\n  expedition-url: https://pack.example.invalid/'+archive.name.encode('ascii')+b'\n'
            cfg.write_bytes(temporary)
        try:
            smoke.run(server,'fresh',port=port,core_hash=offline['jar'],papi_checks=True,expected_models=162,wait_for=marker,expedition=external or local_ndc,server_offer=local_ndc)
        finally:
            probe.rename(dest/'check'/probe.name)
            if local_ndc:props.write_bytes(saved)
        if external:
            check(cfg.read_bytes()==temporary,'config changed')
            cfg.write_bytes(original)
        smoke.run(server,'restart',port=port,core_hash=offline['jar'],papi_checks=True,expected_models=162)
    report=smoke.report(dest,core_hash=offline['jar'],bundle=data,port=port)
    for phase in ('fresh','restart'):
        if modern:
            import atlas123
            atlas123.verify(dest,phase,points)
            check(atlas123.glyphs(dest/'server/plugins/NMinimap/built-pack.zip')==atlas123.glyphs(dest/'server'/s.PACK),'map font')
        else:
            verify_late(dest,phase,points)
        log=(dest/(phase+'.log')).read_text(errors='replace')
        if frame: check(log.count('Frame127 verified 6 directions')==1,'frame')
        check(log.count(marker)==int(phase=='fresh') and 'AuthMe admission active:' in log,phase)
        check('Initialized '+str(plugins_expected+int(phase=='fresh'))+' plugins' in log,'plugin count')
    with ZipFile(kit) as src:
        server=dest/'server'
        plugins=list((server/'plugins').glob('*.jar'))
        check(len(plugins)==plugins_expected,'probe removed')
        for path in plugins+[server/s.CONFIG,server/s.PACK]:
            check(src.read(path.relative_to(server).as_posix())==path.read_bytes(),path.name)
    report.update(kit=data[1],base=base['kit'],unchanged=entries-1-int(hunt or local_ndc)-int(show),regalia=regalia,release='HOLD',
                  probe=s.digest((dest/f'check/{name}.jar').read_bytes()),observed=marker,
                  client_clicks='NOT_RUN',login='NOT_RUN',early_marker_warnings_per_start=31 if modern else 15)
    if show:
        report.update(bridge=bridge,bridge_source=s.digest((s.ROOT/'tools/m4/visuals/ValtheraVisuals.java').read_bytes()),
                      ghost_on_client='NOT_RUN',combat='NOT_RUN')
    if case=='passage134':
        report.update(bridge=bridge,quest_input='synthetic snapshots',player_walk='NOT_RUN')
    if external:
        check(report['fresh']['bytes_served']=={} and len(report['restart']['bytes_served'])==2,'pack modes')
        report.update(pack_sha256=expedition132.digest(archive),pack_sha1=expedition132.digest(archive,'sha1'),
                      fresh_mode='reserved HTTPS address, no local HTTP listener',
                      restart_mode='default local packs',remote_download='NOT_RUN')
    if pursuit:
        row,=[line.split('Pursuit125 pulses ')[1] for line in (dest/'fresh.log').read_text(errors='replace').splitlines() if 'Pursuit125 pulses ' in line]
        report.update(pulses=json.loads(row),minimap='loaded, F1-02 unresolved',player_escape='NOT_RUN')
    if local_ndc:
        check(report['fresh']['bytes_served']=={} and len(report['restart']['bytes_served'])==2,'pack switch')
        report.update(local_pack=proof,server_offer='configured UUID and SHA-1, synthetic status subjects',remote_download='NOT_RUN')
    if ndc or local_ndc:
        for phase in ('fresh','restart'):
            lines=(dest/f'{phase}.log').read_text(errors='replace')
            check(lines.count('GPS ready on NMinimap render event')==1 and 'GPS disabled' not in lines,'GPS')
        report.update(bridge=bridge,ndc=proof,gps_registered=['fresh','restart'])
    if case=='keyboard140':
        import sqlite3,contextlib
        db=dest/'wallet-test/market.db'
        check(not list(db.parent.glob('market.db-*')),'unsettled db')
        with contextlib.closing(sqlite3.connect(db.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as conn:
            check(conn.execute('PRAGMA integrity_check').fetchall()==[('ok',)],'integrity')
            check(conn.execute('SELECT count(*),sum(gold) FROM players').fetchone()==(8,63),'total gold')
            check(not conn.execute('SELECT * FROM auction_listings').fetchall(),'open lots')
            receipts=dict(conn.execute("SELECT action,count(*) FROM item_tx_ledger WHERE state='DELIVERED' AND owner_generation_id=1 GROUP BY action"))
            check(receipts=={'AH_OPEN_V1':63,'AH_SELL_V1':63,'AH_BUY_V1':63}
                  and conn.execute('SELECT count(*) FROM item_tx_ledger').fetchone()==(189,),'receipts')
            check(conn.execute('SELECT count(distinct owner_uuid),count(distinct material_id),sum(quantity) FROM material_balances WHERE quantity>0').fetchone()==(1,63,63),'buyer assets')
        report.update(bridge=bridge,fixture=dict(players=8,gold=63,receipts=receipts,
                     database=s.digest(db.read_bytes()),source='Paper Adventure links and synthetic wallets. Purchases via AuctionManager only.'))
    if case=='lair139':
        logs=(dest/'fresh.log').read_text(errors='replace')
        sites=[row.split('SITE139 ',1)[1].strip() for row in logs.splitlines() if 'SITE139 ' in row]
        check(len(sites)==len(set(x.split()[0] for x in sites))==28,'lair sites')
        report.update(bridge=bridge,sites=sites,observation='real terrain, synthetic viewers and clock offsets, no player or mob spawned')
    if case=='fragments138':
        import sqlite3,contextlib
        db=dest/'wallet-test/market.db'
        check(not list(db.parent.glob('market.db-*')),'unsettled db')
        with contextlib.closing(sqlite3.connect(db.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as conn:
            check(conn.execute('PRAGMA integrity_check').fetchall()==[('ok',)],'integrity')
            check(conn.execute('SELECT count(*),sum(gold) FROM players').fetchone()==(3,300),'total gold')
            check(not conn.execute('SELECT * FROM auction_listings').fetchall(),'open lots')
            receipts=dict(conn.execute("SELECT action,count(*) FROM item_tx_ledger WHERE state='DELIVERED' AND owner_generation_id=1 GROUP BY action"))
            check(receipts=={'AH_OPEN_V1':2,'AH_SELL_V1':1,'AH_BUY_V1':1,'AH_CANCEL_V1':1,'boss_bind_v1':2,'hunt_chest_v1':1}
                  and conn.execute('SELECT count(*) FROM item_tx_ledger').fetchone()==(8,),'receipts')
        report.update(bridge=bridge,fixture=dict(players=3,gold=300,receipts=receipts,
                    database=s.digest(db.read_bytes()),source='isolated synthetic wallets on Paper, no combat or logins'))
    if case=='market137':
        import sqlite3,contextlib
        db=dest/'wallet-test/market.db'
        check(not list(db.parent.glob('market.db-*')),'unsettled db')
        with contextlib.closing(sqlite3.connect(db.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as conn:
            check(conn.execute('PRAGMA integrity_check').fetchall()==[('ok',)],'market integrity')
            totals=conn.execute('SELECT count(*),sum(gold) FROM players').fetchone()
            check(totals==(3,300) and not conn.execute('SELECT * FROM auction_listings').fetchall(),'market balances')
            receipts=dict(conn.execute("SELECT action,count(*) FROM item_tx_ledger WHERE state='DELIVERED' AND owner_generation_id=1 GROUP BY action"))
            check(receipts=={'AH_OPEN_V1':2,'AH_SELL_V1':1,'AH_BUY_V1':1,'AH_CANCEL_V1':1}
                  and conn.execute('SELECT count(*) FROM item_tx_ledger').fetchone()==(5,),'market receipts')
        report.update(bridge=bridge,market_fixture=dict(players=3,gold=300,stones=10,receipts=receipts,
                     database=s.digest(db.read_bytes()),source='synthetic service calls, no player commands'))
    with (review/f'{case}-paper.json').open('x') as f:json.dump(report,f,indent=2)
    print(report['kit'])


if __name__=='__main__':
    run(sys.argv[2]=='--run')
