package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.database.*;
import com.ashenrealms.rpg.character.CharacterManager;
import com.google.gson.Gson;
import java.nio.charset.StandardCharsets;
import java.sql.*;
import java.util.*;
import java.util.concurrent.CompletableFuture;
import java.util.random.RandomGenerator;

/** One receipt per recipient covers progression, wallet and journal. Keep the V1 key for replay safety. */
public final class ValtheraLoot {
    public record Kill(UUID encounter, UUID owner, long generation, String mob, int level, int playerLevel) {
        public Kill {
            Objects.requireNonNull(encounter);
            Objects.requireNonNull(owner);
            Objects.requireNonNull(mob);
            if (generation<=0) throw new IllegalArgumentException("Missing character generation");
        }
        public boolean matches(Result result) { return transaction().equals(result.receipt()); }
        UUID transaction() {
            return receiptId(encounter,owner);
        }
    }
    private static UUID receiptId(UUID encounter,UUID owner){
        return UUID.nameUUIDFromBytes((ACTION+"/"+encounter+"/"+owner).getBytes(StandardCharsets.UTF_8));
    }
    public record Result(UUID receipt, boolean creditedNow, Map<String,Integer> materials,long xp,long gold) {
        public Result { materials = Map.copyOf(materials); }
    }
    private record Payload(Kill kill, Map<String,Integer> materials,long xp,long gold) {}
    private record Settlement(Result result,CharacterManager.EncounterGain gain,List<HuntShare.Staged> shares) {
        Settlement(Result result,CharacterManager.EncounterGain gain){this(result,gain,List.of());}
        void publish(){
            if(gain!=null)gain.publish();
            shares.forEach(s->s.gain().publish());
        }
    }
    private static final String ACTION = "VALTHERA_MATERIALS_V1";
    private static final Gson JSON = new Gson();
    private final ItemTransactionLedger ledger = new ItemTransactionLedger();
    private final MaterialWalletRepository wallet = new MaterialWalletRepository();
    private final DatabaseManager db;
    private final Valthera rules;

    private final CharacterManager characters;
    private final Sylvaris forest;
    private final Khazrund mines;
    private final FrontierRoute route;
    private final FactionReputation reputation;
    private final AshenSurge surge;
    public enum LairPolicy { OPEN, PERSONAL_BINDING }
    private final LairPolicy lairPolicy;
    private final boolean fragmentEconomy;
    public ValtheraLoot(DatabaseManager db, Valthera rules,CharacterManager characters) {
        this(db,rules,characters,null);
    }
    public ValtheraLoot(DatabaseManager db, Valthera rules,CharacterManager characters,Sylvaris forest) {
        this(db,rules,characters,forest,null);
    }
    public ValtheraLoot(DatabaseManager db, Valthera rules,CharacterManager characters,Sylvaris forest,Khazrund mines) {
        this(db,rules,characters,forest,mines,null);
    }
    public ValtheraLoot(DatabaseManager db, Valthera rules,CharacterManager characters,Sylvaris forest,Khazrund mines,FrontierRoute route) {
        this(db,rules,characters,forest,mines,route,null);
    }
    public ValtheraLoot(DatabaseManager db,Valthera rules,CharacterManager characters,Sylvaris forest,Khazrund mines,
                        FrontierRoute route,FactionReputation reputation){
        this(db,rules,characters,forest,mines,route,reputation,null);
    }
    public ValtheraLoot(DatabaseManager db,Valthera rules,CharacterManager characters,Sylvaris forest,Khazrund mines,
                        FrontierRoute route,FactionReputation reputation,AshenSurge surge){
        this(db,rules,characters,forest,mines,route,reputation,surge,false);
    }
    public ValtheraLoot(DatabaseManager db,Valthera rules,CharacterManager characters,Sylvaris forest,Khazrund mines,
                        FrontierRoute route,FactionReputation reputation,AshenSurge surge,boolean fragmentEconomy){
        this(db,rules,characters,forest,mines,route,reputation,surge,fragmentEconomy,LairPolicy.PERSONAL_BINDING);
    }
    public ValtheraLoot(DatabaseManager db,Valthera rules,CharacterManager characters,Sylvaris forest,Khazrund mines,
                        FrontierRoute route,FactionReputation reputation,AshenSurge surge,boolean fragmentEconomy,LairPolicy lairPolicy){
        this.lairPolicy=Objects.requireNonNull(lairPolicy);
        this.fragmentEconomy=fragmentEconomy;
        this.surge=surge;
        this.reputation=reputation;
        if(route!=null && (route.forest()!=forest || route.mines()!=mines))throw new IllegalArgumentException("Route mismatch");
        this.route=route;
        if(mines!=null && forest==null)throw new IllegalArgumentException("Missing floor 2 journal");
        this.mines=mines;
        this.forest=forest;
        this.characters=Objects.requireNonNull(characters);
        this.db = Objects.requireNonNull(db);
        this.rules = Objects.requireNonNull(rules);
    }

