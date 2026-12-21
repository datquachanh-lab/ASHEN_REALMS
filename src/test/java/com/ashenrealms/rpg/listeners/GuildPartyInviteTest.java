package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.character.GuildManager.*;
import com.ashenrealms.rpg.database.GuildPreviewFixture;
import com.ashenrealms.rpg.listeners.PartyManager.Seat;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.event.ClickEvent;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import java.nio.file.Path;
import java.util.*;
import static com.ashenrealms.rpg.listeners.PartyManager.Result.*;
import static org.junit.jupiter.api.Assertions.*;

class GuildPartyInviteTest {
    private static void buttons(Component msg,String group,String suffix){
        assertNull(msg.clickEvent());
        var actions=msg.children().stream().map(Component::clickEvent).filter(Objects::nonNull).toList();
        assertEquals(List.of(ClickEvent.runCommand("/ashen "+group+" accept "+suffix),
                ClickEvent.runCommand("/ashen "+group+" decline "+suffix)),actions);
    }

    @Test void replacedGuildInviteCannotBeAcceptedOrDeclinedFromOldMessage(@TempDir Path dir)throws Exception{
        try(var fixture=new GuildPreviewFixture()){
            fixture.open(dir);
            var service=fixture.service();
            var leader=fixture.leader();
            var guest=fixture.recipient();
            assertTrue(service.leave(guest).join());
            var inbox=new HashMap<Member,Invitation>();
            int now=Integer.MAX_VALUE-12;
            var old=service.invite(leader,guest,now);
            inbox.put(guest,old);
            assertNull(PaperGuild.takeOffer(inbox,guest,old.token().toString(),now+600));
            var fresh=service.invite(leader,guest,now+601);
            inbox.put(guest,fresh);
            String id=fresh.token().toString();
            buttons(InviteMessage.guild("QA0","Dawn",fresh.token()),"guild",id);
            assertNull(PaperGuild.takeOffer(inbox,guest,old.token().toString(),now+602));
            assertNull(PaperGuild.takeOffer(inbox,guest,"",now+603));
            assertNull(PaperGuild.takeOffer(inbox,new Member(guest.session(),guest.generation()+1),id,now+604));
            assertEquals(2,service.list(leader).join().size());
            assertTrue(service.accept(guest,PaperGuild.takeOffer(inbox,guest,id,now+1200),now+1200).join());
            assertNull(PaperGuild.takeOffer(inbox,guest,id,now+1200));
            assertEquals(3,service.list(leader).join().size());
            assertTrue(service.leave(guest).join());
            var manual=service.invite(leader,guest,10);
            inbox.put(guest,manual);
            assertSame(manual,PaperGuild.takeOffer(inbox,guest,null,11));
        }
    }

    @Test void sameLeaderSameTickNewInvitationAndReplay(){
        var parties=new PartyManager();
        var leader=ValtheraPartyTest.seat();
        var guest=ValtheraPartyTest.seat();
        assertEquals(OK,parties.create(leader));
        assertEquals(OK,parties.invite(leader,guest,10));
        String old=parties.tokenFor(guest).toString();
        assertEquals(OK,parties.answer(guest,leader,10,false,old));
        assertEquals(OK,parties.invite(leader,guest,10));
        var fresh=parties.tokenFor(guest);
        buttons(InviteMessage.party("QA0",fresh),"party","QA0 "+fresh);
        assertNull(parties.tokenFor(new Seat(guest.session(),guest.generation()+1)));
        for(boolean accept:List.of(false,true))assertEquals(EXPIRED,parties.answer(guest,leader,11,accept,old));
        assertNull(parties.roster(guest));
        assertEquals(OK,parties.answer(guest,leader,609,true,fresh.toString()));
        assertEquals(EXPIRED,parties.answer(guest,leader,609,true,fresh.toString()));
        assertEquals(List.of(leader,guest),parties.roster(leader).members());
    }

    @Test void partyExpiryAndLogout(){
        var parties=new PartyManager();
        var leader=ValtheraPartyTest.seat();
        var guest=ValtheraPartyTest.seat();
        assertEquals(OK,parties.create(leader));
        assertEquals(OK,parties.invite(leader,guest,1));
        assertEquals(EXPIRED,parties.answer(guest,leader,601,true,parties.tokenFor(guest).toString()));
        assertEquals(OK,parties.invite(leader,guest,602));
        var id=parties.tokenFor(guest);
        parties.quit(leader.session());
        assertNull(parties.tokenFor(guest));
        assertEquals(EXPIRED,parties.answer(guest,leader,603,true,id.toString()));
        assertNull(parties.roster(guest));
    }
}
