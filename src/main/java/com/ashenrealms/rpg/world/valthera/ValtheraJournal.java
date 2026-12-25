package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.database.*;
import com.ashenrealms.rpg.crafting.EnhancementConfig;
import com.ashenrealms.rpg.items.ItemRegistry;
import com.ashenrealms.rpg.items.Tier;
import com.ashenrealms.rpg.world.valthera.ValtheraQuests.*;
import com.google.gson.Gson;
import java.nio.charset.StandardCharsets;
import java.sql.*;
import java.util.*;
import java.util.concurrent.CompletableFuture;

/** V4. Bounded objective slots point to committed kill receipts, never to client counters. */
public final class ValtheraJournal {
    private static final String ACTION="VALTHERA_QUEST_V1";
    private static final Gson JSON=new Gson();
    private static final ItemTransactionLedger ledger=new ItemTransactionLedger();
    private final DatabaseManager db;
    private final ValtheraQuests quests;
    private final GoldCache cache;
    @FunctionalInterface public interface GoldCache { void publish(UUID id,long gold,long time); }
    public record Supply(String id,long available,int required){}
    public enum ForgeCheck { UNCHECKED, NOT_PROVEN, READY }
    public enum FirstForge {
        OTHER, NEW, RECORDED, REVIEW;
        public String hint(){
            return switch(this){
                case OTHER -> "";
                case NEW -> "§bChưa có món rèn. Xem giá T1 theo lớp bằng /ashen blacksmith cost. Dành thêm vàng và đá để nâng T2.";
                case RECORDED -> "§bĐã ghi nhận rèn T1. Kiểm tra đúng món trong túi trước khi nâng lên T2. Nâng hụt không cần rèn lại.";
                case REVIEW -> "§eCần đối soát giao dịch. Đừng rèn hoặc nâng lại. Nếu thiếu đồ, báo quản trị viên.";
            };
        }
    }
    /** A read-only quote for one attempt at the final transition, never a purchase authorization. */
    public record ForgeBudget(EnhancementConfig.TierUpgradeRule rule,String stoneId,long stones,FirstForge first){
        public ForgeBudget(EnhancementConfig.TierUpgradeRule rule,String stoneId,long stones){
            this(rule,stoneId,stones,FirstForge.OTHER);
        }
        public ForgeBudget{
            Objects.requireNonNull(first);
            if(rule==null||stoneId==null||stoneId.isBlank()||stones<0)throw new IllegalArgumentException("Invalid quote");
        }
        public long missingStones(){return Math.max(0,rule.stoneCost()-stones);}
        public String summary(long gold){
            long missingGold=Math.max(0,rule.goldCost()-gold);
            return "§6Một lần nâng "+rule.fromTier()+" → "+rule.toTier()+" §7· "
                    +(missingStones()==0?"§a":"§e")+"Đá "+rule.stoneTier()+" "+stones+"/"+rule.stoneCost()
                    +(missingStones()==0?"":" (thiếu "+missingStones()+")")+" §7· "
                    +(missingGold==0?"§a":"§e")+"Vàng "+gold+"/"+rule.goldCost()
                    +(missingGold==0?"":" (thiếu "+missingGold+")");
        }
    }
    public record Visit(int completed,Reward award,Map<String,Integer> counts,long gold,long time,
                        int level,int requiredLevel,boolean floorTwoOpen,boolean floorThreeOpen,boolean floorFourOpen,
                        boolean guardianDefeated,boolean passageOpen,List<Supply> supplies,ValtheraLoot.Result firstGuardian,
                        ForgeCheck forgeCheck,ForgeBudget forgeBudget,ForgeBudget departureBudget) {
        public Visit(int completed,Reward award,Map<String,Integer> counts,long gold,long time,
                     int level,int requiredLevel,boolean floorTwoOpen,boolean floorThreeOpen,boolean floorFourOpen,
                     boolean guardianDefeated,boolean passageOpen,List<Supply> supplies,ValtheraLoot.Result firstGuardian,
                     ForgeCheck forgeCheck,ForgeBudget forgeBudget) {
            this(completed,award,counts,gold,time,level,requiredLevel,floorTwoOpen,floorThreeOpen,floorFourOpen,
                    guardianDefeated,passageOpen,supplies,firstGuardian,forgeCheck,forgeBudget,null);
        }
        public Visit(int completed,Reward award,Map<String,Integer> counts,long gold,long time,
                     int level,int requiredLevel,boolean floorTwoOpen,boolean floorThreeOpen,boolean floorFourOpen,
                     boolean guardianDefeated,boolean passageOpen,List<Supply> supplies,ValtheraLoot.Result firstGuardian,
                     ForgeCheck forgeCheck){
            this(completed,award,counts,gold,time,level,requiredLevel,floorTwoOpen,floorThreeOpen,floorFourOpen,
                    guardianDefeated,passageOpen,supplies,firstGuardian,forgeCheck,null);
        }
        public Visit(int completed,Reward award,Map<String,Integer> counts,long gold,long time,
                     int level,int requiredLevel,boolean floorTwoOpen,boolean floorThreeOpen,boolean floorFourOpen,
                     boolean guardianDefeated,boolean passageOpen,List<Supply> supplies,ValtheraLoot.Result firstGuardian){
            this(completed,award,counts,gold,time,level,requiredLevel,floorTwoOpen,floorThreeOpen,floorFourOpen,
                    guardianDefeated,passageOpen,supplies,firstGuardian,ForgeCheck.UNCHECKED);
        }
        public String forgeHint(int tier,String destination){
            String goal="T"+tier;
            return switch(forgeCheck){
                case READY -> "Đã xác minh mốc "+goal+". Không cần nâng thêm. Gặp "+destination;
                case NOT_PROVEN -> "Chưa xác minh được mốc "+goal+". Kiểm tra trang bị đã rèn tại /ashen blacksmith. Nếu đã đạt bậc, gặp "+destination;
                case UNCHECKED -> "Cần một món đã rèn đạt ít nhất "+goal+". Tra /ashen quest trước khi nâng. Gặp "+destination;
            };
        }
        public Visit(int completed,Reward award,Map<String,Integer> counts,long gold,long time,
                     int level,int requiredLevel,boolean floorTwoOpen,boolean floorThreeOpen,boolean floorFourOpen,
                     boolean guardianDefeated,boolean passageOpen,List<Supply> supplies){
            this(completed,award,counts,gold,time,level,requiredLevel,floorTwoOpen,floorThreeOpen,floorFourOpen,
                    guardianDefeated,passageOpen,supplies,null);
        }
        public Visit(int completed,Reward award,Map<String,Integer> counts,long gold,long time,
                     int level,int requiredLevel,boolean floorTwoOpen){
            this(completed,award,counts,gold,time,level,requiredLevel,floorTwoOpen,false,false,
                    completed==5,floorTwoOpen,List.of());
        }
        public Visit { counts=Map.copyOf(counts); supplies=List.copyOf(supplies); }
    }
    private record Page(UUID owner,long generation,String slot) {
        String key() { return ACTION+"/"+owner+"/"+generation+"/"+slot; }
        UUID id() { return UUID.nameUUIDFromBytes(key().getBytes(StandardCharsets.UTF_8)); }
        String read(Connection c) throws SQLException {
            var row=ledger.findByTxId(c,id()).orElse(null);
            if (row==null) return null;
            if (!row.intact() || !row.ownerUuid().equals(owner) || row.generation()!=generation
                    || !key().equals(row.requestKey()) || row.attempt()!=null || !ACTION.equals(row.action())
                    || row.state()!=ItemTransactionLedger.TxState.DELIVERED)
                throw new SQLException("Invalid quest proof "+slot);
            return row.payloadJson();
        }
        void write(Connection c,String json) throws SQLException {
            if (!ledger.recordPendingDelivery(c,id(),owner,ACTION,json,key()) || !ledger.markDelivered(c,id()))
                throw new SQLException("Quest receipt conflict");
        }
    }
    private final boolean raidBallots,requireFragments;
    public ValtheraJournal(DatabaseManager db,Valthera rules,GoldCache cache) {
        this(db,rules,cache,false);
    }
    public ValtheraJournal(DatabaseManager db,Valthera rules,GoldCache cache,boolean raidBallots) {
        this(db,rules,cache,raidBallots,false);
    }
    public ValtheraJournal(DatabaseManager db,Valthera rules,GoldCache cache,boolean raidBallots,boolean requireFragments){
        this.requireFragments=requireFragments;
        this.raidBallots=raidBallots;
        this.db=Objects.requireNonNull(db);
        this.quests=rules.quests();
        this.cache=Objects.requireNonNull(cache);
    }
    private static Page heritagePage(UUID id,long gen,Heritage q,int step){
        return new Page(id,gen,"heritage/"+q.id+"/"+step);
    }
    static void alphaVictory(Connection c,ValtheraLoot.Kill kill,AlphaHunt.Proof proof)throws SQLException{
        if(proof==null || !proof.matches(kill))return;
        var id=kill.owner();
        long gen=kill.generation();
        var q=Heritage.ALPHA;
        var page=heritagePage(id,gen,q,1);
        if(heritagePage(id,gen,q,0).read(c)==null || page.read(c)!=null)return;
        var data=new CharacterRepository().findByUuid(c,id).orElseThrow();
        if(data.generation()!=gen || data.getRace()!=q.race || kill.playerLevel()<q.minLevel)return;
        ValtheraLoot.requireDelivered(c,kill);
        page.write(c,JSON.toJson(kill));
    }
    private record Honor(String quest,String title,int gold){}
    public CompletableFuture<Heritage.Visit> heritage(UUID id,long gen,Heritage q,int site,Sylvaris forest,
            FrontierRoute route,boolean carriedFire){
        return ValtheraLoot.atomic(db,id,gen,c->{
            var chars=new CharacterRepository();
            var player=chars.findByUuid(c,id).orElseThrow();
            if(site<0 || site>=q.sites.size() || player.generation()!=gen || player.getRace()!=q.race
                    || !player.isTutorialCompleted() || !player.hasPlayerClass() || player.getLevel()<q.minLevel)
                throw new SQLException("Heritage not admitted");
            boolean open=switch(q.floor){
                case 1 -> chars.hasValtheraAccess(c,id);
                case 2 -> forest!=null && hasFloorTwoAccess(c,id,gen,true);
                case 3 -> route!=null && hasFloorThreeAccess(c,id,gen,route.forest());
                default -> route!=null && route.world(q.world)!=null && admitted(c,id,gen,route,q.floor);
            };
            if(!open)throw new SQLException("Missing heritage passage");
            int progress=0;
            for(int i=0;i<q.needed();i++){
                String raw=heritagePage(id,gen,q,i).read(c);
                if(raw==null)continue;
                if(progress++!=i)throw new SQLException("Broken heritage sequence");
                if(q==Heritage.ALPHA && i==1){
                    var kill=JSON.fromJson(raw,ValtheraLoot.Kill.class);
                    if(!kill.owner().equals(id)||kill.generation()!=gen || !Heritage.PREY.equals(kill.mob())
                            || kill.playerLevel()<q.minLevel)throw new SQLException("Wrong alpha proof");
                    ValtheraLoot.requireDelivered(c,kill);
                }else if(!raw.equals(JSON.toJson(q.id+"/"+i)))throw new SQLException("Wrong heritage step");
            }
            var last=heritagePage(id,gen,q,q.needed());
            var honor=new Honor(q.id,q.honor,q.gold);
            String claim=last.read(c);
            long now=System.currentTimeMillis();
            if(claim!=null){
                if(progress!=q.needed()||!honor.equals(JSON.fromJson(claim,Honor.class)))throw new SQLException("Wrong heritage award");
                return new Heritage.Visit("Danh hiệu · "+q.honor,0,player.getGold(),now);
            }
            if(progress==q.needed() && site==0){
                long gold=Math.addExact(player.getGold(),q.gold);
                if(chars.creditGold(c,id,q.gold,now).orElseThrow()!=gold)throw new SQLException("Heritage gold mismatch");
                last.write(c,JSON.toJson(honor));
                return new Heritage.Visit("Danh hiệu · "+q.honor+" · +"+q.gold+" vàng",q.gold,gold,now);
            }
            if(q==Heritage.FIRE && progress==2 && site==2 && !carriedFire)
                return new Heritage.Visit("Lửa đã tắt. "+q.sites.get(1).hint(),0,player.getGold(),now);
            if(site==progress){
                heritagePage(id,gen,q,site).write(c,JSON.toJson(q.id+"/"+site));
                progress++;
            }
            return new Heritage.Visit(q.hint(progress),0,player.getGold(),now,q==Heritage.FIRE && progress==2 && site==1);
        },result->{if(result.award()>0)cache.publish(id,result.gold(),result.time());});
    }
    private static Page page(ValtheraQuests q,UUID owner,long gen,int step) { return new Page(owner,gen,q.scope()+"step/"+step); }
    private static boolean done(Connection c,ValtheraQuests q,UUID id,long gen,int step) throws SQLException {
        String raw=page(q,id,gen,step).read(c);
        if (raw==null) return false;
        if (!q.reward(step).equals(JSON.fromJson(raw,Reward.class))) throw new SQLException("Quest award mismatch");
        return true;
    }
    private static int progress(Connection c,ValtheraQuests q,UUID id,long gen) throws SQLException {
        int count=0;
        for(int n=1;n<=5;n++) if (done(c,q,id,gen,n) && ++count!=n) throw new SQLException("Out of order quest");
        return count;
    }
    private static Page slot(ValtheraQuests q,UUID id,long gen,Objective objective,int n) {
        return new Page(id,gen,q.scope()+objective.name()+"/"+n);
    }
    static void countKill(Connection c,ValtheraQuests q,ValtheraLoot.Kill kill) throws SQLException {
        for(var objective:q.objectives()) {
            if (!objective.species().contains(kill.mob())) continue;
            UUID id=kill.owner();
            long gen=kill.generation();
            if (!done(c,q,id,gen,objective.step()-1) || done(c,q,id,gen,objective.step())) continue;
            for(int n=1;n<=objective.required();n++) {
                var page=slot(q,id,gen,objective,n);
                if (page.read(c)==null) { page.write(c,JSON.toJson(kill)); break; }
            }
        }
    }
    private static Map<String,Integer> kills(Connection c,ValtheraQuests quests,UUID id,long gen,int step,Map<String,Integer> counts) throws SQLException {
        Set<UUID> seen=new HashSet<>();
        Map<String,Integer> kills=new HashMap<>();
        for(var objective:quests.objectives()) {
            if (objective.step()!=step) continue;
            int count=0;
            for(int n=1;n<=objective.required();n++) {
                String raw=slot(quests,id,gen,objective,n).read(c);
                if (raw==null) continue;
                var kill=JSON.fromJson(raw,ValtheraLoot.Kill.class);
                if (++count!=n || !kill.owner().equals(id) || gen!=kill.generation()
                        || !objective.species().contains(kill.mob()) || !seen.add(kill.encounter()))
                    throw new SQLException("Invalid kill journal");
                ValtheraLoot.requireDelivered(c,kill);
                kills.merge(kill.mob(),1,Integer::sum);
            }
            counts.put(objective.name(),count);
        }
        return kills;
    }
    // Advice only. A craft receipt does not prove inventory custody or authorize a mutation.
    private static FirstForge firstForge(Connection c,UUID id,long gen)throws SQLException{
        if(ledger.hasUnsettledForge(c,id))return FirstForge.REVIEW;
        var owned=new ItemInstanceRepository().findByOwner(c,id);
        var records=ledger.deliveredForgeHistory(c,id);
        if(owned.isEmpty() && records.isEmpty())return FirstForge.NEW;
        if(owned.stream().anyMatch(i->i.tier()!=Tier.T1 || i.generation()!=gen || !i.isOwnedBy(id)))
            return FirstForge.REVIEW;
        var receipts=new HashMap<UUID,ItemTransactionLedger.TxRecord>();
        for(var row:records){
            if(!row.intact() || row.generation()!=gen || !row.ownerUuid().equals(id) || row.requestKey()==null)
                return FirstForge.REVIEW;
            if("CRAFT_T1".equals(row.action())){
                try{
                    var key=UUID.fromString(com.google.gson.JsonParser.parseString(row.payloadJson())
                            .getAsJsonObject().get("instanceId").getAsString());
                    if(receipts.put(key,row)!=null)return FirstForge.REVIEW;
                }catch(RuntimeException malformed){return FirstForge.REVIEW;}
            }
        }
        for(var item:owned){
            var row=receipts.get(item.instanceId());
            if(row==null || !row.payloadJson().equals(
                    com.ashenrealms.rpg.crafting.DualMaterialCraftingEngine.craftPayload(row.requestKey(),item)))
                return FirstForge.REVIEW;
        }
        return owned.isEmpty()?FirstForge.REVIEW:FirstForge.RECORDED;
    }
    private static int forged(Connection c,UUID id,long gen,int target) throws SQLException {
        if(target<2||target>7)throw new SQLException("Invalid forge milestone");
        var items=new ItemInstanceRepository().findByOwner(c,id);
        if (items.stream().noneMatch(i->i.generation()==gen && i.tier().getValue()>=target)) return 0;
        var records=ledger.deliveredForgeHistory(c,id);
        for(var row:records) {
            if (!"TIER_UPGRADE".equals(row.action()) || row.requestKey()==null) continue;
            for(var item:items) if (item.generation()==gen && row.requestKey().startsWith(item.instanceId()+"/")
                    && DeathDurability.reachedTierTwo(row,item)) {
                long issued=records.stream().filter(r->"CRAFT_T1".equals(r.action()) && r.intact()
                        && r.requestKey()!=null && r.ownerUuid().equals(id) && r.generation()==gen
                        && r.payloadJson().equals(com.ashenrealms.rpg.crafting.DualMaterialCraftingEngine.craftPayload(r.requestKey(),item))).count();
                if (issued!=1) continue;
                if(target==2)return 2;
                int previous=DeathDurability.milestoneRevision(row,item,2);
                int tier=3;
                for(;tier<=target;tier++){
                    int found=0;
                    for(var next:records)if(next.requestKey()!=null && next.requestKey().startsWith(item.instanceId()+"/")){
                        int revision=DeathDurability.milestoneRevision(next,item,tier);
                        if(revision==0)continue;
                        if(found!=0 || revision<=previous)throw new SQLException("Invalid milestone order");
                        found=revision;
                    }
                    if(found==0)break;
                    previous=found;
                }
                if(tier>target)return target;
            }
        }
        return 0;
    }
    private record Clear(ValtheraLoot.Kill kill,UUID world,long epoch,long life,int partySize) {}
    private static boolean cleared(Connection c,ValtheraQuests chain,UUID id,long gen) throws SQLException {
        return firstVictory(c,chain,id,gen)!=null;
    }
    private static ValtheraLoot.Result firstVictory(Connection c,ValtheraQuests chain,UUID id,long gen)throws SQLException{
        String raw=new Page(id,gen,chain.scope()+"guardian").read(c);
        if (raw==null) return null;
        var clear=JSON.fromJson(raw,Clear.class);
        var kill=clear.kill;
        if (!id.equals(kill.owner()) || gen!=kill.generation() || !chain.guardian().equals(kill.mob())
                || kill.level()!=chain.guardianLevel() || clear.world==null || clear.epoch<=0 || clear.life<=0
                || clear.partySize<1 || clear.partySize>5) throw new SQLException("Invalid guardian proof");
        return ValtheraLoot.readReceipt(c,kill);
    }
    static void recordVictory(Connection c,ValtheraQuests quests,GuardianTrial.Victory victory) throws SQLException {
        var kill=victory.kill();
        UUID id=kill.owner();
        long gen=kill.generation();
        if (!quests.guardian().equals(kill.mob()) || kill.level()!=quests.guardianLevel()
                || progress(c,quests,id,gen)<4 || !quests.reward(4).proofs().contains(quests.key()))
            throw new SQLException("Missing trial key");
        if (cleared(c,quests,id,gen)) return;
        var life=victory.recipient().life();
        new Page(id,gen,quests.scope()+"guardian").write(c,JSON.toJson(new Clear(kill,victory.world(),
                life.session().sessionEpoch(),life.generation(),victory.partySize())));
    }
    private boolean eligible(Connection c,UUID id,long gen,int level) throws SQLException {
        if(progress(c,quests,id,gen)!=5 || !cleared(c,quests,id,gen))return false;
        var paid=JSON.fromJson(page(quests,id,gen,5).read(c),Reward.class);
        return quests.canUnlockFloorTwo(level,5,paid.proofs());
    }
    public CompletableFuture<Boolean> canUnlockFloorTwo(UUID id,long gen) {
        return ValtheraLoot.atomic(db,id,gen,c->{
            var player=new CharacterRepository().findByUuid(c,id).orElseThrow();
            return player.generation()==gen && player.hasRace() && new CharacterRepository().hasValtheraAccess(c,id)
                    && eligible(c,id,gen,player.getLevel());
        },v->{});
    }

