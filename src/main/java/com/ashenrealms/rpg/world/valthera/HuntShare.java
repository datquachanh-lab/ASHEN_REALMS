package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.character.CharacterManager;
import com.ashenrealms.rpg.character.XpProgression;
import com.ashenrealms.rpg.database.*;
import com.ashenrealms.rpg.world.HuntingAtlas;
import com.google.gson.Gson;
import java.nio.charset.StandardCharsets;
import java.sql.*;
import java.util.*;

/** Owner and nearby admitted companions share one kill budget. Warden extras settle in the same transaction. */
public final class HuntShare {
    private HuntShare(){}
    static final String ACTION="PARTY_HUNT_XP_V1";
    private static final Gson JSON=new Gson();
    public record Member(UUID id,long generation,int level){
        public Member {
            Objects.requireNonNull(id);
            if(generation<=0 || level<1 || level>XpProgression.LEVEL_CAP)throw new IllegalArgumentException("Invalid companion");
        }
    }
    private record Receipt(UUID source,ValtheraLoot.Kill kill,Member recipient,long xp,boolean support){}
    record Staged(CharacterManager.EncounterGain gain,ValtheraLoot.Share share){}
    private static Map<String,Integer> fragments(Map<String,Integer> drops){
        var result=new TreeMap<String,Integer>();
        drops.forEach((id,n)->{if(BossFragments.tradable(id))result.put(id,n);});
        return Map.copyOf(result);
    }
    static ValtheraLoot.HuntEntry readShare(Connection c,ItemTransactionLedger.TxRecord row,UUID owner,long generation)
            throws SQLException {
        if(!owner.equals(row.ownerUuid()) || row.generation()!=generation || !ACTION.equals(row.action())
                || row.state()!=ItemTransactionLedger.TxState.DELIVERED || !row.intact() || row.attempt()!=null)
            throw new SQLException("Invalid party XP receipt");
        Receipt receipt=JSON.fromJson(row.payloadJson(),Receipt.class);
        if(receipt==null || receipt.kill==null || receipt.recipient==null
                || !owner.equals(receipt.recipient.id) || generation!=receipt.recipient.generation
                || owner.equals(receipt.kill.owner()) || receipt.xp<0 || !receipt.kill.transaction().equals(receipt.source))
            throw new SQLException("Unverified party XP recipient");
        String key=ACTION+"/"+receipt.kill.encounter()+"/"+owner+"/"+generation;
        if(!key.equals(row.requestKey()) || !UUID.nameUUIDFromBytes(key.getBytes(StandardCharsets.UTF_8)).equals(row.txId()))
            throw new SQLException("Wrong party XP transaction");
        // Missing support flag on old receipts means XP only. Do not infer extras from current class.
        var source=ValtheraLoot.readReceipt(c,receipt.kill);
        return new ValtheraLoot.HuntEntry(receipt.kill.encounter(),receipt.kill.mob(),receipt.kill.level(),
                true,receipt.xp,receipt.support?source.gold():0,receipt.support?fragments(source.materials()):Map.of());
    }
    interface Passage {boolean admitted(UUID owner,long generation)throws SQLException;}
    /** Same world is checked by the caller. A V4 road is never a party hunting ground. */
    public static boolean withinGround(HuntingAtlas.Floor floor,Valthera.Point member,Valthera.Point kill,
                                       double squaredDistance,boolean activeShare){
        if(!(squaredDistance>=0 && squaredDistance<=32*32))return false;
        if(!activeShare && !floor.terrainV4())return true;
        var den=floor.territory(kill.x(),kill.z());
        if(den!=null)return den==floor.territory(member.x(),member.z());
        var field=floor.zone(kill.x(),kill.z());
        return field!=null && field==floor.zone(member.x(),member.z());
    }
    public static boolean nearby(int killerLevel,int level,double squaredDistance){
        return squaredDistance>=0 && squaredDistance<=32*32 && Math.abs(killerLevel-level)<=5
                && level>0 && level<XpProgression.LEVEL_CAP;
    }
    static Map<UUID,Long> capture(ValtheraLoot.Kill kill,List<Member> peers){
        if(peers.size()>4)throw new IllegalArgumentException("Too many recipients");
        var map=new HashMap<UUID,Long>();
        map.put(kill.owner(),kill.generation());
        for(var p:peers)if(!nearby(kill.playerLevel(),p.level,0) || map.putIfAbsent(p.id,p.generation)!=null)
            throw new IllegalArgumentException("Invalid hunt roster");
        return Map.copyOf(map);
    }
    static long stage(Connection c,CharacterManager characters,ValtheraLoot.Kill kill,List<Member> peers,
                      long budget,List<Staged> gains,Passage passage,Valthera rules,int baseXp,
                      long gold,Map<String,Integer> drops)throws SQLException {
        var repo=new CharacterRepository();
        var ledger=new ItemTransactionLedger();
        var eligible=new ArrayList<Member>();
        var wardens=new HashSet<UUID>();
        var killer=repo.findByUuid(c,kill.owner()).orElseThrow();
        if(!CharacterManager.dawnwatchEligible(killer,kill.generation()) || !passage.admitted(kill.owner(),kill.generation()))
            throw new SQLException("Unverified hunting leader");
        for(var peer:peers){
            var row=repo.findByUuid(c,peer.id).orElseThrow();
            if(!CharacterManager.dawnwatchEligible(row,peer.generation) || !passage.admitted(peer.id,peer.generation))
                throw new SQLException("Unverified companion");
            if(row.getPlayerClass()==com.ashenrealms.rpg.classes.PlayerClass.WARDEN)wardens.add(peer.id);
            if(nearby(killer.getLevel(),row.getLevel(),0))eligible.add(new Member(peer.id,peer.generation,row.getLevel()));
        }
        long each=budget/(eligible.size()+1);
        long retained=budget;
        for(var member:eligible){
            long amount=Math.min(each,Math.round(baseXp*rules.multiplier(member.level-kill.level()))/(eligible.size()+1));
            boolean isWarden=wardens.contains(member.id);
            long coins=isWarden?gold:0;
            Map<String,Integer> items=isWarden?fragments(drops):Map.of();
            if(amount==0 && coins==0 && items.isEmpty())continue;
            try(var scope=GenerationFence.bind(c,member.id,member.generation)){
                long grant=isWarden?Math.multiplyExact(amount,3L):amount;
                var gain=characters.stageEncounter(c,member.id,member.generation,grant,coins);
                if(!items.isEmpty()){
                    var wallet=new MaterialWalletRepository();
                    for(var item:items.entrySet()){
                        long after=Math.addExact(wallet.getBalance(c,member.id,item.getKey()),item.getValue());
                        wallet.credit(c,member.id,item.getKey(),item.getValue());
                        if(wallet.getBalance(c,member.id,item.getKey())!=after)
                            throw new SQLException("Warden shared balance mismatch");
                    }
                }
                String key=ACTION+"/"+kill.encounter()+"/"+member.id+"/"+member.generation;
                UUID id=UUID.nameUUIDFromBytes(key.getBytes(StandardCharsets.UTF_8));
                String payload=JSON.toJson(new Receipt(kill.transaction(),kill,member,gain.xp(),isWarden));
                if(!ledger.recordPendingDelivery(c,id,member.id,ACTION,payload,key) || !ledger.markDelivered(c,id))
                    throw new SQLException("Unresolved party XP");
                retained=Math.subtractExact(retained,amount);
                gains.add(new Staged(gain,new ValtheraLoot.Share(member.id,member.generation,gain.xp(),coins,items)));
            }
        }
        return retained;
    }
}
