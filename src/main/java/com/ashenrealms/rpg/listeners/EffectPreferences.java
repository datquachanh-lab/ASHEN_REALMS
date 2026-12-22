package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.SessionKey;
import java.util.HashMap;
import java.util.Map;

/** Presentation only. A setting lasts until disconnect, including travel and respawn. */
final class EffectPreferences {
    enum Mode {
        FULL("full","Bản thân, đồng đội và quái"),
        SOLO("solo","Bản thân và quái"),
        LIGHT("light","Chỉ hạt và cảnh báo, ẩn dải 3D");

        final String command, description;
        Mode(String command,String description) {
            this.command=command;
            this.description=description;
        }
        boolean own() { return this!=LIGHT; }
        boolean allies() { return this==FULL; }
        boolean enemies() { return this!=LIGHT; }
    }

    private final Map<SessionKey,Mode> choices=new HashMap<>();

    Mode mode(SessionKey key) { return choices.getOrDefault(key,Mode.FULL); }

    String command(SessionKey key,String[] args) {
        if(key==null || key.sessionEpoch()<=0)return "§eChờ nhân vật vào game.";
        if(args.length==1)return "§6Hiệu ứng · §f"+mode(key).description
                +"\n§7/ashen effects full | solo | light · Chỉ lưu trong phiên này.";
        if(args.length==2)for(var choice:Mode.values()) {
            if(!choice.command.equalsIgnoreCase(args[1]))continue;
            if(choice==Mode.FULL)choices.remove(key);
            else choices.put(key,choice);
            return "§aHiệu ứng · "+choice.description+"§7 (từ đòn tiếp theo, đến khi thoát).";
        }
        return "§e/ashen effects full | solo | light";
    }

    void quit(SessionKey key) { choices.remove(key); }
    void clear() { choices.clear(); }
}
