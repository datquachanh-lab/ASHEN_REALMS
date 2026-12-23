package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.character.*;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.world.TowerPortal;
import org.junit.jupiter.api.Test;
import java.util.*;
import java.util.concurrent.CompletableFuture;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraDisplayTest {
    final UUID id=UUID.randomUUID();
    final Life life=new Life(new SessionKey(id,5),3,UUID.randomUUID());
    final CharacterData row=CharacterData.createNew(id,"QA",Race.HUMAN,1,123).withIdentity(2,null);
    final TowerDisplay cache=new TowerDisplay();
    @Test void noPublicationBeforeAdmissionEvenWhenSignalArrivesLater(){
        var gate=new LoginGate<Object>();
        gate.join(this);
        var early=gate.access(this);
        gate.signal(this);
        assertEquals(LoginGate.Action.OPEN,gate.check(this,true,true,true));
        assertFalse(early.getAsBoolean());
        cache.put(this,TowerDisplay.card(life,row,TowerPortal.HUB,2),0,early);
        assertEquals("",cache.read(this,"level",1));
    }
    @Test void revokeBeforeCleanupHidesAllFieldsFromAsyncReader(){
        var gate=new LoginGate<Object>();
        gate.join(this);
        gate.signal(this);
        assertEquals(LoginGate.Action.OPEN,gate.check(this,true,true,true));
        cache.put(this,TowerDisplay.card(life,row,TowerPortal.HUB,2),0,gate.access(this));
        assertEquals("2",CompletableFuture.supplyAsync(()->cache.read(this,"party_size",1)).join());
        assertFalse(gate.permit(this,()->false,()->{
            for(var field:TowerDisplay.FIELDS)
                assertEquals("",CompletableFuture.supplyAsync(()->cache.read(this,field,2)).join());
        }));
        assertNull(cache.read(this,"gold",3));
    }
    @Test void reusingHandleDoesNotReopenOldCard(){
        var gate=new LoginGate<Object>();
        for(int step=0;step<3;step++){
            gate.join(this);
            gate.signal(this);
            assertEquals(LoginGate.Action.OPEN,gate.check(this,true,true,true));
            assertEquals("",cache.read(this,"level",10));
            cache.put(this,TowerDisplay.card(life,row,TowerPortal.HUB,5),10,gate.access(this));
            assertEquals("1",cache.read(this,"level",11));
            if(step==0)assertTrue(gate.retire(this));
            else assertEquals(LoginGate.Action.REVOKE,gate.check(this,step==1,step==2,true));
            assertEquals("",cache.read(this,"level",12));
        }
    }
    @Test void nativeWorldIsNotCharacterProgress(){
        row.setPlayerClass(PlayerClass.VANGUARD);
        row.setGuildId(new GuildManager.Guild(id,2,UUID.randomUUID(),"BìnhMinh").key());
        for(int i=0;i<7;i++){
            var card=TowerDisplay.card(life,row,TowerPortal.FLOORS.get(i),5);
            assertEquals(2,card.characterGeneration());
            assertEquals(""+(i+1),card.values().get("floor"));
            assertEquals("Vanguard",card.values().get("class"));
            assertEquals("BìnhMinh",card.values().get("guild"));
            assertEquals("5",card.values().get("party_size"));
            assertEquals(TowerDisplay.FIELDS,card.values().keySet());
            assertNotNull(card.header());assertNotNull(card.footer());
        }
        for(var world:List.of(TowerPortal.HUB,TowerPortal.FINALE))
            assertEquals("",TowerDisplay.card(life,row,world,0).values().get("floor"));
        assertNull(TowerDisplay.card(life,row,"world",0));
        assertEquals(1,row.getCurrentFloor());
    }
    @Test void isolatedHandlesWorldChangeAndRetirement(){
        String p=new String("same"),other=new String("same");
        var original=TowerDisplay.card(life,row,TowerPortal.HUB,0);
        cache.put(p,original,0);
        assertEquals("Nexus",cache.read(p,"LOCATION",1));
        assertEquals("",cache.read(other,"location",1));
        var next=new Life(life.session(),4,UUID.randomUUID());
        cache.put(p,TowerDisplay.card(next,row,TowerPortal.FLOORS.get(1),2),2);
        cache.retire(life);
        assertEquals("2",cache.read(p,"floor",3));
        cache.retire(next);
        assertEquals("",cache.read(p,"level",3));
    }
    @Test void asyncReadOnlyFieldsAndExpiry(){
        row.setGuildId("legacy");
        var card=TowerDisplay.card(life,row,TowerPortal.HUB,0);
        cache.put(this,card,0);
        row.setLevel(33);
        assertEquals("1",CompletableFuture.supplyAsync(()->cache.read(this,"level",1)).join());
        assertEquals("—",cache.read(this,"guild",1));
        assertEquals("Chưa chọn",cache.read(this,"class",1));
        assertNull(cache.read(this,"gold",1));assertNull(cache.read(this,"uuid",1));
        assertEquals("",cache.read(this,"level",2_000_000_000L));
        assertThrows(UnsupportedOperationException.class,()->card.values().clear());
        cache.put(this,null,2);assertEquals("",cache.read(this,"level",3));
    }
    @Test void noForeignOrUnverifiedData(){
        assertNull(TowerDisplay.card(new Life(new SessionKey(UUID.randomUUID(),5),3,life.world()),row,TowerPortal.HUB,0));
        assertNull(TowerDisplay.card(life,row,TowerPortal.HUB,6));
        var unverified=CharacterData.createNew(id,"QA",Race.HUMAN,1,123);
        assertEquals(0,unverified.generation());
        assertNull(TowerDisplay.card(life,unverified,TowerPortal.HUB,0));
    }
}