    public CompletableFuture<Boolean> hasFloorTwoAccess(UUID id,long gen) {
        return ValtheraLoot.atomic(db,id,gen,c->hasFloorTwoAccess(c,id,gen,false),v->{});
    }
    boolean hasFloorTwoAccess(Connection c,UUID id,long gen,boolean hunting)throws SQLException{
        var player=new CharacterRepository().findByUuid(c,id).orElseThrow();
        return player.generation()==gen && player.hasRace()
                && (!hunting || player.hasPlayerClass() && player.isTutorialCompleted())
                && eligible(c,id,gen,player.getLevel())
                && ValtheraPassage.project(c,id,gen,quests.seal(),true,false);
    }

    public CompletableFuture<Boolean> hasForestKey(UUID id,long gen,Sylvaris forest){
        var q=forest.quests();
        return ValtheraLoot.atomic(db,id,gen,c->hasFloorTwoAccess(c,id,gen,true) && progress(c,q,id,gen)>=4
                && q.reward(4).proofs().contains(q.key())
                && (!requireFragments || BossFragments.unlocked(c,id,gen,q.floor(),0)),v->{});
    }
    public CompletableFuture<Boolean> hasFloorThreeAccess(UUID id,long gen,Sylvaris forest){
        return ValtheraLoot.atomic(db,id,gen,c->hasFloorThreeAccess(c,id,gen,forest),v->{});
    }
    boolean hasFloorThreeAccess(Connection c,UUID id,long gen,Sylvaris forest)throws SQLException{
        return hasFloorTwoAccess(c,id,gen,true) && passage(c,id,gen,forest.quests());
    }
    public CompletableFuture<Boolean> hasFloorFourAccess(UUID id,long gen,Sylvaris forest,Khazrund mines){
        return ValtheraLoot.atomic(db,id,gen,c->hasFloorFourAccess(c,id,gen,forest,mines),v->{});
    }
    boolean hasFloorFourAccess(Connection c,UUID id,long gen,Sylvaris forest,Khazrund mines)throws SQLException{
        return hasFloorThreeAccess(c,id,gen,forest) && passage(c,id,gen,mines.quests());
    }
    boolean admitted(Connection c,UUID id,long gen,FrontierRoute route,int floor)throws SQLException{
        if(floor<4 || floor>7 || floor>4+route.floors().size()
                || !hasFloorFourAccess(c,id,gen,route.forest(),route.mines()))return false;
        for(int prior=4;prior<floor;prior++)if(!passage(c,id,gen,route.floor(prior).quests()))return false;
        return true;
    }
    public CompletableFuture<Boolean> admitted(UUID id,long gen,FrontierRoute route,int floor){
        return ValtheraLoot.atomic(db,id,gen,c->admitted(c,id,gen,route,floor),v->{});
    }
    /** Number of consecutive proven exits, not the highest flag in player_floors. */
    public record Directory(int level,int exits,int steps,boolean guardian,int requiredLevel){
        public boolean proved(int destination){
            return destination>=1 && destination<=8 && destination<=exits+1;
        }
    }
    private List<ValtheraQuests> chains(Sylvaris forest,FrontierRoute route){
        var chains=new ArrayList<ValtheraQuests>();
        chains.add(quests);
        if(forest!=null)chains.add(forest.quests());
        if(route!=null){
            if(route.forest()!=forest)throw new IllegalArgumentException("Inconsistent route");
            chains.add(route.mines().quests());
            for(var f:route.floors())chains.add(f.quests());
        }
        return List.copyOf(chains);
    }
    public record RewardHistory(int floor,List<Reward> rewards){
        public RewardHistory{rewards=List.copyOf(rewards);}
    }
    /** Read the bounded, generation-scoped main quest receipts only. No NPC visit or settlement. */
    public CompletableFuture<List<RewardHistory>> rewards(UUID id,long gen,Sylvaris forest,FrontierRoute route,int floor){
        var chains=chains(forest,route);
        if(floor<0 || floor>7)throw new IllegalArgumentException("Invalid floor");
        return ValtheraLoot.atomic(db,id,gen,c->{
            var repo=new CharacterRepository();
            if(!com.ashenrealms.rpg.character.CharacterManager.dawnwatchEligible(repo.findByUuid(c,id).orElseThrow(),gen)
                    || !repo.hasValtheraAccess(c,id))throw new SQLException("Training not verified");
            var history=new ArrayList<RewardHistory>();
            for(var q:chains){
                if(floor!=0 && q.floor()!=floor)continue;
                int count=progress(c,q,id,gen);
                var rewards=new ArrayList<Reward>();
                for(int n=1;n<=count;n++)rewards.add(q.reward(n));
                history.add(new RewardHistory(q.floor(),rewards));
            }
            return List.copyOf(history);
        },v->{});
    }
    public CompletableFuture<Directory> directory(UUID id,long gen,Sylvaris forest,FrontierRoute route){
        var chains=chains(forest,route);
        return ValtheraLoot.atomic(db,id,gen,c->{
            var repo=new CharacterRepository();
            var row=repo.findByUuid(c,id).orElseThrow();
            if(!com.ashenrealms.rpg.character.CharacterManager.dawnwatchEligible(row,gen)
                    || !repo.hasValtheraAccess(c,id))throw new SQLException("Training not verified");
            int exits=0;
            for(var q:chains){
                if(!(q.floor()==1?hasFloorTwoAccess(c,id,gen,true):passage(c,id,gen,q)))
                    return new Directory(row.getLevel(),exits,progress(c,q,id,gen),cleared(c,q,id,gen),q.guardianLevel());
                exits++;
            }
            return new Directory(row.getLevel(),exits,0,false,0);
        },v->{});
    }
    public CompletableFuture<EndlessTower.Stage> endless(UUID id,long gen,FrontierRoute route,CouncilSeason season){
        return ValtheraLoot.atomic(db,id,gen,c->{
            var row=new CharacterRepository().findByUuid(c,id).orElseThrow();
            if(row.generation()!=gen || row.getLevel()<50 || !row.hasRace() || !row.hasPlayerClass()
                    || !row.isTutorialCompleted() || route==null || route.floors().size()!=4 || !admitted(c,id,gen,route,7)
                    || !passage(c,id,gen,route.floor(7).quests()))throw new IllegalStateException("Missing final seal");
            return EndlessTower.next(c,id,gen,route,season);
        },v->{});
    }
    <T> CompletableFuture<T> raidTransaction(Map<UUID,Long> roster,DatabaseManager.SqlFunction<Connection,T> work){
        return ValtheraLoot.atomicRaid(db,roster,work);
    }
    boolean raidEligible(Connection c,UUID id,long gen,FrontierRoute route)throws SQLException{
        return route!=null && route.floors().size()==4
                && new CharacterRepository().findByUuid(c,id).orElseThrow().getLevel()>=50
                && admitted(c,id,gen,route,7) && passage(c,id,gen,route.floor(7).quests());
    }