    public record GuardianReceipt(int floor,UUID encounter,Result reward){}
    public record HuntEntry(UUID encounter,String mob,int level,boolean shared,long xp,long gold,
                            Map<String,Integer> materials) {
        public HuntEntry { materials=Map.copyOf(materials); }
    }

    /** Personal, persisted balances. The founder's guild reserves share the table but never the view. */
    public record HuntWallet(int level,long xp,long gold,Map<String,Long> items) {
        public HuntWallet {
            if(level<1 || xp<0 || gold<0)throw new IllegalArgumentException("Invalid profile totals");
            var stock=new TreeMap<String,Long>();
            items.forEach((id,n)->{
                if(!BossFragments.tradable(id) && !id.matches("mat_floor_(0[1-9]|1[0-4])|stone_t[1-7]"))return;
                if(n<0)throw new IllegalArgumentException("Invalid personal balance");
                if(n>0)stock.put(id,n);
            });
            items=Collections.unmodifiableMap(stock);
        }
    }
    public CompletableFuture<HuntWallet> huntWallet(UUID owner,long generation) {
        if(generation<=0)return CompletableFuture.failedFuture(new IllegalArgumentException("Missing generation"));
        return db.forGeneration(owner,generation,c->{
            var row=new CharacterRepository().findByUuid(c,owner).orElseThrow();
            if(row.generation()!=generation)throw new SQLException("Wrong wallet generation");
            return new HuntWallet(row.getLevel(),row.getXp(),row.getGold(),wallet.getAllBalances(c,owner));
        });
    }

