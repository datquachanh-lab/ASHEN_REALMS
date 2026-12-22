package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.character.CharacterManager;
import com.ashenrealms.rpg.character.XpProgression;
import com.ashenrealms.rpg.database.*;
import com.ashenrealms.rpg.world.HuntingAtlas;
import com.google.gson.Gson;
import java.nio.charset.StandardCharsets;
import java.sql.*;
import java.util.*;

/** Owner and nearby admitted companions share one kill budget. No secondary Kill or item grants. */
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
    private record Receipt(UUID source,ValtheraLoot.Kill kill,Member recipient,long xp){}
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
        // Verify the original kill without exposing the finisher's identity, gold or drops.
        ValtheraLoot.readReceipt(c,receipt.kill);
        return new ValtheraLoot.HuntEntry(receipt.kill.encounter(),receipt.kill.mob(),receipt.kill.level(),
                true,receipt.xp,0,Map.of());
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
                      long budget,List<CharacterManager.EncounterGain> gains,Passage passage,Valthera rules,int baseXp)throws SQLException {
        var repo=new CharacterRepository();
        var ledger=new ItemTransactionLedger();
        var eligible=new ArrayList<Member>();
        var killer=repo.findByUuid(c,kill.owner()).orElseThrow();
        if(!CharacterManager.dawnwatchEligible(killer,kill.generation()) || !passage.admitted(kill.owner(),kill.generation()))
            throw new SQLException("Unverified hunting leader");
        for(var peer:peers){
            var row=repo.findByUuid(c,peer.id).orElseThrow();
            if(!CharacterManager.dawnwatchEligible(row,peer.generation) || !passage.admitted(peer.id,peer.generation))
                throw new SQLException("Unverified companion");
            if(nearby(killer.getLevel(),row.getLevel(),0))eligible.add(new Member(peer.id,peer.generation,row.getLevel()));
        }
        long each=budget/(eligible.size()+1);
        long retained=budget;
        for(var member:eligible){
            long amount=Math.min(each,Math.round(baseXp*rules.multiplier(member.level-kill.level()))/(eligible.size()+1));
            if(amount==0)continue;
            try(var scope=GenerationFence.bind(c,member.id,member.generation)){
                var gain=characters.stageEncounter(c,member.id,member.generation,amount,0);
                String key=ACTION+"/"+kill.encounter()+"/"+member.id+"/"+member.generation;
                UUID id=UUID.nameUUIDFromBytes(key.getBytes(StandardCharsets.UTF_8));
                String payload=JSON.toJson(new Receipt(kill.transaction(),kill,member,gain.xp()));
                if(!ledger.recordPendingDelivery(c,id,member.id,ACTION,payload,key) || !ledger.markDelivered(c,id))
                    throw new SQLException("Unresolved party XP");
                retained=Math.subtractExact(retained,gain.xp());
                gains.add(gain);
            }
        }
        return retained;
    }
}
