package com.ashenrealms.rpg.database;
import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.crafting.*;
import com.ashenrealms.rpg.crafting.TransactionCoordinator.*;
import com.ashenrealms.rpg.database.DeathDurability.*;
import com.ashenrealms.rpg.database.ItemTransactionLedger.*;
import com.ashenrealms.rpg.items.*;
import com.ashenrealms.rpg.listeners.BoundaryStack;
import com.ashenrealms.rpg.resources.ResourceManager;
import com.ashenrealms.rpg.skills.*;
import com.ashenrealms.rpg.stats.*;
import com.google.gson.*;
import org.bukkit.configuration.file.YamlConfiguration;
import org.junit.jupiter.api.*;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;
import java.util.concurrent.locks.ReentrantLock;
import java.lang.reflect.*;
import java.nio.file.*;
import java.sql.*;
import static org.junit.jupiter.api.Assertions.*;
import static com.ashenrealms.rpg.resources.ResourceType.HP;

@TestMethodOrder(MethodOrderer.OrderAnnotation.class)
class CorrectionBoundaryTest {
    static final Path CFG=Path.of("src/main/resources/config");
    static final String RECIPE="recipe_wpn_vanguard_greatsword", U="TIER_UPGRADE", R="EQUIP_REPAIR";
    static final Gson G=new GsonBuilder().serializeNulls().create();
    static UUID uuid(){return UUID.randomUUID();}
    static void waitFor(CountDownLatch gate){
        try {assertTrue(gate.await(12,TimeUnit.SECONDS),"barrier timeout");}
        catch(InterruptedException ex){Thread.currentThread().interrupt();throw new AssertionError(ex);}
    }
    static Field field(String name)throws Exception{
        Field fld=DatabaseManager.class.getDeclaredField(name);fld.setAccessible(true);return fld;
    }
    static final class Rig implements AutoCloseable {
        final GenerationIdentityTest f=new GenerationIdentityTest();
        final UUID a;
        final Path dir;
        final ItemRegistry reg;
        final EnhancementConfig cfg;
        final EquipmentRepository slots=new EquipmentRepository();
        final ResourceRepository rr=new ResourceRepository();
        final Map<UUID,WeaponCustody.Change> pending=new HashMap<>();
        final List<String> trace=new CopyOnWriteArrayList<>();
        final Map<String,Object> evidence=new LinkedHashMap<>();
        SessionKey key;
        UUID w;
        CharacterData row;
        TransactionCoordinator co;
        EquipmentManager gear;
        WeaponTransactions store;
        DeathDurability dd;
        BoundaryStack tags;
        WeaponCustody active;
        int admissions;
        Rig(String code,String expected)throws Exception{this(code,expected,uuid(),false);}
        Rig(String code,String expected,UUID owner,boolean second)throws Exception{
            a=owner;
            dir=Files.createDirectories(Path.of(System.getProperty("qa.dir","target/boundary"))).resolve(code);
            Files.createDirectory(dir);
            f.dir=dir;
            reg=ItemConfigLoader.loadFromPaths(CFG.resolve("items.yml"),CFG.resolve("runes.yml"));
            cfg=CraftingConfigLoader.loadEnhancement(CFG.resolve("enhancement.yml"));
            f.open();
            evidence.put("fixture",code);evidence.put("owner",a);evidence.put("expected",expected);
            evidence.put("trace",trace);
            try{
                if(second){
                    assertTrue(f.db.forCharacter(a,c->f.players.insert(c,f.fresh(a))).join());
                    var preview=f.manager.reviewReset(a,1).join();
                    assertTrue(f.manager.resetConfirmed(a,1,preview).join());
                    assertTrue(f.db.forCharacter(a,c->f.players.insert(c,f.fresh(a))).join());
                    assertEquals(2L,f.db.generation(a));bind();
                    assertNull(row.gender());evidence.put("initial","g2 empty slot, null gender, no assets");hashes();
                    return;
                }
                var character=f.fresh(a);character.setPlayerClass(PlayerClass.VANGUARD);character.setTutorialCompleted(true);
                assertTrue(f.db.forCharacter(a,c->f.players.insert(c,character)).join());
                bind();
                db(c->{
                    f.players.creditGold(c,a,20000L,1234L).orElseThrow();
                    f.wallet.credit(c,a,"mat_floor_01",8);f.wallet.credit(c,a,"mat_floor_02",4);
                    f.wallet.credit(c,a,"stone_t1",2);f.wallet.credit(c,a,"stone_t2",6);
                    return true;
                });
                UUID craft=uuid();
                var made=crafter().craft(craft,a,RECIPE,Tier.T1,(ownerId,x)->{
                    assertEquals(a,ownerId);assertNotNull(x.attempt());
                    w=UUID.fromString(JsonParser.parseString(x.payloadJson()).getAsJsonObject().get("instanceId").getAsString());
                    tags=new BoundaryStack(a,w,"wpn_vanguard_greatsword");
                    return true;
                }).join();
                assertEquals(TxStatus.COMMITTED_DELIVERED,made.status(),made.message());
                assertEquals(w,made.updatedItem().instanceId());evidence.put("instance",w);
                f.db.executeSync(c->{try(var scope=GenerationFence.bind(c,a,1)){
                    return store.change(c,row,live(),this::live,false);
                }});
                reload();active=live();
                // Reproducible T2 setup only. Actual trials use the service RNG with no prescribed outcome.
                UUID setup=uuid();
                var up=new TierUpgradeEngine(co,reg,cfg,new Random(1)::nextDouble).upgrade(setup,a,w,0).join();
                assertEquals(TxStatus.COMMITTED_DELIVERED,up.status(),up.message());
                assertEquals(Tier.T2,up.updatedItem().tier());
                align();
                var death=damage();active=null;
                dd.submit(death).join();align();
                assertEquals(130,item().durability().current());assertEquals(2,tags.rev());
                evidence.put("setupWrites",tags.writes);admissions=0;
                record("initial");hashes();
            }catch(Throwable failure){close();throw failure;}
        }
        void hashes()throws Exception{
            var result=new LinkedHashMap<String,String>();
            for(String part:List.of("fixture.db","fixture.db-wal","fixture.db-shm")){
                Path q=dir.resolve(part);
                result.put(part,Files.exists(q)?HexFormat.of().formatHex(java.security.MessageDigest.getInstance("SHA-256").digest(Files.readAllBytes(q))):"ABSENT");
            }
            evidence.put("initialFiles",result);
        }
        void bind(){
            key=f.manager.sessions().beginSession(a);
            long g=f.db.generation(a);evidence.put("generation",g);
            row=f.db.forGeneration(a,g,c->f.players.findByUuid(c,a).orElseThrow()).join();
            co=f.coordinator();
            gear=new EquipmentManager(reg);gear.bindGeneration(f.db::generation);
            gear.bindWeaponGate((it,e)->active!=null && !f.db.requiresReconciliation()
                && f.manager.sessions().isCurrent(a,key.sessionEpoch()) && active.equals(live())
                && active.matches(it,e==0?key.sessionEpoch():e,1));
            store=new WeaponTransactions(gear,slots,f.items,f.ledger,f.players,f.db);
            dd=new DeathDurability(f.db,store,f.items,f.ledger);
        }
        void restart()throws Exception{
            active=null;pending.clear();f.restart();bind();reload();trace.add("reopen g="+f.db.generation(a)+" epoch="+key.sessionEpoch());
        }
        <T>T db(DatabaseManager.SqlFunction<Connection,T> op){return f.db.forGeneration(a,f.db.generation(a),op).join();}
        void reload(){db(c->gear.loadFromDatabase(c,slots,f.items,a));}
        DualMaterialCraftingEngine crafter()throws Exception{
            return new DualMaterialCraftingEngine(co,reg,CraftingConfigLoader.loadRecipes(CFG.resolve("recipes.yml")));
        }
        ItemInstance item(){return db(c->f.items.findById(c,w).orElseThrow());}
        TxRecord receipt(UUID id){return db(c->f.ledger.findByTxId(c,id).orElse(null));}
        long gold(){return db(c->f.players.findGold(c,a).orElseThrow());}
        long stones(){return db(c->f.wallet.getBalance(c,a,"stone_t2"));}
        int pity(){return db(c->f.pity.getFailCount(c,a,Tier.T3));}
        WeaponCustody live(){return new WeaponCustody(a,1,key.sessionEpoch(),7,w,"wpn_vanguard_greatsword",tags.rev());}
        Snapshot damage(){return new Snapshot(a,1,key.sessionEpoch(),uuid(),uuid(),"FALL",false,true,State.EFFECTIVE,live(),item().durability().current());}
        Snapshot dp(){return new Snapshot(a,1,key.sessionEpoch(),uuid(),uuid(),"FALL",false,true,State.MUTATION_PENDING,null,-1);}
        Plan plan(){return db(c->dd.plan(c,live()));}
        void align(){
            Plan p=plan();
            if(p.advance())tags.apply(p.before(),p.after().revision());
            Plan checked=db(c->dd.recheck(c,live(),p));
            assertFalse(checked.advance());
            assertEquals(checked.target(),db(c->store.eligible(c,live(),row)));
            reload();active=live();admissions++;
        }
        void record(String label){
            var it=item();assertEquals(a,it.ownerUuid());assertEquals(1,it.generation());
            var receipts=db(c->{var list=new ArrayList<>(f.ledger.findDeliveredByOwner(c,a));
                list.addAll(f.ledger.findPendingByOwner(c,a));return list;});
            assertTrue(receipts.stream().allMatch(x->x.intact()&&x.ownerUuid().equals(a)&&x.generation()==1));
            evidence.put(label,Map.of("item",it,"hpSource","see HP group","receipts",receipts,
                "epoch",key.sessionEpoch(),"gold",gold(),"stones",stones(),"pity",pity(),
                "pdc",tags.rev(),"writes",tags.writes,"admissions",admissions));
        }
        void checkU(UUID tx,TxState state,long money,long rocks){
            TxRecord rec=receipt(tx);assertNotNull(rec);assertEquals(state,rec.state());
            assertEquals(U,rec.action());assertEquals(w+"/2",rec.requestKey());assertTrue(rec.intact());
            assertEquals(a,rec.ownerUuid());assertEquals(1,rec.generation());
            var t=JsonParser.parseString(rec.payloadJson()).getAsJsonObject();
            assertEquals(w.toString(),t.get("instanceId").getAsString());
            assertEquals(3,t.get("revision").getAsInt());assertEquals(t.get("tierAfter").getAsString(),item().tier().name());
            assertEquals(t.get("pityCount").getAsInt(),pity());
            assertEquals(3,item().revision());assertEquals(130,item().durability().current());
            assertEquals(money-400,gold());assertEquals(rocks-3,stones());
        }
        CompletableFuture<TxOutcome> up(UUID tx){
            return new TierUpgradeEngine(co,reg,cfg,Math::random).upgrade(tx,a,w,2);
        }
        CompletableFuture<TxOutcome> repair(UUID tx,int rev){return new EquipmentRepairService(co,cfg).repair(tx,a,w,rev);}
        RuneInfusionService rune(){return new RuneInfusionService(co,reg,cfg,Math::random);}
        void guard(){
            co.bindWeaponMutation(new WeaponMutation(){
                public void begin(Operation op,String action,String k){
                    UUID tx=op.tx(),owner=op.owner();long g=op.generation(),e=op.epoch();
                    if(!a.equals(owner)||g!=1||key.sessionEpoch()!=e||active==null||pending.containsKey(a))
                        throw new IllegalStateException("fixture admission refused");
                    var x=new WeaponCustody.Change(tx,action,k,active);
                    if(!x.validRequest())throw new IllegalArgumentException("key");
                    trace.add("guard began "+x);pending.put(a,x);active=null;
                }
                public void finish(Operation op,TxOutcome result,Throwable ex){ UUID tx=op.tx();
                    trace.add("finish "+tx+" "+result+" "+ex+" busy="+co.isPlayerBusy(a));
                }
            });
        }
        void effective(boolean on){
            var actor=new SkillPorts.Actor(new SkillPorts.Life(key,1,uuid()),"vanguard","human",1,90,346,0,Map.of());
            var mods=new EquipmentStatProvider(gear).getStatModifiers(row);
            var power=new WeaponPowerBridge(gear,reg).resolve(actor,null).weaponPower();
            double s=mods.stream().filter(m->m.statType()==StatType.STR).mapToDouble(m->m.value()).sum();
            double v=mods.stream().filter(m->m.statType()==StatType.VIT).mapToDouble(m->m.value()).sum();
            trace.add("quiescent "+Thread.currentThread().getName()+" "+key+" str="+s+" vit="+v+" power="+power+" rev="+tags.rev());
            assertEquals(on,gear.getEffectiveLoadout(a).weapon().isPresent());
            var it=gear.getLoadout(a).weapon().orElseThrow();
            assertEquals(on?reg.requireTemplate(it.templateId()).scaledWeaponPower(it.tier(),it.rarity()):10.0,power,1e-8);
            assertEquals(on?(it.tier()==Tier.T2?6.90:7.92):0,s,1e-8);
            assertEquals(on?(it.tier()==Tier.T2?3.45:3.96):0,v,1e-8);
        }
        public void close()throws Exception{
            try{if(w!=null && !f.db.requiresReconciliation()&&!f.db.isShuttingDown())record("final");}
            finally{
                f.close();
                Files.writeString(dir.resolve("trace.json"),G.toJson(evidence),StandardOpenOption.CREATE_NEW);
            }
        }
    }