    /** Only the caller's last five confirmed rewards in one bounded ledger window. */
    public CompletableFuture<List<HuntEntry>> huntHistory(UUID owner,long generation) {
        if(generation<=0)return CompletableFuture.failedFuture(new IllegalArgumentException("Missing generation"));
        return db.forGeneration(owner,generation,c->ledger.<HuntEntry>personalPage(c,owner,null,
                Set.of(ACTION,HuntShare.ACTION),row->{
                    if(HuntShare.ACTION.equals(row.action()))
                        return Optional.of(HuntShare.readShare(c,row,owner,generation));
                    if(!row.intact() || row.generation()!=generation || !owner.equals(row.ownerUuid()))
                        throw new SQLException("Unverified personal loot");
                    var payload=JSON.fromJson(row.payloadJson(),Payload.class);
                    if(payload==null || payload.kill==null || !owner.equals(payload.kill.owner)
                            || generation!=payload.kill.generation || !row.txId().equals(payload.kill.transaction()))
                        throw new SQLException("Wrong personal hunt");
                    var kill=payload.kill;
                    var proof=readReceipt(c,kill);
                    return Optional.of(new HuntEntry(kill.encounter,kill.mob,kill.level,false,proof.xp,proof.gold,proof.materials));
                }).entries());
    }
    /** Read committed personal loot only. No settlement, progression or delivery on this path. */
    public CompletableFuture<List<GuardianReceipt>> guardianReceipts(UUID owner,long generation,UUID encounter){
        if(generation<=0)return CompletableFuture.failedFuture(new IllegalArgumentException("Missing generation"));
        return db.forGeneration(owner,generation,c->{
            var rows=encounter==null?ledger.recentHuntReceipts(c,owner)
                    :ledger.findByTxId(c,receiptId(encounter,owner)).stream().toList();
            var results=new ArrayList<GuardianReceipt>();
            for(var row:rows){
                if(row.generation()!=generation || !owner.equals(row.ownerUuid()) || !ACTION.equals(row.action()))continue;
                if(!row.intact())throw new SQLException("Damaged hunt receipt");
                var payload=JSON.fromJson(row.payloadJson(),Payload.class);
                if(payload==null || payload.kill()==null)throw new SQLException("Missing hunt facts");
                var kill=payload.kill();
                if(!owner.equals(kill.owner()) || kill.generation()!=generation || !kill.transaction().equals(row.txId())
                        || (encounter!=null && !encounter.equals(kill.encounter())))throw new SQLException("Wrong encounter");
                int floor=guardianFloor(kill);
                if(floor==0)continue;
                results.add(new GuardianReceipt(floor,kill.encounter(),readReceipt(c,kill)));
                if(results.size()==3)break;
            }
            return List.copyOf(results);
        });
    }
    private int guardianFloor(Kill kill)throws SQLException{
        UpperHunts area=forest!=null && Sylvaris.GUARDIAN.equals(kill.mob())?forest:
                mines!=null && Khazrund.GUARDIAN.equals(kill.mob())?mines:route==null?null:route.species(kill.mob());
        var boss=area==null?rules.registry().get(GuardianTrial.ID):area.guardian();
        if(!boss.id().equals(kill.mob()))return 0;
        if(kill.level()!=boss.maxLevel() || kill.playerLevel()<1
                || kill.playerLevel()>com.ashenrealms.rpg.character.XpProgression.LEVEL_CAP)
            throw new SQLException("Invalid Guardian levels");
        return area==null?1:area.quests().floor();
    }

    public CompletableFuture<Result> guardian(GuardianTrial.Victory victory) {
        if(victory.eligibleCount()!=1)
            return CompletableFuture.failedFuture(new IllegalArgumentException("Incomplete Guardian team"));
        Kill kill=victory.kill();
        return atomic(db,kill.owner,kill.generation,c->stageGuardian(c,victory),Settlement::publish)
                .thenApply(Settlement::result);
    }
    private Settlement stageGuardian(Connection c,GuardianTrial.Victory victory)throws SQLException {
        var kill=victory.kill();
        var result=stage(c,kill,new SplittableRandom());
        if(!result.result.creditedNow())return result;
        var upper=route==null?null:route.species(kill.mob);
        ValtheraJournal.recordVictory(c,
                upper!=null?upper.quests():Khazrund.GUARDIAN.equals(kill.mob)?mines.quests():Sylvaris.GUARDIAN.equals(kill.mob)?forest.quests():rules.quests(),victory);
        if(reputation!=null)reputation.earned(c,kill,true);
        if(victory.run()!=null)EndlessTower.record(c,victory,route);
        return result;
    }

