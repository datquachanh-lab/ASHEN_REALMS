package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.character.GuildManager.*;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.database.GuildPreviewFixture;
import com.ashenrealms.rpg.listeners.PaperGuild.*;
import java.nio.file.Path;
import java.util.*;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import static com.ashenrealms.rpg.character.GuildVault.Result.*;
import static org.junit.jupiter.api.Assertions.*;

class GuildConfirmationTest {
    private final Confirmations book=new Confirmations();
    private final Member leader=new Member(new SessionKey(UUID.randomUUID(),4),1);
    private final Member target=new Member(new SessionKey(UUID.randomUUID(),3),1);
    private final Guild guild=new Guild(leader.id(),1,UUID.randomUUID(),"Dawn");
    private Transfer give(int tick){
        var t=new Transfer(UUID.randomUUID(),guild,target,false,"stone_t3",3,tick);
        book.put(leader,t);
        return t;
    }

    @Test void staleDepositCannotConsumeDistributionOrExtendDeadline(){
        var old=new Transfer(UUID.randomUUID(),guild,leader,true,"stone_t1",5,0);
        book.put(leader,old);
        int start=Integer.MAX_VALUE-10;
        var current=give(start);
        assertNull(book.take(leader,guild,Transfer.class,old.id().toString(),start+398));
        assertNull(book.take(leader,guild,Transfer.class,null,start+398));
        assertSame(current,book.take(leader,guild,Transfer.class,current.id().toString(),start+399));
        assertNull(book.take(leader,guild,Transfer.class,current.id().toString(),start+399));
        current=give(start);
        assertNull(book.take(leader,guild,Transfer.class,old.id().toString(),start+399));
        assertNull(book.take(leader,guild,Transfer.class,current.id().toString(),start+400));
    }

    @Test void logoutRecreatedGuildAndWrongGeneration(){
        for(Member person:List.of(leader,target)){
            var t=give(1);
            book.quit(person.session());
            assertNull(book.take(leader,guild,Transfer.class,t.id().toString(),2));
        }
        var t=give(3);
        var key=t.id().toString();
        assertNull(book.take(new Member(leader.session(),2),guild,Transfer.class,key,4));
        assertNull(book.take(new Member(new SessionKey(leader.id(),5),1),guild,Transfer.class,key,4));
        assertSame(t,book.take(leader,guild,Transfer.class,key,5));
        t=give(6);
        var other=new Guild(leader.id(),1,UUID.randomUUID(),"Dawn");
        assertNull(book.take(leader,other,Transfer.class,t.id().toString(),7));
        assertNull(book.take(leader,guild,Transfer.class,t.id().toString(),8));
    }

    @Test void lateRemovalCannotReplaceVaultPreviewOnReturn(@TempDir Path dir)throws Exception{
        try(var fixture=new GuildPreviewFixture()){
            fixture.open(dir);
            var boss=fixture.leader();
            var g=fixture.guild();
            var visit=new Life(boss.session(),1,UUID.randomUUID());
            var back=new Life(boss.session(),3,visit.world());
            var review=fixture.service().previewRemoval(boss,"QA1",10).join();
            var kick=new Kick(review,g,10);
            var give=new Transfer(UUID.randomUUID(),g,fixture.recipient(),false,"stone_t3",3,12);
            book.put(boss,give);
            assertFalse(book.publishKick(boss,visit,back,kick,13));
            assertSame(give,book.take(boss,g,Transfer.class,give.id().toString(),14));
            assertTrue(book.publishKick(boss,visit,visit,kick,15));
            book.quit(boss.session());
            assertNull(book.take(boss,g,Kick.class,review.token().toString(),16));
            assertFalse(book.publishKick(boss,visit,visit,kick,410));
        }
    }
    @Test void kickAndVaultCannotConsumeEachOther(@TempDir Path dir)throws Exception{
        try(var fixture=new GuildPreviewFixture()){
            fixture.open(dir);
            var service=fixture.service();
            var boss=fixture.leader();
            var g=fixture.guild();
            var old=service.previewRemoval(boss,"QA1",10).join();
            book.put(boss,new Kick(old,g,10));
            var give=new Transfer(UUID.randomUUID(),g,fixture.recipient(),false,"stone_t3",3,11);
            book.put(boss,give);
            assertNull(book.take(boss,g,Kick.class,old.token().toString(),12));
            assertNull(book.take(boss,g,Kick.class,give.id().toString(),12));
            var t=book.take(boss,g,Transfer.class,give.id().toString(),13);
            assertSame(give,t);
            assertEquals(APPLIED,service.vault().move(t.id(),g,boss,t.target(),t.deposit(),t.material(),t.count()).join());
            assertEquals(3,fixture.balance());
            assertEquals(3,service.list(boss).join().size());
            var fresh=service.previewRemoval(boss,"QA1",14).join();
            book.put(boss,new Kick(fresh,g,14));
            assertNull(book.take(boss,g,Transfer.class,give.id().toString(),15));
            assertNull(book.take(boss,g,Kick.class,old.token().toString(),16));
            String key=fresh.token().toString();
            var kick=book.take(boss,g,Kick.class,key,17);
            assertSame(fresh,kick.review());
            assertTrue(service.removeOffline(boss,kick.review(),key,17).join());
            assertNull(book.take(boss,g,Kick.class,key,18));
            assertEquals(2,service.list(boss).join().size());
            assertEquals(Map.of("stone_t3",5L),service.vault().view(g,boss).join());
            assertEquals(3,fixture.balance());
        }
    }
}
