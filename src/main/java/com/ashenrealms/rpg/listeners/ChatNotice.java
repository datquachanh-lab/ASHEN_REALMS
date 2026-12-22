package com.ashenrealms.rpg.listeners;

import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.event.ClickEvent;
import net.kyori.adventure.text.format.NamedTextColor;
import static net.kyori.adventure.text.format.NamedTextColor.*;
import static net.kyori.adventure.text.format.TextDecoration.BOLD;

/** Server notices only. Never parse player chat as formatting or attach commands to the whole line. */
enum ChatNotice {
    PARTY("✦ TỔ ĐỘI",AQUA,"b"), GUILD("◆ BANG HỘI",LIGHT_PURPLE,"d"),
    TRADE("⇄ TRAO ĐỔI",GOLD,"6"), MARKET("◆ CHỢ NEXUS",GOLD,"6"),
    QUEST("✦ NHIỆM VỤ",YELLOW,"e"), REWARD("★ PHẦN THƯỞNG",GREEN,"a"),
    DONE("✓ THÀNH CÔNG",GREEN,"a"), WARNING("! CHÚ Ý",RED,"c");

    private final String tag,code;
    private final NamedTextColor color;
    ChatNotice(String tag,NamedTextColor color,String code){
        this.tag=tag;
        this.color=color;
        this.code=code;
    }
    String line(String body){
        return "§"+code+"§l"+tag+"§r §8│ §f"+body;
    }
    Component heading(String text){
        return Component.empty().append(Component.text(tag,color,BOLD))
                .append(Component.text(" │ ",DARK_GRAY)).append(Component.text(text,WHITE));
    }
    Component timed(String text,int seconds){
        return heading(text).append(Component.text(" · "+seconds+" giây",YELLOW,BOLD));
    }
    static Component action(String label,String command,boolean danger){
        return Component.text("["+label+"]",danger?RED:GREEN,BOLD)
                .hoverEvent(Component.text(label+" · Nhấp để thực hiện",YELLOW))
                .clickEvent(ClickEvent.runCommand(command));
    }
    static Component confirm(String label,String command,boolean danger){
        return Component.text("20 giây  ",YELLOW,BOLD).append(action(label,command,danger));
    }
}