    public CompletableFuture<Boolean> finale(UUID id,long gen,FrontierRoute route){
        if(route==null || route.floors().size()!=4)return CompletableFuture.completedFuture(false);
        return ValtheraLoot.atomic(db,id,gen,c->admitted(c,id,gen,route,7)
                && passage(c,id,gen,route.floor(7).quests()),v->{});
    }
    public CompletableFuture<EternalCouncil.Result> councilGuide(UUID id,long gen,FrontierRoute route,EternalCouncil.Cycle cycle){
        return councilRequest(id,gen,route,cycle,null,false);
    }
    public CompletableFuture<EternalCouncil.Result> council(UUID id,long gen,FrontierRoute route,
            EternalCouncil.Cycle cycle,EternalCouncil.Altar altar,boolean confirm){
        return councilRequest(id,gen,route,cycle,Objects.requireNonNull(altar),confirm);
    }
    private CompletableFuture<EternalCouncil.Result> councilRequest(UUID id,long gen,FrontierRoute route,
            EternalCouncil.Cycle cycle,EternalCouncil.Altar altar,boolean confirm){
        return ValtheraLoot.atomic(db,id,gen,c->{
            var row=new CharacterRepository().findByUuid(c,id).orElseThrow();
            if(row.generation()!=gen || row.getLevel()<20 || !row.hasRace() || !row.hasPlayerClass()
                    || !row.isTutorialCompleted())throw new SQLException("Council not admitted");
            if((altar==null || altar.choice()!=null) && (route==null || route.floors().size()!=4 || !admitted(c,id,gen,route,7)
                    || !passage(c,id,gen,route.floor(7).quests())))throw new SQLException("Missing finale proof");
            if(raidBallots && (altar==null || altar.choice()!=null)){
                // Preserve existing ballots and closed outcomes. Only new votes require a current clear.
                var view=EternalCouncil.inspect(c,id,gen,cycle);
                if(!view.canVote())return view;
                if(row.getLevel()<50 || AetherionTrial.read(c,cycle,id,gen).isEmpty())
                    return view.awaitingRaid();
                if(!confirm || altar==null)return view;
            }
            if(altar==null)return EternalCouncil.inspect(c,id,gen,cycle);
            return EternalCouncil.apply(c,id,gen,cycle,altar,confirm);
        },v->{});
    }
    public CompletableFuture<Boolean> hasFrontierKey(UUID id,long gen,FrontierRoute route,int floor){
        var q=route.floor(floor).quests();
        return ValtheraLoot.atomic(db,id,gen,c->admitted(c,id,gen,route,floor)
                && progress(c,q,id,gen)>=4 && q.reward(4).proofs().contains(q.key())
                && (!requireFragments || BossFragments.unlocked(c,id,gen,q.floor(),0)),v->{});
    }
    public CompletableFuture<Visit> visitFrontier(UUID id,long gen,String npc,FrontierRoute route,int floor){
        return visitChain(id,gen,npc,route.floor(floor).quests(),route.forest(),route);
    }
    private static boolean passage(Connection c,UUID id,long gen,ValtheraQuests q)throws SQLException{
        return progress(c,q,id,gen)==5 && cleared(c,q,id,gen)
                && q.unlocksNext(new CharacterRepository().findByUuid(c,id).orElseThrow().getLevel(),5,q.reward(5).proofs())
                && ValtheraPassage.project(c,id,gen,q.seal(),true,false);
    }
    private Visit report(Connection c,ValtheraQuests chain,UUID id,long gen,String npc,int level,int completed,Reward award,
                         Map<String,Integer> counts,long gold,long now,ValtheraLoot.Result first,Map<String,Long> balances,
                         EnhancementConfig config,ItemRegistry items) throws SQLException {
        boolean open=false;
        if(completed==5){
            if(first==null)throw new SQLException("Missing Guardian victory");
            open=ValtheraPassage.project(c,id,gen,chain.seal(),chain.unlocksNext(level,completed,chain.reward(5).proofs()),chain.giver(5).equals(npc));
        }
        var supplies=completed==1?chain.materials().entrySet().stream().sorted(Map.Entry.comparingByKey())
                .map(e->new Supply(e.getKey(),balances.getOrDefault(e.getKey(),0L),e.getValue())).toList():List.<Supply>of();
        ForgeCheck forge=ForgeCheck.UNCHECKED;
        if(completed==2 && npc==null)
            forge=forged(c,id,gen,chain.forgeTier())==chain.forgeTier()?ForgeCheck.READY:ForgeCheck.NOT_PROVEN;
        ForgeBudget budget=null;
        // Only quote in the read-only journal, never during an NPC reward transaction.
        boolean departure=open && npc==null && chain.floor()<7;
        if((forge==ForgeCheck.NOT_PROVEN || departure) && config!=null && items!=null){
            var from=Tier.fromValue(chain.forgeTier()-1);
            var rule=config.findUpgradeRule(from).orElse(null);
            if(rule!=null && rule.fromTier()==from){
                var stone=items.findStone(rule.stoneTier()).orElse(null);
                if(stone!=null)budget=new ForgeBudget(rule,stone.id(),new MaterialWalletRepository().getBalance(c,id,stone.id()),
                        !departure && chain.floor()==1?firstForge(c,id,gen):FirstForge.OTHER);
            }
        }
        return new Visit(completed,award,counts,gold,now,level,chain.requiredLevel(),chain.floor()==1 && open,
                chain.floor()==2 && open,chain.floor()==3 && open,first!=null,open,supplies,first,forge,
                departure?null:budget,departure?budget:null);
    }