    /** One SQLite commit per finish. Excluded party members are not part of the settlement. */
    public CompletableFuture<Map<UUID,Result>> guardianTeam(List<GuardianTrial.Victory> winners) {
        var team=List.copyOf(winners);
        if(team.isEmpty())return CompletableFuture.completedFuture(Map.of());
        var first=team.getFirst();
        var primary=first.recipient();
        if(team.size()==1)return guardian(first).thenApply(result->Map.of(primary.owner(),result));
        var owners=new LinkedHashMap<UUID,Long>();
        for(var win:team){
            var m=win.recipient();
            if(!first.sameFinish(win) || first.eligibleCount()!=team.size()
                    || owners.putIfAbsent(m.owner(),m.characterGeneration())!=null)
                return CompletableFuture.failedFuture(new IllegalArgumentException("Invalid Guardian team"));
        }
        return db.forOwners(owners,c->transaction(db,primary.owner(),primary.characterGeneration(),c,tx->{
            var staged=new LinkedHashMap<UUID,Settlement>();
            for(var win:team){
                var m=win.recipient();
                if(GenerationFence.state(tx,m.owner())!=m.characterGeneration())throw new SQLException("Stale Guardian team");
                try(var scope=GenerationFence.bind(tx,m.owner(),m.characterGeneration())){
                    staged.put(m.owner(),stageGuardian(tx,win));
                }
            }
            long fresh=staged.values().stream().filter(s->s.result.creditedNow()).count();
            if(fresh!=0 && fresh!=team.size())throw new SQLException("Partial Guardian history");
            return staged;
        },batch->batch.values().forEach(Settlement::publish))).thenApply(batch->{
            var results=new HashMap<UUID,Result>();
            batch.forEach((id,s)->results.put(id,s.result));
            return Map.copyOf(results);
        });
    }

    public CompletableFuture<Result> settle(Kill kill) {
        return settle(kill,new SplittableRandom());
    }

    CompletableFuture<Result> settle(Kill kill, RandomGenerator rng) {
        // Old Valthera callers may read an existing personal receipt, never mint one.
        if(GuardianTrial.ID.equals(kill.mob))
            return db.forGeneration(kill.owner,kill.generation,c->readReceipt(c,kill));
        if(requiresTrial(kill))return CompletableFuture.failedFuture(new IllegalArgumentException("Trial required"));
        return settle(kill,rng,null);
    }
    public CompletableFuture<Result> settleHunt(Kill kill,AlphaHunt.Proof proof){
        if(requiresTrial(kill))return CompletableFuture.failedFuture(new IllegalArgumentException("Trial required"));
        return settle(kill,new SplittableRandom(),proof);
    }
    public record Share(UUID recipient,long generation,long xp,long gold,Map<String,Integer> materials) {
        public Share { materials=Map.copyOf(materials); }
        public Share(UUID recipient,long generation,long xp){ this(recipient,generation,xp,0,Map.of()); }
    }
    public record PaidHunt(Result finisher,List<Share> shares) {
        public PaidHunt { shares=List.copyOf(shares); }
    }

    public CompletableFuture<Result> settleHunt(Kill kill,AlphaHunt.Proof proof,List<HuntShare.Member> companions){
        return settleWithShares(kill,proof,companions).thenApply(PaidHunt::finisher);
    }

    /** Publish only the shares actually persisted, never estimates from the requested roster. */
    public CompletableFuture<PaidHunt> settleWithShares(Kill kill,AlphaHunt.Proof proof,List<HuntShare.Member> companions){
        var peers=List.copyOf(companions);
        if(peers.isEmpty())return settleHunt(kill,proof).thenApply(result->new PaidHunt(result,List.of()));
        if(requiresTrial(kill))return CompletableFuture.failedFuture(new IllegalArgumentException("Trial required"));
        var owners=HuntShare.capture(kill,peers);
        return db.forHunt(owners,c->transaction(db,kill.owner,kill.generation,c,tx->{
            for(var e:owners.entrySet())
                if(GenerationFence.state(tx,e.getKey())!=e.getValue())throw new SQLException("Stale hunt");
            var result=stage(tx,kill,new SplittableRandom(),peers);
            if(result.result.creditedNow() && proof!=null)
                try(var scope=GenerationFence.bind(tx,kill.owner,kill.generation)){ValtheraJournal.alphaVictory(tx,kill,proof);}
            return result;
        },Settlement::publish)).thenApply(settled->new PaidHunt(settled.result,settled.shares.stream()
                .map(HuntShare.Staged::share).toList()));
    }
    // A missing arena must never turn a Guardian into a regular hunt, even solo or on replay.
    private boolean requiresTrial(Kill kill){
        if(GuardianTrial.ID.equals(kill.mob))return true;
        var upper=route==null?null:route.species(kill.mob);
        return (upper!=null && upper.guardian().id().equals(kill.mob))
                || Sylvaris.GUARDIAN.equals(kill.mob) || Khazrund.GUARDIAN.equals(kill.mob);
    }
    private CompletableFuture<Result> settle(Kill kill,RandomGenerator rng,AlphaHunt.Proof proof){
        return atomic(db,kill.owner,kill.generation,c->{
            var result=stage(c,kill,rng);
            if(result.result.creditedNow() && proof!=null)ValtheraJournal.alphaVictory(c,kill,proof);
            return result;
        },Settlement::publish).thenApply(Settlement::result);
    }

