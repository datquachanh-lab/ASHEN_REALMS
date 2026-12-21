package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.character.AuctionManager.Lot;
import com.ashenrealms.rpg.character.GuildManager.Member;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.listeners.PaperAuction.*;
import java.util.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import static com.ashenrealms.rpg.listeners.PaperAuction.takeConfirmation;

class AuctionConfirmationTest {
    final Member actor=new Member(new SessionKey(UUID.randomUUID(),7),1);
    final Map<Member,Ticket> book=new HashMap<>();
    Ticket issue(Intent intent,int tick){
        var lot=new Lot(UUID.randomUUID(),intent==Intent.BUY?UUID.randomUUID():actor.id(),1,"stone_t3",3,120,123);
        var t=new Ticket(UUID.randomUUID(),lot,intent,tick);
        book.put(actor,t);
        return t;
    }

    @Test void staleButtonDoesNotConsumeAnotherIntentOrAllowReplay(){
        for(Intent before:Intent.values())for(Intent after:Intent.values()){
            var old=issue(before,50);
            var current=issue(after,60);
            assertNull(takeConfirmation(book,actor,old.key().toString(),61));
            assertNull(takeConfirmation(book,actor,null,62));
            assertNull(takeConfirmation(book,actor,current.lot().id().toString(),63));
            assertSame(current,takeConfirmation(book,actor,current.key().toString(),64));
            assertNull(takeConfirmation(book,actor,current.key().toString(),64));
            assertTrue(book.isEmpty());
        }
    }

    @Test void expiresAt400EvenAcrossTickWrapAndWrongClickDoesNotExtend(){
        int start=Integer.MAX_VALUE-40;
        for(int age:new int[]{399,400,401}){
            var t=issue(Intent.BUY,start);
            assertNull(takeConfirmation(book,actor,"bad",start+398));
            assertSame(age==399?t:null,takeConfirmation(book,actor,t.key().toString(),start+age));
            assertTrue(book.isEmpty());
        }
    }

    @Test void wrongOwnerGenerationAndEpochCannotConsume(){
        var t=issue(Intent.RETURN,1);
        String key=t.key().toString();
        assertNull(takeConfirmation(book,new Member(actor.session(),2),key,2));
        assertNull(takeConfirmation(book,new Member(new SessionKey(actor.id(),8),1),key,2));
        assertNull(takeConfirmation(book,new Member(new SessionKey(UUID.randomUUID(),7),1),key,2));
        assertSame(t,takeConfirmation(book,actor,key,3));
    }
}
