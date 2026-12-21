"""Run only against the offline guardlevel build and a new synthetic character."""
import json,shutil,hashlib,subprocess,sys,zipfile
from pathlib import Path
if not __debug__: raise RuntimeError('assertions required')
base=Path('.runtime_sandbox/m4_guardlevel')
assert len(sys.argv)==2 and sys.argv[1].isalnum()
out=base/('sentinel-'+sys.argv[1])
jar=base/'target/AshenRPG.jar'
assert hashlib.sha256(jar.read_bytes()).hexdigest()=='f81ef7d15143b57d24f4e23c42ac336196e744b34bf740dd50c38d667b4a88d4'
assert all((base/p).read_bytes()==p.read_bytes() for p in [Path('pom.xml'),*Path('src').rglob('*')] if p.is_file())
with zipfile.ZipFile(jar) as z:
    for p in (base/'target/classes').rglob('*.class'):
        assert z.read(p.relative_to(base/'target/classes').as_posix())==p.read_bytes()
out.mkdir()
args=(base.parent/'m4_heritage/fixture.args').read_text().replace('m4_heritage',base.name)
assert args.count(base.name)==2 and args.startswith('-cp\n".;')
args=args.replace('".;','"'+out.resolve().as_posix()+';')
(out/'fixture.args').write_text(args)
src=Path('review/m4/probe/SentinelKit.java')
(out/src.name).write_bytes(src.read_bytes())
subprocess.run(['javac','-proc:none','-encoding','UTF-8','@'+str(out/'fixture.args'),'-d',str(out),str(out/src.name)],check=True)
data=json.loads(Path('review/m4/classkit-sqlite.json').read_text(encoding='utf-8-sig'))
for role,summary in data['roles'].items():
    seed=base/'classkit-a2'/role/'floor-4.db'
    expected=data['hashes'][seed.as_posix()]
    assert hashlib.sha256(seed.read_bytes()).hexdigest()==expected and not list(seed.parent.glob(seed.name+'-*'))
    folder=out/role
    folder.mkdir()
    shutil.copyfile(seed,folder/'fixture.db')
    with (folder/'sentinel.log').open('x') as log:
        result=subprocess.run(['java','-Xmx512m','@'+str(out/'fixture.args'),'com.ashenrealms.rpg.database.SentinelKit',str(folder),summary['owner']],stdout=log,stderr=subprocess.STDOUT)
    print(role,(folder/'sentinel.log').read_text(errors='replace').splitlines()[-1])
    assert hashlib.sha256(seed.read_bytes()).hexdigest()==expected
    if result.returncode:sys.exit(result.returncode)
