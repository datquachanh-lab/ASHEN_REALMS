package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.character.GuildManager;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.world.TowerPortal;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;
import net.kyori.adventure.text.Component;
import static net.kyori.adventure.text.format.NamedTextColor.*;

/** Main-thread publication, read-only lookups by exact player handle from plugin threads. */
final class TowerDisplay {
    static final Set<String> FIELDS=Set.of("level","race","class","guild","party_size","location","floor");
    record Card(Life life,long characterGeneration,Map<String,String> values){
        Card{values=Map.copyOf(values);}
        Component header(){
            return Component.text("✦  ASHEN REALMS  ✦",GOLD)
                    .append(Component.text("\n"+values.get("location")+"  ·  Cấp "+values.get("level"),YELLOW))
                    .append(Component.text("  ·  "+values.get("race")+" / "+values.get("class"),WHITE));
        }
        Component footer(){
            return Component.text("Bang  ",GOLD).append(Component.text(values.get("guild"),WHITE))
                    .append(Component.text("    ✦    Tổ đội  ",GOLD))
                    .append(Component.text(values.get("party_size")+"/5",AQUA));
        }
    }
    static Card card(Life life,CharacterData row,String world,int count){
        if(life==null||life.session().sessionEpoch()<=0||row==null||row.generation()<1||!life.id().equals(row.getUuid())
                ||!row.hasRace()||row.getLevel()<1||count<0||count>PartyManager.LIMIT||world==null)return null;
        var place=TowerPortal.place(world);
        if(place==null)return null;
        var guild=GuildManager.parse(row.getGuildId());
        return new Card(life,row.generation(),Map.of(
                "race",row.getRace().getDisplayName(),"level",Integer.toString(row.getLevel()),
                "class",row.hasPlayerClass()?row.getPlayerClass().getDisplayName():"Chưa chọn",
                "location",place.label(),"floor",place.floorNumber(),
                "guild",guild==null?"—":guild.name(),"party_size",Integer.toString(count)));
    }

    // Player.equals may match a new login. Never resolve a stale handle by UUID.
    private record Key(Object handle){
        @Override public int hashCode(){return System.identityHashCode(handle);}
        @Override public boolean equals(Object o){return o instanceof Key k&&handle==k.handle;}
    }
    private record Entry(Card card,long written,java.util.function.BooleanSupplier access){}
    private final Map<Key,Entry> entries=new ConcurrentHashMap<>();
    void put(Object player,Card card,long now){
        put(player,card,now,()->true);
    }
    void put(Object player,Card card,long now,java.util.function.BooleanSupplier access){
        var key=new Key(Objects.requireNonNull(player));
        if(card==null || !access.getAsBoolean())entries.remove(key);
        else entries.put(key,new Entry(card,now,access));
    }
    void retire(Life life){entries.values().removeIf(e->e.card.life.equals(life));}
    void clear(){entries.clear();}
    String read(Object player,String field,long now){
        if(field==null)return null;
        String name=field.toLowerCase(Locale.ROOT);
        if(!FIELDS.contains(name))return null;
        var value=player==null?null:entries.get(new Key(player));
        return value==null||now-value.written>=2_000_000_000L||!value.access.getAsBoolean()
                ?"":value.card.values.get(name);
    }
}
