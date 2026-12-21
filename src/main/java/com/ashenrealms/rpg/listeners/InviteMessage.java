package com.ashenrealms.rpg.listeners;

import java.util.UUID;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.event.ClickEvent;
import static net.kyori.adventure.text.format.NamedTextColor.*;

final class InviteMessage {
    private InviteMessage(){}
    static Component guild(String name,String guild,UUID token){
        return prompt(name+" mời bạn vào bang "+guild,"guild"," "+token);
    }
    static Component party(String name,UUID token){
        return prompt(name+" mời bạn vào tổ đội","party"," "+name+" "+token);
    }
    private static Component prompt(String title,String group,String suffix){
        String prefix="/ashen "+group+" ";
        return Component.text(title,GOLD)
                .append(Component.text(" · 30 giây\n",GRAY))
                .append(Component.text("[Tham gia]",GREEN).clickEvent(ClickEvent.runCommand(prefix+"accept"+suffix)))
                .append(Component.text("   "))
                .append(Component.text("[Từ chối]",RED).clickEvent(ClickEvent.runCommand(prefix+"decline"+suffix)));
    }
}