    // Only the connection of this synthetic DB is wrapped. All other calls, including equals/hashCode,
    // delegate to the original JDBC connection so the real V4 scope and triggers remain active.
    static final class Fault implements AutoCloseable {
        final Rig r;
        final Connection real;
        final Field f;
        int commits,rollbacks;
        boolean injected;
        @SuppressWarnings("unchecked")
        private static <E extends Throwable> void raise(Throwable error) throws E {throw (E)error;}
        void beforeIntent(UUID t) {
            try {
                    var record=r.f.ledger.findByTxId(real,t).orElseThrow();
                    var written=r.f.items.findById(real,r.w).orElseThrow();
                    r.trace.add("before commit "+record+" "+written+" stones="+r.f.wallet.getBalance(real,r.a,"stone_t2")+" gold="+r.f.players.findGold(real,r.a));
                    assertEquals(TxState.COMMITTED_PENDING_DELIVERY,record.state());
                    assertTrue(record.intact());assertEquals(3,written.revision());
                    assertEquals(1,GenerationFence.expected(r.a));

                assertFalse(real.getAutoCommit());
                injected=true;
            } catch(SQLException ex){throw new AssertionError(ex);}
            Fault.<RuntimeException>raise(new SQLException("after pending before intent"));
        }
        Fault(Rig r,String mode,UUID t)throws Exception{
            this.r=r;f=field("connection");real=(Connection)f.get(r.f.db);
            Connection wrapped=(Connection)Proxy.newProxyInstance(Connection.class.getClassLoader(),
                    new Class<?>[]{Connection.class},(p,m,args)->{
                String name=m.getName();
                if(!injected&&mode.equals("pre")&&name.equals("setAutoCommit")&&Boolean.FALSE.equals(args[0])){
                    injected=true;r.trace.add("before setAutoCommit neutral="+real.getAutoCommit());
                    throw new SQLException("boundary before transaction");
                }
                if(!injected&&mode.equals("rollback")&&name.equals("commit")){
                    var record=r.f.ledger.findByTxId(real,t).orElseThrow();
                    var written=r.f.items.findById(real,r.w).orElseThrow();
                    r.trace.add("before commit "+record+" "+written+" stones="+r.f.wallet.getBalance(real,r.a,"stone_t2")+" gold="+r.f.players.findGold(real,r.a));
                    assertEquals(TxState.COMMITTED_PENDING_DELIVERY,record.state());
                    assertTrue(record.intact());assertEquals(3,written.revision());
                    assertEquals(1,GenerationFence.expected(r.a));
                    injected=true;throw new SQLException("before delegate after pending");
                }
                Object result;
                try{result=m.invoke(real,args);}catch(InvocationTargetException e){throw e.getCause();}
                if(name.equals("commit")){
                    commits++;r.trace.add("delegate commit returned");
                    if(!injected&&mode.equals("lost")){
                        injected=true;throw new SQLException("lost caller ACK after commit");
                    }
                }
                if(name.equals("rollback")){rollbacks++;r.trace.add("delegate rollback returned");}
                return result;
            });
            assertTrue(GenerationFence.enabled(wrapped));
            f.set(r.f.db,wrapped);
        }
        public void close()throws Exception{
            f.set(r.f.db,real);
            r.trace.add("delegate counts commit="+commits+" rollback="+rollbacks+" auto="+real.getAutoCommit());
        }
    }
    @Test void tx02CC06()throws Exception{
        try(var r=new Rig("TX02","real rollback then death summary without bound U or child")){
            r.guard();UUID t=uuid();long g=r.gold(),s=r.stones();int pity=r.pity();
            var before=r.item();var ready=new CountDownLatch(1);var release=new CountDownLatch(1);
            Snapshot snap;CompletableFuture<Receipt> death;
            try(var fault=new Fault(r,"beforeIntent",t)){
            r.co.setCheckpointListenerForTest((cp,id)->{if(cp==TxCheckpoint.BEFORE_COMMIT){
                ready.countDown();waitFor(release);fault.beforeIntent(id);
            }});

                var result=r.up(t);
                try{
                    waitFor(ready);
                    snap=r.dp().captureUpgrade(r.pending.get(r.a),before);assertNotNull(snap.upgrade());
                    death=r.dd.submit(snap);assertFalse(death.isDone());
                }finally{release.countDown();}
                assertEquals(TxStatus.ROLLED_BACK,result.join().status());
                assertEquals(-1,death.join().revision());
                assertTrue(fault.real.getAutoCommit());assertFalse(r.f.db.requiresReconciliation());
                assertTrue(fault.injected);assertEquals(1,fault.rollbacks);assertEquals(1,fault.commits);
            }
            r.restart();
            assertEquals(before,r.item());assertEquals(g,r.gold());assertEquals(s,r.stones());assertEquals(pity,r.pity());
            assertNull(r.receipt(t));assertEquals(2,r.tags.rev());
            var hits=r.db(c->r.f.ledger.findDeliveredByOwner(c,r.a)).stream()
                .filter(x->x.requestKey().startsWith(snap.key())).toList();
            assertEquals(1,hits.size());
            var obj=JsonParser.parseString(hits.get(0).payloadJson()).getAsJsonObject();
            assertTrue(!obj.has("upgradeHash")||obj.get("upgradeHash").isJsonNull());
            assertEquals(0,obj.getAsJsonArray("children").size());
            assertTrue(r.db(c->r.f.ledger.findPendingByOwner(c,r.a)).isEmpty());
            r.align();r.effective(true);assertEquals(2,r.tags.writes);
        }
    }
    @Test void tx03()throws Exception{
        try(var r=new Rig("TX03","real commit, lost caller ACK, P -> L, only then one CAS")){
            long g=r.gold(),s=r.stones();UUID t=uuid();r.guard();
            try(var fault=new Fault(r,"lost",t)){
                var result=r.up(t).join();assertEquals(TxStatus.DATABASE_ERROR,result.status());
                assertTrue(fault.injected);assertEquals(1,fault.commits);assertTrue(r.f.db.requiresReconciliation());
            }
            r.effective(false);assertEquals(2,r.tags.rev());r.restart();
            r.checkU(t,TxState.COMMITTED_PENDING_DELIVERY,g,s);r.record("afterReopen");
            r.effective(false);assertThrows(CompletionException.class,r::plan);
            assertEquals(List.of(t),r.co.reconcilePendingDeliveries(r.a,(a,x)->fail("grant")).join());
            r.checkU(t,TxState.DELIVERED,g,s);
            r.align();r.effective(true);assertEquals(3,r.tags.writes);
            assertFalse(r.plan().advance());assertTrue(r.co.reconcilePendingDeliveries(r.a,(a,x)->fail()).join().isEmpty());
        }
    }
    @Test void tx10AlignedWithoutProof()throws Exception{
        try(var r=new Rig("TX10B","aligned orphan revision must not obtain a usable transition proof")){
            // Adversarial fixture made only with repository CAS, no SQL, no synthetic ledger rows.
            var old=r.item();var next=old.withNextRevision();var before=r.live();r.active=null;
            assertTrue(r.db(c->r.f.items.updateWithRevision(c,next,old.revision())).booleanValue());
            r.tags.apply(before,next.revision());r.restart();
            r.effective(false);int writes=r.tags.writes;
            assertThrows(CompletionException.class,r::plan);
            assertThrows(CompletionException.class,()->r.db(c->r.store.eligible(c,r.live(),r.row)));
            boolean accepted;
            try{
                Plan proposal=r.plan();var again=r.db(c->r.dd.recheck(c,r.live(),proposal));
                var eligible=r.db(c->r.store.eligible(c,r.live(),r.row));
                accepted=!again.advance()&&again.target().equals(eligible)&&again.claim()==null&&again.upgrade()==null;
                r.evidence.put("unprovenPlan",again);
            }catch(CompletionException rejected){
                assertInstanceOf(SQLException.class,rejected.getCause());r.trace.add(rejected.toString());accepted=false;
            }
            assertEquals(writes,r.tags.writes);r.effective(false);
            assertFalse(accepted,"plan + recheck + eligible admitted aligned r3 without any r3 receipt");
        }
    }

