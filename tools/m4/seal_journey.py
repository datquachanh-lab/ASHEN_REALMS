"""Run only against the offline seal route build and a new synthetic character."""
import hashlib,subprocess,sys,zipfile
from pathlib import Path
if not __debug__: raise RuntimeError('assertions required')
base=Path('.runtime_sandbox/m4_sealroute')
assert len(sys.argv)==2 and sys.argv[1].isalnum()
out=base/('seals-'+sys.argv[1])
jar=base/'target/AshenRPG.jar'
assert hashlib.sha256(jar.read_bytes()).hexdigest()=='182d6790449af71ef17be6e978232e1b670ed0d3cd913500b4ae0bbe0822d00b'
assert all((base/p).read_bytes()==p.read_bytes() for p in [Path('pom.xml'),*Path('src').rglob('*')] if p.is_file())
with zipfile.ZipFile(jar) as z:
    for p in (base/'target/classes').rglob('*.class'):
        assert z.read(p.relative_to(base/'target/classes').as_posix())==p.read_bytes()
out.mkdir()
args=(base.parent/'m4_heritage/fixture.args').read_text().replace('m4_heritage',base.name)
assert args.count(base.name)==2 and args.startswith('-cp\n".;')
args=args.replace('".;','"'+out.resolve().as_posix()+';')
(out/'fixture.args').write_text(args)

# Reuse the unchanged climb; only add observations, a close/reopen and repeated NPC reads.
source=Path('review/m4/probe/ClimbFixture.java').read_text(encoding='utf8')
def insert(marker,extra):
    global source
    assert source.count(marker)==1
    source=source.replace(marker,extra+'\n                '+marker)
insert("turn(4);",'''String world=TowerPortal.FLOORS.get(floor-1);
                var guide=new com.ashenrealms.rpg.gui.HuntDirectory(world,atlas,
                    key->forest.book().require(world,key).mob(),q,rules,upper);
                double x=atlas.city().x()+.5,z=atlas.city().z()+.5;
                var keyHint=guide.sealRoute(visit,x,z);
                check(keyHint.size()==2&&keyHint.getLast().contains("Nhận chìa khóa"),"no key hint "+floor);
                System.out.println("key-route "+floor+" "+String.join(" | ",keyHint));''')
insert("int goal=visit.requiredLevel();",'''check(guide.sealRoute(visit,x,z).isEmpty(),"unearned seal");''')
insert("turn(5);",'''inspect();
                check(visit.completed()==4&&!visit.passageOpen()&&visit.guardianDefeated(),"stage");
                var receipt=visit.firstGuardian().receipt();
                var coin=visit.gold();
                var wallet=bag();
                var equipped=item();
                var beforeHint=guide.sealRoute(visit,x,z);
                check(beforeHint.size()==2&&beforeHint.getLast().contains("Nhận ấn"),"missing route");
                db.close();
                Files.copy(dir.resolve("fixture.db"),dir.resolve("won-"+floor+".db"));
                db.open();bind();inspect();
                check(receipt.equals(visit.firstGuardian().receipt())&&visit.completed()==4&&!visit.passageOpen(),"restart proof");
                check(coin==visit.gold()&&wallet.equals(bag())&&equipped.equals(item()),"restart assets");
                check(guide.sealRoute(visit,x,z).equals(beforeHint),"restart directions");
                System.out.println("won-route "+floor+" "+receipt+" "+String.join(" | ",beforeHint));''')
insert('check(visit.passageOpen(),"locked");','''check(guide.sealRoute(visit,x,z).isEmpty(),"stale route");
                var afterGold=visit.gold();
                var afterBag=bag();
                var keeper=q.giver(5);
                var replay=(switch(floor){
                    case 1->journal.visit(id,1,keeper);
                    case 2->journal.visitForest(id,1,keeper,forest);
                    case 3->journal.visitMines(id,1,keeper,forest,mine);
                    default->journal.visitFrontier(id,1,keeper,route,floor);
                }).join();
                check(replay.award()==null&&replay.passageOpen()&&afterGold==replay.gold()
                    &&afterBag.equals(bag())&&equipped.equals(item()),"duplicate award");
                check(receipt.equals(replay.firstGuardian().receipt()),"changed proof");
                System.out.println("seal-route "+floor+" "+coin+" "+afterGold+" "+receipt);''')
fixture=out/'ClimbFixture.java'
fixture.write_text(source,encoding='utf8')
subprocess.run(['javac','-proc:none','-encoding','UTF-8','@'+str(out/'fixture.args'),'-d',str(out),str(fixture)],check=True)
with (out/'journey.log').open('x',encoding='utf8') as log:
    result=subprocess.run(['java','-Dfile.encoding=UTF-8','-Xmx512m','@'+str(out/'fixture.args'),'com.ashenrealms.rpg.database.ClimbFixture',str(out)],stdout=log,stderr=subprocess.STDOUT)
print('\n'.join((out/'journey.log').read_text(encoding='utf8',errors='replace').splitlines()[-12:]))
sys.exit(result.returncode)