    public static <T> CompletableFuture<T> atomic(DatabaseManager db,UUID owner,long generation,
            DatabaseManager.SqlFunction<Connection,T> work,java.util.function.Consumer<T> afterCommit) {
        return db.forGeneration(owner,generation,c -> transaction(db,owner,generation,c,work,afterCommit));
    }
    public static <T> CompletableFuture<T> atomicOwners(DatabaseManager db,UUID primary,long generation,
            UUID peer,long peerGeneration,DatabaseManager.SqlFunction<Connection,T> work){
        return atomicOwners(db,primary,generation,peer,peerGeneration,work,ignored->{});
    }
    public static <T> CompletableFuture<T> atomicOwners(DatabaseManager db,UUID primary,long generation,
            UUID peer,long peerGeneration,DatabaseManager.SqlFunction<Connection,T> work,java.util.function.Consumer<T> publish){
        if(primary.equals(peer)){
            if(generation!=peerGeneration)return CompletableFuture.failedFuture(new SQLException("Conflicting generation"));
            return atomic(db,primary,generation,work,publish);
        }
        return db.forOwners(Map.of(primary,generation,peer,peerGeneration),
                c->transaction(db,primary,generation,c,work,publish));
    }
    static <T> CompletableFuture<T> atomicRaid(DatabaseManager db,Map<UUID,Long> roster,
            DatabaseManager.SqlFunction<Connection,T> work){
        var team=Map.copyOf(roster);
        var first=team.entrySet().iterator().next();
        if(team.size()==1)return atomic(db,first.getKey(),first.getValue(),work,v->{});
        return db.forOwners(team,c->transaction(db,first.getKey(),first.getValue(),c,work,v->{}));
    }

    private static <T> T transaction(DatabaseManager db,UUID owner,long generation,Connection c,
            DatabaseManager.SqlFunction<Connection,T> work,java.util.function.Consumer<T> afterCommit) throws SQLException {
            if (!GenerationFence.enabled(c) || db.requiresReconciliation() || !c.getAutoCommit()
                    || generation<=0 || GenerationFence.expected(owner)!=generation)
                throw new SQLException("Wallet not ready");
            c.setAutoCommit(false);
            boolean committing = false;
            T result;
            try {
                if (GenerationFence.state(c,owner)!=generation) throw new SQLException("Stale encounter");
                result = work.apply(c);
                committing = true;
                c.commit();
                c.setAutoCommit(true);
            } catch (SQLException | RuntimeException | Error failure) {
                if (committing) db.freezeForReconciliation();
                try {
                    c.rollback();
                    c.setAutoCommit(true);
                } catch (SQLException | RuntimeException rollback) {
                    db.freezeForReconciliation();
                    failure.addSuppressed(rollback);
                }
                throw failure;
            }
            afterCommit.accept(result);
            return result;
    }

