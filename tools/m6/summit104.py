"""Assemble the local-only kit and compare its loaded classes with both Guardian measurements."""
import io
from copy import copy
import json
import sys
from zipfile import ZipFile, ZIP_DEFLATED
import privacy100 as prior

s = prior.s
check = s.check
output = s.QA / 'Summit104-private.zip'
target = s.QA / 'm4_summit104'
core = s.QA / 'm4_townwalk103/target/AshenRPG.jar'
reports = s.ROOT / 'review/m4'
pin = json.loads((reports/'warden103-offline.json').read_bytes())['jar']
prefix = 'com/ashenrealms/rpg/listeners/'


def assemble(build):
    check(s.digest(prior.KIT.read_bytes())==prior.KIT_PIN, 'baseline')
    check(s.digest(core.read_bytes())==pin, 'tested candidate')
    with ZipFile(prior.KIT) as z:
        check(s.digest(z.read(s.JAR))==s.CORE, 'original core')
        with ZipFile(io.BytesIO(z.read(s.JAR))) as old, ZipFile(core) as new:
            a,b=set(old.namelist()),set(new.namelist())
            check(len(a)==len(old.namelist()) and len(b)==len(new.namelist()) and a<=b,'entries')
            changed=sorted((b-a) | {k for k in a if old.read(k)!=new.read(k)})
            check(set(changed)=={prefix+k+'.class' for k in (
                'WardenFight','WardenWarning','WardenWarning$1','GuardianFight','EclipseWarning','EclipseWarning$Point')},
                changed)
        if build:
            with ZipFile(output,'x',compression=ZIP_DEFLATED,compresslevel=6) as kit:
                for entry in z.infolist():
                    kit.writestr(copy(entry),core.read_bytes() if entry.filename==s.JAR else z.read(entry.filename))
        with ZipFile(output) as kit:
            check(kit.namelist()==z.namelist() and len(set(kit.namelist()))==741,'inventory')
            for name in kit.namelist():
                check(kit.read(name)==(core.read_bytes() if name==s.JAR else z.read(name)),name)
    return s.digest(output.read_bytes()),changed


def main(build):
    sha, changed = assemble(build and not output.exists())
    check(sha=='6702129181c59a357c88e008e616347a898b95f42383ae7ea8979e3916cd917b','kit fingerprint')
    s.smoke.PROOF['pins'][s.a.REGALIA]=s.a.PINS['pack']
    bundle=(output,sha)
    if build:
        server=s.smoke.prepare(target,archives=[bundle])
        with ZipFile(output) as z:
            for name in z.namelist():
                check((server/name).read_bytes()==z.read(name),name)
        for phase in ('fresh','restart'):
            s.smoke.run(server,phase,core_hash=pin)
            check(s.digest((server/s.MAP_CFG).read_bytes())==prior.PIN,'map config')
    result=s.smoke.report(target,core_hash=pin,bundle=bundle)
    for phase in ('fresh','restart'):
        lines=(target/(phase+'.log')).read_text(errors='replace').splitlines()
        for token in ('Initialized 7 plugins','AuthMe admission active:', 'Enabling NMinimap v'):
            check(sum(token in line for line in lines)==1,token)
        done=next(i for i,t in enumerate(lines) if 'Done (' in t)
        warnings=[i for i,t in enumerate(lines) if 'for static marker' in t]
        check(all(i<done for i in warnings),'late warnings')
        result[phase]['early_marker_warnings']=len(warnings)
    check(s.digest((target/'server'/s.MAP_CFG).read_bytes())==prior.PIN,'map settings')
    with ZipFile(target/'server/plugins/.paper-remapped/AshenRPG.jar') as loaded:
        matches={}
        for path,key,report in [('GuardianFight','guardian_fight_remapped','eclipse102'),
                                ('WardenFight','warden_fight_remapped','warden104')]:
            expected=json.loads((reports/(report+'-paper.json')).read_bytes())[key]
            actual=s.digest(loaded.read(prefix+path+'.class'))
            check(expected==actual,path)
            matches[path]=actual
    result.update(kit=sha,bytes=output.stat().st_size,base=prior.KIT_PIN,unchanged_files=740,
                  jar_delta=changed,remap_matches=matches,auth_flow='NOT_RUN',release='HOLD')
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    check(sys.argv[1:] in (['--run'],['--report-only']),'mode')
    main(sys.argv[1]=='--run')
