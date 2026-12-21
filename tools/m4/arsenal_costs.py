"""Isolated branches from the closed four-class SQLite journey, never a server DB."""
from pathlib import Path
import hashlib,json,sys,subprocess,shutil
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
base=Path('.runtime_sandbox/m4_townwalk09')
parent=base/'first-forge-Arsenal01'
data=json.loads(Path('review/m4/arsenal.json').read_bytes())
assert __debug__ and all(sha(Path(k))==v for k,v in data['hashes'].items())
assert all((base/p).read_bytes()==p.read_bytes() for p in [Path('pom.xml'),*Path('src').rglob('*')] if p.is_file())
assert sys.argv[1].isalnum()
out=base/('costs-'+sys.argv[1])
if __name__=='__main__':
    out.mkdir()
    files=[]
    for k in ('ArsenalCosts','ClimbFixture','ArsenalJourney'):
        src=Path('review/m4/probe')/(k+'.java')
        if k!='ArsenalCosts':assert sha(src)==sha(parent/src.name)
        files.append(shutil.copyfile(src,out/src.name))
    args=out/'fixture.args'
    cp=(parent/'fixture.args').read_text()
    assert cp.count(parent.resolve().as_posix())==1
    args.write_text(cp.replace(parent.resolve().as_posix(),out.resolve().as_posix()))
    subprocess.run(['javac','-encoding','UTF-8','-proc:none','@'+str(args),'-d',str(out),*map(str,files)],check=True)
    with (out/'actors.txt').open('x') as f:
        for job in data['jobs']:
            k=job['job']
            p=parent/'runs'/k/'fixture.db'
            assert not list(p.parent.glob('*.db-*')) and sha(p)==data['hashes'][p.as_posix()]
            dest=out/k/'prepare'
            dest.mkdir(parents=True)
            shutil.copyfile(p,dest/p.name)
            print(k,job['owner'],file=f)
    log=out/'costs.log'
    with log.open('x') as f:
        proc=subprocess.run(['java','-Xmx384m','@'+str(args),'com.ashenrealms.rpg.database.ArsenalCosts',str(out)],stdout=f,stderr=subprocess.STDOUT)
    lines=log.read_text(errors='replace').splitlines()
    print(*([l for l in lines if l.startswith('cost-ok')] if not proc.returncode else lines[-14:]),sep='\n')
    assert all(sha(Path(k))==v for k,v in data['hashes'].items())
    sys.exit(proc.returncode)
