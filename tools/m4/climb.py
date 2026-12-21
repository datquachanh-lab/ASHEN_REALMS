"""Run only against the offline forgeproof build and a new synthetic character."""
import hashlib,subprocess,sys,zipfile
from pathlib import Path
if not __debug__: raise RuntimeError('assertions required')
base=Path('.runtime_sandbox/m4_forgeproof')
assert len(sys.argv)==2 and sys.argv[1].isalnum()
out=base/('climb-'+sys.argv[1])
jar=base/'target/AshenRPG.jar'
assert hashlib.sha256(jar.read_bytes()).hexdigest()=='067c1ae4b924e8f20adf77c7ca40a8f56077275e28a740db2eebcb575c6061f8'
assert all((base/p).read_bytes()==p.read_bytes() for p in [Path('pom.xml'),*Path('src').rglob('*')] if p.is_file())
with zipfile.ZipFile(jar) as z:
    for p in (base/'target/classes').rglob('*.class'):
        assert z.read(p.relative_to(base/'target/classes').as_posix())==p.read_bytes()
out.mkdir()
args=(base.parent/'m4_heritage/fixture.args').read_text().replace('m4_heritage',base.name)
assert args.count(base.name)==2 and args.startswith('-cp\n".;')
args=args.replace('".;','"'+out.resolve().as_posix()+';')
(out/'fixture.args').write_text(args)
src=Path('review/m4/probe/ClimbFixture.java')
(out/src.name).write_bytes(src.read_bytes())
subprocess.run(['javac','-proc:none','-encoding','UTF-8','@'+str(out/'fixture.args'),'-d',str(out),str(out/src.name)],check=True)
with (out/'climb.log').open('x') as log:
    result=subprocess.run(['java','-Xmx512m','@'+str(out/'fixture.args'),'com.ashenrealms.rpg.database.ClimbFixture',str(out)],stdout=log,stderr=subprocess.STDOUT)
print('\n'.join((out/'climb.log').read_text(errors='replace').splitlines()[-14:]))
sys.exit(result.returncode)