    /** Read-only. Only step 3 checks forge evidence. No NPC grant or cache publication. */
    public CompletableFuture<Visit> inspect(UUID id,long gen,int floor,Sylvaris forest,FrontierRoute route){
        return inspect(id,gen,floor,forest,route,null,null);
    }
    public CompletableFuture<Visit> inspect(UUID id,long gen,int floor,Sylvaris forest,FrontierRoute route,
                                            EnhancementConfig config,ItemRegistry items){
        if(floor<1||floor>7||route!=null&&route.forest()!=forest)throw new IllegalArgumentException("Invalid route");
        var chain=switch(floor){
            case 1->quests;
            case 2->Objects.requireNonNull(forest).quests();
            case 3->Objects.requireNonNull(route).mines().quests();
            default->Objects.requireNonNull(route).floor(floor).quests();
        };
        return ValtheraLoot.atomic(db,id,gen,c->{
            var repo=new CharacterRepository();
            var row=repo.findByUuid(c,id).orElseThrow();
            if(!com.ashenrealms.rpg.character.CharacterManager.dawnwatchEligible(row,gen) || !switch(floor){
                case 1->row.getCurrentFloor()==1 && repo.hasValtheraAccess(c,id);
                case 2->hasFloorTwoAccess(c,id,gen,true);
                case 3->hasFloorThreeAccess(c,id,gen,forest);
                default->admitted(c,id,gen,route,floor);
            })throw new SQLException("Quest directory access denied");
            int completed=progress(c,chain,id,gen);
            var counts=new HashMap<String,Integer>();
            if(completed==1||completed==3)kills(c,chain,id,gen,completed+1,counts);
            var balances=new HashMap<String,Long>();
            if(completed==1){
                var wallet=new MaterialWalletRepository();
                for(String key:chain.materials().keySet())balances.put(key,wallet.getBalance(c,id,key));
            }
            return report(c,chain,id,gen,null,row.getLevel(),completed,null,counts,row.getGold(),
                    System.currentTimeMillis(),completed>=4?firstVictory(c,chain,id,gen):null,balances,config,items);
        },ignored->{});
    }

