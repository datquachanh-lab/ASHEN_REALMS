package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.database.*;
import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.EternalCouncil.Faction;
import com.ashenrealms.rpg.world.valthera.ValtheraLoot.Kill;
import com.google.gson.Gson;
import java.sql.*;
import java.time.*;
import java.util.*;
import java.util.concurrent.CompletableFuture;

/** The clock is server-owned. No client-supplied day, points or price. */
public final class FactionReputation {
    public static final int HUNTS=5, COST=4, DAILY_POINTS=10, GUARDIAN_POINTS=25, GIFT_POINTS=5;
    private static final String ACTION="FACTION_REPUTATION_V1";
    private static final Gson JSON=new Gson();
    private static final ZoneId ZONE=ZoneId.of("Asia/Ho_Chi_Minh");
    private final ItemTransactionLedger ledger=new ItemTransactionLedger();
    private final MaterialWalletRepository wallet=new MaterialWalletRepository();
    private final DatabaseManager db;
    private final Clock clock;

    public FactionReputation(DatabaseManager db){this(db,Clock.systemUTC());}
    FactionReputation(DatabaseManager db,Clock clock){this.db=Objects.requireNonNull(db);this.clock=Objects.requireNonNull(clock);}
    private long today(){return LocalDate.now(clock.withZone(ZONE)).toEpochDay();}
    public static int desk(String world,int x,int y,int z){
        if(!TowerPortal.HUB.equals(world)||y!=100||z!=-32||x< -18||x>18||x%6!=0)return 0;
        return 4+x/6;
    }
    public static String material(int floor){
        if(floor<1||floor>7)throw new IllegalArgumentException("Unknown material desk");
        return String.format(Locale.ROOT,"mat_floor_%02d",floor*2-1);
    }
    public record Quote(UUID owner,long gen,Faction faction,long day,int floor,long balance){}
    public record Standing(Faction faction,int points,int hunts,int guardians,boolean donated,boolean paid,Quote quote){}
    public record Progress(LocalDate date,Standing standing,Set<Integer> creditedFloors){
        public Progress {creditedFloors=Set.copyOf(creditedFloors);}
    }
    private enum Kind { DAILY, GUARDIAN, GIFT }
    private record Entry(Kind kind,Faction faction,long day,int floor,int slot,Kill kill,long before,long after){}
    private static String key(UUID id,long gen,Kind kind,long day,int floor,int slot){
        return ACTION+"/"+id+"/"+gen+"/"+kind+"/"+switch(kind){
            case DAILY -> day+"/"+slot;
            case GUARDIAN -> Integer.toString(floor);
            case GIFT -> Long.toString(day);
        };
    }
    private static int floor(Kill k){
        return TowerPortal.FLOORS.indexOf(MobModels.nativeWorld(k.mob()).orElseThrow())+1;
    }
    private static boolean inRange(Kill k){return k.playerLevel()>=20 && Math.abs((long)k.playerLevel()-k.level())<=5;}
    void earned(Connection c,Kill kill,boolean guardian)throws SQLException{
        if(!guardian && !inRange(kill))return;
        var id=kill.owner();
        long gen=kill.generation();
        var faction=EternalCouncil.pledged(c,id,gen);
        if(faction==null)return;
        int floor=floor(kill);
        long day=today();
        var kind=guardian?Kind.GUARDIAN:Kind.DAILY;
        for(int slot=1;slot<=(guardian?1:HUNTS);slot++){
            String key=key(id,gen,kind,day,floor,slot);
            var row=ledger.findByTxId(c,EternalCouncil.token(key)).orElse(null);
            if(row==null){
                ValtheraLoot.requireDelivered(c,kill);
                EternalCouncil.write(c,id,ACTION,key,new Entry(kind,faction,day,floor,slot,kill,0,0));
                return;
            }
            EternalCouncil.require(row,ACTION,key);
            var entry=JSON.fromJson(row.payloadJson(),Entry.class);
            if(!id.equals(row.ownerUuid())||gen!=row.generation()||entry.faction!=faction||entry.kind!=kind
                    ||entry.slot!=slot||entry.kill==null||guardian && entry.floor!=floor||!guardian && entry.day!=day)
                throw new SQLException("Conflicting reputation slot");
            if(entry.kill.encounter().equals(kill.encounter()))return;
        }
    }
    /** Read verified receipts only. No material quote or wallet access. */
    public Standing standing(Connection c,UUID id,long gen,long day)throws SQLException{
        return progress(c,id,gen,day).standing();
    }
    /** No desk, wallet, quote or write path. Use the same proof checks as the guild totals. */
    public CompletableFuture<Progress> personal(UUID id,long gen){
        return ValtheraLoot.atomic(db,id,gen,c->progress(c,id,gen,today()),ignored->{});
    }
    private Progress progress(Connection c,UUID id,long gen,long day)throws SQLException{
            if(gen<=0||GenerationFence.expected(id)!=gen||GenerationFence.state(c,id)!=gen)
                throw new SQLException("Stale reputation owner");
            var faction=EternalCouncil.pledged(c,id,gen);
            Set<UUID> kills=new HashSet<>();
            Map<Long,BitSet> daily=new HashMap<>();
            int points=0;
            Set<Integer> floors=new HashSet<>();
            boolean donated=false;
            for(var row:ledger.reputationHistory(c,id)){
                if(faction==null)throw new SQLException("Missing pledge for reputation");
                var e=JSON.fromJson(row.payloadJson(),Entry.class);
                EternalCouncil.require(row,ACTION,key(id,gen,e.kind,e.day,e.floor,e.slot));
                if(!id.equals(row.ownerUuid())||gen!=row.generation()||e.faction!=faction||e.floor<1||e.floor>7
                        ||e.day>day)throw new SQLException("Invalid reputation receipt");
                if(e.kind==Kind.GIFT){
                    if(e.kill!=null||e.slot!=0||e.before<COST||e.after!=e.before-COST)throw new SQLException("Bad donation");
                    points=Math.addExact(points,GIFT_POINTS);
                    if(e.day==day)donated=true;
                    continue;
                }
                var k=e.kill;
                if(k==null||!id.equals(k.owner())||gen!=k.generation()||e.floor!=floor(k)||!kills.add(k.encounter()))
                    throw new SQLException("Invalid encounter contribution");
                ValtheraLoot.requireDelivered(c,k);
                if(e.kind==Kind.GUARDIAN){
                    if(e.slot!=1)throw new SQLException("Bad Guardian slot");
                    if(!floors.add(e.floor))throw new SQLException("Duplicate Guardian credit");
                    points=Math.addExact(points,GUARDIAN_POINTS);
                }else{
                    if(!inRange(k)||e.slot<1||e.slot>HUNTS)throw new SQLException("Bad daily slot");
                    daily.computeIfAbsent(e.day,d->new BitSet()).set(e.slot-1);
                }
            }
            for(var bits:daily.values()){
                if(bits.length()!=bits.cardinality())throw new SQLException("Missing daily proof");
                if(bits.cardinality()==HUNTS)points=Math.addExact(points,DAILY_POINTS);
            }
            var standing=new Standing(faction,points,daily.getOrDefault(day,new BitSet()).cardinality(),floors.size(),donated,false,null);
            return new Progress(LocalDate.ofEpochDay(day),standing,floors);
    }
    public long snapshotDay(){return today();}
    public CompletableFuture<Standing> view(UUID id,long gen,int floor,Quote confirmation){
        String item=material(floor);
        return ValtheraLoot.atomic(db,id,gen,c->{
            var player=new CharacterRepository().findByUuid(c,id).orElseThrow();
            if(player.generation()!=gen||!player.hasRace()||!player.hasPlayerClass()||!player.isTutorialCompleted()
                    ||player.getLevel()<20)throw new SQLException("Reputation not admitted");
            long day=today();
            var current=standing(c,id,gen,day);
            if(current.faction()==null)return current;
            var faction=current.faction();
            int points=current.points();
            boolean donated=current.donated();
            long balance=wallet.getBalance(c,id,item);
            var quote=new Quote(id,gen,faction,day,floor,balance);
            boolean paid=!donated && balance>=COST && quote.equals(confirmation);
            if(paid){
                if(!wallet.debit(c,id,item,COST)||wallet.getBalance(c,id,item)!=balance-COST)
                    throw new SQLException("Donation debit mismatch");
                EternalCouncil.write(c,id,ACTION,key(id,gen,Kind.GIFT,day,floor,0),
                        new Entry(Kind.GIFT,faction,day,floor,0,null,balance,balance-COST));
                points=Math.addExact(points,GIFT_POINTS);
                donated=true;
            }
            return new Standing(faction,points,current.hunts(),current.guardians(),donated,paid,
                    donated?null:quote);
        },v->{});
    }
}
