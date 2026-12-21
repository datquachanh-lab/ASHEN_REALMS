package com.ashenrealms.bridge;

import com.ashenrealms.rpg.AshenRPG;
import me.clip.placeholderapi.expansion.PlaceholderExpansion;
import org.bukkit.OfflinePlayer;
import org.bukkit.plugin.java.JavaPlugin;

/** Optional companion, compiled only against the actual installed PlaceholderAPI jar. */
public final class AshenPlaceholders extends JavaPlugin {
    private Expansion expansion;

    @Override public void onEnable(){
        if(!(getServer().getPluginManager().getPlugin("AshenRPG") instanceof AshenRPG core)||!core.isEnabled())
            throw new IllegalStateException("AshenRPG unavailable");
        var next=new Expansion(core);
        if(!next.register())throw new IllegalStateException("Cannot register ashen placeholders");
        expansion=next;
    }
    @Override public void onDisable(){
        if(expansion!=null){
            expansion.unregister();
            expansion=null;
        }
    }
    private static final class Expansion extends PlaceholderExpansion {
        private final AshenRPG core;
        Expansion(AshenRPG core){this.core=core;}
        @Override public String getIdentifier(){return "ashen";}
        @Override public String getAuthor(){return "AshenRealms";}
        @Override public String getVersion(){return "1.0.0";}
        @Override public boolean persist(){return true;}
        @Override public String onRequest(OfflinePlayer player,String params){
            return core.displayPlaceholder(player,params);
        }
    }
}
