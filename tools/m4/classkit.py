"""Run only against the offline guardlevel build and a new synthetic character."""
import hashlib,subprocess,sys,zipfile
from pathlib import Path
if not __debug__: raise RuntimeError('assertions required')
base=Path('.runtime_sandbox/m4_guardlevel')
assert len(sys.argv)==2 and sys.argv[1].isalnum()
out=base/('classkit-'+sys.argv[1])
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
for name in ['LoadoutFixture.java','ClassKitFixture.java']:
    (out/name).write_bytes((Path('review/m4/probe')/name).read_bytes())
subprocess.run(['javac','-proc:none','-encoding','UTF-8','@'+str(out/'fixture.args'),'-d',str(out),str(out/'ClassKitFixture.java'),str(out/'LoadoutFixture.java')],check=True)
with (out/'classkit.log').open('x') as log:
    result=subprocess.run(['java','-Xmx512m','@'+str(out/'fixture.args'),'com.ashenrealms.rpg.database.ClassKitFixture',str(out)],stdout=log,stderr=subprocess.STDOUT)
print('\n'.join((out/'classkit.log').read_text(errors='replace').splitlines()[-14:]))
sys.exit(result.returncode)
