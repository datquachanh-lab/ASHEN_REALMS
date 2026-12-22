"""Cold start using only the released region ZIP. No server, level or UID files supplied by the bundle."""
from pathlib import Path
import json,shutil,subprocess,sys,re,socket,time,gzip,uuid
from zipfile import ZipFile
from nexus_world import HUB,END
import paper_frame as pf
from portal_check import sites,audit,Nbt
from map_pins import inspect
from quest_edition import ROOT,read,inspect as roads
from nexus_paper import paths
from nexus_spawn import PLAZA,check_fresh_nexus
pf.dst=dst=pf.sandbox/'m4_cold10'
server=dst/'server'
template=pf.src/'server'
release=ROOT/'nexus04'
archive=release/'Ashen-9-worlds-Regions.zip'
manifest=read(release/'manifest.json')
spawns={w:PLAZA if w==HUB else xyz for w,k,xyz,r in sites(7,True,(95,66,175)) if not r}
assert __debug__ and len(spawns)==9 and pf.sha(archive)==manifest['sha256']=='74f08091191f0e225c9bde226aef158527ce23520f8c072af13db075c9074c41'

def prepare():
    pf.preflight()
    dst.mkdir()
    (dst/'probe').mkdir()
    args=(pf.src/'probe.args').read_text().splitlines()[:7]
    args[6]='"'+(dst/'probe').as_posix()+'"'
    (dst/'probe.args').write_text('\n'.join(args+['tools/m5/ColdMapProbe.java']))
    subprocess.run(['javac','@'+str(dst/'probe.args')],check=True)
    (dst/'probe/plugin.yml').write_text('name: ColdMapProbe\nversion: "1"\napi-version: "1.21.4"\nmain: qa.ColdMapProbe\n')
    (server/'plugins').mkdir(parents=True)
    shutil.copyfile(pf.src/'hosts',dst/'hosts')
    for k in ('eula.txt','server.properties','spigot.yml','bukkit.yml','paper-1.21.4.jar'):
        shutil.copyfile(template/k,server/k)
    for k in ('cache','versions','config','libraries'):shutil.copytree(template/k,server/k)
    subprocess.run(['jar','cf',str(server/'plugins/ColdMapProbe.jar'),'-C',str(dst/'probe'),'.'],check=True)
    with ZipFile(archive) as z:
        assert len(z.namelist())==260 and set(z.namelist())==set(manifest['files'])
        for k in z.namelist():
            assert re.fullmatch(r'[a-z0-9_]+/region/r\.-?\d+\.-?\d+\.mca',k) and k.split('/')[0] in spawns
            z.extract(k,server)
            assert pf.sha(server/k)==manifest['files'][k]
    assert not any(next(server.rglob(k),None) for k in ('uid.dat','level.dat','*.db','playerdata'))
    check_fresh_nexus(server/HUB)
    with (server/'cold.tsv').open('x') as f:
        for w,xyz in spawns.items():print(w,*xyz,sep='\t',file=f)

def boot(first,fit=False,residents=False,navigation=False,homecheck=False):
    assert shutil.disk_usage(dst).free>1_000_000_000
    with socket.socket() as sock:sock.bind(('127.0.0.1',25755))
    assert (dst/'hosts').read_text().strip()=='127.0.0.1 localhost'
    assert {'server-ip=127.0.0.1','server-port=25755','enable-rcon=false','enable-query=false','resource-pack='}<=set((server/'server.properties').read_text().splitlines())
    name='homecheck' if homecheck else 'navigation' if navigation else 'residents' if residents else 'fit' if fit else 'first' if first else 'restart'
    finish='navigation-ended' if navigation else 'survey-ended' if fit else 'cold-ok'
    flag=str(first).lower()
    log=dst/(name+'.log')
    with log.open('x') as f:
        proc=subprocess.Popen(['java','-Xms384m','-Xmx1600m','-XX:ActiveProcessorCount=4','-Dfile.encoding=UTF-8','-Djdk.net.hosts.file='+str(dst/'hosts'),'-Dqa.cold=true','-Dqa.homecheck='+str(homecheck).lower(),'-Dqa.navigation='+str(navigation).lower(),'-Dqa.fit='+str(fit).lower(),'-Dqa.first='+flag,'-jar','paper-1.21.4.jar','--nogui'],cwd=server,stdin=subprocess.PIPE,stdout=f,stderr=subprocess.STDOUT)
        try:
            deadline=time.monotonic()+240
            while time.monotonic()<deadline and proc.poll() is None:
                time.sleep(1)
                lines=log.read_text(errors='replace')
                if any(t in lines for t in ['cold-error',finish,'survey-error','navigation-error','joined the game','Tower map loading stopped','Failed to start']):break
        finally:
            if proc.poll() is None:
                proc.stdin.write(b'stop\n')
                proc.stdin.flush()
            proc.wait()
    assert proc.returncode==0
    return verify(name,flag)

def verify(name,flag):
    lines=(dst/(name+'.log')).read_text(errors='replace')
    assert 'All dimensions are saved' in lines and 'cold-ok '+flag in lines
    assert not any(t in lines for t in ['cold-error','joined the game','logged in with entity','Tower map loading stopped'])
    bad=[s for s in lines.splitlines() if ' ERROR]' in s and 'Failed to request yggdrasil public key' not in s]
    assert not bad,bad[:3]
    ids={}
    for w,xyz in spawns.items():
        tag=Nbt(gzip.decompress((server/w/'level.dat').read_bytes())).root()['Data']
        assert tuple(tag['Spawn'+k] for k in 'XYZ')==xyz and int(tag['GameRules']['spawnRadius'])==0
        uid=str(uuid.UUID(bytes=(server/w/'uid.dat').read_bytes()))
        assert lines.count('world-ready '+w+' '+uid+' '+' '.join(map(str,xyz)))==1
        if flag=='false' and w!=HUB:assert lines.count('Tower map ready '+w+' '+uid)==1
        ids[w]=uid
    result=audit(server,7,True)
    assert len(result)==25 and all(q['status']=='OK' for q in result),[q for q in result if q['issues']][:2]
    print(name,'verified',len(ids),len(result),flush=True)
    return ids

def activate():
    pins=inspect(server,7,True)
    cfg=server/'plugins/AshenRPG'
    cfg.mkdir()
    old=(template/'plugins/AshenRPG/config.yml').read_text(encoding='utf8')
    prefix,tail=old.split('tower-map-uuids:')
    assert 'eternal-nexus-uuid:' in tail
    (cfg/'config.yml').write_text(prefix+pins+'\n\neternal-council:'+tail.split('eternal-council:')[1],encoding='utf8')
    # Runtime class dependencies and local plugin assets only. No RPG database or old player state.
    for k in ('BetterModel-2.2.0-paper.jar','ValtheraVisuals.jar','AshenRPG.jar'):
        shutil.copyfile(template/'plugins'/k,server/'plugins'/k)
    shutil.copytree(template/'plugins/BetterModel',server/'plugins/BetterModel')
    assert not list(server.rglob('ashen_realms.db'))
    assert pf.sha(server/'plugins/AshenRPG.jar')=='cea2b0d9b3c05758cdc7ec1dd1d51a62a6dd644a8020acd119701fe93bd611a5'
if __name__=='__main__':
    if sys.argv[1:]==['--first']:
        prepare();boot(True)
    elif sys.argv[1:]==['--restart']:
        a=verify('first','true')
        activate()
        b=boot(False)
        assert a==b
    else:raise ValueError('explicit --first or --restart required')
