package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.character.GuildManager.*;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.listeners.PaperGuild.*;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class GuildClosureTokenTest {
    final Member actor=new Member(new SessionKey(UUID.randomUUID(),1),1);
    final Life life=new Life(actor.session(),1,UUID.randomUUID());
    final Guild g=new Guild(actor.id(),1,UUID.randomUUID(),"Dawn");
    final Confirmations book=new Confirmations();
    final int tick=Integer.MAX_VALUE-1;
    final Dissolve ticket=new Dissolve(UUID.randomUUID(),g,tick);
    final String token=ticket.id().toString();

    @Test void noWrongGenerationOrLateVisit(){
        assertFalse(book.publish(new Member(actor.session(),2),life,life,ticket,tick));
        assertFalse(book.publish(actor,life,new Life(actor.session(),2,life.world()),ticket,tick));
        assertNull(book.take(actor,g,Dissolve.class,token,tick));
        assertTrue(book.publish(actor,life,life,ticket,tick));
        book.quit(actor.session());
        assertNull(book.take(actor,g,Dissolve.class,token,tick+1));
    }
    @Test void onceBeforeExpiryAndNeverAtDeadline(){
        assertTrue(book.publish(actor,life,life,ticket,tick));
        assertNull(book.take(actor,g,Transfer.class,token,tick+3));
        assertNull(book.take(actor,g,Dissolve.class,"wrong",tick+4));
        assertSame(ticket,book.take(actor,g,Dissolve.class,token,tick+399));
        assertNull(book.take(actor,g,Dissolve.class,token,tick+399));
        book.put(actor,ticket);
        assertNull(book.take(actor,g,Dissolve.class,token,tick+400));
    }
    @Test void supersededButtonCannotConsumeDeposit(){
        book.put(actor,ticket);
        var deposit=new Transfer(UUID.randomUUID(),g,actor,true,"stone_t3",1,tick+1);
        book.put(actor,deposit);
        assertNull(book.take(actor,g,Dissolve.class,token,tick+2));
        assertSame(deposit,book.take(actor,g,Transfer.class,deposit.id().toString(),tick+2));
    }
}
