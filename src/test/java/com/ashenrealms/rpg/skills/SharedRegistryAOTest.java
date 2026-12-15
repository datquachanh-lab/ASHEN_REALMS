package com.ashenrealms.rpg.skills;
import com.ashenrealms.rpg.database.*;
import com.ashenrealms.rpg.character.*;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.stats.*;
import java.util.*;
import java.util.logging.Logger;
import java.nio.file.Path;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import static com.ashenrealms.rpg.skills.SkillPorts.*;
import static com.ashenrealms.rpg.resources.ResourceType.*;
import static org.junit.jupiter.api.Assertions.*;
class SharedRegistryAOTest extends PaperBridgeHarness {
    @TempDir Path root;
    CombatSkillBridge currentBridge;
    Actor actor(Life who, CharacterData d) {
        return new Actor(who,null,d.getRace().getId(),d.getLevel(),100,value(who,HP),0,Map.of());
    }
    long left(Life who){
        return currentBridge.casts().peekCooldownView(who.session(),"human_resolve",6,now).activeSkillRemainingNanos();
    }
    @Test void newRowSameUuidWithinCooldown() throws Exception {
        var u=UUID.randomUUID();
        var logger=Logger.getAnonymousLogger();
        var db=new DatabaseManager(root.resolve("synthetic.db").toFile(),DatabaseManager.identityMigrations(),logger);
        try{
            db.initialize();
            var mgr=CharacterManager.open(db,new CharacterRepository(),null,logger,root);
            assertTrue(mgr.adminSetRace(u,"SandboxAN",Race.HUMAN).join());
            var epoch=mgr.sessions().beginSession(u);
            var life=new CombatLife(mgr.sessions(),resources,clock);
            var pipe=new CombatHits(life,resources,new CombatHits.Hooks(){
                public DamageInput.Armor armor(SessionKey k){return new DamageInput.Armor(0,0,0,0);}
                public void lethal(SessionKey k,boolean exempt){life.claim(k);}
            });
            var bridge=new CombatSkillBridge(catalog,life,pipe,resources,registry,this);
            currentBridge=bridge;
            resources.initializeOrSync(u,new StatManager(null,null,null).recalculateUnassigned(u));
            assertTrue(life.enter(epoch));
            var caster=new Life(epoch,40,realm);
            lives.put(u,caster);identities.put(u,new CombatTarget.PlayerTarget(epoch,realm.toString()));
            assertEquals(caster.session(),epoch);
            var row=mgr.loadPlayer(u,"SandboxAN",epoch.sessionEpoch()).join().orElseThrow();
            assertEquals(1,row.generation());
            assertTrue(mgr.selectGender(u,1,epoch.sessionEpoch(),CharacterGender.MALE).join());
            var old=actor(caster,row);
            assertTrue(bridge.casts().start(old,6,"human_resolve").isPresent());
            bridge.advance();
            assertEquals(24000000000L,left(caster));
            assertTrue(bridge.casts().executor().effects().strongest(u,"human")>0);
            bridge.clearSession(caster);life.quit(epoch);
            mgr.unloadPlayer(u,epoch.sessionEpoch()).join();
            var preview=mgr.reviewReset(u,1).join();
            assertTrue(mgr.resetConfirmed(u,1,preview).join());
            assertTrue(mgr.adminSetRace(u,"SandboxAN",Race.HUMAN).join());
            var key=mgr.sessions().beginSession(u);
            assertNotEquals(epoch,key);
            var row2=mgr.loadPlayer(u,"SandboxAN",key.sessionEpoch()).join().orElseThrow();
            assertEquals(2,row2.generation());assertNull(row2.gender());
            assertTrue(mgr.selectGender(u,2,key.sessionEpoch(),CharacterGender.FEMALE).join());
            assertFalse(mgr.selectGender(u,1,epoch.sessionEpoch(),CharacterGender.MALE).join());
            assertEquals(CharacterGender.FEMALE,mgr.getCached(u).orElseThrow().gender());
            
            var active=new SessionKey(u,mgr.sessions().currentEpoch(u));
            assertEquals(key,active);assertTrue(life.enter(active));
            var next=new Life(active,41,realm);
            lives.put(u,next);identities.put(u,new CombatTarget.PlayerTarget(active,realm.toString()));
            var fresh=actor(next,row2);
            now=1000000000L;bridge.advance();
            assertEquals(0,left(caster));assertEquals(23000000000L,left(next));
            assertEquals(0,bridge.casts().executor().effects().strongest(u,"human"));
            assertTrue(bridge.casts().start(fresh,6,"human_resolve").isEmpty());
            now=23999999999L;bridge.advance();assertEquals(1,left(next));
            now++;bridge.advance();assertEquals(0,left(next));
            assertTrue(bridge.casts().start(old,6,"human_resolve").isEmpty());
            assertTrue(bridge.casts().start(fresh,6,"human_resolve").isPresent());
            bridge.advance();assertEquals(24000000000L,left(next));
            mgr.unloadPlayer(u,key.sessionEpoch()).join();bridge.close();
        } finally {db.shutdown();}
    }
}