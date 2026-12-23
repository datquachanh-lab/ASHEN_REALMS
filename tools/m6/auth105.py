"""Vietnamese AuthMe onboarding in a disposable Summit104 copy. No client, account, or login."""
import io
import json
import os
import sqlite3
import subprocess
import sys
from contextlib import closing
from copy import copy
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import yaml
import summit104 as base

s,check=base.s,base.check
root=Path(__file__).resolve().parent
target=s.QA/'m4_auth105'
server=target/'server'
probe=server/'plugins/Auth105Probe.jar'
kit=s.QA/'Summit105-private.zip'
previous=json.loads((s.ROOT/'review/m5/summit104-paper.json').read_bytes())['kit']
cfg='plugins/AuthMe/config.yml'
locale='plugins/AuthMe/messages/messages_vn.yml'
overlay=yaml.safe_load((root/'auth105-vn.yml').read_bytes())
language={'messagesLanguage':'vn','perPlayerLocale':False}


def payload():
    check(s.digest(base.output.read_bytes())==previous,'base')
    with ZipFile(base.output) as archive, ZipFile(io.BytesIO(archive.read('plugins/AuthMe.jar'))) as plugin:
        raw=plugin.read('messages/messages_vn.yml').decode()
    doc=yaml.compose(raw)
    spans=[]
    data=yaml.safe_load(raw)
    for group,section in doc.value:
        for key,old in section.value:
            path=group.value+'.'+key.value
            if path in overlay:
                check('%' not in old.value and "'" not in overlay[path],path)
                data[group.value][key.value]=overlay[path]
                spans.append((old.start_mark.index,old.end_mark.index,overlay[path]))
    check(len(spans)==len(overlay)==23,'message keys')
    for start,end,value in reversed(spans):
        raw=raw[:start]+"'"+value+"'"+raw[end:]
    check(yaml.safe_load(raw)==data,'locale')
    return {cfg:yaml.safe_dump({'settings':language}).encode(),locale:raw.encode()}


def stage():
    additions=payload()
    if not kit.exists():
        with ZipFile(base.output) as old, ZipFile(kit,'x') as new:
            for info in old.infolist():
                new.writestr(copy(info),old.read(info),compresslevel=6)
            for path,b in additions.items():
                new.writestr(ZipInfo(path),b,compress_type=ZIP_DEFLATED)
    with ZipFile(base.output) as old, ZipFile(kit) as new:
        check(new.namelist()==old.namelist()+list(additions),'kit files')
        for name in old.namelist():
            check(new.read(name)==old.read(name),name)
        for name,b in additions.items():
            check(new.read(name)==b,name)
    fingerprint=s.digest(kit.read_bytes())
    check(fingerprint=='a2bca0542c01b5db60f23e6a421b9b51b56e6535437413ed26fb8316bb82095b','kit digest')
    return fingerprint


def compile_probe():
    out=target/'probe'
    out.mkdir()
    (target/'keys.txt').write_text('\n'.join(overlay),encoding='utf8')
    cp=os.pathsep.join(p.as_posix() for p in [server/'plugins/AuthMe.jar',*sorted((server/'libraries').rglob('*.jar'))])
    args=target/'compile.args'
    args.write_text(f'-proc:none -encoding UTF-8 -cp "{cp}" -d "{out.as_posix()}" "{(root/"Auth105Probe.java").as_posix()}"')
    subprocess.run(['javac','@'+str(args)],check=True)
    with ZipFile(probe,'x') as z:
        z.writestr('plugin.yml',"name: Auth105Probe\nversion: '1'\napi-version: '1.21.4'\nmain: qa.Auth105Probe\ndepend: [AuthMe, AshenRPG]\n")
        z.write(out/'qa/Auth105Probe.class','qa/Auth105Probe.class')


def compare():
    expected=yaml.safe_load((base.target/'server'/cfg).read_bytes())
    expected['settings'].update(language)
    live=yaml.safe_load((server/cfg).read_bytes())
    check(live==expected,'settings differ outside language')
    messages=yaml.safe_load((server/locale).read_bytes())
    for k,v in overlay.items():
        group,key=k.split('.')
        check(messages[group][key]==v,k)
    for name,table in [('NMinimap/database.db','nminimap_players'),('AuthMe/authme.db','authme')]:
        path=server/'plugins'/name
        check(path.is_file() and not list(path.parent.glob(path.name+'-*')),name)
        with closing(sqlite3.connect(path.as_uri()+'?mode=ro&immutable=1',uri=True)) as db:
            check(db.execute('pragma integrity_check').fetchall()==[('ok',)],name)
            check(db.execute('SELECT COUNT(*) FROM '+table).fetchone()==(0,),table)


def verify_messages():
    results=(target/'rendered.txt').read_text(encoding='utf8').splitlines()
    expected=[lang+'\t'+k+'\t'+v.replace('&','§') for lang in ['vi_VN','en_US'] for k,v in overlay.items()]
    check(results==expected,'message text or formatting')
    return len(results)


def main(run):
    check(run or kit.is_file(),'missing kit')
    pin=stage()
    s.smoke.PROOF['pins'][s.a.REGALIA]=s.a.PINS['pack']
    if run:
        s.smoke.prepare(target,archives=[(kit,pin)])
        compile_probe()
        s.smoke.run(server,'probe',core_hash=base.pin,wait_for='Auth105 resolved 46')
        compare()
        verify_messages()
        probe.rename(target/probe.name)
        for phase in ('fresh','restart'):
            s.smoke.run(server,phase,core_hash=base.pin)
            compare()
    compare()
    result=s.smoke.report(target,core_hash=base.pin,bundle=(kit,pin))
    check(not probe.exists() and (target/probe.name).is_file(),'QA probe removed')
    warnings={}
    for phase in ('probe','fresh','restart'):
        text=(target/(phase+'.log')).read_text(errors='replace')
        s.smoke.check_log(text)
        row=json.loads((target/(phase+'.json')).read_bytes())
        check(row['log_sha256']==s.digest((target/(phase+'.log')).read_bytes()) and
              row['exit']==row['players']==row['character_rows']==0 and row['db_integrity']=='ok',phase)
        warnings[phase]=dict(geoip_disabled='GeoIp protections will be disabled' in text,
                             marker_warnings=text.count('for static marker'))
        check(text.count('AuthMe admission active:')==1 and text.count('Enabling NMinimap v')==1,'hooks')
        check(('Auth105 resolved 46' in text)==(phase=='probe'),'probe')
        if phase!='probe':
            check('Initialized 7 plugins' in text and 'Auth105Probe' not in text,'clean')
    result.update(kit=pin,base=previous,locale=language,unchanged_files=741,authme_rows=0,warnings=warnings,
                  rendered_sha256=s.digest((target/'rendered.txt').read_bytes()),
                  lookup=verify_messages(),input='AuthMe Messages.retrieve with vi_VN and en_US proxy recipients',
                  probe_log=s.digest((target/'probe.log').read_bytes()),auth_flow='NOT_RUN',release='HOLD')
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    check(sys.argv[1:] in (['--run'],['--report-only']),'mode')
    main(sys.argv[1]=='--run')
