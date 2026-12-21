"""One disposable localhost copy of the stopped V4 course. No real player."""
from pathlib import Path
import hashlib,json,shutil,subprocess,time,socket,sys
if not __debug__:raise RuntimeError('assertions required')
base=Path('.runtime_sandbox/m4_bossbook').resolve()
src=base/'course'
label='meadow'
if __name__=='__main__' and sys.argv[1:]:
    assert sys.argv[1:] in (['--density'],['--dividend'],['--rhythm'],['--activity'])
    label=sys.argv[1][2:]
probe=label.capitalize()+'Probe'
dst=base/label
server=dst/'server'
doc=Path('review/m4')
report=json.loads((doc/'course-paper.json').read_bytes())
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def checked_chunks():
    # Paper also persists partial neighbours. Only request full chunks verified on warm boot.
    chunks=set()
    for row in (src/'server/course.tsv').read_text().splitlines():
        world,z,left,right,*_=row.split()
        chunks.update((world,i,int(z)>>4) for i in range(int(left)>>4,(int(right)>>4)+1))
    assert len(chunks)==8016
    return chunks
def inputs():
    assert src.resolve()==src and not dst.exists()
    assert 'All dimensions are saved' in (src/'restart.log').read_text(errors='replace')
    assert digest(src/'server/plugins/AshenRPG.jar')=='7ce97eddc33e537ad09808e0e6405e16869b3beb7adc105684b4ca7834f7edb1'
    assert not list((src/'server/plugins/AshenRPG').glob('ashen_realms.db-*'))
    for name,h in report['sha256'].items():
        if '/server/' in name:assert digest(Path(name))==h,name
    assert not any(p.is_symlink() or p.stat().st_file_attributes&1024 for p in (src/'server').rglob('*'))
    props=set((src/'server/server.properties').read_text().splitlines())
    assert {'server-ip=127.0.0.1','server-port=25755','enable-rcon=false','enable-query=false','resource-pack='}<=props
    with socket.socket() as s:s.bind(('127.0.0.1',25755))
    dst.mkdir()
    (dst/'probe').mkdir()
    args=(src/'probe.args').read_text().replace('CourseProbe.java',probe+'.java').replace('/course/probe"',f'/{label}/probe"')
    if label=='activity':
        candidate=base.parent/'m4_activity/target/AshenRPG.jar'
        subprocess.run([sys.executable,'-B','-X','utf8','tools/m4/audit_activity.py','--offline'],check=True)
        original=(src/'server/plugins/AshenRPG.jar').as_posix()
        assert args.count(original)==1
        args=args.replace(original,candidate.as_posix())
    assert f'"{dst.as_posix()}/probe"' in args
    (dst/'probe.args').write_text(args)
    subprocess.run(['javac','@'+str(dst/'probe.args')],check=True)
    (dst/'probe/plugin.yml').write_text((src/'probe/plugin.yml').read_text().replace('CourseProbe',probe))
    shutil.copyfile(src/'hosts',dst/'hosts')
    shutil.copytree(src/'server',server,ignore=shutil.ignore_patterns('logs','.paper-remapped','session.lock','CourseProbe.jar'))
    subprocess.run(['jar','cf',str(server/'plugins'/(probe+'.jar')),'-C',str(dst/'probe'),'.'],check=True)
    if label=='dividend':
        seed=base.parent/'m4_hunt_share/gate-input'
        assert digest(seed/'fixture.db')=='0a39a0ba22583f4de1f7f9fa956dedaa0f445be88c3d4eb497bb1399d0d5e312'
        assert not list(seed.glob('fixture.db-*'))
        recovery={p.name for p in seed.glob('character_recovery*')}
        assert recovery=={p.name for p in (server/'plugins/AshenRPG').glob('character_recovery*')}
        for name in recovery:shutil.copyfile(seed/name,server/'plugins/AshenRPG'/name)
        shutil.copyfile(seed/'fixture.db',server/'plugins/AshenRPG/ashen_realms.db')
        shutil.copyfile(seed/'owners.txt',server/'owners.txt')
        return
    if label=='activity':
        shutil.copyfile(candidate,server/'plugins/AshenRPG.jar')
    if label=='rhythm':
        candidate=base.parent/'m4_forgewallet/target/AshenRPG.jar'
        assert digest(candidate)=='d99afb12229528ab65fbf464221ed08f0783f2f69763ac1e0b0219f8def81002'
        shutil.copyfile(candidate,server/'plugins/AshenRPG.jar')
    verified=checked_chunks()
    with (server/'meadow.tsv').open('x') as out:
        for w,data in report['worlds'].items():
            for z in data['zones']:
                x,y,b=z['center']
                radius=92 if label=='density' else 48
                chunks=[f'{i},{j}' for i in range((x-radius)//16,(x+radius)//16+1) for j in range((b-radius)//16,(b+radius)//16+1)
                        if (w,i,j) in verified]
                print(w,x,y,b,';'.join(chunks),*(','.join(map(str,[m['id'],*m['example']])) for m in z['mobs']),sep='\t',file=out)
def run(warm=False):
    log=dst/('restart.log' if warm else 'paper.log')
    with log.open('x',encoding='utf8') as out:
        p=subprocess.Popen(['java','-Xms512m','-Xmx1800m','-Dfile.encoding=UTF-8','-Djdk.net.hosts.file='+str(dst/'hosts'),f'-Dqa.{label}=true',f'-Dqa.warm={str(warm).lower()}','-jar','paper-1.21.4.jar','--nogui'],cwd=server,stdin=subprocess.PIPE,stdout=out,stderr=subprocess.STDOUT)
        try:
            deadline=time.monotonic()+600
            while p.poll() is None and time.monotonic()<deadline:
                time.sleep(1)
                if label+'-finished' in log.read_text(errors='replace'):break
        finally:
            if p.poll() is None:
                p.stdin.write(b'stop\n')
                p.stdin.flush()
            print('Paper exit',p.wait())
    lines=log.read_text(errors='replace')
    assert p.returncode==0 and label+'-verified' in lines and 'All dimensions are saved' in lines
if __name__=='__main__':
    inputs()
    run()
    if label=='dividend':
        db=server/'plugins/AshenRPG/ashen_realms.db'
        assert not list(db.parent.glob(db.name+'-*'))
        shutil.copyfile(db,dst/'after-first.db')
        run(True)
