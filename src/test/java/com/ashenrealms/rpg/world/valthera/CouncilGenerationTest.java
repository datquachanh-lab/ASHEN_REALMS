package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.character.CharacterManager;
import com.ashenrealms.rpg.database.*;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.world.valthera.EternalCouncil.*;
import java.nio.file.Path;
import java.util.*;
import java.util.logging.Logger;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;

class CouncilGenerationTest {
    // Test the ledger below quest admission. Both lives use the same UUID and creation timestamp.
    @Test void resetPreservesOneBallotButDoesNotRevealTheOldChoice(@TempDir Path dir)throws Exception{
        var logger=Logger.getAnonymousLogger();
        var db=new DatabaseManager(dir.resolve("council.db").toFile(),DatabaseManager.identityMigrations(),logger);
        db.initialize();
        try{
            var players=new CharacterRepository();
            var manager=CharacterManager.open(db,players,null,logger,dir);
            UUID owner=UUID.randomUUID();
            var cycle=new Cycle("winter",3);
            var oath=new Altar(Faction.DRAGON_THRONE,null);
            var vote=new Altar(null,Ending.DIVINE_ASCENSION);
            assertTrue(db.forCharacter(owner,c->players.insert(c,CharacterData.createNew(owner,"QA",Race.HUMAN,1,123))).join());
            var first=ValtheraLoot.atomic(db,owner,1,c->{
                EternalCouncil.apply(c,owner,1,cycle,oath,true);
                return EternalCouncil.apply(c,owner,1,cycle,vote,true);
            },v->{}).join();
            assertTrue(first.recorded());
            assertEquals(vote.choice(),first.vote());
            assertEquals(oath.faction(),first.faction());
            var preview=manager.reviewReset(owner,1).join();
            assertTrue(manager.resetConfirmed(owner,1,preview).join());
            assertTrue(db.forCharacter(owner,c->players.insert(c,CharacterData.createNew(owner,"QA",Race.HUMAN,1,123))).join());
            assertEquals(2,db.generation(owner));
            var after=ValtheraLoot.atomic(db,owner,2,c->EternalCouncil.inspect(c,owner,2,cycle),v->{}).join();
            assertTrue(after.accountVoted());
            assertFalse(after.canVote());
            assertNull(after.vote());
            assertNull(after.faction());
            assertEquals(first.counts(),after.counts());
            var duplicate=ValtheraLoot.atomic(db,owner,2,c->EternalCouncil.apply(c,owner,2,cycle,
                new Altar(null,Ending.MORTAL_FREEDOM),true),v->{}).join();
            assertEquals(after,duplicate);
            var ledger=new ItemTransactionLedger();
            var history=db.forGeneration(owner,2,c->ledger.councilBallots(c,cycle.id())).join();
            assertEquals(1,history.size());
            assertEquals(1,history.getFirst().generation());
            var next=ValtheraLoot.atomic(db,owner,2,c->EternalCouncil.inspect(c,owner,2,new Cycle("spring",3)),v->{}).join();
            assertTrue(next.canVote());
            assertTrue(next.counts().isEmpty());
        }finally{db.shutdown();}
    }
}