    static StatManager stats(Rig r){
        var logger=r.f.logger;
        var stats=new StatManager(
            StatConfig.fromConfig(YamlConfiguration.loadConfiguration(CFG.resolve("stats.yml").toFile()),logger),
            RaceModifierRegistry.fromConfig(YamlConfiguration.loadConfiguration(CFG.resolve("races.yml").toFile()),logger),
            ClassModifierRegistry.fromConfig(YamlConfiguration.loadConfiguration(CFG.resolve("classes.yml").toFile()),logger));
        stats.registerProvider(new EquipmentStatProvider(r.gear));return stats;
    }
    static ResourceManager resources(Rig r){
        return new ResourceManager(com.ashenrealms.rpg.resources.ResourceMaxChangePolicy.CLAMP_CURRENT,r.f.db,r.rr,r.f.logger);
    }
    static double stored(Rig r){return r.db(c->r.rr.findByUuid(c,r.a).orElseThrow()).currentHp();}

    @Test void afterIntentBeforeDelegate()throws Exception{
        try(var r=new Rig("B1","uncertain to caller, unchanged on reopen")){
            r.guard(); var tx=uuid();var item=r.item();long gold=r.gold(),stones=r.stones();
            try(var fault=new Fault(r,"rollback",tx)){
                assertEquals(TxStatus.DATABASE_ERROR,r.up(tx).join().status());
                assertTrue(r.f.db.requiresReconciliation());assertTrue(fault.injected);
                assertEquals(0,fault.commits);assertEquals(1,fault.rollbacks);
            }
            r.effective(false);r.restart();assertNull(r.receipt(tx));assertEquals(item,r.item());
            assertEquals(gold,r.gold());assertEquals(stones,r.stones());assertEquals(2,r.tags.writes);
        }
    }

