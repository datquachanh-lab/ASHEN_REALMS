package com.ashenrealms.rpg.listeners;

import java.util.*;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.event.ClickEvent;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class ReceiptLinksTest {
    private static List<ClickEvent> clicks(Component bar) {
        return bar.children().stream().map(Component::clickEvent).filter(Objects::nonNull).toList();
    }

    @Test void eachChannelCanPageAndReturnWithoutSendingMutationCommands() {
        UUID a=UUID.randomUUID(), b=UUID.randomUUID();
        for(var channel:ReceiptLinks.values()){
            String root=switch(channel){
                case TRADE->"/trade history";
                case AUCTION->"/ah history";
                case VAULT->"/ashen guild vault history";
            };
            String prefix=root.substring(root.indexOf(' ')+1);
            var initial=channel.parse(prefix.split(" "));
            assertTrue(clicks(channel.controls(initial,null)).isEmpty());
            assertEquals(List.of(ClickEvent.runCommand(root+" before "+a)),clicks(channel.controls(initial,a)));
            var older=channel.parse((prefix+" before "+a).split(" "));
            assertEquals(new ReceiptLinks.Query(null,a),older);
            assertEquals(List.of(ClickEvent.runCommand(root),ClickEvent.runCommand(root+" before "+b)),
                    clicks(channel.controls(older,b)));
            assertEquals(List.of(ClickEvent.runCommand(root)),clicks(channel.controls(older,null)));
            assertEquals(new ReceiptLinks.Query(a,null),channel.parse((prefix+" "+a).split(" ")));
            assertThrows(IllegalArgumentException.class,()->channel.controls(older,a));
        }
    }

    @Test void rejectTruncatedExtraAndCrossChannelArguments() {
        for(String raw:List.of("history before","history 1-2-3-4-5","history next "+UUID.randomUUID(),
                "history before "+UUID.randomUUID()+" confirm","confirm "+UUID.randomUUID(),"guild vault history"))
            assertThrows(IllegalArgumentException.class,()->ReceiptLinks.TRADE.parse(raw.split(" ")));
        assertThrows(IllegalArgumentException.class,()->ReceiptLinks.VAULT.parse(new String[]{"history"}));
    }
}