    static void requireDelivered(Connection c,Kill kill) throws SQLException {
        delivered(c,kill);
    }
    private static Payload delivered(Connection c,Kill kill) throws SQLException {
        var row=new ItemTransactionLedger().findByTxId(c,kill.transaction()).orElseThrow(()->new SQLException("Missing kill"));
        if (!row.intact() || !kill.owner.equals(row.ownerUuid()) || row.generation()!=kill.generation
                || !ACTION.equals(row.action()) || row.attempt()!=null || row.state()!=ItemTransactionLedger.TxState.DELIVERED
                || !(ACTION+"/"+kill.encounter+"/"+kill.owner+"/"+kill.generation).equals(row.requestKey()))
            throw new SQLException("Invalid encounter proof");
        var payload=JSON.fromJson(row.payloadJson(),Payload.class);
        if(payload==null || !kill.equals(payload.kill))throw new SQLException("Invalid encounter proof");
        return payload;
    }
    static Result readReceipt(Connection c,Kill kill)throws SQLException{
        var payload=delivered(c,kill);
        if(payload.gold<0 || payload.xp<0 || payload.materials==null
                || payload.materials.values().stream().anyMatch(n->n==null || n<=0))
            throw new SQLException("Invalid encounter amounts");
        return new Result(kill.transaction(),false,payload.materials,payload.xp,payload.gold);
    }

