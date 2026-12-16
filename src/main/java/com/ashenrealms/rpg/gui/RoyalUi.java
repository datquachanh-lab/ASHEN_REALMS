package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.character.*;
import com.ashenrealms.rpg.resources.*;
import com.ashenrealms.rpg.stats.*;
import net.kyori.adventure.key.Key;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.format.NamedTextColor;
import org.bukkit.entity.Player;
import org.bukkit.event.*;
import org.bukkit.event.player.*;
import java.util.*;

/** Optional 1.21.4 inventory title overlay. The font contract lives in ui/royal/build.py. */
public final class RoyalUi implements Listener {
    public static final UUID PACK = UUID.fromString("6573a410-1d05-4b86-872f-42cdb7e29082");
    private static final Set<Player> loaded = Collections.newSetFromMap(new IdentityHashMap<>());

    @EventHandler public void status(PlayerResourcePackStatusEvent e) {
        if (!PACK.equals(e.getID())) return;
        if (e.getStatus() == PlayerResourcePackStatusEvent.Status.SUCCESSFULLY_LOADED && e.getPlayer().isOnline())
            loaded.add(e.getPlayer());
        else loaded.remove(e.getPlayer());
    }
    @EventHandler public void quit(PlayerQuitEvent e) { loaded.remove(e.getPlayer()); }
    public static void clear() { loaded.clear(); }
    static boolean ready(Player p) { return loaded.contains(p); }

    private final StringBuilder text = new StringBuilder();
    private int cursor = 32;
    private boolean fits = true;

    private void put(int x, int glyph, int width) {
        text.append((char)(0xe100 + x - cursor)).append((char)glyph);
        cursor = x + width + 1;
    }
    public RoyalUi() {}
    RoyalUi(int page) {
        for (int i=0; i<(page<3 ? 8 : 12); i++) put(i%4*56, 0xe300+12*page+i, 56);
    }
    Component title() {
        return Component.text(text.toString(), NamedTextColor.WHITE).font(Key.key("ashen:royal"));
    }
    static Component page(int page) { return new RoyalUi(page).title(); }

    void value(int x, int row, Object data, int limit) {
        String s = data.toString();
        if (s.length()>limit || !s.chars().allMatch(c -> c>=32 && c<=126)) { fits=false; return; }
        for (int i=0; i<s.length(); i++) put(x+i*4,0xe400+96*row+s.charAt(i)-32,3);
    }
    static Component profile(CharacterData d, CharacterStats stats, ResourceSnapshot pool) {
        if (!d.hasRace() || d.gender()==null) return null;
        RoyalUi ui = new RoyalUi(5);
        int look = d.getRace().ordinal()*2 + (d.gender()==CharacterGender.MALE ? 0 : 1);
        ui.put(13,0xe350+look*2,44);
        ui.put(13,0xe351+look*2,44);
        ui.value(85,0,d.getUsername(),14);
        ui.value(105,1,d.getRace().getDisplayName(),9);
        if (d.hasPlayerClass()) ui.value(88,2,d.getPlayerClass().getDisplayName(),13);
        else ui.put(88,0xe382,62);
        ui.value(177,3,d.getLevel(),9);
        ui.value(177,4,d.getXp(),9);
        ui.value(177,5,d.getCurrentFloor(),9);
        ui.value(177,6,d.getGold(),9);
        ui.put(115,d.isTutorialCompleted()?0xe381:0xe380,62);
        for (ResourceType type : ResourceType.values()) {
            int i=type.ordinal();
            double cur=pool.getCurrent(type), max=pool.getMax(type);
            for (int j=0; j<PlayerJournal.filled(cur,max); j++) ui.put(94+j*4,0xe370+i,4);
            ui.value(163,7+i,Math.round(cur)+"/"+Math.round(max),12);
        }
        StatType[] types={StatType.STR,StatType.INT,StatType.VIT,StatType.AGI,StatType.DEX,
                StatType.WIS,StatType.DEF,StatType.CRIT,StatType.RES};
        for (int i=0; i<types.length; i++) {
            String s=PlayerJournal.number(stats.getFinal(types[i]))+(types[i]==StatType.CRIT?"%":"");
            ui.value(i<5?57:161,11+i%5,s,10);
        }
        return ui.fits ? ui.title() : null;
    }
}
