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
    public static final UUID FORGE_PACK = UUID.fromString("05c85fe9-2681-4694-b790-32a9ae499fde");

    public static final UUID JOURNAL_PACK=UUID.fromString("2c54b170-035f-450a-b61f-972cec8ea99f");
    static final UUID PANEL_PACK=UUID.fromString("274a13e0-da33-4c64-a90f-a8a5f8aa91dc");
    static final UUID COMPACT_PACK=UUID.fromString("1c9f377d-1868-46be-8a4f-24a6ae3e6326");
    static final String COMPACT_SHA1="a087d3885561d10c9deecade50824850d969a849";
    static final String GUIDE_SHA1="a793ae15ce4aa772b82e9f1f4a52a09e4eea9a33";
    static final String FIT_SHA1="b54edd98e30e07cf6b7050a2ebc4aa0194b43b73";
    static final String PANEL_SHA1="365cbfeb9e10cae3019990fe5132b2a784a0b547";
    static final String JOURNAL_SHA1="af41e5277075ecf6c105fdcd4125456d880c9d30";
    // Disabled by default. A separate server pack or R4 owns delivery if configured.
    static boolean offer(String url, boolean serverPack, boolean r4) {
        if (serverPack || r4 || url==null || url.isBlank()) return false;
        try {
            var uri=java.net.URI.create(url);
            return uri.getHost()!=null && uri.getUserInfo()==null && uri.getFragment()==null
                    && ("https".equalsIgnoreCase(uri.getScheme())
                    || ("http".equalsIgnoreCase(uri.getScheme()) && "127.0.0.1".equals(uri.getHost())));
        } catch (IllegalArgumentException badUrl) { return false; }
    }

    // Panel and Fit share the same glyph contract, but not the same archive.
    record Archive(UUID id, String url, String sha1) {}
    public static final UUID REGALIA_PACK=UUID.fromString("6228db7e-000b-47ee-8ea8-79f0d8fa455e");
    public static final String REGALIA_SHA1="b471da89c0ad4f8841c0372cfb0cf191c6b3fdcf";
    static final UUID FOUNDRY_PACK=UUID.fromString("b2252c63-0c3e-45a9-b808-6384d15c243b");
    static Archive foundry(String url, Archive fallback) {
        return url == null || url.isBlank() ? fallback :
                new Archive(FOUNDRY_PACK,url,"96ddbcc27c53323862be476318cc2402d3f41e7b");
    }
    static final String SENTINEL_SHA1 = "3710097ef7e63ca778a5396db641de79de9e954c";
    static Archive sentinel(String url, Archive fallback) {
        return url == null || url.isBlank() ? fallback : new Archive(COMPACT_PACK,url,SENTINEL_SHA1);
    }

    static final String ATELIER_SHA1 = "8ff4d943d24ea680bf4c6d6cdbe8919df9fcd555";
    static Archive atelier(String url, Archive fallback) {
        return url == null || url.isBlank() ? fallback : new Archive(COMPACT_PACK, url, ATELIER_SHA1);
    }

    static Archive archive(String compact, String guide, String fit, String panel, String journal) {
        return compact == null ? archive(guide,fit,panel,journal) : new Archive(COMPACT_PACK,compact,COMPACT_SHA1);
    }

    static Archive archive(String guide, String fit, String panel, String journal) {
        return guide == null ? archive(fit, panel, journal) : new Archive(PANEL_PACK, guide, GUIDE_SHA1);
    }

    static Archive archive(String fit, String panel, String journal) {
        if (fit!=null) return new Archive(PANEL_PACK,fit,FIT_SHA1);
        if (panel!=null) return new Archive(PANEL_PACK,panel,PANEL_SHA1);
        return new Archive(JOURNAL_PACK,journal,JOURNAL_SHA1);
    }

    public record Offers(org.bukkit.plugin.java.JavaPlugin plugin) implements Listener {
        @EventHandler public void join(PlayerJoinEvent event) {
            if(plugin instanceof com.ashenrealms.rpg.AshenRPG core && core.guardedLogin())return;
            admit(event.getPlayer());
        }
        public void admit(Player p) {
            var cfg=plugin.getConfig();
            var local=plugin instanceof com.ashenrealms.rpg.AshenRPG core ? core.getAppearance() : null;
            String remote=plugin instanceof com.ashenrealms.rpg.AshenRPG core ? core.expeditionUrl() : null;
            String regalia=local==null?null:local.regaliaUrl();
            var pack=remote!=null ? new Archive(REGALIA_PACK,remote,ExpeditionPack.clientHash(remote))
                    : regalia!=null ? new Archive(REGALIA_PACK,regalia,local.regaliaSha1()) : foundry(cfg.getString("royal-ui.foundry-url"),sentinel(cfg.getString("royal-ui.sentinel-url"),atelier(cfg.getString("royal-ui.atelier-url"),archive(cfg.getString("royal-ui.compact-url"),cfg.getString("royal-ui.guide-url"),cfg.getString("royal-ui.fit-url"),cfg.getString("royal-ui.panel-url"),
                    cfg.getString("royal-ui.journal-url")))));
            if (!offer(pack.url(),plugin.getServer().getServerResourcePack()!=null,regalia==null && cfg.getBoolean("r4-local.enabled"))) return;
            plugin.getServer().getScheduler().runTask(plugin,()->{
                if(plugin instanceof com.ashenrealms.rpg.AshenRPG core && !core.authenticated(p))return;
                if (!p.isOnline() || plugin.getServer().getPlayer(p.getUniqueId())!=p || ready(p)) return;
                if(remote!=null && !expedition.begin(p))return;
                try {
                    p.addResourcePack(pack.id(),pack.url(),HexFormat.of().parseHex(pack.sha1()),"Ashen Realms • Royal UI",false);
                } catch (RuntimeException unavailable) {
                    expedition.remove(p);
                    plugin.getLogger().warning("Royal UI unavailable. Keeping basic menus ("+unavailable.getClass().getSimpleName()+")");
                }
            });
        }
    }

    // Player objects have connection lifetime. Do not share pack state between reconnects.
    static final class Packs<P> {
        private final Map<P,Set<UUID>> sessions = new IdentityHashMap<>();
        boolean ready(P p) { return sessions.containsKey(p); }
        boolean forge(P p) { return sessions.getOrDefault(p,Set.of()).contains(FORGE_PACK) || journal(p); }
        boolean regalia(P p) { return sessions.getOrDefault(p,Set.of()).contains(REGALIA_PACK); }
        boolean foundry(P p) { return regalia(p) || sessions.getOrDefault(p,Set.of()).contains(FOUNDRY_PACK); }
        boolean compact(P p) { return foundry(p) || sessions.getOrDefault(p,Set.of()).contains(COMPACT_PACK); }
        boolean panel(P p) { return compact(p) || sessions.getOrDefault(p,Set.of()).contains(PANEL_PACK); }
        boolean journal(P p) { return panel(p) || sessions.getOrDefault(p,Set.of()).contains(JOURNAL_PACK); }
        void reset(P p) { sessions.remove(p); }

        boolean update(P p, UUID id, PlayerResourcePackStatusEvent.Status status, boolean online) {
            if (!PACK.equals(id) && !FORGE_PACK.equals(id) && !JOURNAL_PACK.equals(id) && !PANEL_PACK.equals(id) && !COMPACT_PACK.equals(id) && !FOUNDRY_PACK.equals(id) && !REGALIA_PACK.equals(id)) return false;
            if (online && status==PlayerResourcePackStatusEvent.Status.SUCCESSFULLY_LOADED) {
                sessions.computeIfAbsent(p,k->new HashSet<>()).add(id);
                return false;
            }
            var current=sessions.get(p);
            if (current==null || !current.remove(id)) return false;
            if (current.isEmpty()) reset(p);
            return true;
        }
    }
    private static final Packs<Player> loaded=new Packs<>();
    private static final ExpeditionPack.Sessions<Player> expedition=new ExpeditionPack.Sessions<>();
    private ExpeditionPack.ServerPack serverPack;
    private boolean expeditionOnly;
    public RoyalUi(boolean expeditionOnly,ExpeditionPack.ServerPack serverPack){
        this.expeditionOnly=expeditionOnly;
        this.serverPack=serverPack;
    }
    @EventHandler public void status(PlayerResourcePackStatusEvent e) {
        Player p=e.getPlayer();
        if(serverPack!=null && !serverPack.matches(e.getID()))return;
        if(expeditionOnly && (!REGALIA_PACK.equals(e.getID()) || !expedition.accept(p,e.getStatus())))return;
        boolean journal=loaded.journal(p);
        boolean panel=loaded.panel(p);
        boolean compact=loaded.compact(p);
        boolean foundry=loaded.foundry(p);
        if (!loaded.update(p,serverPack==null?e.getID():REGALIA_PACK,e.getStatus(),p.isOnline()) || !p.isOnline()) return;
        // An open title and its custom items belong to the previous client pack.
        if (p.getOpenInventory().getTopInventory().getHolder() instanceof AshenGuiHolder menu
                && (!ready(p) || (compact && !loaded.compact(p) && menu.getGuiType()==AshenGuiHolder.GuiType.PROFILE)
                || (panel && !loaded.panel(p)) || (journal!=loaded.journal(p) && menu.getGuiType()==AshenGuiHolder.GuiType.SKILLS)
                || (menu.getGuiType()==AshenGuiHolder.GuiType.BLACKSMITH && (!loaded.forge(p) || (foundry && !loaded.foundry(p)))))) {
            p.closeInventory();
        }
    }
    @EventHandler public void quit(PlayerQuitEvent e) { loaded.reset(e.getPlayer()); expedition.remove(e.getPlayer()); }
    public static void clear() { loaded.sessions.clear(); expedition.clear(); }
    static boolean ready(Player p) { return loaded.ready(p); }
    static boolean compact(Player p) { return loaded.compact(p); }
    static boolean panel(Player p) { return loaded.panel(p); }
    static int bookSlot(Player p) { return loaded.journal(p) ? 4 : 13; }
    public static boolean regalia(Player p) { return loaded.regalia(p); }
    static boolean foundry(Player p) { return loaded.foundry(p); }
    static boolean forge(Player p) { return loaded.forge(p); }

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
    static final String ORIGINS_SHA1="4bb094fabb1a6aa7afb32ea6b4dac512ae1bd9ca";
    public static final String ATLAS_SHA1="3a98e09ffe8b7eb052800e260e0447436bcf641e";
    public static final String NDC_SHA1="6e5203fa5dbd74c0660c2be9895025f18d5243a1";
    public static final String HUNT_SHA1="e7acda1ef82547102e058be63aef85f4004243ee";
    static Component hunt(int floor){
        if(floor<1 || floor>7)throw new IllegalArgumentException("Hunt floor");
        var title=new RoyalUi();
        for(int i=0;i<12;i++)title.put(i%4*56,0xee00+(floor-1)*12+i,56);
        return title.title();
    }
    static boolean supportsSteps(String hash) {
        return STEPS_SHA1.equals(hash) || ATLAS_SHA1.equals(hash) || HUNT_SHA1.equals(hash);
    }
    static final String STEPS_SHA1="b5579a527d03028dbd76ea433d2737432947e5d3";
    static Component step(int page){
        if(page<0 || page>7)throw new IllegalArgumentException("Unknown selection page");
        var title=new RoyalUi();
        for(int i=0;i<12;i++)title.put(i%4*56,0xed10+page*12+i,56);
        for(int i=0;i<12;i++)title.put(i%4*56,0xeb10+i,56);
        return title.title();
    }
    static Component origins(){
        var title=new RoyalUi();
        for(int i=0;i<12;i++)title.put(i%4*56,0xed00+i,56);
        for(int i=0;i<12;i++)title.put(i%4*56,0xeb10+i,56);
        return title.title();
    }
    static Component page(int page) { return new RoyalUi(page).title(); }

    static Component skillsTitle(boolean panel) {
        RoyalUi ui = new RoyalUi(3);
        if (!panel) return ui.title();
        for (int i = 0; i < 12; i++) ui.put(i % 4 * 56, 0xeb30 + i, 56);
        return ui.title();
    }

    static Component forgeTitle(boolean panel) {
        RoyalUi ui=new RoyalUi(4);
        if (!panel) return ui.title();
        for (int i=0;i<12;i++) ui.put(i%4*56,0xeb00+i,56);
        return ui.title().color(net.kyori.adventure.text.format.TextColor.color(0xfbf2c6));
    }
    static Component profileTitle(Component title, boolean panel) {
        return title==null || !panel ? title :
                title.color(net.kyori.adventure.text.format.TextColor.color(0xfdf1c7));
    }

    void value(int x, int row, Object data, int limit) {
        String s = data.toString();
        if (s.length()>limit || !s.chars().allMatch(c -> c>=32 && c<=126)) { fits=false; return; }
        for (int i=0; i<s.length(); i++) put(x+i*4,0xe400+96*row+s.charAt(i)-32,3);
    }
    static Component profile(CharacterData d, CharacterStats stats, ResourceSnapshot pool) {
        return profile(d,stats,pool,false);
    }

    static Component profile(CharacterData d, CharacterStats stats, ResourceSnapshot pool, boolean compact) {
        return profile(d,stats,pool,compact,null);
    }
    static Component profile(CharacterData d, CharacterStats stats, ResourceSnapshot pool, boolean compact,
                             com.ashenrealms.rpg.world.TowerPortal.Place place) {
        if (!d.hasRace() || d.gender()==null) return null;
        RoyalUi ui = new RoyalUi(5);
        int look = d.getRace().ordinal()*2 + (d.gender()==CharacterGender.MALE ? 0 : 1);
        ui.put(13,0xe350+look*2,44);
        ui.put(13,0xe351+look*2,44);
        String name=d.getUsername();
        if (compact && name.length()>14 && name.length()<=16 && name.chars().allMatch(c -> c>=32 && c<=126)) {
            // Glyphs advance 4 units. Compact alone has a half-unit backspace.
            // Restore an integral cursor before placing the next field.
            for (int i=0;i<name.length();i++) {
                ui.put(85+i*4,0xe400+name.charAt(i)-32,3);
                ui.text.append((char)0xe390);
            }
            if (name.length()==15) ui.text.append((char)0xe390);
            ui.cursor-=8;
        } else ui.value(85,0,name,14);
        ui.value(105,1,d.getRace().getDisplayName(),9);
        if (d.hasPlayerClass()) ui.value(88,2,d.getPlayerClass().getDisplayName(),13);
        else ui.put(88,0xe382,62);
        ui.value(177,3,d.getLevel(),9);
        ui.value(177,4,d.getXp(),9);
        ui.value(177,5,place==null?d.getCurrentFloor():place.compact(),9);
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
