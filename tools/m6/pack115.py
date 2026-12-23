"""Generate a candidate BetterModel pack in an isolated Paper/BetterModel-only staging directory."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from landmarks110 import smoke, s, check
from astral115 import folder,name
import subprocess, json, time, sys

kit=s.QA/'Summit114-private.zip'
base=json.loads((s.ROOT/'review/m4/aetherion114-paper.json').read_bytes())
model=folder/(name+'.bbmodel')
modelkey='plugins/BetterModel/models/'+model.name
pin='85b9652ec5696f3bd942053bff092de0d1d408af1634c50f923808f01e06adbd'
dest=s.QA/'m4_pack115'
pack=dest/'server/plugins/BetterModel/build.zip'


def generate():
    check(s.digest(kit.read_bytes())==base['kit'] and s.digest(model.read_bytes())==pin,'source')
    archive=s.QA/'pack115-stage.zip'
    with ZipFile(kit) as src, ZipFile(archive,'x',compression=ZIP_DEFLATED) as out:
        for key in src.namelist():
            if key.startswith(('plugins/BetterModel/','world_nexus/','plugins/BetterModel-2.2.0-paper.jar')) and not key.endswith(('/build.zip','/zip-hash.txt')):
                out.writestr(key,src.read(key))
        out.write(model,modelkey)
    server=smoke.prepare(dest,archives=[(archive,s.digest(archive.read_bytes()))])
    smoke.local(server)
    log=dest/'compile.log'
    cmd=['java','-Xms384m','-Xmx1700m','-XX:ActiveProcessorCount=4','-Dfile.encoding=UTF-8',
         '-Djdk.net.hosts.file='+str(dest/'hosts'),'-Djava.net.preferIPv4Stack=true',
         '-Djava.net.useSystemProxies=false','-Dhttp.proxyHost=127.0.0.1','-Dhttp.proxyPort=1',
         '-Dhttps.proxyHost=127.0.0.1','-Dhttps.proxyPort=1','-jar',smoke.PAPER,'--nogui']
    with log.open('xb') as out:
        proc=subprocess.Popen(cmd,cwd=server,stdin=subprocess.PIPE,stdout=out,stderr=subprocess.STDOUT)
        try:
            stop=time.monotonic()+180
            while proc.poll() is None and time.monotonic()<stop:
                time.sleep(1)
                text=log.read_text(errors='replace')
                smoke.check_log_errors(text)
                check('joined the game' not in text,'unexpected login')
                if 'Done (' in text and 'Plugin is loaded.' in text and pack.exists():break
            else:raise RuntimeError('pack unavailable')
        finally:
            if proc.poll() is None:
                proc.stdin.write(b'stop\n')
                proc.stdin.flush()
            proc.wait(timeout=120)
    smoke.check_log_errors(log.read_text(errors='replace'))
    check(proc.returncode==0,'exit')
    print(pack.stat().st_size,s.digest(pack.read_bytes()))
    with ZipFile(pack) as z:
        keys=[k for k in z.namelist() if name in k]
        print(len(keys),keys[:4])


if __name__=='__main__':generate()
