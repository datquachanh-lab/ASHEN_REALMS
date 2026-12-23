"""Verify same-UUID guest isolation in the Paper listener layer on a disposable Summit105 copy."""
from copy import copy
from zipfile import ZipFile
from pathlib import Path
import subprocess
import json
import os
import sys
import auth105 as base

s,check=base.s,base.check
smoke=s.smoke
folder=s.QA/'m4_visits106'
kit=s.QA/'Summit106-private.zip'
previous=json.loads((s.ROOT/'review/m4/auth105-paper.json').read_bytes())['kit']
jar=s.QA/'m4_townwalk106/target/AshenRPG.jar'
pin=json.loads((s.ROOT/'review/m4/visits106-offline.json').read_bytes())['jar']
source=Path(__file__).resolve().with_name('Visits106Probe.java')
marker='Visits106 checked joins=2 quits=2 early_admissions=0'


def prepare_probe(server):
    out = folder / 'probe'
    out.mkdir()
    cp = os.pathsep.join(p.as_posix() for p in [jar, *sorted((server / 'libraries').rglob('*.jar'))])
    argfile = folder / 'compile.args'
    argfile.write_text(f'-proc:none -encoding UTF-8 -cp "{cp}" -d "{out.as_posix()}" "{source.as_posix()}"')
    subprocess.run(['javac', '@'+str(argfile)], check=True)
    with ZipFile(server / 'plugins/Visits106Probe.jar', 'x') as plugin:
        plugin.writestr('plugin.yml', "name: Visits106Probe\nversion: '1'\napi-version: '1.21.4'\n"
                        "main: qa.Visits106Probe\ndepend: [AshenRPG]\n")
        for f in out.rglob('*.class'):
            plugin.write(f, f.relative_to(out).as_posix())


def main(run):
    check(s.digest(base.kit.read_bytes())==previous and s.digest(jar.read_bytes())==pin,'input')
    with ZipFile(base.kit) as old:
        if run and not kit.exists():
            with ZipFile(kit,'x') as z:
                for entry in old.infolist():
                    z.writestr(copy(entry),jar.read_bytes() if entry.filename==s.JAR else old.read(entry),compresslevel=6)
        with ZipFile(kit) as new:
            check(old.namelist()==new.namelist() and len(set(new.namelist()))==743,'inventory')
            for name in old.namelist():
                check(new.read(name)==(jar.read_bytes() if name==s.JAR else old.read(name)),name)
    bundle=(kit,s.digest(kit.read_bytes()))
    smoke.PROOF['pins'][s.a.REGALIA]=s.a.PINS['pack']
    if run:
        server=smoke.prepare(folder,archives=[bundle])
        prepare_probe(server)
        smoke.run(server,'probe',core_hash=pin,wait_for=marker)
        (server/'plugins/Visits106Probe.jar').rename(folder/'Visits106Probe.jar')
        for phase in ('fresh','restart'):
            smoke.run(server,phase,core_hash=pin)
    result=smoke.report(folder,core_hash=pin,bundle=bundle)
    for phase in ('probe','fresh','restart'):
        log=(folder/(phase+'.log')).read_bytes()
        text=log.decode(errors='replace')
        smoke.check_log(text)
        row=json.loads((folder/(phase+'.json')).read_bytes())
        check(row['log_sha256']==s.digest(log) and row['exit']==row['players']==row['character_rows']==0
              and row['db_integrity']=='ok','lifecycle')
        check(text.count('AuthMe admission active:')==text.count('Enabling NMinimap v')==1,'hooks')
        if phase=='probe':
            check(text.count(marker)==1,'listener probe')
            result['probe_log']=s.digest(log)
        else:
            check('Initialized 7 plugins' in text and 'Visits106Probe' not in text,'clean')
            result[phase]['early_marker_warnings']=text.count('for static marker')
    result.update(base=previous,kit=bundle[1],unchanged=742,
                  input='2 synthetic PlayerJoinEvent and 2 PlayerQuitEvent, same UUID proxies, registered R4Appearance and AuthAdmission only',
                  early_admissions=0,client='NOT_RUN',login='NOT_RUN',pack_status='NOT_RUN',release='HOLD')
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    check(sys.argv[1:] in (['--run'],['--report-only']),'mode')
    main(sys.argv[1]=='--run')
