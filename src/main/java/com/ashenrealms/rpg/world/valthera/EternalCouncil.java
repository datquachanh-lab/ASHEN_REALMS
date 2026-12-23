package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.database.*;
import com.ashenrealms.rpg.world.TowerPortal;
import com.google.gson.Gson;
import java.nio.charset.StandardCharsets;
import java.sql.*;
import java.util.*;

/** Immutable V4 receipts. Faction belongs to a character, a ballot to an account in one cycle. */
public final class EternalCouncil {
    private EternalCouncil(){}
    public enum Ending {
        ETERNAL_SEAL("ending_01_eternal_seal","Phong Ấn Vĩnh Cửu","server_defense_regen_blessing","Hiến bảy thánh tích để phong ấn Aetherion."),
        SHATTERED_REBIRTH("ending_02_shattered_rebirth","Tái Sinh Trong Tro Tàn","ashen_hardcore_stone_surge","Giải phóng Aetherion để thiêu rụi trật tự cũ."),
        DIVINE_ASCENSION("ending_03_divine_ascension","Thần Quyền Mới","server_elemental_power_blessing","Hấp thụ lõi Aetherion để kế thừa thần lực."),
        MORTAL_FREEDOM("ending_04_mortal_freedom","Tự Do Phàm Trần","unlock_endless_tower_mode","Phá tháp và xiềng xích của Thất Thần.");
        public final String id,title,effect,story;
        public int altarX(){return -9+6*ordinal();}
        Ending(String id,String title,String effect,String story){this.id=id;this.title=title;this.effect=effect;this.story=story;}
    }
    public enum Faction {
        DAWN_COVENANT("The Dawn Covenant",Ending.ETERNAL_SEAL),
        VERDANT_CIRCLE("The Verdant Circle",Ending.ETERNAL_SEAL),
        ASHEN_CHOIR("The Ashen Choir",Ending.SHATTERED_REBIRTH),
        ARCANE_CONCLAVE("The Arcane Conclave",Ending.DIVINE_ASCENSION),
        DRAGON_THRONE("The Dragon Throne",Ending.DIVINE_ASCENSION),
        VEILED_ORDER("The Veiled Order",Ending.MORTAL_FREEDOM);
        public final String title;
        public final Ending aligned;
        Faction(String title,Ending aligned){this.title=title;this.aligned=aligned;}
    }
    public record Altar(Faction faction,Ending choice){
        public Altar{if((faction==null)==(choice==null))throw new IllegalArgumentException("One altar");}
        public static Altar at(String world,int x,int y,int z){
            if(y!=100)return null;
            if(TowerPortal.HUB.equals(world) && z==-24)
                for(var f:Faction.values())if(x==-15+6*f.ordinal())return new Altar(f,null);
            if(TowerPortal.FINALE.equals(world) && z==-12)
                for(var e:Ending.values())if(x==e.altarX())return new Altar(null,e);
            return null;
        }
        public String title(){return faction==null?choice.title:faction.title;}
    }
    public record Cycle(String id,int quorum){
        public Cycle{
            if(id==null||!id.matches("[a-z0-9_-]{1,32}")||quorum<1||quorum>10000)
                throw new IllegalArgumentException("Invalid council cycle");
        }
        private String action(){return "ETERNAL_VOTE_V1/"+id;}
    }
    public record Result(Faction faction,Ending vote,Map<Ending,Integer> counts,Ending winner,boolean recorded,boolean accountVoted,boolean needsRaid){
        public Result(Faction faction,Ending vote,Map<Ending,Integer> counts,Ending winner,boolean recorded,boolean accountVoted){
            this(faction,vote,counts,winner,recorded,accountVoted,false);
        }
        public Result(Faction faction,Ending vote,Map<Ending,Integer> counts,Ending winner,boolean recorded){
            this(faction,vote,counts,winner,recorded,vote!=null);
        }
        public Result{counts=Map.copyOf(counts);}
        public boolean canVote(){return !needsRaid && !accountVoted && winner==null;}
        Result awaitingRaid(){
            if(!canVote())throw new IllegalStateException("Ballot already closed");
            return new Result(faction,null,counts,null,false,false,true);
        }
    }
    private record Ballot(Cycle cycle,UUID owner,long generation,int position,Ending choice){}
    private static final Gson JSON=new Gson();
    private static final ItemTransactionLedger LEDGER=new ItemTransactionLedger();
    static UUID token(String key){return UUID.nameUUIDFromBytes(key.getBytes(StandardCharsets.UTF_8));}
    static void write(Connection c,UUID id,String action,String key,Object value)throws SQLException{
        var tx=token(key);
        if(!LEDGER.recordPendingDelivery(c,tx,id,action,JSON.toJson(value),key)||!LEDGER.markDelivered(c,tx))
            throw new SQLException("Council receipt conflict");
    }
    static void require(ItemTransactionLedger.TxRecord row,String action,String key)throws SQLException{
        if(!row.intact()||!action.equals(row.action())||!key.equals(row.requestKey())||!row.txId().equals(token(key))
                ||row.generation()<1||row.attempt()!=null||row.state()!=ItemTransactionLedger.TxState.DELIVERED)
            throw new SQLException("Invalid council receipt");
    }
    static Ending winner(Map<Ending,Integer> counts,int quorum){
        int total=0,high=0;
        Ending leader=null;
        for(var e:Ending.values()){
            int n=counts.getOrDefault(e,0);
            total+=n;
            if(n>high){leader=e;high=n;}else if(n==high)leader=null;
        }
        return total>=quorum?leader:null;
    }
    static Faction pledged(Connection c,UUID owner,long generation)throws SQLException{
        String action="ETERNAL_FACTION_V1",key=action+"/"+owner+"/"+generation;
        var receipt=LEDGER.findByTxId(c,token(key)).orElse(null);
        Faction faction=null;
        if(receipt!=null){
            require(receipt,action,key);
            faction=JSON.fromJson(receipt.payloadJson(),Faction.class);
            if(!owner.equals(receipt.ownerUuid())||receipt.generation()!=generation||faction==null)throw new SQLException("Bad faction");
        }
        return faction;
    }
    static Result apply(Connection c,UUID owner,long generation,Cycle cycle,Altar altar,boolean confirm)throws SQLException{
        String action="ETERNAL_FACTION_V1",key=action+"/"+owner+"/"+generation;
        Faction faction=pledged(c,owner,generation);
        if(altar.faction()!=null){
            boolean add=confirm && faction==null;
            if(add){faction=altar.faction();write(c,owner,action,key,faction);}
            return new Result(faction,null,Map.of(),null,add);
        }
        return ballots(c,owner,generation,cycle,faction,confirm?altar.choice():null);
    }
    static Result inspect(Connection c,UUID owner,long generation,Cycle cycle)throws SQLException{
        return ballots(c,owner,generation,cycle,pledged(c,owner,generation),null);
    }
    static Ending outcome(Connection c,Cycle cycle)throws SQLException{
        return ballots(c,null,0,cycle,null,null).winner();
    }
    private static Result ballots(Connection c,UUID owner,long generation,Cycle cycle,Faction faction,Ending choice)throws SQLException{
        var votes=new TreeMap<Integer,Ballot>();
        var accounts=new HashSet<UUID>();
        String scope=cycle.action();
        for(var row:LEDGER.councilBallots(c,cycle.id)){
            require(row,scope,scope+"/"+row.ownerUuid());
            var b=JSON.fromJson(row.payloadJson(),Ballot.class);
            if(!cycle.equals(b.cycle)||!row.ownerUuid().equals(b.owner)||row.generation()!=b.generation
                    ||b.choice==null||!accounts.add(b.owner)||votes.put(b.position,b)!=null)throw new SQLException("Invalid ballot");
        }
        var counts=new EnumMap<Ending,Integer>(Ending.class);
        Ending mine=null,leader=null;
        boolean cast=false;
        int index=0;
        for(var b:votes.values()){
            if(leader!=null||b.position!=++index)throw new SQLException("Invalid ballot order");
            if(b.owner.equals(owner)){cast=true;if(generation==b.generation)mine=b.choice;}
            counts.merge(b.choice,1,Integer::sum);
            leader=winner(counts,cycle.quorum);
        }
        boolean add=choice!=null && !cast && leader==null;
        if(add){
            mine=choice;
            write(c,owner,scope,scope+"/"+owner,new Ballot(cycle,owner,generation,index+1,mine));
            counts.merge(mine,1,Integer::sum);
            leader=winner(counts,cycle.quorum);
        }
        return new Result(faction,mine,counts,leader,add,cast || add);
    }
}
