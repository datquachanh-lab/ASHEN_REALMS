package com.ashenrealms.rpg.listeners;

import java.util.*;
import net.kyori.adventure.text.*;
import net.kyori.adventure.text.event.ClickEvent;
import net.kyori.adventure.text.format.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class ChatNoticeTest {
    @Test void labelsRemainDistinctWithoutColourAndResetBoldBeforeDetails(){
        Set<String> labels=new HashSet<>();
        for(var kind:ChatNotice.values()){
            String line=kind.line("150 vàng");
            assertTrue(line.contains("§l"));
            assertTrue(line.endsWith("§r §8│ §f150 vàng"));
            assertTrue(labels.add(line.replaceAll("§.","").split(" │ ")[0]));
            var header=kind.heading("Kim");
            assertNull(header.clickEvent());
            assertEquals(TextDecoration.State.TRUE,header.children().getFirst().decoration(TextDecoration.BOLD));
            assertEquals(NamedTextColor.WHITE,header.children().getLast().color());
        }
    }
    @Test void noConsentOnTimerOrSpace(){
        for(boolean danger:new boolean[]{true,false}){
            String command="/ah confirm "+UUID.randomUUID();
            var timer=ChatNotice.confirm("Xác nhận",command,danger);
            assertNull(timer.clickEvent());
            assertEquals("20 giây  ",((TextComponent)timer).content());
            assertEquals(1,timer.children().size());
            var button=timer.children().getFirst();
            assertEquals(ClickEvent.runCommand(command),button.clickEvent());
            assertNotNull(button.hoverEvent());
            assertEquals(danger?NamedTextColor.RED:NamedTextColor.GREEN,button.color());
        }
    }
    @Test void inviteNamesAndTimersAreInert(){
        var id=UUID.randomUUID();
        for(var invite:List.of(InviteMessage.party("QA",id),InviteMessage.guild("QA","Dawn",id))){
            var nodes=invite.children();
            assertNull(invite.clickEvent());
            assertEquals(2,nodes.stream().filter(n->n.clickEvent()!=null).count());
            assertTrue(nodes.stream().anyMatch(n->n instanceof TextComponent t && t.content().contains("30 giây") && n.clickEvent()==null));
            for(var n:nodes)if(n.clickEvent()!=null)assertTrue(n.clickEvent().value().endsWith(" "+id));
        }
    }
}
