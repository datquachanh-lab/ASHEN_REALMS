package com.ashenrealms.rpg.listeners;

import java.util.UUID;
import net.kyori.adventure.text.Component;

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
        return (group.equals("party")?ChatNotice.PARTY:ChatNotice.GUILD).timed(title,30)
                .append(Component.newline())
                .append(ChatNotice.action("Tham gia",prefix+"accept"+suffix,false))
                .append(Component.text("   "))
                .append(ChatNotice.action("Từ chối",prefix+"decline"+suffix,true));
    }
}