    @Test void alignedRepairAndRune()throws Exception{
        try(var r=new Rig("P2","repair and rune edges remain admissible when aligned")){
            r.active=null;
            for(int rev=2;rev<=4;rev++){
                var before=r.live();
                var outcome=switch(rev){
                    case 2 -> r.repair(uuid(),rev).join();
                    case 3 -> r.rune().unlockSocket(uuid(),r.a,r.w,rev).join();
                    default -> r.rune().infuseRune(uuid(),r.a,r.w,rev,"rune_ruby").join();
                };
                assertEquals(TxStatus.COMMITTED_DELIVERED,outcome.status(),outcome.message());
                r.tags.apply(before,rev+1);
                r.reload();
                var p=r.plan();assertFalse(p.advance());
                assertEquals(p.target(),r.db(c->r.store.eligible(c,r.live(),r.row)));
                assertEquals(rev+1,r.tags.writes);
            }
        }
    }

    @Test void changedProofAndForeignLife()throws Exception{
        try(var r=new Rig("P34","proof mismatch and stale identifiers fail closed")){
            r.active=null;var p=r.plan();assertFalse(p.proof().isEmpty());
            var fake=new Plan(p.before(),p.after(),p.target(),p.claim(),p.upgrade(),List.of());
            assertThrows(CompletionException.class,()->r.db(c->r.dd.recheck(c,r.live(),fake)));
            var w=r.live();
            for(var v:List.of(new WeaponCustody(r.a,2,w.epoch(),7,r.w,w.template(),2),
                    new WeaponCustody(uuid(),1,w.epoch(),7,r.w,w.template(),2),
                    new WeaponCustody(r.a,1,w.epoch(),7,uuid(),w.template(),2),
                    new WeaponCustody(r.a,1,w.epoch(),7,r.w,"wrong",2))){
                assertThrows(CompletionException.class,()->r.db(c->r.dd.plan(c,v)));
                assertThrows(CompletionException.class,()->r.db(c->r.store.eligible(c,v,r.row)));
            }
            r.effective(false);assertEquals(2,r.tags.writes);
        }
    }

