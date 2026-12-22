"""Run only against the offline seal route build and a new synthetic character."""
import hashlib,subprocess,sys,zipfile
from pathlib import Path
if not __debug__: raise RuntimeError('assertions required')
atomic=sys.argv[2:]==['--duo71']
duo=atomic or sys.argv[2:]==['--duo64']
current=duo or sys.argv[2:]==['--qa64']
base=Path('.runtime_sandbox')/('m4_townwalk71' if atomic else 'm4_townwalk64' if current else 'm4_sealroute')
assert (current or len(sys.argv)==2) and sys.argv[1].isalnum()
out=base/('seals-'+sys.argv[1])
jar=base/'target/AshenRPG.jar'
expected='c841ddd08eb8f14085d09da0e740c7053e386e1a1938d714214fee1b7870a0b8' if current else '182d6790449af71ef17be6e978232e1b670ed0d3cd913500b4ae0bbe0822d00b'
if atomic:expected='74da2e1b2da4a7c26dbc11cdb778c1186b61e8a2b546c745e36f2f7417387136'
assert hashlib.sha256(jar.read_bytes()).hexdigest()==expected
assert all((base/p).read_bytes().replace(b'\r\n',b'\n')==p.read_bytes().replace(b'\r\n',b'\n') for p in [Path('pom.xml'),*Path('src').rglob('*')] if p.is_file())
with zipfile.ZipFile(jar) as z:
    for p in (base/'target/classes').rglob('*.class'):
        assert z.read(p.relative_to(base/'target/classes').as_posix())==p.read_bytes()
out.mkdir()
if current:
    from xml.etree import ElementTree as ET
    xml,=(base/'target/surefire-reports').glob('TEST-*.EconomyCreditTest.xml')
    paths=[Path(p).resolve(strict=True) for p in ET.parse(xml).find(".//property[@name='java.class.path']").get("value").split(';') if p]
    assert paths[:2]==[(base/'target'/name).resolve() for name in ('test-classes','classes')]
    assert all(p.suffix=='.jar' and p.is_relative_to((Path.home()/'.m2/repository').resolve()) for p in paths[2:])
    args='-cp\n"'+';'.join(p.as_posix() for p in [out.resolve(),jar.resolve(),paths[0],*paths[2:]])+'"\n'
else:
    args=(base.parent/'m4_heritage/fixture.args').read_text().replace('m4_heritage',base.name)
    assert args.count(base.name)==2 and args.startswith('-cp\n".;')
    args=args.replace('".;','"'+out.resolve().as_posix()+';')
(out/'fixture.args').write_text(args)
if duo:
    sources=['review/m4/probe/'+name+'.java' for name in ('ClimbFixture','DuoClimb')]
    if atomic:
        # Keep the sealed QA64 fixture intact. Only replace its obsolete per-person settlement.
        source=Path(sources[1]).read_text(encoding='utf8')
        start=source.index('        for(var win:wins){')
        stop=source.index('        for(var h:pair){',start)
        assert source[start:stop].count('c.loot.guardian(win)')==2
        batch="""        var rewards=c.loot.guardianTeam(wins).join();
        var replay=c.loot.guardianTeam(wins.reversed()).join();
        check(rewards.size()==2 && rewards.keySet().equals(replay.keySet()),"team size");
        for(var win:wins){
            var owner=win.recipient().owner();
            var result=rewards.get(owner);
            var repeated=replay.get(owner);
            check(result.creditedNow() && receipts.add(result.receipt()) && !repeated.creditedNow()
                && result.receipt().equals(repeated.receipt()),"guardian replay");
        }
"""
        sources[1]=out/'DuoClimb.java'
        sources[1].write_text(source[:start]+batch+source[stop:],encoding='utf8',newline='\n')
    subprocess.run(['javac','-proc:none','-encoding','UTF-8','@'+str(out/'fixture.args'),'-d',str(out),*sources],check=True)
    with (out/'duo.log').open('xb') as log:
        run=subprocess.run(['java','-Dfile.encoding=UTF-8','-Dstdout.encoding=UTF-8','-Dstderr.encoding=UTF-8',
            '-XX:ActiveProcessorCount=2','-Xmx384m','@'+str(out/'fixture.args'),
            'com.ashenrealms.rpg.database.DuoClimb',str(out)],stdout=log,stderr=subprocess.STDOUT)
    print('\n'.join((out/'duo.log').read_text(encoding='utf8').splitlines()[-12:]))
    sys.exit(run.returncode)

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
if current:
    source=source.replace('trial.begin(eid,List.of(member));','''int hp=trial.hp(rules);
                trial.begin(eid,List.of(member),Math.ceilDiv(hp,100));
                check(trial.damage(eid,member,hp-1),"guardian damage");
                check(trial.contribution(member).orElseThrow().enough(),"contribution");''').replace(
                    'member.life(),List.of(member)).getFirst()', 'member.life(),List.of(member),1).getFirst()')
    insert('turn(5);','''check(!journal.directory(id,1,forest,route).join().proved(floor+1),"early unlock");
                check(loot.guardianReceipts(id,1,eid).join().getFirst().reward().receipt().equals(receipt),"wrong Guardian");
                check(loot.huntWallet(id,1).join().gold()==coin,"wrong pre-seal gold");''')
    insert('var before=item();','''var saved=loot.huntWallet(id,1).join();
                var stock=new TreeMap<>(bag());
                stock.values().removeIf(v->v==0);
                check(saved.gold()==afterGold&&saved.items().equals(stock)&&saved.level()==level
                        &&saved.xp()==db.row().getXp(),"personal wallet");''')
    insert('System.out.println("climb-floor "+floor+" "+n+" "+db.row().getLevel()+" "+db.row().getGold()+" "+attempts+" "+before.revision());','''check(saved.equals(loot.huntWallet(id,1).join()),"wallet changed after reopen");
                var directory=journal.directory(id,1,forest,route).join();
                check(directory.proved(floor+1)&&!directory.proved(floor+2),"wrong exit");
                System.out.println("wallet-verified "+floor+" "+hp+" "+trial.minimum());''')
fixture=out/'ClimbFixture.java'
fixture.write_text(source,encoding='utf8')
subprocess.run(['javac','-proc:none','-encoding','UTF-8','@'+str(out/'fixture.args'),'-d',str(out),str(fixture)],check=True)
with (out/'journey.log').open('x',encoding='utf8') as log:
    result=subprocess.run(['java','-Dfile.encoding=UTF-8','-Dstdout.encoding=UTF-8','-Dstderr.encoding=UTF-8','-Xmx512m','@'+str(out/'fixture.args'),'com.ashenrealms.rpg.database.ClimbFixture',str(out)],stdout=log,stderr=subprocess.STDOUT)
sys.stdout.reconfigure(errors='backslashreplace')
print('\n'.join((out/'journey.log').read_text(encoding='utf8',errors='replace').splitlines()[-12:]))
sys.exit(result.returncode)