    private Settlement stage(Connection c, Kill kill, RandomGenerator rng) throws SQLException {
        return stage(c,kill,rng,List.of());
    }
    private Settlement stage(Connection c, Kill kill, RandomGenerator rng,List<HuntShare.Member> peers) throws SQLException {
        UUID id = kill.transaction();
        String key = ACTION+"/"+kill.encounter+"/"+kill.owner+"/"+kill.generation;
        var previous = ledger.findByTxId(c,id);
        if (previous.isPresent()) {
            var row = previous.get();
            if (!row.intact() || !kill.owner.equals(row.ownerUuid()) || row.generation()!=kill.generation
                    || !ACTION.equals(row.action()) || !key.equals(row.requestKey()) || row.attempt()!=null
                    || row.state()!=ItemTransactionLedger.TxState.DELIVERED)
                throw new SQLException("Unresolved material receipt");
            Payload payload = JSON.fromJson(row.payloadJson(),Payload.class);
            if (!kill.equals(payload.kill)) throw new SQLException("Conflicting encounter facts");
            return new Settlement(new Result(id,false,payload.materials,payload.xp,payload.gold),null);
        }
        double factor=rules.multiplier(kill.playerLevel-kill.level);
        boolean mini=forest!=null && forest.mini(kill.mob);
        boolean guardian=forest!=null && Sylvaris.GUARDIAN.equals(kill.mob);
        boolean syl=mini || guardian || forest!=null && forest.roaming(kill.mob);
        if(syl && !new ValtheraJournal(db,rules,characters::syncCachedGold)
                .hasFloorTwoAccess(c,kill.owner,kill.generation,true))throw new SQLException("Sylvaris passage denied");
        boolean colossus=mines!=null && Khazrund.GUARDIAN.equals(kill.mob);
        boolean mine=mines!=null && (colossus || mines.roaming(kill.mob) || mines.mini(kill.mob));
        if(mine && !new ValtheraJournal(db,rules,characters::syncCachedGold)
                .hasFloorThreeAccess(c,kill.owner,kill.generation,forest))throw new SQLException("Khazrund passage denied");
        var upper=route==null?null:route.species(kill.mob);
        if(upper!=null && !new ValtheraJournal(db,rules,characters::syncCachedGold)
                .admitted(c,kill.owner,kill.generation,route,upper.floor()))throw new SQLException("Frontier passage denied");
        var mob=upper!=null?upper.book().require(upper.worldName(),kill.mob).mob()
                :colossus?mines.guardian():mine?mines.species(kill.mob):syl?forest.book.require(Sylvaris.WORLD,kill.mob).mob():rules.registry().get(kill.mob);
        if(mob==null)throw new SQLException("Inactive species");
        var materials=upper!=null?upper.materials(mob,kill.level,kill.playerLevel,factor,rng)
                :colossus?mines.guardianMaterials(factor,rng):mine?mines.materials(kill.mob,kill.level,kill.playerLevel,factor,rng)
                :guardian?forest.guardianMaterials(factor,rng)
                :mini?forest.miniMaterials(kill.mob,kill.level,kill.playerLevel,factor,rng)
                :syl?forest.materials(kill.mob,kill.level,kill.playerLevel,factor,rng)
                :rules.rollMaterials(kill.mob,kill.level,kill.playerLevel,rng);
        long gold=Math.round(rng.nextLong(mob.goldMin(),(long)mob.goldMax()+1)*factor);
        if(surge!=null && surge.active())
            materials=AshenSurge.roll(materials,upper!=null?upper.floor():mine?3:syl?2:1,mob.tier(),factor,rng);
        if(fragmentEconomy){
            int floor=upper!=null?upper.floor():mine?3:syl?2:1;
            if(lairPolicy==LairPolicy.PERSONAL_BINDING && mob.tier()==Valthera.Tier.MINI_BOSS &&
                    !BossFragments.unlocked(c,kill.owner,kill.generation,floor,BossFragments.index(floor,mob.id())))
                throw new SQLException("No personal mini boss binding");
            materials=BossFragments.roll(materials,floor,mob,factor,rng);
        }
        long xp=Math.round(mob.xp()*factor);
        var gains=new ArrayList<HuntShare.Staged>();
        if(!peers.isEmpty()){
            if(mob.tier()==Valthera.Tier.WORLD_GUARDIAN)throw new SQLException("Trial required");
            var journal=new ValtheraJournal(db,rules,characters::syncCachedGold);
            xp=HuntShare.stage(c,characters,kill,peers,xp,gains,(owner,gen)->
                    upper!=null?journal.admitted(c,owner,gen,route,upper.floor()):
                    mine?journal.hasFloorThreeAccess(c,owner,gen,forest):
                    syl?journal.hasFloorTwoAccess(c,owner,gen,true):new CharacterRepository().hasValtheraAccess(c,owner),rules,mob.xp(),gold,materials);
        }
        try(var ownerScope=GenerationFence.bind(c,kill.owner,kill.generation)){
        boolean ownerIsWarden=new CharacterRepository().findByUuid(c,kill.owner)
                .map(d->d.getPlayerClass()==com.ashenrealms.rpg.classes.PlayerClass.WARDEN).orElse(false);
        long finalXp=ownerIsWarden?Math.multiplyExact(xp,3L):xp;
        var gain=characters.stageEncounter(c,kill.owner,kill.generation,finalXp,gold);
        String payload = JSON.toJson(new Payload(kill,materials,gain.xp(),gold));
        if (!ledger.recordPendingDelivery(c,id,kill.owner,ACTION,payload,key))
            throw new SQLException("Duplicate material receipt");
        for (var award : materials.entrySet()) {
            long expected = Math.addExact(wallet.getBalance(c,kill.owner,award.getKey()),award.getValue());
            wallet.credit(c,kill.owner,award.getKey(),award.getValue());
            if (wallet.getBalance(c,kill.owner,award.getKey())!=expected)
                throw new SQLException("Material balance mismatch");
        }
        if (!ledger.markDelivered(c,id)) throw new SQLException("Material receipt not finalized");
        ValtheraJournal.countKill(c,upper!=null?upper.quests():mine?mines.quests():syl?forest.quests():rules.quests(),kill);
        if(reputation!=null && (mob.tier()==Valthera.Tier.NORMAL||mob.tier()==Valthera.Tier.ELITE))
            reputation.earned(c,kill,false);
        return new Settlement(new Result(id,true,materials,gain.xp(),gold),gain,List.copyOf(gains));
        }
    }
}