    public CompletableFuture<Boolean> hasKey(UUID id,long gen) {
        return ValtheraLoot.atomic(db,id,gen,c->progress(c,quests,id,gen)>=4
                && quests.reward(4).proofs().contains(quests.key())
                && (!requireFragments || BossFragments.unlocked(c,id,gen,quests.floor(),0)),v->{});
    }
    public CompletableFuture<Visit> visit(UUID id,long gen,String npc) {
        return visitChain(id,gen,npc,quests,null);
    }
    public CompletableFuture<Visit> visitForest(UUID id,long gen,String npc,Sylvaris forest) {
        return visitChain(id,gen,npc,forest.quests(),null);
    }
    public CompletableFuture<Visit> visitMines(UUID id,long gen,String npc,Sylvaris forest,Khazrund mines) {
        return visitChain(id,gen,npc,mines.quests(),forest);
    }
    public CompletableFuture<Boolean> hasMineKey(UUID id,long gen,Sylvaris forest,Khazrund mines){
        var q=mines.quests();
        return ValtheraLoot.atomic(db,id,gen,c->hasFloorThreeAccess(c,id,gen,forest)
                && progress(c,q,id,gen)>=4 && q.reward(4).proofs().contains(q.key())
                && (!requireFragments || BossFragments.unlocked(c,id,gen,q.floor(),0)),v->{});
    }
    private CompletableFuture<Visit> visitChain(UUID id,long gen,String npc,ValtheraQuests chain,Sylvaris forest) {
        return visitChain(id,gen,npc,chain,forest,null);
    }
    private CompletableFuture<Visit> visitChain(UUID id,long gen,String npc,ValtheraQuests chain,Sylvaris forest,FrontierRoute route) {
        return ValtheraLoot.atomic(db,id,gen,c->{
            var chars=new CharacterRepository();
            var player=chars.findByUuid(c,id).orElseThrow();
            if(chain.floor()>=4){
                if(!admitted(c,id,gen,route,chain.floor()))throw new SQLException("Missing passage");
            }else if(chain.floor()==3){
                if(!hasFloorThreeAccess(c,id,gen,forest))throw new SQLException("Khazrund access denied");
            }else if(chain.floor()==2){
                if(!hasFloorTwoAccess(c,id,gen,true))throw new SQLException("Sylvaris access denied");
            }else if (player.generation()!=gen || !player.hasRace() || player.getCurrentFloor()!=1 || !chars.hasValtheraAccess(c,id))
                throw new SQLException("Valthera access denied");
            int completed=progress(c,chain,id,gen);
            int step=completed+1;
            Map<String,Integer> counts=new HashMap<>();
            var wallet=new MaterialWalletRepository();
            var kills=kills(c,chain,id,gen,step,counts);
            var balances=step==2 || step==1 && chain.giver(1).equals(npc)?wallet.getAllBalances(c,id):Map.<String,Long>of();
            int tier=step==3 && chain.giver(step).equals(npc)?forged(c,id,gen,chain.forgeTier()):0;
            var first=completed>=4?firstVictory(c,chain,id,gen):null;
            boolean hasClear=step==5 && first!=null;
            if (hasClear) kills.put(chain.guardian(),1);
            var reward=chain.evaluate(new Facts(completed,npc,kills,balances,tier,hasClear)).orElse(null);
            long now=System.currentTimeMillis();
            if (reward==null) return report(c,chain,id,gen,npc,player.getLevel(),completed,null,counts,player.getGold(),now,first,balances,null,null);
            long expected=Math.addExact(player.getGold(),reward.gold());
            if (chars.creditGold(c,id,reward.gold(),now).orElseThrow()!=expected) throw new SQLException("Gold mismatch");
            for(var stone:reward.stones().entrySet()) {
                long amount=Math.addExact(wallet.getBalance(c,id,stone.getKey()),stone.getValue());
                wallet.credit(c,id,stone.getKey(),stone.getValue());
                if (wallet.getBalance(c,id,stone.getKey())!=amount) throw new SQLException("Stone mismatch");
            }
            page(chain,id,gen,step).write(c,JSON.toJson(reward));
            return report(c,chain,id,gen,npc,player.getLevel(),step,reward,counts,expected,now,first,balances,null,null);
        },result->{ if (result.award()!=null) cache.publish(id,result.gold(),result.time()); });
    }
}