    @Test void hp01cc11()throws Exception{
        try(var r=new Rig("HP01","preserve HP 380 pending proof, no provisional debit or healing")){
            var rm=resources(r);var s=stats(r);
            r.effective(true);
            rm.loadOrInitializeAsync(r.a,s.recalculate(r.row,r.key.sessionEpoch()),true,1).join();
            double cap=rm.getMax(r.a,HP);r.trace.add("initial max "+cap);
            assertEquals(389.5925,cap,1e-7);
            rm.applyLossUpToCurrent(r.a,HP,rm.getCurrent(r.a,HP)-380);
            assertEquals(380,rm.getCurrent(r.a,HP),1e-7);
            assertTrue(rm.savePlayerAsync(r.a).join());assertEquals(380,stored(r),1e-7);
            r.evidence.put("saved",r.db(c->r.rr.findByUuid(c,r.a).orElseThrow()));
            r.restart();r.effective(false);
            var ns=stats(r);var nr=resources(r);

            long epoch=r.key.sessionEpoch();
            var off=ns.recalculate(r.row,epoch);
            assertEquals(345.95,off.getMaxResources().get(HP),1e-7);
            var ticket=nr.beginCustody(r.a,1,epoch);
            var raw=r.db(c->nr.readCustody(c,ticket));
            assertEquals(380,raw.stored().currentHp(),1e-7);
            assertThrows(IllegalStateException.class,()->nr.initializeOrSync(r.a,off));
            assertFalse(nr.markPersistedAndSaveAsync(r.a,off,1).join());
            assertFalse(nr.hasActiveEntry(r.a));assertFalse(nr.isDirty(r.a));
            nr.savePlayerAsync(r.a).join();assertEquals(0,nr.flushDirtyAsync().join().intValue());
            nr.unloadAndSaveAsync(r.a).join();nr.flushForShutdown();
            assertEquals(raw.stored(),r.db(c->r.rr.findByUuid(c,r.a).orElseThrow()));
            var fresh=nr.beginCustody(r.a,1,epoch);
            var verified=r.db(c->nr.readCustody(c,fresh));
            assertFalse(nr.completeCustody(raw,epoch,off));
            assertFalse(nr.completeCustody(verified,epoch+1,off));
            assertTrue(nr.currentCustody(fresh));
            r.align();r.effective(true);var on=ns.recalculate(r.row,epoch);
            assertTrue(nr.completeCustody(verified,epoch,on));
            assertEquals(380,nr.getCurrent(r.a,HP),1e-7);
            assertEquals(389.5925,nr.getMax(r.a,HP),1e-7);
            assertFalse(nr.completeCustody(verified,epoch,off));
            nr.unloadAndSaveAsync(r.a).join();
            var third=nr.beginCustody(r.a,1,epoch);
            var last=r.db(c->nr.readCustody(c,third));
            assertTrue(nr.completeCustody(last,epoch,off));
            assertFalse(nr.completeCustody(last,epoch,off));
            assertEquals(345.95,nr.getCurrent(r.a,HP),1e-7);
            assertTrue(nr.syncEquipmentMax(r.a,1,on,"verified"));
            assertEquals(345.95,nr.getCurrent(r.a,HP),1e-7);
            assertEquals(389.5925,nr.getMax(r.a,HP),1e-7);
        }
    }
    @Test void pendingRetryRemainsRawUntilAdmission()throws Exception{
        try(var r=new Rig("HRetry","retained retry without provisional clamp")){
            var rm=resources(r); long epoch=r.key.sessionEpoch();
            var on=stats(r).recalculate(r.row,epoch);
            rm.loadOrInitializeAsync(r.a,on,true,1).join();
            rm.applyLossUpToCurrent(r.a,HP,rm.getCurrent(r.a,HP)-380);
            var ready=new CountDownLatch(1);var release=new CountDownLatch(1);
            var holder=new AtomicReference<ResourceManager.Custody>();
            var read=r.f.db.forGeneration(r.a,1,c->{
                ready.countDown();waitFor(release);
                return rm.readCustody(c,holder.get());
            });
            waitFor(ready);
            CompletableFuture<Void> unloading;
            try {
                unloading=rm.unloadAndSaveAsync(r.a);
                assertTrue(rm.hasPendingRetry(r.a));
                holder.set(rm.beginCustody(r.a,1,epoch+1));
            } finally {release.countDown();}
            var raw=read.join();unloading.join();
            assertTrue(raw.retryVersion()>0);assertEquals(380,raw.stored().currentHp(),1e-7);
            assertFalse(rm.hasActiveEntry(r.a));
            assertTrue(rm.completeCustody(raw,epoch+1,on));
            assertEquals(380,rm.getCurrent(r.a,HP),1e-7);
            assertEquals(380,stored(r),1e-7);
        }
    }
}
